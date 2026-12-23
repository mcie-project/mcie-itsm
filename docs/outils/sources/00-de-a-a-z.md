---
numero: 0
titre: MCIE ITSM de A à Z
sous: Le parcours complet, de la machine vide à l'application en service
image: tableau.png
---
# MCIE ITSM de A à Z

**MCIE ITSM 1.0.0** : application web, pour **Debian 13 « trixie »**. Un portail web en français, en HTTPS sur le port **10980**, sans dépendance externe : Python 3, SQLite et systemd. Il s'installe par une ISO prête à l'emploi, par un zip sur une Debian 13 existante, ou depuis **MCIE Server 2**.

![MCIE ITSM](images/artwork/banner-1600x420.png)

## 1. Le parcours

| Étape | Quoi | Guide |
|---|---|---|
| 1 | Télécharger ou fabriquer l'ISO, la copier sur une clé USB | 8 |
| 2 | Installer : ISO, zip ou MCIE Server 2 | 1 |
| 3 | Premier démarrage, adresse fixe, mot de passe `admin` | 10 |
| 4 | Première connexion à `https://IP:10980` | 2 |
| 5 | Comptes, annuaire, courriel, double authentification | 6 |
| 6 | Utiliser l'application | guides suivants |
| 7 | Sauvegardes, mises à jour, supervision | 7 |
| 8 | En cas de problème | 9 |

## 2. Ce que fait MCIE ITSM

MCIE ITSM réunit dans un seul portail web ce dont un service informatique a besoin :

| Domaine | Contenu |
|---|---|
| **Assistance** | tickets (incidents et demandes), problèmes, changements, tâches, solutions, demandes d'accord, délais (SLA), kanban, planning, tickets récurrents, statistiques, satisfaction |
| **Parc** | ordinateurs, moniteurs, réseau, périphériques, imprimantes, téléphones, baies, logiciels, consommables ; inventaire automatique avec GLPI Agent ; relations et analyse d'impact |
| **Gestion** | licences, contrats, fournisseurs, contacts, budgets, certificats et noms de domaine, avec alertes d'échéance |
| **Outils** | base de connaissances et FAQ, projets, réservations de matériel, annonces |
| **Libre-service** | catalogue de services avec formulaires, suivi des demandes, FAQ, réservation |
| **Administration** | utilisateurs, groupes, 5 profils, LDAP / Active Directory, courriel, double authentification, journal d'audit, API, sauvegardes |

L'application est écrite en Python 3, sans dépendance externe, avec une base SQLite. Elle reprend les grandes fonctions des outils de gestion de services comme GLPI, mais c'est une **application originale** : elle ne contient aucun code de GLPI et n'est ni affiliée ni approuvée par ses auteurs.

### Ce que MCIE ITSM ne fait pas (version 1.0.0)

- pas de gestion multi-entités : une installation correspond à une organisation ;
- pas de greffons ;
- pas de découverte réseau lancée par le serveur (les inventaires SNMP envoyés par GLPI Agent sont acceptés) ;
- pas de reprise directe d'une base GLPI : les données passent par des fichiers CSV (section 9) ;
- profils fixes, sans réglage droit par droit.

## 3. Les règles d'or

> **Le portail reste sur le réseau local** (ou derrière un VPN). N'ouvrez jamais le port 10980 sur Internet sans protection.

> **Sauvegardez hors du serveur** : une copie quotidienne est faite sur place ; recopiez-la sur un NAS ou un disque externe.

> **Une mise à jour garde tout** : configuration, comptes et données ; une sauvegarde est faite juste avant.

## 4. Où trouver quoi

| Besoin | Où |
|---|---|
| Adresse du portail | `https://IP:10980` (affichée à la fin de l'installation) |
| Vérifier tout | `sudo mcie-itsm-diagnostic` |
| Sauvegarder / restaurer | `sudo mcie-itsm-sauvegarde` · `sudo mcie-itsm-restaurer ARCHIVE` |
| Configuration | `/etc/mcie-itsm/itsm.json` |
| Données | `/var/lib/mcie-itsm` |
| Journal du service | `sudo journalctl -u mcie-itsm` |
| Signaler un problème | https://github.com/mcie-project/mcie-itsm/issues |

## 5. Ports et sécurité

Le portail (10980/TCP, HTTPS) reste sur le réseau local ou derrière un VPN. Mots de passe hachés (PBKDF2), double authentification, protection CSRF, service isolé sans droits.

## 6. Les guides

| N° | Guide | Contenu |
|---|---|---|
| 1 | Installation | Configuration requise, installation sur une Debian 13 existante ou par l'ISO, certificat, mise à jour, désinstallation |
| 2 | Premiers pas | Première connexion, écran d'accueil, menus et réglages de base |
| 3 | L'assistance | L'assistance |
| 4 | Le parc | Le parc |
| 5 | Utiliser MCIE ITSM au quotidien | Statistiques |
| 6 | Administration, annuaires et sécurité | Annuaire LDAP et Active Directory, Courriel, Importer depuis GLPI ou Excel, API, Sécurité |
| 7 | Exploitation au quotidien | Commandes, sauvegardes, mises à jour, journaux, supervision, intégration à MCIE Server 2 |
| 8 | Construction de l'ISO | Fabriquer, tester et publier l'ISO Debian 13 de MCIE ITSM |
| 9 | Guide des points critiques | Les blocages réellement rencontrés et les points à surveiller — symptôme, cause, solution |
| 10 | Mise en service | Du premier démarrage à la liste de contrôle finale |

Annexe : **Guide d'installation et de mise à jour**. Manuels : 1 — Installer et mettre en service ; 2 — MCIE ITSM ; 3 — Créer l'ISO.
