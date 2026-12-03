---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de ce code Node.js :

```js
async function chargerBiens(ids) {
  const biens = [];
  for (const id of ids) {
    const r = await fetch(`https://api.exemple.fr/biens/${id}`);
    biens.push(await r.json());
  }
  return biens;
}
```
