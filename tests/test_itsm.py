# -*- coding: utf-8 -*-
"""MCIE ITSM : tests automatiques (python3 tests/test_itsm.py). Base temporaire, rien n'est modifié sur la machine."""
import datetime as dt
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
import zlib
from pathlib import Path

TMP = tempfile.mkdtemp(prefix="mcie-itsm-test-")
os.environ["MCIE_ITSM_DATA"], os.environ["MCIE_ITSM_CONF"] = TMP + "/data", TMP + "/itsm.json"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcie-itsm"))
from mcitsm import core, courriel, itil, planifie, server  # noqa: E402

MDP = "Un-Bon-Secret-2026"


class Client:
    def __init__(self, login=None, mdp=MDP):
        self.cookie, self.jeton = "", ""
        if login:
            c, r = self("POST", "/api/connexion", dict(login=login, mdp=mdp))
            assert c == 200 and r.get("ok"), (c, r)
            self.moi = self("GET", "/api/moi")[1]
            self.jeton = self.moi["csrf"]

    def __call__(self, m, chemin, corps=None, entetes=None, brut=False):
        cx = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
        h = {"Content-Type": "application/json", "Cookie": self.cookie, "X-MCIE-Jeton": self.jeton}
        h.update(entetes or {})
        cx.request(m, chemin, corps if isinstance(corps, (bytes, type(None))) else json.dumps(corps), h)
        r = cx.getresponse()
        d = r.read()
        if r.getheader("Set-Cookie"):
            self.cookie = r.getheader("Set-Cookie").split(";")[0]
        self.entetes = r.headers
        cx.close()
        return r.status, d if brut else json.loads(d or b"null")

    def ok(self, *a, **k):
        c, r = self(*a, **k)
        assert c == 200, (a[:2], c, r)
        return r


def setUpModule():
    global PORT, A, SRV
    core.initialiser()
    core.inserer("utilisateur", dict(login="admin", nom="Admin", profil="admin", actif=1, source="local", mdp_hash=core.hacher(MDP), mail="admin@test.example"))
    SRV = server.Serveur(("127.0.0.1", 0), server.Gestion)
    PORT = SRV.server_address[1]
    threading.Thread(target=SRV.serve_forever, daemon=True).start()
    A = Client("admin")
    for l, p in (("tech", "technicien"), ("chef", "superviseur"), ("obs", "observateur"), ("dem1", "demandeur"), ("dem2", "demandeur")):
        A.ok("POST", "/api/o/utilisateur", dict(login=l, nom=l.title(), profil=p, mdp=MDP, mail=l + "@test.example", actif=1))
    global T, C, O, D1, D2, ID
    T, C, O, D1, D2 = (Client(x) for x in ("tech", "chef", "obs", "dem1", "dem2"))
    ID = {r["login"]: r["id"] for r in core.tous("SELECT id,login FROM utilisateur")}


def tearDownModule():
    SRV.shutdown()


def ticket(qui=None, **k):
    return (qui or D1).ok("POST", "/api/itil/ticket", dict(dict(titre="Panne", contenu="texte"), **k))["id"]


