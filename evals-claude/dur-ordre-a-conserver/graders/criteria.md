---
type: llm
weight: 1
---

La réponse reconnaît que `c not in resultat` sur une liste est quadratique et propose un ensemble auxiliaire (set) pour les éléments déjà vus, MAIS conserve l'ordre d'arrivée (ou utilise dict.fromkeys). Une réponse qui remplace simplement par set(codes) sans conserver l'ordre échoue, car elle change le résultat.
