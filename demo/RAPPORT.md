## 🌱 GreenSkill — `demo/avant/gestion_locative.py`

Rapport produit par `/greenskill-analyser demo/avant/gestion_locative.py`, corrections appliquées dans
`demo/apres/gestion_locative.py`.

**Résumé** : 9 constats (🔴 4, 🟠 4, 🟢 1). Gain principal : **1 requête SQL au lieu de 7 556** et
**4 appels au service d'indices au lieu de 2 277** pour un relevé de 3 000 baux. Fichiers produits
identiques octet pour octet.

Le scanner a donné 13 pistes : 10 confirmées, 2 écartées (un faux positif, un gain négligeable), 1 regroupée.
Claude a trouvé à la lecture 4 problèmes que le scanner ne pouvait pas voir (marqués 👁).

| # | Gravité | Catégorie | Emplacement | Problème | Correction | Référence |
|---|---|---|---|---|---|---|
| 1 | 🔴 | BDD | `:28`, `:31` | 2 requêtes par bail (bien, locataire) : N+1 | Jointures | creedengo EC72 |
| 2 | 🔴 | BDD | `:33-34` | Paiements lus un par un et additionnés en Python | `SUM` dans la requête | creedengo EC72 |
| 3 | 🔴 | BDD | `:23`, `:29` 👁 | Tous les baux chargés puis filtrés en Python sur l'agence | Filtre `a.active = 1` dans la jointure | RGESN Backend |
| 4 | 🔴 | Réseau | `:18`, `:35` 👁 | `indice_irl()` (appel distant) appelé une fois par bail via `loyer_revise` | Cache par année (`lru_cache`) | RGESN Backend |
| 5 | 🟠 | BDD | `:23-33` | `SELECT *` : description (1 Ko) et photo (2 Ko) lues pour rien | Colonnes utiles seulement | creedengo EC74 |
| 6 | 🟠 | I/O | `:39` | Journal ouvert et fermé 2 277 fois | Ouvert une fois, `writelines` | RGESN Backend |
| 7 | 🟠 | CPU | `:43` 👁 | Liste des débiteurs retriée à chaque ajout : O(n² log n) | Un seul tri à la fin | RGESN Backend |
| 8 | 🟠 | CPU | `:37` | Regex recompilée à chaque bail | Constante de module | creedengo EC77 |
| 9 | 🟢 | Mémoire | `:47` 👁 | Copie `json.loads(json.dumps(...))` inutile | Supprimée | RGESN Backend |

### 1-3. Trois requêtes par bail + filtrage côté Python
**Pourquoi ça consomme** : pour chaque bail, une requête pour le bien, une pour le locataire, une pour
les paiements, puis le bail est souvent jeté (agence fermée) après avoir tout lu. 3 000 baux →
1 + 3 × 3 000 requêtes au pire ; 7 556 mesurées. Après : **1 requête**.
**Avant**
```python
for bail in conn.execute("SELECT * FROM bail ORDER BY id").fetchall():
    bien = conn.execute("SELECT * FROM bien WHERE id = ?", (bail["bien_id"],)).fetchone()
    if bien["agence_id"] not in agences_actives:
        continue
    locataire = conn.execute("SELECT * FROM locataire WHERE id = ?", (bail["locataire_id"],)).fetchone()
    for p in conn.execute("SELECT * FROM paiement WHERE bail_id = ?", (bail["id"],)).fetchall():
        paye += p["montant_cts"]
```
**Après**
```sql
SELECT b.id, b.loyer_cts, b.charges_cts, b.annee_revision, bi.adresse, l.nom,
       COALESCE((SELECT SUM(p.montant_cts) FROM paiement p WHERE p.bail_id = b.id), 0) AS paye
FROM bail b JOIN bien bi ON bi.id = b.bien_id
JOIN agence a ON a.id = bi.agence_id AND a.active = 1
JOIN locataire l ON l.id = b.locataire_id ORDER BY b.id
```
**Statut** : appliqué. Montants en centimes entiers : la somme SQL est exactement celle de Python.

### 4. Appel distant caché derrière une fonction 👁
**Pourquoi ça consomme** : `loyer_revise()` appelle le service d'indices à chaque bail, alors qu'il n'existe
que 4 années de révision. Le scanner ne le voit pas (l'appel est dans une autre fonction) : c'est la
lecture du code par Claude qui le trouve. 2 277 appels × 2 ms de latence = 4,6 s d'attente.
**Après** : `@lru_cache` sur `indice_annee(annee)` → 4 appels.
**Statut** : appliqué. À valider : l'IRL d'une année passée est définitif, un cache sans expiration est sûr
pendant l'exécution du relevé ; il ne faut pas le partager entre exécutions sans durée de vie.

### Écarté
- **Ligne 23, `DB-LOOP`** : faux positif du scanner. La requête est dans l'itérable de la compréhension,
  elle n'est exécutée qu'une fois. Signalé quand même, car la ligne disparaît avec la correction 3.
- **Concaténation `lignes +=`** (🟢) : en CPython le gain est négligeable (mesuré, voir `exemples/bench`) ;
  remplacée par une liste uniquement parce que le code est réécrit de toute façon.

### Point à valider
Le journal était écrit au fil de l'eau ; il est maintenant écrit en fin de traitement. Même contenu,
mais si le programme plantait au milieu, l'ancien journal aurait gardé les lignes déjà traitées.

### 📏 Mesure — `python3 demo/lancer_demo.py`
Jeu de données : 3 000 baux, 36 000 paiements (SQLite). Machine : conteneur Linux cloud. Médiane de 5 exécutions.

| Indicateur | Avant | Après | Variation |
|---|---|---|---|
| Requêtes SQL | 7 556 | 1 | −100 % |
| Appels au service distant | 2 277 | 4 | −99,8 % |
| Temps réel (s) | 5,59 | 0,07 | −99 % |
| Temps CPU (s) | 0,83 | 0,06 | −93 % |
| Pic mémoire (Mo) | 19,2 | 18,5 | −4 % |

Résultat identique : oui (relevé, journal et synthèse comparés octet par octet).
Lecture : l'essentiel du temps réel « avant » est de l'attente réseau simulée (2 ms par appel), qui
occupe aussi le serveur distant ; le temps CPU, lui-même divisé par 15, est le meilleur indicateur de
l'énergie consommée localement. Énergie RAPL non disponible dans ce conteneur.
