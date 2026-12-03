# Évaluation du skill avec / sans plugin (`claude plugin eval`)

```bash
claude plugin eval . --eval-dir evals-claude --runs 5 --max-cost-usd 3 --trust-plugin --no-publish
```

3 cas, un juge LLM (haiku, 3 votes) par cas, chaque cas rejoué **avec** puis **sans** le plugin.

| Cas | Avec GreenSkill | Sans le plugin | Écart |
|---|---|---|---|
| `n-plus-1` (une requête par bail) | 4/5 | 0/5 | +0,8 |
| `concat-module` (`+=` au niveau module) | 5/5 | 4/5 | +0,2 |
| `code-sobre` (rien à corriger) | 4/5 | 0/5 | +0,8 |

Run du 2026-12-03 sur `main` (`resultats.json`, 5 exécutions par cas, 1,35 $) : score moyen 0,87 avec,
0,27 sans, écart moyen +0,6. Installation depuis GitHub (`/plugin marketplace add arkf0rest/GreenSkill`)
testée en profil vierge : OK. Les 2 échecs « avec » sont des exécutions où le skill ne s'est pas
déclenché ou n'a pas suivi son format : le déclenchement n'est pas garanti à 100 %.

**À lire avec prudence** :
- 5 exécutions par cas mais seulement 3 cas écrits par nous : c'est un indice solide, pas une preuve générale.
- Les critères exigent aussi le format du skill (gravité, raison, « rien à corriger » sans réécriture).
  Sans le plugin, Claude trouve le N+1 et propose la même jointure ; il échoue sur le format et sur
  la sobriété (il propose une micro-optimisation inutile sur le code déjà sobre). L'apport mesuré est donc
  surtout la **méthode et la retenue**, pas la capacité à trouver le N+1.
