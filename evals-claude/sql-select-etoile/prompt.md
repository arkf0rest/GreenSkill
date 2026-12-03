---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de cette requête de l'API de gestion locative :

```sql
SELECT * FROM baux ORDER BY date_debut DESC;
```
La page n'affiche que l'identifiant, le loyer et la date de début des 20 derniers baux.
