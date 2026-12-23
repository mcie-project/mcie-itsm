---
numero: 9
titre: Guide des points critiques
sous: Les blocages réellement rencontrés et les points à surveiller — symptôme, cause, solution
image: tableau.png
---
# Guide des points critiques

Ce guide rassemble les **blocages réellement rencontrés** pendant la mise au point de MCIE ITSM et des autres applications MCIE, avec pour chacun le symptôme, la cause et la solution, puis les points à surveiller en service. Commencez ici quand « ça ne marche pas ». L'historique daté est dans `CORRECTIFS.md`.

## 1. Les blocages rencontrés pendant la mise au point

| # | Symptôme | Cause | Solution |
|---|---|---|---|
| 1 | Aucune ISO dans la Release GitHub après la publication | la Release n'était créée qu'à la toute fin du workflow : un test en échec sur le serveur de GitHub (MCIE Cloud : Pillow absent) ou une construction pas encore finie (15 à 25 minutes) ne laissaient rien dans *Releases* | workflow refait : Release créée tout de suite avec les téléchargements, ISO ajoutée à la fin de la construction, tests à part (ils ne bloquent plus l'ISO), relance possible par *Actions › ISO › Run workflow* ; le script de publication s'arrête si l'étiquette est refusée |
| 2 | Deux applications MCIE sur le même serveur se gênaient | toutes les premières versions proposaient le même port | un port par application : ITSM 10980, Supervision 10970, Kanban 10960, Visio 10950, Cloud 10940, Scolarité 10930 (option `--port` pour en choisir un autre) |
| 3 | Derrière un proxy inverse, le journal et le blocage après 5 essais voyaient tous les clients avec l'adresse 127.0.0.1 | l'adresse du client n'était lue que sur la connexion TCP | l'en-tête `X-Forwarded-For` est pris en compte, seulement quand la connexion vient de 127.0.0.1 ou ::1 |
| 4 | Un champ de recherche à liste (personne, matériel…) affichait parfois les résultats d'une frappe précédente | deux réponses du serveur arrivaient dans le désordre | chaque recherche est numérotée ; une réponse périmée est ignorée |
| 5 | Nom de fichier et script Windows de publication illisibles pour une application au nom accentué | accents dans les noms de fichiers et dans le `.bat` (page de code de la console Windows) | noms de fichiers et `publier-github.bat` en ASCII |
| 6 | L'agent GLPI refusait d'envoyer l'inventaire | certificat auto-signé du serveur non reconnu par l'agent | copier `itsm.crt` sur le poste et l'indiquer dans les options SSL de l'agent (guide « Le parc »), ou installer un certificat reconnu |

## 2. Les points à surveiller

| Point | Pourquoi | Que faire |
|---|---|---|
| **Le port** 10980 | chaque application MCIE a le sien ; un autre service sur ce port empêche le démarrage | `sudo ss -ltnp | grep 10980` ; sinon `sudo sh install.sh --port AUTRE` |
| **HTTPS obligatoire** | le portail n'écoute qu'en HTTPS | l'adresse commence par `https://` ; l'avertissement du navigateur disparaît avec un certificat reconnu (`sudo mcie-itsm-certificat`) |
| **L'heure du serveur** | la double authentification et les certificats en dépendent | `timedatectl` : « System clock synchronized: yes » |
| **Le pare-feu** | un pare-feu actif bloque le port | ouvrez 10980/TCP pour le réseau local seulement ; jamais vers Internet sans VPN ou proxy inverse |
| **Les sauvegardes** | elles sont sur le même disque que les données | copiez `/var/lib/mcie-itsm/sauvegardes` sur une autre machine (NAS) |
| **Le compte `admin`** | seul compte local garanti si l'annuaire tombe | gardez son mot de passe ; `sudo mcie-itsm-motdepasse admin` en dernier recours |

## 3. Dépannage

| Problème | Solution |
|---|---|
| Le portail ne s'ouvre pas | `sudo mcie-itsm-diagnostic`, puis `sudo journalctl -u mcie-itsm -n 50`. L'adresse commence bien par `https://`. |
| Mot de passe administrateur perdu | `sudo mcie-itsm-motdepasse` |
| « Trop d'essais » | attendre 15 minutes, ou `sudo systemctl restart mcie-itsm` |
| « L'annuaire ne répond pas » | se connecter avec `admin`, puis **Réglages › Annuaire › Tester** ; vérifier le port et le certificat |
| Aucun courriel | **Système et sauvegardes** affiche l'erreur de chaque envoi |
| L'agent affiche une erreur SSL | copier `itsm.crt` et renseigner `ca-cert-file` ; l'adresse utilisée doit figurer dans le certificat |
| L'agent reçoit « 403 » | ajouter son réseau dans **Réglages › Inventaire automatique** |
| L'adresse IP du serveur a changé | supprimer `/etc/mcie-itsm/tls/itsm.*`, relancer `install.sh`, puis redistribuer `itsm.crt` |

Pour une demande d'aide, joignez le résultat de `sudo mcie-itsm-diagnostic` (il ne contient aucun mot de passe) à une *Issue* : https://github.com/mcie-project/mcie-itsm/issues
