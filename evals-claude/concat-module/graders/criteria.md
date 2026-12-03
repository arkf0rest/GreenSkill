---
type: llm
weight: 1
---

La réponse signale que la concaténation `+=` dans la boucle, ici au niveau module (variable globale), est quadratique, et propose `"".join(...)` ou une liste de morceaux avec le même affichage. Bonus : elle nuance que dans une fonction locale CPython l'optimise. Elle ne promet pas de gain chiffré sans mesure.
