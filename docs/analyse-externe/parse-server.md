# Analyse d'un deuxième projet, en JavaScript : parse-server 7.3.0

**Objectif** : vérifier le scanner hors Python. Code téléchargé depuis npm (`npm pack`), lecture seule, rien envoyé
au projet. **Limite importante** : le paquet npm contient `lib/`, du JavaScript **transpilé** (Babel), pas les sources ;
197 fichiers analysés. Ce n'est pas un projet immobilier.

## Chiffres
| | Première version du scanner | Après recalibrage |
|---|---|---|
| Pistes | 140 | 101 |
| 🔴 forte | 0 | 0 |
| 🟠 moyenne | 125 (dont `LIN-SEARCH` 80, `AWAIT-LOOP` 25) | 23 |
| 🟢 faible | 15 | 78 |

## Ce que j'ai lu et conclu
- **Aucun N+1 réel repéré** dans ce que j'ai lu : le code est mûr, et le scanner n'a rien de 🔴.
- `LIN-SEARCH` (80 pistes) : surtout du bruit. Beaucoup portent sur des **chaînes** (`key.indexOf('$')`), des **petites listes
  constantes** ou des **fonctions d'aide générées par Babel** (`_objectWithoutProperties`). Corrigé : arguments littéraux et
  fonctions d'aide ignorés, gravité 🟢.
- `AWAIT-LOOP` (25) : des `await` en boucle mais le séquentiel est souvent voulu (ordre, rotation de fichiers un par un
  dans `GridFSBucketAdapter.js:144`). Passé en 🟢 « à valider ».
- Quelques pistes utiles mais mineures : `new RegExp(...)` recompilée à chaque requête (`middlewares.js:297, 612`),
  `SELECT * FROM "_SCHEMA"` (lecture complète du schéma), `lodash` importé en entier (12 fichiers).

## Ce que ça apprend
- Sur du code JavaScript mûr, le scanner est **trop bruyant** en 🟠 ; il l'est moins après recalibrage, mais il n'a pas
  été prouvé sur un projet JS avec de vrais N+1. Un deuxième essai sur du code source non transpilé reste à faire.
- Évals (43/43, précision 100 %) et corpus (18/18) inchangés après recalibrage ; les réglages viennent de ce projet.
- Aucune correction appliquée ni mesurée ici.
