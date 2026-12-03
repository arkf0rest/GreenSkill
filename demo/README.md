# Démo GreenSkill : un relevé d'impayés à rendre sobre

Un programme réaliste de gestion locative (le métier de Salvia), écrit **volontairement** avec les erreurs
d'optimisation qu'on retrouve dans du vrai code, puis corrigé par le skill.

```bash
python3 demo/lancer_demo.py        # tout en une commande, sans dépendance
```

| Fichier | Rôle |
|---|---|
| `avant/gestion_locative.py` | Version d'origine : N+1, filtre en Python, appel distant par bail, `SELECT *`, I/O en boucle, tri répété… |
| `apres/gestion_locative.py` | Version corrigée, chaque correction numérotée `[n]` comme dans le rapport |
| `RAPPORT.md` | Rapport GreenSkill : 9 constats, avant/après, mesures |
| `preparer_donnees.py` | Base SQLite fictive et déterministe (3 000 baux) |
| `service_indices.py` | Service d'indices de loyer simulé (latence 2 ms, compteur d'appels) |
| `lancer_demo.py` | Données → scanner → exécution des 2 versions → comparaison des sorties → mesure |
| `mesure_carbone.py` | Énergie et CO₂ estimés avant/après avec CodeCarbon (`pip install codecarbon`) |
| `RESULTATS_ENERGIE.md` | Résultats CodeCarbon commentés, prêts pour le jury |

## Résultat
| | Avant | Après |
|---|---|---|
| Requêtes SQL | 7 556 | **1** |
| Appels au service distant | 2 277 | **4** |
| Temps CPU | 0,83 s | **0,06 s** (−93 %) |
| Temps réel | 5,6 s | **0,07 s** (−99 %) |
| Énergie estimée (CodeCarbon) | 16,9 mWh | **0,069 mWh** (−99,6 %) |
| dont processeur seul | 1,13 mWh | **0,020 mWh** (−98 %) |
| Fichiers produits | | **identiques octet pour octet** |

Énergie : **estimations** CodeCarbon dans un conteneur sans compteur RAPL, voir `RESULTATS_ENERGIE.md`.

## Déroulé conseillé devant le jury (5 minutes)
1. **Montrer `avant/gestion_locative.py`** : il a l'air normal et lisible. C'est le piège.
2. **Lancer `python3 demo/lancer_demo.py`** et commenter l'étape 2 : le scanner trouve en quelques
   millisecondes les requêtes en boucle, sans IA.
3. **Dans Claude Code : `/greenskill-analyser demo/avant/gestion_locative.py`**. Montrer ce que seule
   la lecture par l'IA trouve : l'appel réseau caché dans `loyer_revise()`, le filtre fait en Python,
   le tri répété, et le faux positif ligne 23 qu'elle écarte.
4. **Montrer `RAPPORT.md` et `apres/`** : chaque correction est numérotée et référencée (creedengo, RGESN).
5. **Finir sur l'étape 3 et 4 de la démo** : 7 556 → 1 requête, résultats identiques. *On mesure, on ne
   suppose pas.*
