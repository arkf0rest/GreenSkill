## 🌱 GreenSkill — `exemples/avant/` (5 fichiers, 5 langages)

**Résumé** : 25 constats (🔴 10, 🟠 10, 🟢 5). Gain principal attendu : pour n éléments traités,
**2 à 3 requêtes BDD au lieu de 1 + 2n**, **1 appel HTTP au lieu de n** (avec endpoint batch),
et plus aucune concaténation en O(n²). Versions corrigées : `exemples/apres/`.

Scanner : 32 pistes sur `avant/`, dont 7 écartées après lecture (doublons de lignes ou bruit) ;
1 N+1 trouvé à la lecture seulement (`bail.locataire.nom`). Sur `apres/` : 2 pistes restantes, attendues
(voir « Non corrigé volontairement »).

| # | Gravité | Catégorie | Emplacement | Problème | Correction |
|---|---|---|---|---|---|
| 1 | 🔴 | BDD | `rapport_loyers.py:8-11` | Table `Bail` entière chargée, filtrée en Python, + 2 requêtes par bail (locataire, comptage) | `filter(bien_id__in=…)`, `select_related`, `annotate(Count)` |
| 2 | 🔴 | Réseau | `rapport_loyers.py:14` | 1 appel HTTP par bail | Appel groupé par code postal + `Session` |
| 3 | 🔴 | I/O | `rapport_loyers.py:16` | Fichier ouvert/fermé à chaque bail | Une ouverture, `writelines` |
| 4 | 🔴 | BDD | `LotsService.cs:13` | `FirstOrDefault` par id (n requêtes) | `Where(ids.Contains)` + `ToDictionaryAsync` |
| 5 | 🔴 | Réseau | `LotsService.cs:14-15` | `new HttpClient()` + appel bloquant par lot | `IHttpClientFactory`, appel batch, `await` |
| 6 | 🔴 | BDD | `LotsService.cs:18` | `SaveChanges` par itération sans aucune modification | Supprimé |
| 7 | 🔴 | BDD | `ProprietaireController.php:7-9` | `all()` + `biens->count()` + `Agence::find` par propriétaire | `whereIn`, `withCount`, `with('agence:id,nom')` |
| 8 | 🔴 | BDD | `QuittanceService.java:5` | `findById` par id | `findAllById` + `Map` |
| 9 | 🔴 | Réseau | `biens.js:6` | `await fetch` séquentiel par bien | Parallélisme borné (10) ; batch conseillé |
| 10 | 🔴 | Front | `biens.js:12` | `innerHTML +=` par bien : re-parsing + reflow n fois | Une seule écriture DOM |
| 11 | 🟠 | CPU | `rapport_loyers.py:9`, `biens.js:7`, `ProprietaireController.php:10` | Recherche dans une liste dans une boucle, O(n·m) | `set` / `Set` / filtre SQL |
| 12 | 🟠 | CPU | `rapport_loyers.py:12`, `LotsService.cs:16`, `QuittanceService.java:6` | Regex recompilée à chaque tour | Constante de module / `[GeneratedRegex]` / `static final Pattern` |
| 13 | 🟠 | Mémoire | `LotsService.cs:17`, `QuittanceService.java:7` | Concaténation de chaîne en boucle, O(n²) octets copiés | `StringBuilder` |
| 14 | 🟠 | Front | `biens.js:1` | `lodash` importé entier et inutilisé | Import supprimé |
| 15 | 🟠 | BDD | `ProprietaireController.php:14` | `SELECT *` + `LOWER(email) LIKE '%…'` (scan complet), résultat jamais utilisé | Requête supprimée (à valider) |
| 16 | 🟢 | Mémoire | `ProprietaireController.php:11`, `rapport_loyers.py:15` | `.=` / `+=` en boucle (CPython l'optimise : gain mesuré ~10 %) | Tableau + `implode` / `join` |
| 17 | 🟢 | Front | `biens.js:12` | `<img>` sans `loading="lazy"` ni dimensions | Ajoutés |
| 18 | 🟢 | CPU | `biens.js:15` | Clonage `JSON.parse(JSON.stringify())` | `structuredClone` (à valider) |
| 19 | 🟢 | Réseau | `biens.js:14` | Polling toutes les 2 s, jamais arrêté | Non corrigé (voir plus bas) |

### 1. N+1 et filtrage côté Python (`rapport_loyers.py:8-11`)
**Pourquoi ça consomme** : toute la table `Bail` est transférée puis filtrée en Python, et chaque bail
retenu déclenche 2 requêtes (`bail.locataire`, `Quittance…count()`). Pour 1 000 baux actifs :
1 + 2 000 requêtes → **1 requête**.
**Avant**
```python
for bail in Bail.objects.all():
    if bail.bien_id in ids_biens_actifs:
        locataire = bail.locataire.nom
        nb = Quittance.objects.filter(bail=bail).count()
```
**Après**
```python
baux = (Bail.objects.filter(bien_id__in=set(ids_biens_actifs))
        .select_related("locataire")
        .annotate(nb_quittances=Count("quittances")))
```
**Statut** : appliqué dans `apres/` ; à valider : nom de la relation inverse (`quittances`).

### 4-6. Lots : n requêtes, n connexions HTTP, n transactions (`LotsService.cs`)
**Pourquoi ça consomme** : par lot, une requête SQL, un nouveau `HttpClient` (nouvelle poignée TLS,
socket en `TIME_WAIT`), un appel bloquant et un `SaveChanges` vide (aller-retour inutile).
n lots → 3n allers-retours ; après : **2**.
**Après** (extrait)
```csharp
var lots = await _db.Lots.AsNoTracking().Where(l => idsLots.Contains(l.Id))
    .Select(l => new { l.Id, l.Surface }).ToDictionaryAsync(l => l.Id);
var prix = await _http.GetFromJsonAsync<Dictionary<int, string>>($"…/prix?ids={string.Join(',', idsLots)}");
```
**Statut** : appliqué ; à valider : endpoint `prix?ids=` à créer côté API, signature devenue `async`.

### 7. Propriétaires : 1 + 2n requêtes (`ProprietaireController.php`)
**Après** : `whereIn('id', $idsVip)->withCount('biens')->with('agence:id,nom')` → 3 requêtes fixes,
et seuls les propriétaires VIP sont chargés. **Statut** : appliqué ; relation `agence()` supposée.

### 8. Quittances : n `findById` (`QuittanceService.java`)
**Après** : `findAllById(ids)` en `Map`, ordre d'entrée conservé, même exception si un id manque.
**Statut** : appliqué.

### 9-10. Biens : fetch séquentiels et DOM réécrit n fois (`biens.js`)
**Pourquoi ça consomme** : n requêtes l'une après l'autre (latence × n) ; `innerHTML +=` re-sérialise et
re-parse toute la liste à chaque bien, O(n²).
**Statut** : appliqué (parallélisme borné à 10, une écriture DOM). Le vrai gain viendra d'un endpoint
`GET /api/biens?ids=…` (n requêtes → 1).

### Non corrigé volontairement
- **Polling `/api/notifications` toutes les 2 s** (`biens.js:14`) : 1 800 requêtes/heure par onglet ouvert.
  Le remplacer par SSE/WebSocket ou un intervalle long arrêté quand l'onglet est caché change le
  comportement : décision produit.
- **Endpoints batch** (`/indices`, `/prix?ids=`, `/api/biens?ids=`) : supposés dans `apres/`, à créer côté API.
- **Sécurité (hors éco-conception)** : `biens.js` et le contrôleur PHP injectent des données sans
  échappement dans le HTML (risque XSS). Conservé tel quel pour ne pas changer la sortie, à corriger.

### Pour aller plus loin
Compter les requêtes avant/après : `assertNumQueries` (Django), Laravel Debugbar, logs EF Core
(`LogTo`), `hibernate.generate_statistics`, onglet Réseau du navigateur. Rien n'a été mesuré ici :
les gains annoncés sont des comptes de requêtes et des complexités, pas des mesures.
Le code corrigé n'est pas testé (les exemples n'ont ni modèles ni tests), il a été relu contre l'original.