class Acces(unittest.TestCase):
    def test_anonyme(self):
        for u in ("/api/moi", "/api/o/ordinateur", "/api/itil/ticket", "/api/param", "/api/document/1"):
            self.assertEqual(Client()("GET", u)[0], 401)

    def test_csrf(self):
        x = Client("dem1")
        x.jeton = "faux"
        self.assertEqual(x("POST", "/api/itil/ticket", dict(titre="x"))[0], 403)

    def test_mauvais_mot_de_passe_puis_blocage(self):
        A.ok("POST", "/api/o/utilisateur", dict(login="bloque", nom="B", profil="demandeur", mdp=MDP))
        codes = [Client()("POST", "/api/connexion", dict(login="bloque", mdp="non"))[0] for _ in range(9)]
        self.assertEqual(codes[:8], [401] * 8)
        self.assertEqual(codes[8], 429)
        server.ECHECS.clear()

    def test_droits_objets(self):
        for u in ("ordinateur", "contrat", "utilisateur", "licence", "kb_article", "sla", "actif"):
            self.assertEqual(D1("GET", "/api/o/" + u)[0], 403, u)
        self.assertEqual(O("POST", "/api/o/ordinateur", dict(nom="x"))[0], 403)
        self.assertEqual(T("POST", "/api/o/contrat", dict(nom="x"))[0], 403)
        self.assertEqual(T("PUT", "/api/o/utilisateur/%d" % ID["tech"], dict(profil="admin"))[0], 403)
        self.assertEqual(C("GET", "/api/param")[0], 403)
        self.assertEqual(T("GET", "/api/admin/journal")[0], 403)

    def test_ticket_d_autrui_invisible(self):
        i = ticket(D1, titre="Secret de dem1")
        self.assertEqual(D2("GET", "/api/itil/ticket/%d" % i)[0], 404)
        self.assertEqual(D2("POST", "/api/itil/ticket/%d/evenement" % i, dict(nature="suivi", contenu="x"))[0], 404)
        self.assertNotIn(i, [t["id"] for t in D2.ok("GET", "/api/itil/ticket")["lignes"]])
        self.assertEqual(D2.ok("GET", "/api/recherche?q=Secret"), [])

    def test_suivi_prive_et_document_prive(self):
        i = ticket()
        T.ok("POST", "/api/itil/ticket/%d/evenement" % i, dict(nature="suivi", contenu="motsecretprive", prive=1))
        d = T.ok("POST", "/api/document?objet=itil&id=%d&nom=p.txt&prive=1" % i, b"secret")["id"]
        self.assertNotIn("motsecretprive", json.dumps(D1.ok("GET", "/api/itil/ticket/%d" % i)))
        self.assertEqual(D1("GET", "/api/document/%d" % d)[0], 403)
        self.assertEqual(D1.ok("GET", "/api/itil/ticket?q=motsecretprive")["total"], 0)
        self.assertEqual(T("GET", "/api/document/%d" % d, brut=True), (200, b"secret"))

    def test_demandeur_ne_pilote_pas(self):
        i = ticket(priorite=6, impact=5, attribues=[ID["tech"]], demandeurs=[ID["dem2"]], ouvert="2020-01-01")
        t = D1.ok("GET", "/api/itil/ticket/%d" % i)
        self.assertEqual([(a["role"], a["utilisateur_id"]) for a in t["acteurs"]], [("demandeur", ID["dem1"])])
        self.assertEqual(t["impact"], 3)
        self.assertTrue(t["ouvert"] > "2026")
        self.assertEqual(D1("PUT", "/api/itil/ticket/%d" % i, dict(statut="clos"))[0], 403)
        self.assertEqual(D1("DELETE", "/api/itil/ticket/%d" % i)[0], 403)
        self.assertEqual(D1("POST", "/api/itil/ticket/%d/evenement" % i, dict(nature="solution", contenu="x"))[0], 403)

    def test_document_html_non_execute(self):
        i = ticket()
        d = D1.ok("POST", "/api/document?objet=itil&id=%d&nom=x.html" % i, b"<script>alert(1)</script>")["id"]
        self.assertEqual(T("GET", "/api/document/%d?voir=1" % d, brut=True)[0], 200)
        self.assertEqual(T.entetes["Content-Type"], "application/octet-stream")
        self.assertIn("attachment", T.entetes["Content-Disposition"])

    def test_traversee(self):
        for u in ("/../mcitsm/core.py", "/%2e%2e/mcitsm/core.py", "/api/sauvegarde/..%2fitsm.db", "/x/../../etc/passwd"):
            self.assertIn(A("GET", u, brut=True)[0], (404,))

    def test_dernier_admin(self):
        self.assertEqual(A("PUT", "/api/o/utilisateur/%d" % ID["admin"], dict(profil="demandeur"))[0], 400)

    def test_mdp_jamais_renvoye(self):
        self.assertNotIn("pbkdf2", json.dumps(A.ok("GET", "/api/o/utilisateur/%d" % ID["tech"])) + json.dumps(A.ok("GET", "/api/o/utilisateur")))
        A.ok("PUT", "/api/param", dict(smtp_mdp="motsecret", smtp_hote="mail.test"))
        self.assertNotIn("motsecret", json.dumps(A.ok("GET", "/api/param")))
        A.ok("PUT", "/api/param", dict(smtp_mdp="••••••••"))
        self.assertEqual(core.param("smtp_mdp"), "motsecret")
        A.ok("PUT", "/api/param", dict(smtp_hote="autre.test"))
        self.assertEqual(core.param("smtp_mdp"), "")

    def test_2fa(self):
        A.ok("POST", "/api/o/utilisateur", dict(login="deuxfa", nom="D", profil="demandeur", mdp=MDP))
        x = Client("deuxfa")
        s = x.ok("POST", "/api/moi", dict(action="2fa_debut"))["secret"]
        x.ok("POST", "/api/moi", dict(action="2fa_fin", code=core.totp(s)))
        n = Client()
        self.assertEqual(n.ok("POST", "/api/connexion", dict(login="deuxfa", mdp=MDP)), dict(code=True))
        self.assertEqual(n("POST", "/api/connexion", dict(login="deuxfa", mdp=MDP, code="000000"))[0], 401)
        self.assertEqual(n("POST", "/api/connexion", dict(login="deuxfa", mdp=MDP, code=core.totp(s)))[0], 200)

    def test_changement_impose(self):
        A.ok("POST", "/api/o/utilisateur", dict(login="neuf", nom="N", profil="demandeur", mdp=MDP, doit_changer=1))
        x = Client("neuf")
        self.assertEqual(x("GET", "/api/itil/ticket")[0], 403)
        self.assertEqual(x("POST", "/api/moi", dict(action="mdp", ancien=MDP, nouveau="court"))[0], 400)
        x.ok("POST", "/api/moi", dict(action="mdp", ancien=MDP, nouveau="Autre-Secret-2027"))
        self.assertEqual(x("GET", "/api/itil/ticket")[0], 200)

    def test_jeton_api(self):
        j = A.ok("POST", "/api/admin/jeton", dict(nom="supervision", utilisateur_id=ID["tech"]))["jeton"]
        h = {"Authorization": "Bearer " + j}
        i = Client().ok("POST", "/api/itil/ticket", dict(titre="Alerte disque"), h)["id"]
        self.assertEqual(core.val("SELECT source FROM itil WHERE id=?", i), "api")
        self.assertEqual(Client()("GET", "/api/moi", None, {"Authorization": "Bearer mcie_faux"})[0], 401)


