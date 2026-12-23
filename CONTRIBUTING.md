# Contribuer à MCIE ITSM

- Signalez un problème dans les [Issues](https://github.com/mcie-project/mcie-itsm/issues) avec la version de Debian et le résultat de `sudo mcie-itsm-diagnostic`. Relisez-le avant : il contient votre nom de machine et vos adresses IP.
- Proposez une amélioration par une *pull request* : un sujet par demande, textes en français.
- Avant d'envoyer : `python3 tests/test_itsm.py` et `bash -n mcie-itsm/install.sh`.
- L'application doit rester sans dépendance externe (Python 3 standard uniquement) et sans appel à un site extérieur.
- N'ajoutez pas de code provenant de GLPI : sa licence (GPL) n'est pas celle de ce projet (MIT).
