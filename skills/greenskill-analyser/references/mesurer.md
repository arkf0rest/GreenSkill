# Mesurer le gain

Une correction d'éco-conception doit pouvoir se justifier par une mesure, même grossière.
Propose la mesure la plus simple adaptée au constat. Pour un tableau avant/après automatique
(temps CPU, mémoire, énergie RAPL), utiliser le skill `/greenskill-mesurer` et son script `greenmesure.py`.

## Ce qu'on peut compter sans outil
- **Nombre de requêtes BDD / HTTP** par action utilisateur (avant : 1 + n, après : 2). C'est la métrique
  la plus parlante pour un N+1.
- **Complexité** : O(n·m) → O(n+m). Donne un exemple chiffré : 1 000 × 1 000 = 1 000 000 comparaisons
  contre 2 000 opérations.
- **Octets transférés** : taille des images, du bundle JS, de la réponse API.

## Outils par langage
| Contexte | Temps / CPU | Mémoire | Requêtes |
|---|---|---|---|
| Python | `timeit`, `cProfile`, `pyinstrument` | `tracemalloc`, `memory_profiler` | `django-debug-toolbar`, `assertNumQueries` |
| Node / JS | `console.time`, `--cpu-prof`, `clinic` | `process.memoryUsage()`, `--heap-prof` | logs ORM |
| C# | BenchmarkDotNet, `Stopwatch`, dotnet-trace | `[MemoryDiagnoser]`, dotnet-counters | logs EF Core |
| Java | JMH, JFR / Mission Control | JFR, VisualVM | stats Hibernate |
| PHP | Xdebug profiler, Blackfire | `memory_get_peak_usage()` | Laravel Debugbar / Telescope |
| SQL | `EXPLAIN ANALYZE` | — | `pg_stat_statements`, slow query log |
| Front | Lighthouse, onglet Réseau, WebPageTest | onglet Mémoire | — |

## Outils énergie / environnement
- **EcoIndex** (ecoindex.fr) et **GreenIT-Analysis** (extension navigateur) : note A–G d'une page
  à partir du poids, du nombre de requêtes et de la taille du DOM.
- **CodeCarbon** (Python) : estime l'énergie et le CO₂ d'un traitement.
- **Scaphandre**, **PowerJoular**, **Intel RAPL** : mesure de puissance sur Linux.
- **Website Carbon Calculator**, **Lighthouse** : poids et performance.

## Mini protocole de benchmark
1. Isoler la fonction et des données réalistes (même volume qu'en production).
2. Mesurer l'original plusieurs fois (chauffe, puis médiane).
3. Appliquer la correction, mesurer de la même façon.
4. Rapporter : « avant X ms / Y requêtes / Z Mo → après … (−N %) », avec le volume de données utilisé.

Ne jamais inventer de chiffres : si rien n'a été mesuré, présenter le gain comme une estimation
théorique (nombre de requêtes, complexité) et proposer la commande de mesure.