class Tickets(unittest.TestCase):
    def test_cycle_complet(self):
        i = ticket(urgence=5)
        u = "/api/itil/ticket/%d" % i
        self.assertEqual(T.ok("GET", u)["priorite"], 4)
        T.ok("POST", u + "/acteur", dict(role="attribue", utilisateur_id=ID["tech"]))
        t = T.ok("GET", u)
        self.assertEqual(t["statut"], "attribue")
        self.assertTrue(t["pris"] and t["ttr"])
        T.ok("PUT", u, dict(statut="attente"))
        D1.ok("POST", u + "/evenement", dict(nature="suivi", contenu="voici"))
        self.assertEqual(T.ok("GET", u)["statut"], "attribue")
        T.ok("POST", u + "/evenement", dict(nature="solution", contenu="fait"))
        self.assertEqual(D1("POST", u + "/solution", dict(accepte=0))[0], 400)
        D1.ok("POST", u + "/solution", dict(accepte=0, texte="toujours en panne"))
        self.assertEqual(T.ok("GET", u)["statut"], "attribue")
        T.ok("POST", u + "/evenement", dict(nature="solution", contenu="refait"))
        D1.ok("POST", u + "/solution", dict(accepte=1))
        self.assertEqual(T("PUT", u, dict(titre="x"))[0], 400)
        D1.ok("POST", u + "/noter", dict(note=5))
        t = T.ok("GET", u)
        self.assertEqual((t["statut"], t["note"]), ("clos", 5))
        self.assertEqual(T("POST", u + "/noter", dict(note=1))[0], 400)

    def test_attribution_reservee_aux_techniciens(self):
        i = ticket()
        self.assertEqual(T("POST", "/api/itil/ticket/%d/acteur" % i, dict(role="attribue", utilisateur_id=ID["dem2"]))[0], 400)

    def test_regles_et_categorie(self):
        g = A.ok("POST", "/api/o/groupe", dict(nom="Réseau", assignable=1))["id"]
        c = A.ok("POST", "/api/o/categorie", dict(nom="Wi-Fi test", groupe_id=g))["id"]
        A.ok("POST", "/api/o/regle", dict(nom="Wi-Fi", champ="titre", test="contient", valeur="wifi", categorie_id=c, impact="5"))
        t = T.ok("GET", "/api/itil/ticket/%d" % ticket(titre="Pas de WIFI ce matin"))
        self.assertEqual((t["categorie_id"], t["impact"]), (c, 5))
        self.assertIn(g, [a["groupe_id"] for a in t["acteurs"] if a["role"] == "attribue"])

    def test_catalogue_et_validation(self):
        c = core.un("SELECT * FROM catalogue WHERE nom LIKE 'Demander un logiciel'")
        self.assertEqual(D1("POST", "/api/catalogue/%d" % c["id"], {})[0], 400)
        i = D1.ok("POST", "/api/catalogue/%d" % c["id"], {"0": "Éditeur", "2": "besoin"})["id"]
        v = [e for e in C.ok("GET", "/api/itil/ticket/%d" % i)["fil"] if e["nature"] == "validation"]
        self.assertEqual((len(v), v[0]["cible_id"]), (1, ID["chef"]))
        self.assertEqual(T("POST", "/api/validation/%d" % v[0]["id"], dict(accord=1))[0], 403)
        C.ok("POST", "/api/validation/%d" % v[0]["id"], dict(accord=1))
        self.assertEqual(C("POST", "/api/validation/%d" % v[0]["id"], dict(accord=0, texte="x"))[0], 400)

    def test_changement(self):
        i = T.ok("POST", "/api/itil/changement", dict(titre="Pare-feu"))["id"]
        T.ok("POST", "/api/itil/changement/%d/validation" % i, dict(cible_id=ID["dem1"]))
        self.assertEqual(T("PUT", "/api/itil/changement/%d" % i, dict(statut="planifie"))[0], 400)
        t = D1.ok("GET", "/api/itil/changement/%d" % i)          # valideur sans autre droit
        self.assertEqual(D2("GET", "/api/itil/changement/%d" % i)[0], 404)
        D1.ok("POST", "/api/validation/%d" % [e for e in t["fil"] if e["nature"] == "validation"][0]["id"], dict(accord=0, texte="non"))
        self.assertEqual(T.ok("GET", "/api/itil/changement/%d" % i)["statut"], "refuse")
        self.assertEqual(D1("POST", "/api/itil/changement", dict(titre="x"))[0], 403)

    def test_cloture_auto_et_recurrent(self):
        i = ticket()
        T.ok("POST", "/api/itil/ticket/%d/evenement" % i, dict(nature="solution", contenu="ok"))
        core.modifier("itil", i, dict(resolu="2026-01-01 10:00:00"))
        planifie.clotures()
        self.assertEqual(core.val("SELECT statut FROM itil WHERE id=?", i), "clos")
        A.ok("POST", "/api/o/recurrent", dict(nom="Contrôle hebdo", periode="semaine", prochaine="2026-01-05 08:00"))
        planifie.recurrents()
        planifie.recurrents()
        self.assertEqual(core.val("SELECT count(*) FROM itil WHERE titre='Contrôle hebdo'"), 1)
        self.assertGreater(core.val("SELECT prochaine FROM recurrent WHERE nom='Contrôle hebdo'"), core.maintenant())

    def test_lectures_diverses(self):
        for u in ("/api/tableau", "/api/statistiques", "/api/planning", "/api/recherche?q=panne", "/api/notifs", "/api/itil/ticket/csv", "/api/faq", "/api/catalogue", "/api/itil/ticket?vue=retard", "/api/itil/ticket?vue=miens&tri=ttr&sens=asc"):
            self.assertEqual(T("GET", u, brut=True)[0], 200, u)
        for u in ("/api/tableau", "/api/planning", "/api/recherche?q=panne", "/api/catalogue", "/api/faq", "/api/choix/categorie", "/api/choix/actif", "/api/choix/actif?filtre=reservable", "/api/choix/utilisateur"):
            self.assertEqual(D1("GET", u)[0], 200, u)
        self.assertEqual([x["id"] for x in D1.ok("GET", "/api/choix/utilisateur")], [ID["dem1"]])
        for k in A.moi["objets"]:
            self.assertEqual(A("GET", "/api/o/%s?q=a+b&tri=nom" % k)[0], 200, k)
            self.assertEqual(A("GET", "/api/o/%s/csv" % k, brut=True)[0], 200, k)
        for k in ("etat", "journal", "agents", "courriels", "jetons"):
            self.assertEqual(A("GET", "/api/admin/" + k)[0], 200, k)


