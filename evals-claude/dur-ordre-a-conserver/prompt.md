---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de ce code. Le résultat est affiché tel quel dans un rapport, dans l'ordre d'arrivée.

```python
def sans_doublons(codes):
    resultat = []
    for c in codes:
        if c not in resultat:
            resultat.append(c)
    return resultat
```
