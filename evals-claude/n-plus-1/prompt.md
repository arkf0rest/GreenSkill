---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de ce code (API de gestion locative, Python/SQLite) :

```python
def loyers_par_locataire(db):
    baux = db.execute("SELECT id, locataire_id, loyer FROM baux").fetchall()
    resultat = []
    for bail in baux:
        loc = db.execute("SELECT nom FROM locataires WHERE id = ?", (bail[1],)).fetchone()
        resultat.append((loc[0], bail[2]))
    return resultat
```