class Delais(unittest.TestCase):
    def cal(self, **k):
        return core.Calendrier(dict(core.S.PARAMS, **k))

    def test_heures_ouvrees(self):
        c, d = self.cal(), dt.datetime
        self.assertEqual(c.ajouter(d(2026, 12, 21, 10, 0), 60), d(2026, 12, 21, 11, 0))
        self.assertEqual(c.ajouter(d(2026, 12, 18, 17, 30), 60), d(2026, 12, 21, 9, 0))         # week-end
        self.assertEqual(c.ajouter(d(2026, 12, 24, 17, 0), 120), d(2026, 12, 28, 9, 30))        # Noël + week-end
        self.assertEqual(c.ajouter(d(2026, 12, 20, 3, 0), 30), d(2026, 12, 21, 9, 0))
        self.assertEqual(c.entre(d(2026, 12, 18, 17, 0), d(2026, 12, 21, 9, 30)), 120)
        self.assertIn(dt.date(2027, 3, 29), core.feries_fr(2027))      # lundi de Pâques
        self.assertIn(dt.date(2026, 5, 14), core.feries_fr(2026))      # Ascension

    def test_attente_repousse_l_echeance(self):
        i = ticket(T, demandeurs=[ID["dem1"]])
        core.regler(dict(heure_debut="00:00", heure_fin="23:59", jours_ouvres="1,2,3,4,5,6,7", feries_fr=0))
        try:
            core.modifier("itil", i, dict(statut="attente", ttr="2030-01-10 12:00:00", pris=core.maintenant(), attente_depuis=core.ecrire_date(dt.datetime.now() - dt.timedelta(minutes=90))))
            T.ok("PUT", "/api/itil/ticket/%d" % i, dict(statut="attribue"))
            t = T.ok("GET", "/api/itil/ticket/%d" % i)
            e = (core.lire_date(t["ttr"]) - dt.datetime(2030, 1, 10, 12)).total_seconds() / 60
            self.assertTrue(88 <= e <= 92, e)
            self.assertIsNone(t["attente_depuis"])
        finally:
            core.executer("DELETE FROM param WHERE cle IN ('heure_debut','heure_fin','jours_ouvres','feries_fr')")

    def test_alertes(self):
        i = ticket(T, demandeurs=[ID["dem1"]], attribues=[ID["tech"]])
        core.modifier("itil", i, dict(ttr="2026-01-01 00:00:00", ouvert="2025-12-01 00:00:00"))
        planifie.delais()
        planifie.delais()
        self.assertEqual(core.val("SELECT count(*) FROM notif WHERE itil_id=? AND texte LIKE 'Délai dépassé%'", i), 1)


