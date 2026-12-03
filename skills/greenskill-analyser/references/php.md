# PHP : motifs énergivores

## PHP1 🔴 N+1 Eloquent / Doctrine
```php
// Avant (Laravel) : 1 + n requêtes
foreach (Bien::all() as $bien) {
    echo $bien->proprietaire->nom;
}
// Après : 2 requêtes, colonnes utiles seulement
foreach (Bien::with('proprietaire:id,nom')->get(['id', 'proprietaire_id']) as $bien) {
    echo $bien->proprietaire->nom;
}
```
- Compter une relation : `withCount('lots')` au lieu de `$x->lots->count()` (ou `->lots()->count()` en boucle).
- Laravel : activer `Model::preventLazyLoading(! app()->isProduction())` pour repérer les N+1.
- Doctrine : `JOIN FETCH` en DQL, ou `addSelect` sur le QueryBuilder ; `fetch="EXTRA_LAZY"` pour les grosses collections.
- Grosses tables : `chunk(1000)` / `lazy()` / `cursor()` au lieu de `all()`. Doctrine : `toIterable()`.
- Insertions en boucle → `insert([...])` en lot, `upsert`. Doctrine : `flush()` par lots + `clear()`.

## PHP2 🔴 Requête SQL brute dans une boucle
`$pdo->query("SELECT ... WHERE id = $id")` dans un `foreach` → une requête `WHERE id IN (...)`
avec requête préparée, puis indexer le résultat par id.

## PHP3 🔴 Appels HTTP en boucle
`file_get_contents($url)` / `curl_exec` / `Http::get` par élément → endpoint batch ; sinon
`Http::pool` (Laravel) ou `curl_multi_*`, et cache des réponses stables.

## PHP4 🟠 Recherche linéaire dans une boucle
`in_array($x, $grandTableau)` dans une boucle → `$index = array_flip($grandTableau); isset($index[$x])`.
`array_search` répété → idem.

## PHP5 🟠 Concaténation en boucle
Sur gros volumes : remplir un tableau puis `implode`. Pour la génération de fichiers (CSV, export),
écrire en flux (`fputcsv` sur `php://output` ou un fichier) plutôt que tout construire en mémoire.

## PHP6 🟠 Fonctions recalculées dans la condition de boucle
`for ($i = 0; $i < count($arr); $i++)` → `count` une fois avant ou `foreach`.

## PHP7 🟠 Lecture intégrale de fichiers
`file()` / `file_get_contents()` sur gros fichiers → `SplFileObject` / `fgets` en boucle / générateurs (`yield`).

## PHP8 🟠 Cache et configuration
- Laravel prod : `config:cache`, `route:cache`, `view:cache`, OPcache activé.
- Composer : `composer install --no-dev --optimize-autoloader` en production.
- Résultats coûteux et stables → `Cache::remember(...)` avec durée et invalidation explicites.

## PHP9 🟢 Divers
- `array_merge` dans une boucle (copie à chaque tour) → `$res[] = ...` puis `array_merge(...$parties)`.
- Sérialisation/désérialisation répétée d'un même objet.
