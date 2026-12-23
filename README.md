# MCIE ITSM 1.0.0 pour Debian 13

**MCIE ITSM : application web, pour Debian 13 « trixie », avec portail web en français, liaison aux annuaires LDAP Synology, OpenLDAP et Active Directory, et ISO d'installation prête à l'emploi.**
Projet communautaire pour les administrateurs systèmes et réseaux — Serge Martins · Martins & Cie · [inframcie.fr](https://inframcie.fr)

> **MCIE ITSM pour Debian 13** « trixie ». Une **version pour Rocky Linux** est prévue prochainement, comme pour MCIE Mail.

**Dépôt** : [https://github.com/mcie-project/mcie-itsm](https://github.com/mcie-project/mcie-itsm) · **ISO** : [Releases](https://github.com/mcie-project/mcie-itsm/releases) · **Problèmes** : [Issues](https://github.com/mcie-project/mcie-itsm/issues) · compte GitHub [mcie-project](https://github.com/mcie-project)

![MCIE ITSM](docs/images/artwork/banner-1600x420.png)

## Sommaire

1. [Les sous-projets](#1-les-sous-projets)
2. [Fonctions](#2-fonctions)
3. [Démarrage rapide](#3-démarrage-rapide)
4. [Créer l'ISO](#4-créer-liso)
5. [Documentation (PDF, HTML, Markdown)](#5-documentation-pdf-html-markdown)
6. [Téléchargements](#6-téléchargements)
7. [Arborescence du dépôt](#7-arborescence-du-dépôt)
8. [Ports et sécurité](#8-ports-et-sécurité)
9. [Commandes](#9-commandes)
10. [Contribuer, licence](#10-contribuer-licence)

## Le but du projet

> **Nouveau** : documentation au format MCIE Mail (11 guides, manuels, annexe d'installation et de mise à jour, guide complet, rapport de projet), installation sans questions de l'ISO (`iso/reponses.cfg`), script de fabrication de l'ISO en une commande, historique des problèmes rencontrés ([CORRECTIFS.md](CORRECTIFS.md)).

> Explication complète du projet : **[PROJET.md](PROJET.md)** · rapport de projet : [PDF](docs/pdf/mcie-itsm-rapport-projet.pdf) / [HTML](docs/html/mcie-itsm-rapport-projet.html) · problèmes rencontrés et correctifs : [CORRECTIFS.md](CORRECTIFS.md).

Offrir, sur **Debian 13**, une application de **application web** auto-hébergée, en français, sans dépendance extérieure : une ISO s'installe sur un PC, un mini-PC ou une machine virtuelle ; un **portail web** pilote tout ; les comptes peuvent venir de l'**annuaire existant** (LDAP Synology, OpenLDAP, Active Directory). MCIE ITSM fait partie de la famille **MCIE** (MCIE Mail, MCIE Server, MCIE ITSM, MCIE Supervision, MCIE Kanban, MCIE Visio, MCIE Cloud) et sert aussi de **support pédagogique** (BTS SIO / SISR).

## 1. Les sous-projets

| Sous-projet | Rôle | Dossier | Adresse |
|---|---|---|---|
| **MCIE ITSM** 1.0.0 | l'application et son portail web | [`mcie-itsm/`](mcie-itsm/) | `https://IP:10980` |
| **ISO MCIE ITSM** | Debian 13 net install + l'application ; assistant du premier démarrage ; installation sans questions | [`iso/`](iso/) | `mcie-itsm-1.0.0-debian-13-amd64-netinst.iso` |
| **Documentation** | 11 guides, 1 annexe, 3 manuels, un guide complet, un rapport de projet : PDF, HTML, Markdown, texte | [`docs/`](docs/) | |

Composants : Debian 13, Python 3 (bibliothèque standard seulement), SQLite, systemd ; `ldap-utils` pour l'annuaire.

## 2. Fonctions

- **Assistance** : tickets, problèmes, changements avec accords, tâches, solutions, délais en heures ouvrées, règles métier, gabarits, kanban, planning, tickets récurrents, statistiques, satisfaction.
- **Parc** : 7 types de matériel, logiciels, consommables, relations et analyse d'impact, **inventaire automatique compatible GLPI Agent**, import et export CSV.
- **Gestion** : licences, contrats, fournisseurs, budgets, certificats et domaines, avec alertes d'échéance.
- **Libre-service** : catalogue de services, FAQ, suivi des demandes, réservation de matériel.
- **Comptes** : 5 profils, LDAP Synology, OpenLDAP, Active Directory, double authentification, journal d'audit.
- **Échanges** : notifications par courriel, tickets créés par messagerie, API avec jetons.

État des essais de la version 1.0.0 : portail, installation, mise à jour, sauvegarde et restauration testés sur Debian 13 ; connexion LDAP (OpenLDAP), envoi SMTP et inventaire par GLPI Agent testés en laboratoire. **Pas encore testés** : Active Directory, LDAP Synology, relève IMAP réelle, agent sous Windows. Vos retours sont les bienvenus dans les Issues.

## 3. Démarrage rapide

**Sur un Debian 13 existant :**
```
unzip mcie-itsm-1.0.0-debian13.zip && cd mcie-itsm-1.0.0 && sudo sh install.sh --organisation "Mon entreprise"
```
Ajoutez `--demo` pour des données d'exemple. Portail : `https://IP:10980`, utilisateur `admin`. Relancer `sudo sh install.sh` met à jour une installation existante (données conservées, sauvegarde faite avant).

**Avec l'ISO :** téléchargez-la dans les [Releases](https://github.com/mcie-project/mcie-itsm/releases), copiez-la sur une clé USB (Rufus en mode DD, balenaEtcher, Ventoy) et suivez les écrans.

**Avec MCIE Server 2 :** Centre logiciel › *Applications MCIE* › MCIE ITSM › *Installer*.

## 4. Créer l'ISO

```
sudo apt-get install xorriso cpio gzip curl
bash iso/construire-iso.sh            # télécharge et vérifie la dernière netinst Debian 13
# → dist/mcie-itsm-1.0.0-debian-13-amd64-netinst.iso + .sha256 (démarrage BIOS et UEFI)
```
- **Sans cloner** : `sh telechargements/fabriquer-iso-mcie-itsm.sh` (le kit est inclus dans le script).
- **GitHub Actions** : *Actions › ISO › Run workflow*, ou une étiquette `v*` : l'ISO est jointe à la Release ([iso/ISO-RELEASES.md](iso/ISO-RELEASES.md)).
- **Installation sans questions** : `iso/reponses.cfg.exemple` → `iso/reponses.cfg`.

## 5. Documentation (PDF, HTML, Markdown)

| Document | Pour | PDF | HTML |
|---|---|---|---|
| **Manuel 1 — Installer et mettre en service** | tous | [PDF](docs/pdf/mcie-itsm-manuel-1-installation-iso.pdf) | [HTML](docs/html/mcie-itsm-manuel-1-installation-iso.html) |
| **Manuel 2 — MCIE ITSM** | utilisateurs, administrateur | [PDF](docs/pdf/mcie-itsm-manuel-2-mcie-itsm.pdf) | [HTML](docs/html/mcie-itsm-manuel-2-mcie-itsm.html) |
| **Manuel 3 — Créer l'ISO** | mainteneur | [PDF](docs/pdf/mcie-itsm-manuel-3-creation-iso.pdf) | [HTML](docs/html/mcie-itsm-manuel-3-creation-iso.html) |
| **Rapport de projet** | décideurs, formateurs, communauté | [PDF](docs/pdf/mcie-itsm-rapport-projet.pdf) | [HTML](docs/html/mcie-itsm-rapport-projet.html) |
| **Annexe — Guide d'installation et de mise à jour** | tous | [PDF](docs/pdf/mcie-itsm-annexe-installation-mise-a-jour.pdf) | [HTML](docs/html/mcie-itsm-annexe-installation-mise-a-jour.html) |
| **Guide complet** (tous les guides et l'annexe) | — | [PDF](docs/pdf/mcie-itsm-guide-complet.pdf) | [HTML](docs/html/mcie-itsm-guide-complet.html) |

Guides séparés (Markdown, PDF et HTML dans `docs/`) : [0 MCIE ITSM de A à Z](docs/mcie-itsm-00-de-a-a-z.md) · [1 Installation](docs/mcie-itsm-01-installation.md) · [2 Premiers pas](docs/mcie-itsm-02-premiers-pas.md) · [3 L'assistance](docs/mcie-itsm-03-l-assistance.md) · [4 Le parc](docs/mcie-itsm-04-le-parc.md) · [5 Utiliser MCIE ITSM au quotidien](docs/mcie-itsm-05-utilisation.md) · [6 Administration, annuaires et sécurité](docs/mcie-itsm-06-administration.md) · [7 Exploitation au quotidien](docs/mcie-itsm-07-exploitation.md) · [8 Construction de l'ISO](docs/mcie-itsm-08-construction-iso.md) · [9 Guide des points critiques](docs/mcie-itsm-09-points-critiques.md) · [10 Mise en service](docs/mcie-itsm-10-mise-en-service.md) · [Annexe installation et mise à jour](docs/mcie-itsm-annexe-installation-mise-a-jour.md) · [Rapport de projet](docs/mcie-itsm-rapport-projet.md)

Toute la documentation en un fichier : [`telechargements/mcie-itsm-1.0.0-debian13-documentation-pdf-html.zip`](telechargements/).
Régénérer : `pip install markdown weasyprint pillow` puis `python3 docs/outils/construire.py` (ou `bash docs/outils/construire-telechargements.sh` pour la documentation et les téléchargements).

## 6. Téléchargements

Dossier [`telechargements/`](telechargements/) : zips prêts à installer (aussi joints à chaque Release).

| Fichier | Contenu |
|---|---|
| `mcie-itsm-1.0.0-debian13.zip` | MCIE ITSM prête à installer (avec les guides PDF) |
| `mcie-itsm-iso-kit-1.0.0-debian13.zip` | kit de création de l'ISO |
| `fabriquer-iso-mcie-itsm.sh` | script autonome de création de l'ISO (kit inclus) |
| `mcie-itsm-1.0.0-debian13-documentation-pdf-html.zip` | toute la documentation PDF, HTML, Markdown et texte |
| `mcie-itsm-1.0.0-debian13-guide-installation-mise-a-jour.zip` | guide d'installation et de mise à jour (PDF, HTML, Markdown) |
| `RELEASE-v1.0.0.md` | notes de version pour la Release GitHub |
| `SHA256SUMS` | empreintes de tous les fichiers |

## 7. Arborescence du dépôt

```text
mcie-itsm/
├── README.md · PROJET.md · CHANGELOG.md · CORRECTIFS.md · CONTRIBUTING.md · LICENSE
├── mcie-itsm/             l'application : install.sh, code Python 3, web/
├── iso/                   construire-iso.sh, preseed.cfg, reponses.cfg.exemple, mcie/ (questions, premier démarrage, thème),
│                          ISO-RELEASES.md
├── docs/                  guides .md, html/, pdf/, txt/, images/ (captures, artwork/), outils/ (construire.py, construire-telechargements.sh…)
├── tests/                 tests automatiques : python3 tests/test_*.py
├── telechargements/       zips, script de création de l'ISO, documentation complète, SHA256SUMS
├── publier/               publication sur GitHub (Windows : .bat, Linux : .sh)
└── .github/workflows/     iso.yml (tests, construction de l'ISO, Release)
```

## 8. Ports et sécurité

Le portail (10980/TCP, HTTPS) reste sur le réseau local ou derrière un VPN. Mots de passe hachés (PBKDF2), double authentification, protection CSRF, service isolé sans droits.

| Port | Service | Ouvert sur Internet |
|---|---|---|
| **10980** | portail MCIE ITSM (HTTPS) | **non** : réseau local ou VPN |
| 22 | SSH | **jamais** : réseau local ou VPN |

Les autres applications MCIE ont chacune leur port : ITSM 10980, Supervision 10970, Kanban 10960, Visio 10950, Cloud 10940, Scolarité 10930, MCIE Server 10990, MCIE Mail 10999.

## 9. Commandes

```text
sudo mcie-itsm-diagnostic                  # vérification complète
sudo mcie-itsm-sauvegarde                  # sauvegarde immédiate (une par jour automatiquement)
sudo mcie-itsm-restaurer ARCHIVE           # restauration
sudo mcie-itsm-certificat CERT CLE         # certificat reconnu (Let's Encrypt…)
sudo sh install.sh [--port P] [--demo]    # installation, mise à jour, réparation
sudo journalctl -u mcie-itsm -n 50         # journal du service
```

## 10. Contribuer, licence

Dépôt : [https://github.com/mcie-project/mcie-itsm](https://github.com/mcie-project/mcie-itsm) — signaler un problème : [Issues](https://github.com/mcie-project/mcie-itsm/issues).

Voir [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) et [CORRECTIFS.md](CORRECTIFS.md). Joignez le résultat de `sudo mcie-itsm-diagnostic` (il ne contient aucun mot de passe).

**Licence** : MIT ([LICENSE](LICENSE)). MCIE ITSM est une application originale, écrite pour ce projet, sans code d'autres logiciels du même domaine ; elle n'est ni affiliée ni approuvée par leurs auteurs.

## Publier sur GitHub (mainteneur)

Le dossier [`publier/`](publier/) dépose une nouvelle version dans le profil **mcie-project** avec **Git seulement** (aucun autre outil) :

| Système | Commande |
|---|---|
| Windows | mettre `publier-github.bat`, `publier-github.sh` et `MCIE-ITSM-1.0.0-Debian13-depot-github-final.zip` dans un même dossier, puis **double-cliquer** sur `publier-github.bat` (il utilise le Git Bash installé avec Git pour Windows) |
| Linux / macOS | `sh publier-github.sh MCIE-ITSM-1.0.0-Debian13-depot-github-final.zip` |

Le dépôt doit exister (https://github.com/new : propriétaire `mcie-project`, nom `mcie-itsm`, Public, **sans** README ni licence). Le script clone le dépôt, remplace les fichiers par ceux du zip dans un **nouveau commit** (historique conservé), pose l'étiquette `v1.0.0` et pousse. La connexion à GitHub s'ouvre dans le navigateur sous Windows ; sous Linux, git demande l'utilisateur et un jeton d'accès (cases `repo` et `workflow`). L'étiquette lance le workflow **ISO** : la Release « MCIE ITSM v1.0.0 pour Debian 13 » est créée avec l'ISO et les fichiers de `telechargements/`.

**Nouvelle version** : changez `VERSION="…"` dans `mcie-itsm/install.sh` (et dans le code de l'application), ajoutez-la dans `CHANGELOG.md` avec un fichier `RELEASE-vX.Y.Z.md`, lancez `bash docs/outils/construire-telechargements.sh`, puis faites le zip du dépôt et publiez-le comme ci-dessus.
