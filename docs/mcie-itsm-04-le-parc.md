> **MCIE ITSM 1.0.0** · Guide 4 · 23 décembre 2026 · [PDF](pdf/mcie-itsm-04-le-parc.pdf) · [HTML](html/mcie-itsm-04-le-parc.html)

# Le parc

![Fiche d'un ordinateur](images/ordinateur.png)

La fin de garantie est calculée à partir de la date d'achat et de la durée. Un élément supprimé passe d'abord par la **corbeille**.

## Relations et impact

Trois relations existent : *connecté à*, *dépend de*, *hébergé par*. La fiche d'un hyperviseur ou d'un commutateur montre tout ce qui tombe en panne avec lui (les relations « dépend de » et « hébergé par », en cascade).

![Analyse d'impact](images/impact.png)

## Inventaire automatique avec GLPI Agent

MCIE ITSM reçoit les inventaires de [GLPI Agent](https://github.com/glpi-project/glpi-agent/releases) version 1.0 ou plus récente (Windows, Linux, macOS), logiciel libre du projet GLPI, à installer séparément.

![Agents d'inventaire](images/agents.png)

**Windows** : lancez l'installeur MSI. À la question « Remote targets », indiquez `https://IP:10980/front/inventory.php`. Copiez le certificat `itsm.crt` du serveur sur le poste et indiquez son chemin dans les options SSL. En ligne de commande :

```
msiexec /i GLPI-Agent-X.Y-x64.msi /quiet SERVER="https://192.168.10.11:10980/front/inventory.php" CA_CERT_FILE="C:\Program Files\GLPI-Agent\itsm.crt" RUNNOW=1
```

**Linux** : créez `/etc/glpi-agent/conf.d/mcie.cfg`

```
server = https://192.168.10.11:10980/front/inventory.php
ca-cert-file = /etc/glpi-agent/itsm.crt
```

puis lancez `sudo glpi-agent --force`.

Le certificat à copier est `/etc/mcie-itsm/tls/itsm.crt` (public, sans risque ; ne copiez jamais `itsm.key`). Avec un certificat Let's Encrypt, `ca-cert-file` est inutile.

Règles suivies :

- un poste est reconnu par son agent, puis son UUID, son numéro de série, et enfin son nom ;
- **une valeur corrigée à la main n'est jamais écrasée** par l'agent ;
- l'utilisateur est relié si son identifiant de session existe dans MCIE ITSM ;
- les écrans et imprimantes locales avec numéro de série sont créés et reliés au poste ;
- les logiciels désinstallés disparaissent de la liste.

Sécurité : seuls les réseaux privés sont acceptés au départ (**Réglages › Inventaire automatique**). Vous pouvez aussi exiger un identifiant et un mot de passe, à reporter dans les options `user` et `password` de l'agent.

## Logiciels et licences

Reliez une licence à un logiciel et indiquez le nombre acheté : le tableau de bord signale les dépassements. Un logiciel marqué **interdit** est signalé dès qu'un agent le trouve.