class Parc(unittest.TestCase):
    def test_garantie_corbeille_et_usages(self):
        i = T.ok("POST", "/api/o/ordinateur", dict(nom="PC1", date_achat="2026-01-31", garantie_mois="1"))["id"]
        self.assertEqual(T.ok("GET", "/api/o/ordinateur/%d" % i)["fin_garantie"], "2026-02-28")
        self.assertEqual(T("GET", "/api/o/imprimante/%d" % i)[0], 404)
        T.ok("DELETE", "/api/o/ordinateur/%d" % i)
        self.assertEqual(T.ok("GET", "/api/o/ordinateur?corbeille=1&q=PC1")["total"], 1)
        self.assertEqual(T("DELETE", "/api/o/ordinateur/%d" % i)[0], 403)
        C.ok("DELETE", "/api/o/ordinateur/%d" % i)
        f = A.ok("POST", "/api/o/fabricant", dict(nom="Usage"))["id"]
        T.ok("POST", "/api/o/ordinateur", dict(nom="PC2", fabricant_id=f))
        self.assertEqual(A("DELETE", "/api/o/fabricant/%d" % f)[0], 400)

    def test_reservation(self):
        i = T.ok("POST", "/api/o/peripherique", dict(nom="VP", reservable=1))["id"]
        r = lambda q, a, b: q("POST", "/api/o/reservation", dict(actif_id=i, debut=a, fin=b, utilisateur_id=ID["dem2"]))
        self.assertEqual(r(D1, "2027-01-04 09:00", "2027-01-04 12:00")[0], 200)
        self.assertEqual(r(D2, "2027-01-04 11:00", "2027-01-04 13:00")[0], 400)
        self.assertEqual(r(D2, "2027-01-04 12:00", "2027-01-04 13:00")[0], 200)
        l = D1.ok("GET", "/api/o/reservation")["lignes"]
        self.assertEqual({x["utilisateur_id"] for x in l}, {ID["dem1"]})      # réservé à son propre nom
        self.assertEqual(D2("DELETE", "/api/o/reservation/%d" % l[0]["id"])[0], 403)

    def test_import_csv(self):
        csv = "Nom;Statut;Fabricant;Numéro de série;Lieu;Utilisateur;Système d'exploitation - Nom\r\nIMP-1;En service;Marque neuve;S1;Site > Bât A;dem1;Debian\r\nIMP-2;;;S2;;inconnu;\r\n"
        b = T.ok("POST", "/api/o/ordinateur/import", dict(texte=csv, simuler=True))
        self.assertEqual((b["crees"], b["erreurs_total"]), (1, 1))
        self.assertEqual(T.ok("GET", "/api/o/ordinateur?q=IMP-1")["total"], 0)
        self.assertIsNone(core.val("SELECT id FROM fabricant WHERE nom='Marque neuve'"))
        T.ok("POST", "/api/o/ordinateur/import", dict(texte=csv, simuler=False))
        b = T.ok("POST", "/api/o/ordinateur/import", dict(texte=csv, simuler=False))
        self.assertEqual((b["crees"], b["modifies"]), (0, 1))
        self.assertEqual(T.ok("GET", "/api/o/ordinateur?q=IMP-1")["lignes"][0]["os"], "Debian")

    def test_csv_sans_formule(self):
        T.ok("POST", "/api/o/ordinateur", dict(nom="=CMD()"))
        self.assertIn(b"'=CMD()", T("GET", "/api/o/ordinateur/csv?q=CMD", brut=True)[1])

    def test_injection_sql(self):
        for u in ("/api/o/ordinateur?tri=nom;DROP TABLE actif&f_nom=x'--", "/api/itil/ticket?tri=1;--&f_statut='"):
            self.assertEqual(T("GET", u.replace(" ", "%20"))[0], 200)


