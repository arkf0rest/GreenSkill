# Ce qu'il faut chercher (vue d'ensemble)

Classé par impact typique, du plus fort au plus faible :

1. **Appels réseau / BDD dans une boucle** : N+1 ORM, `fetch`/`HttpClient`/`requests`
   par élément, requête SQL par ligne. → regrouper (`IN (...)`, jointure, eager loading,
   endpoint batch), paralléliser seulement si on ne peut pas regrouper.
2. **I/O disque répétées** : ouvrir/lire/écrire un fichier dans une boucle, relire une
   config à chaque requête, logs verbeux en production. → lire une fois, bufferiser, cacher.
3. **Requêtes SQL trop larges** : `SELECT *`, pas de `LIMIT`/pagination, filtre ou tri fait
   côté application, index manquant sur colonnes de `WHERE`/`JOIN`, `LIKE '%x'`.
4. **Algorithmes inadaptés** : recherche linéaire dans une liste à l'intérieur d'une boucle
   (`in list`, `includes`, `indexOf`, `Contains` sur List) → Set/Map/Dictionary ;
   tri répété ; doubles boucles évitables.
5. **Chargement intégral en mémoire** : lire un gros fichier ou une table entière au lieu de
   streamer / itérer / paginer ; matérialiser une liste qu'on ne parcourt qu'une fois.
6. **Concaténation de chaînes en boucle** : `+=` sur string en C#, Java, Python, PHP, JS
   sur gros volumes → StringBuilder, `join`, `implode`, tableau puis `join`.
7. **Travail recalculé** : même calcul / même regex compilée / même objet créé à chaque
   itération ou chaque requête → sortir de la boucle, mémoïser, mettre en cache.
8. **Attente active et polling** : `while(true)` + sleep court, `setInterval` qui interroge
   un serveur → événements, webhooks, WebSocket/SSE, backoff.
9. **Front web** : images non compressées / non dimensionnées / sans `loading="lazy"`,
   bundles JS lourds, polices multiples, re-rendus inutiles, écouteurs non retirés,
   animations JS au lieu de CSS, absence de cache HTTP et de compression.
10. **Ressources non libérées** : connexions, fichiers, flux, timers, abonnements non fermés
   → `using`, `with`, `try-with-resources`, `finally`, nettoyage des effets.
11. **API et données** : listes sans pagination, réponses trop riches, cache HTTP désactivé,
   pas de compression gzip/Brotli, logs DEBUG en production, données et fichiers conservés
   sans durée de vie. → pagination, DTO, `Cache-Control` + `ETag`, compression, rétention.
   La rétention est une décision métier et légale : pose la question, classe « à valider ».

