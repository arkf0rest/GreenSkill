---
name: greenskill-mesurer
description: Mesure et chiffre le gain d'une optimisation d'éco-conception (requêtes, temps CPU, mémoire, énergie RAPL) en comparant la version avant et après. À utiliser après /greenskill-analyser, quand on demande « mesure le gain », « prouve que c'est plus sobre », ou via /greenskill-mesurer.
argument-hint: "[fichier ou fonction corrigé] [--n 5]"
allowed-tools: Read, Grep, Glob
---

# GreenSkill : mesurer le gain avant/après

Une correction d'éco-conception n'est crédible que si elle est **mesurée**. Ce skill produit
un tableau avant/après chiffré, honnête, reproductible. Il complète `greenskill-analyser`.

## Méthode

1. **Choisir l'indicateur qui correspond au constat.**
   | Constat | Indicateur principal | Comment le compter |
   |---|---|---|
   | N+1, requêtes en boucle | nombre de requêtes BDD | log SQL de l'ORM ou du driver (voir plus bas) |
   | Appels HTTP en boucle | nombre de requêtes réseau, octets | compteur dans un mock, onglet Réseau |
   | Algorithme, recalcul, regex | temps CPU | `greenmesure.py` |
   | Chargement intégral, allocations | pic mémoire | `greenmesure.py`, `tracemalloc`, `[MemoryDiagnoser]` |
   | Front (images, JS) | octets transférés, nb de requêtes, EcoIndex | Lighthouse, EcoIndex, GreenIT-Analysis |
2. **Préparer deux exécutables** équivalents, sur le **même jeu de données réaliste**
   (volume proche de la production) : la version d'origine et la version corrigée. Le plus
   simple : un petit script qui appelle la fonction avec `--version avant|apres`
   (modèle : `exemples/bench/bench_demo.py` du dépôt GreenSkill), ou deux commits.
3. **Vérifier l'équivalence** : les deux versions doivent produire le même résultat
   (comparer les sorties). Une version plus rapide mais fausse n'est pas un gain.
4. **Mesurer** :
   `python3 <dossier_du_skill>/scripts/greenmesure.py --avant "<cmd avant>" --apres "<cmd après>" -n 5`
   Il exécute chaque version dans un processus neuf (1 chauffe + n mesures, médiane) et
   rapporte temps réel, temps CPU, pic mémoire et énergie CPU (RAPL) si la machine l'expose.
   Ajouter `--markdown mesure.md` pour garder le tableau et `--json mesure.json` pour les
   **séries brutes** (chaque exécution, ordre de passage, versions, machine, commit) : les chiffres
   restent recalculables et auditables. L'ordre avant/après est alterné à chaque répétition.
   **Sécurité** : `greenmesure.py` exécute les commandes données. Montre-les à l'utilisateur et
   obtiens son accord avant de lancer du code du projet ; le script retire les variables d'environnement
   sensibles, borne durée, mémoire, taille des fichiers écrits et volume de sortie (voir `--help`). Si le script est absent, mesurer
   avec les outils du langage (`timeit`, BenchmarkDotNet, JMH, `console.time`…).
5. **Compter les requêtes** quand le constat porte sur la BDD ou le réseau (c'est souvent le
   chiffre le plus parlant) :
   - Python/SQLite : `conn.set_trace_callback(...)` ; Django : `assertNumQueries`,
     `connection.queries` ; SQLAlchemy : événement `before_cursor_execute`.
   - Laravel : `DB::enableQueryLog(); … count(DB::getQueryLog())`.
   - EF Core : `LogTo` ou un `DbCommandInterceptor` qui compte.
   - Hibernate : `hibernate.generate_statistics=true` → `getPrepareStatementCount()`.
   - Node/Prisma : `$on('query', ...)` ; HTTP : compter les appels d'un mock (`nock`, `msw`).
6. **Décider** (règle obligatoire, appliquée correction par correction) :
   | Résultat de la mesure | Décision par défaut |
   |---|---|
   | Sorties différentes entre avant et après | **Annuler** la correction : elle change le comportement. |
   | Gain établi sur l'indicateur principal (≥ 5 % et supérieur à la dispersion mesurée), sans dégradation forte ailleurs | **Garder**. |
   | Pas de gain, ou gain inférieur à la dispersion | **Annuler** la correction, sauf gain théorique fort (ex. n requêtes → 1) non mesurable ici : la garder marquée « non prouvé » et proposer la mesure en conditions réelles. |
   | Indicateur principal dégradé | **Annuler** uniquement cette correction (les autres restent). |
   | Gain principal mais dégradation forte d'un autre indicateur (ex. mémoire +50 %) | **Demander** à l'utilisateur en montrant le compromis chiffré ; par défaut, annuler. |
   | Mesure impossible (erreur, outil absent) | Statut « non mesuré » ; garder seulement si l'équivalence est vérifiée et le gain théorique fort. |
   Le rapport garde toujours le verdict exact, même pour une correction annulée.
7. **Rapporter** :

```
### 📏 Mesure — <cible>
Jeu de données : <volume>. Machine : <type>. Médiane de <n> exécutions.

| Indicateur | Avant | Après | Variation |
|---|---|---|---|
| Requêtes SQL | 6 001 | 1 | −100 % |
| Temps CPU (s) | 0,99 | 0,07 | −93 % |
| Pic mémoire (Mo) | 20,7 | 23,8 | +15 % |

Résultat identique : oui (sorties comparées).
Lecture : <1 à 2 phrases, y compris les effets négatifs ou nuls>.
```

## Règles

- **Ne jamais inventer un chiffre.** Si rien n'a pu être mesuré, dire « estimation théorique »
  et donner la complexité ou le nombre de requêtes calculé.
- **Rapporter aussi ce qui se dégrade** (ex. mémoire en hausse avec un cache ou un `join`) :
  l'honnêteté du tableau fait sa valeur. Une correction sans gain mesurable peut être retirée.
- **Énergie** : RAPL mesure tout le processeur (fermer les autres programmes) et n'existe pas
  en machine virtuelle, sur Mac ni sous Windows. Le temps CPU est alors le meilleur indicateur.
  Pour aller plus loin : CodeCarbon (Python, estime kWh et CO₂), Scaphandre ou PowerJoular (Linux),
  Green Metrics Tool (mesure d'un scénario complet en conteneurs).
- **Ordres de grandeur** : un aller-retour BDD local coûte ~0,1 à 1 ms, un appel HTTP entre
  services ~10 à 100 ms ; c'est pourquoi les N+1 dominent presque toujours les micro-optimisations.
