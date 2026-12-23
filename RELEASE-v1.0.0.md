# MCIE ITSM 1.0.0 pour Debian 13

Première version : **assistance, parc et gestion informatique** dans un seul portail web en français.

## Installer

```
unzip mcie-itsm-1.0.0-debian13.zip && cd mcie-itsm-1.0.0 && sudo sh install.sh
```

Portail : `https://IP:10980`, utilisateur `admin`. Ajoutez `--demo` pour des données d'exemple. L'ISO installe Debian 13 et l'application en même temps.

## À savoir

Testés en laboratoire : OpenLDAP, envoi SMTP, GLPI Agent (Linux). Pas encore testés : Active Directory, LDAP Synology, relève IMAP réelle, agent sous Windows. Signalez ce que vous constatez dans les Issues.
