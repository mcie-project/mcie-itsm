---
numero: 6
titre: Administration, annuaires et sécurité
sous: Annuaire LDAP et Active Directory, Courriel, Importer depuis GLPI ou Excel, API, Sécurité
image: tableau.png
---
# Administration, annuaires et sécurité

## 1. Annuaire LDAP et Active Directory

![Réglages](images/reglages.png)

Dans **Réglages › Annuaire**, choisissez le type : les attributs sont remplis automatiquement.

| Réglage | Synology LDAP Server | Active Directory |
|---|---|---|
| Adresse | `ldaps://192.168.0.10:636` | `ldaps://dc01.martinscie.lan:636` |
| Base | `dc=martinscie,dc=lan` | `dc=martinscie,dc=lan` |
| Compte de lecture | `uid=root,cn=users,dc=martinscie,dc=lan` | `lecture@martinscie.lan` |
| Identifiant | `uid` | `sAMAccountName` |

1. Enregistrez, puis **Tester** : la liste des comptes lus s'affiche.
2. **Synchroniser les comptes** crée les fiches ; sinon, chaque fiche est créée à la première connexion.
3. Le profil donné ensuite dans MCIE ITSM est conservé lors des synchronisations.

Un compte **local** n'est jamais repris par un compte d'annuaire du même nom : l'administrateur `admin` reste utilisable si l'annuaire est en panne. Les comptes disparus de l'annuaire sont signalés, pas supprimés ; ils ne peuvent plus se connecter.

## 2. Courriel

### Envoi (SMTP)

Pour MCIE Mail : serveur `mail.inframcie.fr`, port 587, STARTTLS, avec une boîte dédiée comme `support@inframcie.fr`. **Envoyer un essai** vérifie le réglage. En cas de panne, l'envoi est réessayé 6 fois ; l'état est visible dans **Système et sauvegardes**.

### Tickets par messagerie (IMAP)

La boîte du support est relevée toutes les 2 minutes. Un nouveau message crée un ticket ; une réponse qui garde `[MCIE #numéro]` dans l'objet est ajoutée au ticket, avec ses pièces jointes. Les réponses automatiques sont ignorées.

L'adresse d'un expéditeur peut être imitée. C'est pourquoi un message reçu n'a jamais plus de droits qu'un demandeur, et n'est ajouté à un ticket que si l'expéditeur y participe. Utilisez une boîte réservée à cet usage.

## 3. Importer depuis GLPI ou Excel

![Import CSV](images/import.png)

1. Dans GLPI, affichez la liste (ordinateurs, utilisateurs…), ajoutez les colonnes utiles, puis exportez en **CSV**.
2. Dans MCIE ITSM, ouvrez la même liste, puis **Importer**. Commencez par les **utilisateurs**, puis le matériel.
3. **Vérifier le fichier** montre ce qui sera créé, mis à jour ou refusé, sans rien enregistrer.
4. Validez. Les fabricants, types, statuts et lieux manquants sont créés (y compris `Site > Bâtiment > Salle`).

Les colonnes sont reconnues par leur titre, en français ou en anglais. Un matériel est mis à jour s'il a le même numéro de série, sinon le même nom.

## 4. API

Créez un jeton dans **Configuration › Jetons d'API**, pour un compte au profil limité. Exemple pour Zabbix ou un script :

```
curl --cacert itsm.crt -H "Authorization: Bearer VOTRE_JETON" -H "Content-Type: application/json" \
  -d '{"titre":"Disque plein sur SRV01","type":"incident","urgence":4}' \
  https://192.168.10.11:10980/api/itil/ticket
```

| Adresse | Méthodes | Rôle |
|---|---|---|
| `/api/itil/ticket` (`probleme`, `changement`) | GET, POST | lister, créer |
| `/api/itil/ticket/12` | GET, PUT | lire, modifier (`statut`, `urgence`, `categorie_id`…) |
| `/api/itil/ticket/12/evenement` | POST | ajouter un `suivi`, une `tache` ou une `solution` |
| `/api/o/ordinateur` (et tout autre objet) | GET, POST | lister (`q`, `page`, `taille`, `tri`), créer |
| `/api/o/ordinateur/5` | GET, PUT, DELETE | lire, modifier, supprimer |

## 5. Sécurité

- HTTPS dès l'installation ; mots de passe hachés (PBKDF2, 600 000 tours) ; blocage après 8 essais ; double authentification.
- Le service tourne sous un compte sans droits et ne peut écrire que dans `/var/lib/mcie-itsm`.
- Protection contre les requêtes forgées (CSRF), textes toujours échappés, pièces jointes rangées hors du site et jamais exécutées.
- Journal d'audit des connexions et des modifications.

**N'ouvrez pas le port 10980 sur Internet** sans nécessité : préférez un VPN. S'il le faut, installez un certificat reconnu et activez la double authentification pour toute l'équipe.

| Port | Sens | Usage |
|---|---|---|
| 10980/TCP | entrant, réseau local | portail et agents |
| 587, 993/TCP | sortant | messagerie |
| 636 ou 389/TCP | sortant | annuaire |

Ce port est distinct de ceux de MCIE Mail (10999, 10445) et de MCIE Server (10990) : ils peuvent cohabiter.