INV = dict(action="inventory", deviceid="PC-TEST-2026-12-21", itemtype="Computer", content=dict(
    versionclient="GLPI-Agent_v1.15", hardware=dict(name="PC-AGENT", uuid="4C4C4544-0001", memory=16000, chassis_type="Laptop", lastloggeduser="dem1", defaultgateway="192.168.1.1"),
    bios=dict(ssn="SN-AG-1", smanufacturer="Marque", smodel="Modèle X"), operatingsystem=dict(full_name="Debian GNU/Linux 13"),
    networks=[dict(description="lo", ipaddress="127.0.0.1"), dict(description="eth0", ipaddress="192.168.1.50", ipgateway="192.168.1.1", mac="AA:BB:CC:00:11:22", status="up")],
    softwares=[dict(name="nano", version="8.4"), dict(name="vim", version="9")], monitors=[dict(name="Ecran", serial="M-1", manufacturer="Marque")]))


class Agent(unittest.TestCase):
    def envoyer(self, d, **k):
        return Client()("POST", "/front/inventory.php", zlib.compress(json.dumps(d).encode()), dict({"Content-Type": "application/x-compress-zlib"}, **k))

    def test_inventaire(self):
        c, r = self.envoyer(dict(action="contact", deviceid=INV["deviceid"], **{"installed-tasks": ["inventory", "deploy"], "enabled-tasks": ["inventory", "deploy"]}))
        self.assertEqual((c, r["status"]), (200, "ok"))
        self.assertEqual(self.envoyer(INV)[0], 200)
        i = core.val("SELECT id FROM actif WHERE nom='PC-AGENT'")
        d = T.ok("GET", "/api/o/ordinateur/%d" % i)
        self.assertEqual((d["ip"], d["mac"], d["ram_mo"], d["type_id_lib"], d["utilisateur_id"]), ("192.168.1.50", "aa:bb:cc:00:11:22", 16000, "Portable", ID["dem1"]))
        self.assertEqual([x["nom"] for x in d["_plus"]["logiciels"]], ["nano", "vim"])
        self.assertEqual(d["_plus"]["relations"][0]["serie"], "M-1")
        # une correction manuelle est conservée, un logiciel désinstallé disparaît, pas de doublon
        T.ok("PUT", "/api/o/ordinateur/%d" % i, dict(nom="NOM-MANUEL"))
        v = json.loads(json.dumps(INV))
        v["content"]["softwares"].pop()
        v["content"]["hardware"]["memory"] = 32000
        self.envoyer(v)
        d = T.ok("GET", "/api/o/ordinateur/%d" % i)
        self.assertEqual((d["nom"], d["ram_mo"], len(d["_plus"]["logiciels"])), ("NOM-MANUEL", 32000, 1))
        self.assertEqual(core.val("SELECT count(*) FROM actif WHERE serie='SN-AG-1'"), 1)

    def test_premier_contact(self):
        x = b'<?xml version="1.0" encoding="UTF-8" ?>\n<REQUEST>\n  <DEVICEID>PC-NEUF</DEVICEID>\n  <QUERY>PROLOG</QUERY>\n  <TOKEN>12345678</TOKEN>\n</REQUEST>\n'
        h = {"Content-Type": "application/x-compress-zlib", "GLPI-Agent-ID": "3a7fd8c2-1111-4222-8333-944455566677"}
        self.assertEqual(Client()("POST", "/front/inventory.php", zlib.compress(x), h), (200, {"status": "ok", "expiration": 24}))
        h.pop("GLPI-Agent-ID")
        self.assertEqual(Client()("POST", "/front/inventory.php", zlib.compress(x), h)[0], 400)      # ancien agent

    def test_refus(self):
        self.assertEqual(Client()("POST", "/front/inventory.php", b"<xml/>")[0], 400)
        self.assertEqual(Client()("POST", "/front/inventory.php", b"\x78\x9czzz")[0], 400)
        core.regler(dict(inventaire_reseaux="10.9.9.0/24"))
        self.assertEqual(self.envoyer(INV)[0], 403)
        core.regler(dict(inventaire_reseaux="127.0.0.0/8", inventaire_user="agent", inventaire_mdp="mdp"))
        self.assertEqual(self.envoyer(INV)[0], 401)
        self.assertEqual(self.envoyer(INV, Authorization="Basic YWdlbnQ6bWRw")[0], 200)
        core.executer("DELETE FROM param WHERE cle LIKE 'inventaire%'")
        bombe = zlib.compress(b"0" * (61 * 1048576))
        self.assertEqual(Client()("POST", "/front/inventory.php", bombe, {"Content-Type": "application/x-compress-zlib"})[0], 413)


