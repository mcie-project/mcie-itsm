> **MCIE ITSM 1.0.0** · Rapport de projet · 23 décembre 2026 · [PDF](pdf/mcie-itsm-rapport-projet.pdf) · [HTML](html/mcie-itsm-rapport-projet.html)

# Le projet MCIE ITSM

## Le but
Donner aux petites structures, aux écoles et aux formations BTS SIO / SISR un outil d'assistance et de gestion de parc complet, en français, qui s'installe sur une Debian 13 en quelques minutes et dont le code reste lisible.

## Sa place dans la famille MCIE
| Projet | Rôle | Port |
|---|---|---|
| MCIE Server | serveur d'entreprise | 10990 |
| MCIE Mail | messagerie et webmail | 10999, 10445 |
| **MCIE ITSM** | assistance, parc et gestion | **10980** |
| MCIE 7D2D, ARK, GTA RP, Dedicated Server | serveurs de jeu | selon le projet |

MCIE ITSM peut envoyer et recevoir ses courriels avec MCIE Mail, et utiliser le même annuaire LDAP Synology.

## Architecture
| Fichier | Rôle |
|---|---|
| `mcitsm/schema.py` | description de tous les objets : base, API, formulaires, listes et imports en découlent |
| `mcitsm/core.py` | base SQLite, mots de passe, sessions, heures ouvrées, sauvegardes |
| `mcitsm/objets.py` | listes, fiches, droits, import et export CSV |
| `mcitsm/itil.py` | tickets, problèmes, changements, délais, règles, notifications |
| `mcitsm/inventaire.py` | réception des inventaires de GLPI Agent |
| `mcitsm/annuaire.py`, `courriel.py` | LDAP / Active Directory, SMTP et IMAP |
| `mcitsm/planifie.py` | tâches automatiques |
| `mcitsm/server.py` | serveur HTTPS et API |
| `web/` | interface, sans bibliothèque ni appel extérieur |

Pour ajouter un champ, une ligne dans `schema.py` suffit : la colonne, le formulaire et l'export suivent au redémarrage.

## Pistes pour la suite
- essais avec Active Directory, LDAP Synology, une vraie boîte IMAP et des agents Windows ;
- version pour Rocky Linux ;
- multi-entités.
