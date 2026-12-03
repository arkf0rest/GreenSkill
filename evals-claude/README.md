# Évaluation du skill avec / sans plugin (`claude plugin eval`)

```bash
claude plugin eval . --eval-dir evals-claude --runs 3 --max-cost-usd 3 --trust-plugin --no-publish
```

3 cas, un juge LLM (haiku, 3 votes) par cas, chaque cas rejoué **avec** puis **sans** le plugin.

| Cas | Avec GreenSkill | Sans | Écart |
|---|---|---|---|
| `n-plus-1` (une requête par bail) | réussi | échoué | +1 |
| `concat-module` (`+=` au niveau module) | réussi | réussi | 0 |
| `code-sobre` (rien à corriger) | réussi | échoué | +1 |

Run du 2026-12-03 (`resultats.json`, 1 exécution par cas, 0,27 $) : score moyen 3/3 avec, 1/3 sans.

**À lire avec prudence** :
- 1 seule exécution par cas, 3 cas écrits par nous : c'est un indice, pas une preuve.
- Les critères exigent aussi le format du skill (gravité, raison, « rien à corriger » sans réécriture).
  Sans le plugin, Claude trouve le N+1 et propose la même jointure ; il échoue sur le format et sur
  la sobriété (il propose une micro-optimisation inutile sur le code déjà sobre). L'apport mesuré est donc
  surtout la **méthode et la retenue**, pas la capacité à trouver le N+1.
- Relancer avec `--runs 3` ou plus pour une vraie variance.
