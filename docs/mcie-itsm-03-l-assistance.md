> **MCIE ITSM 1.0.0** · Guide 3 · 23 décembre 2026 · [PDF](pdf/mcie-itsm-03-l-assistance.pdf) · [HTML](html/mcie-itsm-03-l-assistance.html)

# L'assistance

## Le portail des demandeurs

![Portail libre-service](images/portail.png)

Un demandeur choisit un service du catalogue, répond aux questions et joint une capture d'écran. Il ne voit que ses tickets, jamais les messages privés de l'équipe.

![Formulaire du catalogue](images/portail-demande.png)

## Traiter un ticket

![Fiche d'un ticket](images/ticket.png)

| Statut | Signification |
|---|---|
| Nouveau | personne ne l'a pris en charge |
| En cours (attribué) | un technicien s'en occupe |
| En cours (planifié) | une tâche est prévue à une date |
| En attente | on attend le demandeur ou un fournisseur : **les délais sont suspendus** |
| Résolu | une solution est proposée au demandeur |
| Clos | solution acceptée, ou sans réponse depuis 5 jours (réglable) |

- **Répondre** : message au demandeur. **Privé** le réserve à l'équipe. **Mettre en attente** suspend les délais ; la réponse du demandeur relance le ticket.
- **Tâche** : travail à faire ou fait, avec durée et date ; elle apparaît dans le planning. Le temps passé additionne les tâches terminées.
- **Solution** : passe le ticket à « Résolu ». Le demandeur accepte (le ticket est clos et il peut donner une note) ou refuse (le ticket est rouvert).
- **Créer un article d'aide** : reprend le problème et la solution dans la base de connaissances.

La **priorité** est calculée à partir de l'urgence (vue du demandeur) et de l'impact (vu de l'équipe) :

| Urgence \ Impact | Très bas | Bas | Moyen | Haut | Très haut |
|---|---|---|---|---|---|
| **Très haute** | Basse | Moyenne | Haute | Très haute | Très haute |
| **Haute** | Basse | Moyenne | Haute | Haute | Très haute |
| **Moyenne** | Basse | Basse | Moyenne | Haute | Haute |
| **Basse** | Très basse | Basse | Basse | Moyenne | Moyenne |
| **Très basse** | Très basse | Très basse | Basse | Basse | Basse |

Elle peut aussi être fixée à la main, jusqu'à « Majeure ».

## Kanban et planning

![Tableau kanban](images/kanban.png)

Glissez une carte pour changer le statut. Déposée dans « Résolu », elle demande la solution.

![Planning](images/planning.png)

## Délais (SLA)

**Configuration › Niveaux de service** donne, pour chaque priorité, un délai de prise en charge et de résolution en **minutes ouvrées**. Valeurs de départ :

| Priorité | Prise en charge | Résolution |
|---|---|---|
| Majeure | 15 min | 2 h |
| Très haute | 30 min | 4 h |
| Haute | 1 h | 8 h |
| Moyenne | 4 h | 24 h |
| Basse | 8 h | 40 h |
| Très basse | 16 h | 80 h |

Le calcul suit les heures ouvrées des Réglages (8 h 30 à 18 h du lundi au vendredi au départ), les jours fériés français et vos jours de fermeture. Les techniciens attribués sont prévenus à 80 % du délai, puis à son dépassement.

## Règles métier et catalogue

![Règle métier](images/regles.png)

Une règle s'applique à la création d'un ticket : *si le titre contient « wifi », alors attribuer au groupe Réseau et classer dans « Réseau et Internet »*. Les règles sont lues dans l'ordre ; pour une même valeur, la dernière qui correspond l'emporte. Sans règle, c'est l'attribution d'office de la catégorie (ou de sa catégorie parente) qui s'applique.

Dans **Configuration › Catalogue de services**, chaque question tient sur une ligne :

```
Libellé | type | obligatoire | choix 1 ; choix 2
Que se passe-t-il ? | zone | oui
Êtes-vous bloqué ? | liste | oui | Oui ; Partiellement ; Non
```

Types possibles : `texte`, `zone`, `nombre`, `date`, `liste`, `case`. Avec **Accord du superviseur nécessaire**, chaque demande est soumise aux superviseurs.

## Problèmes et changements

Un **problème** recherche la cause de plusieurs incidents. Un **changement** décrit une intervention : plan de déploiement, retour arrière, contrôles, fenêtre prévue.

![Changement](images/changement.png)

Le bouton **Demander un accord** envoie la question à une personne. Tant qu'une réponse manque, le changement ne peut pas être planifié ; un seul refus le fait passer à « Refusé ».

## Tickets récurrents

Contrôle des sauvegardes chaque semaine, révision annuelle… Après un arrêt prolongé du serveur, un seul ticket est créé, pas un par période manquée.
