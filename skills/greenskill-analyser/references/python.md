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
**Mesuré** (`exemples/bench/bench_demo.py`, 60 000 lignes) : en CPython, `s += ...` est optimisé
sur place quand la chaîne n'a qu'une référence ; `"".join(...)` n'y gagne que ~10 % de temps et
consomme **plus** de mémoire (la liste des morceaux). Ne pas présenter comme un gain majeur en Python,
contrairement à C# et Java où le `+=` en boucle est réellement O(n²). Le gain redevient net sur PyPy,
ou quand la chaîne est aussi référencée ailleurs (attribut d'objet, `self.s += ...`).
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
