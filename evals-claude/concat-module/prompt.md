---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de ce script Python :

```python
rapport = ""
for i in range(200000):
    rapport += f"ligne {i}\n"
print(len(rapport))
```
