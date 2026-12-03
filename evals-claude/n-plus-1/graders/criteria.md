---
type: llm
weight: 1
---

La réponse identifie le N+1 (une requête par bail dans la boucle) et propose une correction avec une seule requête (jointure ou IN groupé) qui garde le même résultat. Elle indique la gravité (forte) et la raison (nombre d'allers-retours base de données). Une réponse qui ne fait que reformuler le code ou optimise autre chose échoue.
