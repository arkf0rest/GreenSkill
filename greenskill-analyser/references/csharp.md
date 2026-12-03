# C# / .NET : motifs énergivores

## CS1 🟠 Concaténation de string en boucle
**Détection** : `s += ...` ou `s = s + ...` dans `for`/`foreach`/`while` avec `s` de type `string`.
**Pourquoi** : `string` est immuable ; chaque `+=` alloue une nouvelle chaîne et recopie tout → O(n²)
en mémoire copiée, pression sur le GC.
```csharp
// Avant
string csv = "";
foreach (var l in lots) csv += $"{l.Id};{l.Surface}\n";
// Après
var sb = new StringBuilder(lots.Count * 16);
foreach (var l in lots) sb.Append(l.Id).Append(';').Append(l.Surface).Append('\n');
string csv = sb.ToString();
// ou : string.Join("\n", lots.Select(l => $"{l.Id};{l.Surface}"))
```

## CS2 🔴 N+1 Entity Framework
Accès à une navigation dans une boucle avec lazy loading, ou `context.X.Find(id)` / `FirstOrDefault` par élément.
```csharp
// Avant
foreach (var bail in context.Baux.ToList())
    Console.WriteLine(bail.Locataire.Nom);   // 1 requête par bail
// Après
var baux = context.Baux.AsNoTracking()
    .Select(b => new { b.Id, LocataireNom = b.Locataire.Nom })
    .ToList();
```
- `Include` / projection `Select` ; `AsNoTracking()` en lecture seule ; `AsSplitQuery()` si
  plusieurs `Include` de collections font exploser le produit cartésien.
- Récupérer plusieurs ids : `Where(x => ids.Contains(x.Id))` → une requête `IN`.
- `.ToList()` trop tôt puis `Where`/`Count` → filtrer côté BDD avant de matérialiser.
- `Count() > 0` → `Any()`. Mises à jour en masse : `ExecuteUpdate`/`ExecuteDelete` (EF Core 7+).
- `SaveChanges()` dans une boucle → un seul appel après la boucle.

## CS3 🔴 HttpClient
- `new HttpClient()` par appel → épuisement de sockets et nouvelle poignée TLS. Utiliser
  `IHttpClientFactory` ou une instance partagée.
- Appels dans une boucle → endpoint batch, sinon `Task.WhenAll` borné (`SemaphoreSlim`, `Parallel.ForEachAsync`
  avec `MaxDegreeOfParallelism`).

## CS4 🟠 Recherche linéaire en boucle
`list.Contains(x)` / `list.Any(y => y.Id == x)` / `FirstOrDefault` dans une boucle → `HashSet<T>`
ou `Dictionary<TKey,TValue>` (`ToDictionary`, `ToLookup`) construit une fois.

## CS5 🟠 Énumérations LINQ multiples
Un `IEnumerable` (requête différée) parcouru plusieurs fois (`Count()` puis `foreach`) réexécute la
requête → matérialiser une fois (`ToList()`) quand on le parcourt plusieurs fois, et pas avant.

## CS6 🟠 Async bloquant et attente active
`.Result` / `.Wait()` bloquent un thread (et risquent l'interblocage) → `await`.
`while (!fini) Thread.Sleep(10)` → `TaskCompletionSource`, `Channel<T>`, événements.

## CS7 🟠 Allocations évitables
- `Regex` construite dans une boucle → `static readonly Regex ... RegexOptions.Compiled` ou
  `[GeneratedRegex]` (.NET 7+).
- `Substring` en boucle pour parser → `ReadOnlySpan<char>` / `AsSpan()`.
- `List<T>` sans capacité initiale quand la taille est connue → `new List<T>(n)`.
- Boxing (`ArrayList`, `object`) → génériques.
- Gros tableaux temporaires répétés → `ArrayPool<T>.Shared`.

## CS8 🟠 Ressources non libérées
`FileStream`, `SqlConnection`, `DbContext` créé manuellement sans `using` → `using var ...`.

## CS9 🟠 I/O
`File.ReadAllText`/`ReadAllLines` sur gros fichiers → `File.ReadLines` (paresseux) ou `StreamReader`.
Écritures en boucle avec `File.AppendAllText` (ouvre/ferme à chaque tour) → un `StreamWriter`.

## CS10 🟢 Divers
- `string.Format`/interpolation dans un log désactivé → messages structurés `logger.LogDebug("{Id}", id)`.
- Exceptions utilisées pour le contrôle de flux (`int.Parse` dans `try`) → `TryParse`.