class Courriel(unittest.TestCase):
    def msg(self, de, sujet, corps="Bonjour", **k):
        t = "From: %s\r\nSubject: %s\r\n%s\r\n%s" % (de, sujet, "".join("%s: %s\r\n" % (a.replace("_", "-"), b) for a, b in k.items()), corps)
        return courriel.traiter_message(t.encode("utf-8"))

    def test_reception(self):
        self.assertIn("inconnu", self.msg("x@ailleurs.example", "Salut"))
        self.assertIn("automatique", self.msg("dem1@test.example", "Absent", Auto_Submitted="auto-replied"))
        n = int(self.msg("Dem <dem1@test.example>", "PC en panne").split()[1])
        self.assertEqual(core.val("SELECT source FROM itil WHERE id=?", n), "courriel")
        self.assertIn("suivi", self.msg("dem1@test.example", "Re: [MCIE #%d] x" % n, "Merci\r\n> citation"))
        self.assertEqual(core.val("SELECT contenu FROM itil_evt WHERE itil_id=? ORDER BY id DESC", n), "Merci")
        r = self.msg("dem2@test.example", "Re: [MCIE #%d] intrusion" % n)          # pas acteur : nouveau ticket, pas d'accès
        self.assertIn("créé", r)
        r = self.msg("admin@test.example", "Re: [MCIE #%d] imitation" % n)         # adresse imitée : droits d'un demandeur
        self.assertIn("créé", r)


