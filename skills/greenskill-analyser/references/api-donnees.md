# API et données : motifs énergivores

Une API de gestion (biens, baux, quittances) est appelée en continu : chaque octet de réponse
et chaque donnée stockée « pour rien » se paie à chaque appel et chaque jour de stockage.

## API1 🔴 Pas de pagination
**Détection** : `findMany()` / `findAll()` / `ToList()` / `->get()` sur une table métier, renvoyé
tel quel par un endpoint de liste. Règle scanner `NO-PAGINATION` (creedengo EC13, EC24).
**Pourquoi** : la réponse grossit avec la base : 50 biens au début, 50 000 deux ans plus tard.
```js
// Avant
app.get("/api/biens", async (req, res) => res.json(await prisma.bien.findMany()));
// Après : page bornée + champs utiles seulement
app.get("/api/biens", async (req, res) => {
  const page = Math.max(0, Number(req.query.page ?? 0));
  res.json(await prisma.bien.findMany({
    take: 50, skip: page * 50, orderBy: { id: "asc" },
    select: { id: true, nom: true, ville: true },
  }));
});
```
Sur de grosses tables, préférer la pagination par curseur (`WHERE id > :dernier LIMIT 50`) à `OFFSET`.
**À valider** : changer une API de liste change son contrat (front, clients externes).

## API2 🟠 Réponses trop riches
Objets complets (avec relations, champs texte longs, binaires) renvoyés alors que l'écran affiche
3 colonnes → DTO / projection, paramètre `fields=`, endpoint dédié à la liste et au détail.
Éviter le « chatty API » inverse : un écran qui fait 15 appels pour s'afficher → endpoint agrégé.

## API3 🟠 Cache HTTP absent ou désactivé
**Détection** : `Cache-Control: no-store` / `no-cache` sur des ressources stables, aucun `ETag`.
Règle scanner `NO-CACHE`.
- Ressources statiques versionnées (`app.3f2a.js`) : `Cache-Control: public, max-age=31536000, immutable`.
- Données qui changent peu (référentiels, liste des agences) : `max-age` court + `ETag` → `304 Not Modified`
  sans corps de réponse.
- `no-store` seulement pour les données sensibles (personnelles, financières) : c'est un choix de
  sécurité, à garder, mais à limiter aux bonnes routes.
Frameworks : `express.static(…, { maxAge, immutable })`, `etag` (Express par défaut), `[ResponseCache]`
et `OutputCache` (ASP.NET Core), `@cache_control` / `ConditionalGetMiddleware` (Django),
`Cache-Control` via middleware (Laravel `cache.headers`), `CacheControl` (Spring).

## API4 🟠 Compression absente
Réponses JSON/HTML/CSS/JS servies sans gzip ni Brotli : le JSON se compresse souvent de 70 à 90 %.
→ `compression()` (Express), `UseResponseCompression()` (ASP.NET Core), `GZipMiddleware` (Django),
`server.compression.enabled=true` (Spring), ou au niveau du reverse proxy (nginx `gzip on; brotli on;`).
Ne pas recompresser les images/vidéos déjà compressées.

## API5 🟠 Rétention des données et des logs
L'éco-conception couvre aussi ce qu'on **garde** : stockage, sauvegardes et réplications consomment
tant que la donnée existe. Le RGESN demande une politique de durée de conservation.
- Logs en `DEBUG` en production (règle scanner `LOG-DEBUG`) → `INFO`/`WARNING`, rotation
  (`RotatingFileHandler`, `logrotate`, `winston-daily-rotate-file`) et durée de conservation.
- Données métier sans fin de vie (anciens locataires, brouillons, fichiers temporaires, exports
  générés) → date d'expiration, purge planifiée, archivage froid. Aligné avec le RGPD
  (durées de conservation légales, ex. pièces comptables).
- Fichiers uploadés en pleine résolution jamais affichés → redimensionner à l'upload, supprimer l'original
  si non nécessaire.
- Tables de sessions, jetons, files de messages traités → TTL / tâche de nettoyage.
Le scanner ne peut pas voir l'absence de purge : **pose la question** quand tu analyses un modèle de
données ou un service d'upload, et classe la proposition « à valider » (décision métier et légale).

## API6 🟢 Polling et webhooks
Un client qui interroge l'API toutes les quelques secondes → SSE, WebSocket ou webhooks, et
`Retry-After` / backoff côté serveur.
