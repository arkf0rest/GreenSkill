# Analyse de code que nous n'avons pas écrit : django-helpdesk 2.6.2

**Objectif** : tester GreenSkill sur un vrai projet Django open source (billetterie / helpdesk, 198 fichiers,
~11 900 lignes Python hors migrations et tests), au lieu de nos exemples. **Lecture seule** : le code a été téléchargé
depuis PyPI (`pip download --no-binary`), rien n'a été modifié ni envoyé au projet. Ce n'est pas de la gestion
immobilière : je n'ai pas pu cloner un dépôt GitHub tiers depuis cet environnement.

## Chiffres
| | Résultat |
|---|---|
| Fichiers analysés / pistes du scanner (première version) | 198 / 115 (🔴 70, 🟠 16, 🟢 29) |
| Fausses pistes que j'ai supprimées dans le scanner après lecture | 6 (requête dans l'itérable d'un `for` ou d'une compréhension, évaluée **une seule fois**) |
| Pistes après correction du scanner | 109, dont 59 `DB-LOOP` |
| `DB-LOOP` : écritures (`save`, `create`, `delete`…) | 43 |
| `DB-LOOP` : lectures (`get`, `filter`, `count`, `exists`) | 16 |
| Lectures dans un chemin utilisateur (formulaires, modèle, vues, e-mail) | 9 lignes, 6 endroits |
| Lectures dans des migrations ou commandes d'administration (usage ponctuel) | 7 lignes, à ignorer |

**Lecture honnête** : sur ce projet, la quasi-totalité des 16 lectures signalées sont de vraies requêtes dans une
boucle. En revanche, seuls **6 endroits** méritent une correction ; les 43 écritures sont presque toutes légitimes
(mise à jour de chaque objet avec ses signaux et son historique). Le scanner sur-signalait les écritures en 🔴 : elles sont
désormais en 🟠 « à valider » (corrigé ensuite : 🔴 64 → 22 sur ce projet). Ces comptes viennent d'un tri manuel sur ce seul projet.

## Les 6 endroits à corriger (non appliqués, non mesurés)
1. `views/staff.py:1653-1655` : tableau de bord, 3 `count()` par file → `3 × n` requêtes. Un seul `annotate(Count(..., filter=Q(...)))`
   donne les 3 compteurs en 1 requête (à vérifier : nom de la relation inverse).
2. `forms.py:177-185` : une requête `TicketCustomFieldValue.get` par champ personnalisé à l'affichage du formulaire
   → charger les valeurs du ticket en une requête et les indexer par `field_id`.
3. `forms.py:215-230` et `models.py:947-964` : 1 à 2 requêtes par champ personnalisé à l'enregistrement et à l'affichage
   → même principe (dictionnaire pré-chargé).
4. `email.py:560` : une recherche d'utilisateur par adresse en copie → un seul `filter(email__in=...)`.
5. `templatetags/ticket_to_link.py:33` : un `Ticket.objects.get` par numéro de ticket cité dans un texte
   → `Ticket.objects.in_bulk(numeros)`.
6. `user.py:41-49` : pour chaque catégorie ou article de base de connaissances, `can_access_...` / `get_team()` rappelés
   (N+1 probable, à confirmer en lisant les modèles).

Hors de ces 6 : `webhooks.py:34,60` envoie les webhooks l'un après l'autre (🔴 `NET-LOOP`) ; le nombre d'URL est petit, gain faible.

## Ce que ça apprend sur GreenSkill
- Le scanner trouve de vrais N+1 sur du code inconnu ; il ne distinguait pas lecture et écriture : corrigé pour Python (écriture par objet = 🟠 « à valider »).
- Il avait 6 fausses pistes sur ce projet (compréhensions et `for` multilignes) : corrigées, avec un piège ajouté dans
  `evals/pieges/iterable_une_fois.py`. Les évals et le corpus restent à 100 % (43/43 et 18/18) ; mais ces
  corrections viennent de ce projet, donc rejouer sur un deuxième projet serait le vrai test.
- Pas de mesure de gain ici : appliquer et chiffrer ces corrections demande de faire tourner Django et sa base.