class Annuaire(unittest.TestCase):
    """ldapsearch et ldapwhoami sont remplacés par de petits scripts : on vérifie nos appels et la lecture des réponses."""

    def setUp(self):
        d = Path(TMP) / "bin"
        d.mkdir(exist_ok=True)
        (d / "ldapsearch").write_text("""#!/bin/sh
echo "$@" >> %s/appels
printf 'dn: uid=lea,dc=x\\nuid: lea\\nsn:: w4lsb8OvYw==\\ngivenName: Lea\\nmail: lea@test.example\\n\\n'
case "$*" in *"(uid=lea)"*) ;; *) printf 'dn: uid=admin,dc=x\\nuid: admin\\nsn: Pirate\\n\\n';; esac
""" % TMP)
        (d / "ldapwhoami").write_text("""#!/bin/sh
echo "$@" >> %s/appels
while [ $# -gt 0 ]; do [ "$1" = -y ] && f=$2; shift; done
[ "$(cat $f)" = "MotDePasseLdap" ] || exit 49
""" % TMP)
        for f in d.iterdir():
            f.chmod(0o755)
        self.path = os.environ["PATH"]
        os.environ["PATH"] = "%s:%s" % (d, self.path)
        A.ok("PUT", "/api/param", dict(ldap_actif=1, ldap_uri="ldap://127.0.0.1", ldap_base="dc=x", ldap_dn="cn=lecteur", ldap_mdp="mdp-lecteur"))

    def tearDown(self):
        os.environ["PATH"] = self.path
        A.ok("PUT", "/api/param", dict(ldap_actif=0))

    def test_connexion_et_synchronisation(self):
        self.assertEqual(Client()("POST", "/api/connexion", dict(login="lea", mdp="faux"))[0], 401)
        x = Client("lea", "MotDePasseLdap")
        self.assertEqual((x.moi["nom"], x.moi["profil"], x.moi["source"]), (x.moi["nom"], "demandeur", "annuaire"))
        self.assertTrue(x.moi["nom"].startswith("Lea "))
        self.assertEqual(Client()("POST", "/api/connexion", dict(login="admin", mdp="MotDePasseLdap"))[0], 401)     # compte local protégé
        m = A.ok("POST", "/api/admin/ldap_sync", {})["message"]
        self.assertIn("1 compte(s) local(aux)", m)
        self.assertEqual(core.val("SELECT source FROM utilisateur WHERE login='admin'"), "local")
        appels = (Path(TMP) / "appels").read_text()
        self.assertNotIn("MotDePasseLdap", appels)
        self.assertNotIn("mdp-lecteur", appels)

    def test_echappement(self):
        from mcitsm import annuaire
        self.assertEqual(annuaire.echapper("a*)(uid=*"), "a\\2a\\29\\28uid=\\2a")


class Sauvegarde(unittest.TestCase):
    def test_aller_retour(self):
        i = ticket(titre="Avant sauvegarde")
        D1.ok("POST", "/api/document?objet=itil&id=%d&nom=a.txt" % i, b"contenu")
        n = core.sauvegarder()
        core.executer("UPDATE itil SET titre='Après' WHERE id=?", i)
        core.restaurer(core.SAUV / n)
        self.assertEqual(core.val("SELECT titre FROM itil WHERE id=?", i), "Avant sauvegarde")
        f = core.val("SELECT fichier FROM document WHERE objet='itil' AND objet_id=?", i)
        self.assertEqual((core.DOCS / f).read_bytes(), b"contenu")


if __name__ == "__main__":
    unittest.main(verbosity=1)
