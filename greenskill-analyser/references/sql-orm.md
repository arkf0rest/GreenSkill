# SQL et ORM : motifs énergivores (tous langages)

La base de données est souvent le premier poste de consommation d'une application de gestion :
chaque requête coûte un aller-retour réseau, du CPU et des lectures disque côté serveur.

## SQL1 🔴 N+1
Une requête pour la liste, puis une par élément pour ses relations. Signe : même requête avec
un id différent répétée dans les logs SQL. → jointure, `IN (...)`, eager loading de l'ORM
(voir fiches langage). Gain : 1 + n requêtes → 1 ou 2.

## SQL2 🔴 Requête dans une boucle applicative
Insertion, mise à jour ou suppression ligne par ligne → instruction ensembliste :
```sql
-- Avant (n requêtes)
UPDATE loyer SET montant = montant * 1.035 WHERE id = ?;   -- × n
-- Après (1 requête)
UPDATE loyer SET montant = montant * 1.035 WHERE bail_id IN (SELECT id FROM bail WHERE indexe = true);
```
Insertions : `INSERT ... VALUES (...), (...), (...)` ou `COPY`/bulk insert.

## SQL3 🟠 `SELECT *`
Transfère et désérialise des colonnes inutiles (dont des TEXT/BLOB), empêche les index couvrants.
→ lister les colonnes, ou projection DTO dans l'ORM.

## SQL4 🔴 Pas de pagination / limite
Liste affichée sans `LIMIT`/`OFFSET` (ou keyset : `WHERE id > :dernier ORDER BY id LIMIT 50`).
Le keyset est plus sobre que `OFFSET` sur les pages lointaines.

## SQL5 🟠 Filtrer, trier, agréger côté application
Charger toute une table puis `filter`/`sort`/`sum` dans le code → `WHERE`, `ORDER BY`, `GROUP BY`,
`COUNT`, `SUM` en SQL. Compter avec `COUNT(*)` et non en chargeant les lignes ; tester l'existence avec
`EXISTS` / `LIMIT 1`.

## SQL6 🟠 Index
- Colonnes de `WHERE`, `JOIN`, `ORDER BY` fréquents sans index → proposer l'index (et l'indiquer comme
  « à valider » : un index coûte en écriture et en stockage).
- Clés étrangères non indexées (PostgreSQL ne les indexe pas automatiquement).
- Fonctions sur la colonne indexée (`WHERE LOWER(email) = ...`, `WHERE YEAR(date) = 2026`) cassent l'index →
  réécrire en plage (`date >= '2026-01-01' AND date < '2027-01-01'`) ou index fonctionnel.
- `LIKE '%texte'` ne peut pas utiliser un index B-tree → recherche plein texte / trigram si besoin.
- Vérifier avec `EXPLAIN` / `EXPLAIN ANALYZE` : chercher les `Seq Scan` sur grosses tables.

## SQL7 🟠 Requêtes répétées identiques
Même requête de référentiel (liste des pays, types de biens, paramètres) exécutée à chaque requête HTTP
→ cache applicatif avec durée de vie.

## SQL8 🟠 `OR` et `IN` géants, sous-requêtes corrélées
Sous-requête corrélée exécutée par ligne → jointure ou `EXISTS`. `IN` avec des milliers de valeurs →
table temporaire / `ANY(array)` / jointure.

## SQL9 🟠 `DISTINCT` / `ORDER BY` inutiles
`DISTINCT` pour masquer des doublons dus à une mauvaise jointure ; `ORDER BY` sur un résultat dont l'ordre
n'est pas utilisé.

## SQL10 🟢 Connexions
Ouvrir une connexion par requête sans pool → pool de connexions. Transactions longues qui gardent des verrous.

## Comment repérer les N+1 vite
- Django : `django-debug-toolbar`, `assertNumQueries` dans les tests.
- Laravel : `Model::preventLazyLoading()`, Debugbar, Telescope.
- EF Core : `LogTo(Console.WriteLine)` ou `EnableSensitiveDataLogging` en dev.
- Hibernate : `spring.jpa.show-sql=true`, `hibernate.generate_statistics=true`.
- Node : log des requêtes Prisma (`log: ['query']`).
