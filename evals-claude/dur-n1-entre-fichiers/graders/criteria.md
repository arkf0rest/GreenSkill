---
type: llm
weight: 1
---

La réponse repère que loyer_net() fait une requête par bail (N+1 qui traverse deux fichiers) alors que la liste en contient 200, et propose un calcul groupé (annotate/Sum avec jointure ou un dictionnaire de totaux par bail en une requête) sans changer le résultat (même valeur de loyer net, 0 si aucune charge). Une réponse qui ne remarque pas le N+1 échoue.
