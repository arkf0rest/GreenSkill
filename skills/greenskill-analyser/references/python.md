# Python : motifs énergivores

## PY1 🔴 N+1 avec l'ORM (Django, SQLAlchemy)
**Détection** : boucle sur un queryset qui accède à une relation (`for c in Commande.objects.all(): c.client.nom`).
```python
# Avant : 1 + n requêtes
for c in Commande.objects.all():
    print(c.client.nom, c.lignes.count())
# Après : 2 requêtes, comptage en SQL
qs = (Commande.objects.select_related("client")
      .annotate(nb_lignes=Count("lignes")))
for c in qs:
    print(c.client.nom, c.nb_lignes)
```
- FK / OneToOne → `select_related` ; ManyToMany / reverse FK → `prefetch_related`.
- SQLAlchemy : `selectinload`, `joinedload`.
- `len(qs)` → `qs.count()` ; `if qs:` → `qs.exists()` ; seulement certains champs → `.only()`/`.values_list()`.
- Écritures en boucle (`obj.save()` × n) → `bulk_create`, `bulk_update`, `qs.update(...)`.

## PY2 🔴 Requêtes HTTP en boucle
`requests.get` par élément → endpoint batch ; sinon `requests.Session()` (réutilise la connexion TCP/TLS)
et, si besoin, `httpx.AsyncClient` + `asyncio.gather` borné par un `Semaphore`.

## PY3 🟠 Recherche dans une liste à l'intérieur d'une boucle
```python
# Avant : O(n·m)
resultat = [x for x in a if x in liste_b]
# Après : O(n+m)
set_b = set(liste_b)
resultat = [x for x in a if x in set_b]
```

## PY4 🟢 Concaténation de chaînes en boucle
**Mesuré, et c'est nuancé** (`exemples/bench/bench_demo.py` et `corpus/`) :
- Dans une **fonction** (variable locale à une seule référence), CPython optimise `s += ...` sur place :
  `"".join(...)` ne gagne presque rien et consomme plus de mémoire. Ne pas le présenter comme un gain.
- **Au niveau module (variable globale), dans un attribut (`self.s += ...`) ou si la chaîne est aussi
  référencée ailleurs**, l'optimisation ne s'applique pas : `+=` est O(n²). Mesuré : 3,6 s → 0,02 s (−99 %).
Dans C# et Java, le `+=` en boucle est toujours O(n²). Avant de corriger, regarder la portée de la variable.
```python
# Avant
s = ""
for ligne in lignes:
    s += ligne + "\n"
# Après
s = "\n".join(lignes) + "\n"
```
Pour une écriture fichier, écrire directement (`f.writelines`) plutôt que construire une chaîne géante.

## PY5 🟠 Tout charger en mémoire
- `f.read()` / `f.readlines()` sur un gros fichier → itérer `for ligne in f`.
- Liste en compréhension passée à `sum`/`any`/`max` → générateur : `sum(x.prix for x in items)`.
- `pandas.read_csv` d'un gros fichier → `usecols=`, `dtype=`, `chunksize=`.
- Django : `Model.objects.all()` sur une grosse table → `.iterator(chunk_size=2000)`.

## PY6 🟠 Boucles Python sur des données numériques (pandas / numpy)
`df.iterrows()`, `df.apply(..., axis=1)` pour une opération vectorisable → opérations vectorisées
(`df["ttc"] = df["ht"] * 1.2`), `np.where`, `merge` au lieu de recherches ligne à ligne.

## PY7 🟠 Recalcul et recompilation
- `re.compile`/`re.match(motif_littéral)` dans une boucle chaude → compiler au niveau module.
- Fonction pure appelée souvent avec mêmes arguments → `functools.lru_cache` / `cache`.
- Lecture de config / chargement de modèle ML à chaque requête → au démarrage.

## PY8 🟠 I/O en boucle
`open(...)` dans une boucle pour ajouter une ligne → ouvrir une fois. `print` massif → `logging` avec niveau.
`time.sleep` court dans `while True` (attente active) → événements, file de messages, `asyncio.Event`.

## PY9 🟠 Ressources non fermées
Fichiers, connexions, sessions sans `with` → `with open(...) as f:`, `with Session() as s:`.

## PY10 🟢 Divers
- `list(dict.keys())` pour tester une clé → `cle in d`.
- Copie inutile `list(x)` / `x[:]` sur grosse liste lue seulement.
- `+` sur listes en boucle → `extend` / `itertools.chain`.

## PY8 🟢 Cache sans limite (creedengo EC89)
`@lru_cache(maxsize=None)` ou `@functools.cache` garde chaque résultat pour toujours : avec des arguments
très variés (identifiants, dates), la mémoire grossit sans fin. Corriger en bornant : `@lru_cache(maxsize=1024)`.
Garder tel quel si les arguments sont peu nombreux et connus (énumération, constantes) ; le dire dans le rapport.

## PY9 🟠 Relation paresseuse dans une boucle (Django, règle `FK-LAZY`)
`for bail in Bail.objects.all(): ... bail.locataire.nom` : sans `select_related`, chaque accès à la clé
étrangère déclenche une requête (N+1 caché, aucun `.objects` visible dans la boucle). Corriger avec
`Bail.objects.select_related("locataire")` (clé étrangère) ou `prefetch_related(...)` (liste / many-to-many).
Le scanner ne le signale que si le fichier n'utilise aucun préchargement ; à confirmer en lisant le modèle.
