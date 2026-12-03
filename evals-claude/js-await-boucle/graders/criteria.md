---
type: llm
weight: 1
---

La réponse identifie les appels réseau séquentiels dans la boucle (latence × n, un appel par id) et propose un endpoint groupé (batch) ou, à défaut, Promise.all avec une concurrence bornée, en gardant l'ordre des résultats. Elle indique une gravité forte ou élevée et le motif en termes d'allers-retours réseau.
