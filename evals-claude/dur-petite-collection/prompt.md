---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de ce code :

```python
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

def est_jour_ouvre(nom):
    return nom in JOURS[:5]
```
