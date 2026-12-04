# GreenSkill : skills Claude d'éco-conception du code

Défi **GreenSkill** (Salvia Développement), Nuit de l'info 2026.

Deux skills complémentaires :
- **`greenskill-analyser`** détecte et corrige les structures de code qui surconsomment (CPU, mémoire,
  I/O disque, réseau, base de données, octets envoyés au navigateur) sans changer le comportement.
  Déclenché par « réduis la consommation de … » ou `/greenskill-analyser [cible] [--fix] [--rapport]`.
- **`greenskill-mesurer`** prouve le gain : tableau avant/après (requêtes, temps CPU, pic mémoire,
  énergie RAPL si disponible). Déclenché par « mesure le gain » ou `/greenskill-mesurer`.

## Démarrage rapide
```
/plugin marketplace add arkf0rest/GreenSkill
/plugin install greenskill@greenskill
```
Puis, dans Claude Code : « réduis la consommation de `demo/avant/gestion_locative.py` » ou
`/greenskill:greenskill-analyser demo/avant`. Sans Claude : `python3 demo/lancer_demo.py` rejoue la démo
(même résultat avant et après, chiffres affichés). Script de présentation de 5 minutes : `docs/PRESENTATION.md`.

## Les chiffres en un coup d'œil (tout est rejouable)
| Quoi | Résultat | Où |
|---|---|---|
| Démo « gestion locative » (3 000 baux) | 2 277 appels distants → 4 ; 5,75 s → 0,018 s (−99,7 %) ; sortie identique | `demo/RAPPORT.md` |
| Énergie estimée (CodeCarbon, estimation) | 16,9 → 0,07 mWh par relevé (−99,6 %) ; processeur seul −98 % | `demo/RESULTATS_ENERGIE.md` |
| ⚠️ **Énergie SIMULÉE** (modèle, pas une mesure RAPL) | démo 871 → 2,4 J SIMULÉS par relevé, serveur distant et réseau inclus ; formule et hypothèses visibles | `simulation/ENERGIE_SIMULEE.md` |
| Scanner sur nos exemples | rappel 100 % (43/43, dont 1 cas ajouté après coup pour le corriger), précision 100 %, 0 alerte sur code sobre | `evals/run_evals.py` |
| Corpus de 21 cas (Python, JS, Java, PHP) | sorties identiques 21/21 ; problème vu par le scanner 18/18, 0 fausse alerte | `corpus/` |
| Avec / sans le plugin (7 cas × 5 exécutions) | score 0,91 avec, 0,57 sans ; surcoût ~1,8× par réponse | `evals-claude/README.md` |
| Poids du skill | ~250 tokens en permanence ; ~2 150 à l'appel | `claude plugin details greenskill` |

Limites assumées : jeux de test écrits par nous ; énergie estimée (pas de compteur RAPL dans notre conteneur) ;
installation depuis claude.ai non testée ; les temps varient d'une machine à l'autre, les compteurs (requêtes, appels) non.

## Ce qui le distingue
| | |
|---|---|
| **Détecter** | Scanner sans dépendance (`greenscan.py`, 6 langages + HTML/SQL), puis lecture par Claude qui suit les appels entre fichiers (N+1 cachés) |
| **Corriger** | 9 fiches avant/après (langages, SQL, front, API et données), idiomes du framework en place, correction refusée si l'équivalence est douteuse |
| **Prouver** | `greenmesure.py` : médiane sur n exécutions, processus neufs, énergie RAPL ; démo chiffrée dans `exemples/bench/` |
| **Justifier** | Règles reliées à **creedengo** (ex-ecoCode, Green Code Initiative : EC72 SQL en boucle, EC74 `SELECT *`, EC75 concaténation…) et à la thématique **RGESN 2024** |
| **Fiabiliser** | `evals/` : vérité terrain annotée, rappel/précision, pièges anti-faux-positifs, 4 scénarios de test du skill |
| **Protéger** | `--fail-on forte`, `--changed-only` (seulement les lignes de la PR), `--sarif` (Code scanning GitHub), GitHub Action + hook pre-commit ; faux positifs assumés avec `greenskill: ignore` |
| **S'adapter** | `profil_projet.py` génère `references/projet.md` (stack, idiomes, comptage des requêtes) en une commande |
| **Rester frugal** | Scanner d'abord, puis seulement les fiches utiles : l'analyse elle-même consomme peu de tokens |

## Résultats sur nos exemples
- Scanner évalué par `evals/run_evals.py` : **rappel 100 % (43/43, dont 1 cas ajouté après coup pour le corriger), précision 100 %, 0 alerte sur le
  code sobre**. Le dernier raté (N+1 par accès `bail.locataire.nom`) a été corrigé par la règle `FK-LAZY`, écrite
  après coup : ce 100 % est donc optimiste. Attention : jeu de test petit et construit par nous ; le vrai test sera le code du sujet national.
- `exemples/bench/bench_demo.py` (SQLite en mémoire, 3 000 baux ; temps indicatifs, ils varient d'une exécution à l'autre) :

| Correction | Avant | Après |
|---|---|---|
| N+1 → une requête avec jointure | 6 001 requêtes, 27 ms | 1 requête, 7 ms |
| Recherche dans une liste → `set` | 863 ms | 0,8 ms |
| Concaténation `+=` → `join` (Python) | 109 ms, 1,3 Mo | 97 ms, 5,5 Mo |
| Charge complète (`greenmesure.py`, médiane de 3) | 0,99 s CPU | 0,07 s CPU (−93 %) |

La ligne « concaténation » est volontaire : dans une fonction, CPython optimise `+=` et `join` consomme plus
de mémoire. Mais **au niveau module ou sur un attribut, `+=` est O(n²)** (corpus : 3,6 s → 0,02 s). Le skill
classe donc ce motif 🟢 en local et signale la nuance ; il reste 🟠 en C#/Java. **On mesure au lieu de supposer.**

## Une IA frugale
Faire tourner une IA consomme aussi : le skill est conçu pour que l'analyse coûte le moins de tokens possible.
- **Chargement progressif** : tant qu'il n'est pas déclenché, seul le nom et la description du skill
  (~120 tokens) sont dans le contexte. Une fois actif : `SKILL.md` (~2 150 tokens) + **uniquement** les fiches
  du langage concerné (~600 à 1 000 tokens chacune), soit ~4 000 tokens pour un projet web typique au lieu
  d'environ 10 000 si tout était chargé (estimations : nombre de caractères / 4).
- **Scanner d'abord** : `greenscan.py` (déterministe, quelques millisecondes, 0 token) désigne les lignes
  suspectes ; Claude ne lit que celles-là et leurs appels, pas tout le dépôt.
- **Pas d'optimisation gratuite** : le skill a pour consigne de ne pas produire de rapport sur du code déjà
  sobre (vérifié par le scénario « code déjà sobre » de `evals/scenarios.json`).
- **CI sans IA** : le garde-fou quotidien (`--fail-on forte`) tourne sans appel à un modèle ; l'IA n'intervient
  que pour corriger.

## Contenu
```
skills/greenskill-analyser/       # skill 1
├── SKILL.md
├── references/                   # js-ts, python, php, csharp, java, sql-orm, front-web, api-donnees, mesurer (+ projet.md généré)
└── scripts/
    ├── greenscan.py              # scanner heuristique, --json, --fail-on
    └── profil_projet.py          # génère references/projet.md
skills/greenskill-mesurer/        # skill 2
├── SKILL.md
└── scripts/greenmesure.py        # mesure avant/après
tests/                            # test_securite.py, test_sortie.py (SARIF, --changed-only)
corpus/                           # 21 cas avant/après rejoués (rejouer.py) + détection (detection.py)
simulation/                       # énergie SIMULÉE (modèle documenté, pas une mesure) + hypothèses
demo/                             # démo jury : programme avant/après, énergie CodeCarbon
evals-claude/                     # claude plugin eval : avec / sans le plugin
docs/                             # PRESENTATION.md (5 minutes), exemple de profil projet musée
.claude-plugin/                   # plugin.json, marketplace.json, icon.png : plugin installable
evals/                            # attendus.json, run_evals.py, scenarios.json, pieges/, cas/
ci/                               # greenskill.yml (GitHub Action), pre-commit-config.yaml, pre-commit-sans-outil.sh
exemples/                         # avant/, apres/ (5 langages), bench/, GREENSKILL_RAPPORT.md
```

## Installation
- **Plugin (recommandé)** — Claude Code 2.1.275 ou plus :
  ```
  /plugin marketplace add arkf0rest/GreenSkill
  /plugin install greenskill@greenskill
  ```
  Les commandes sont alors `/greenskill:greenskill-analyser` et `/greenskill:greenskill-mesurer`
  (le nom court `/greenskill-analyser` fonctionne en installation « dossier de skills » ci-dessous).
  Validation : `claude plugin validate . --strict`.
- **Dans le dépôt du projet (recommandé)** : copier `skills/greenskill-analyser/` et `skills/greenskill-mesurer/`
  dans `.claude/skills/`, commiter. Toute l'équipe et la CI en profitent.
- **Perso** : copier dans `~/.claude/skills/`.
- **claude.ai** (non testé par nous) : zipper chaque dossier de `skills/` puis Paramètres › Capacités › Skills › importer.

## Le jour J (sujet national connu)
```bash
python3 .claude/skills/greenskill-analyser/scripts/profil_projet.py . \
        --ecrire .claude/skills/greenskill-analyser/references/projet.md   # puis compléter « À compléter »
cp ci/greenskill.yml .github/workflows/                                    # garde-fou CI
```
Puis dans Claude Code : `/greenskill-analyser src/ --rapport`, et `/greenskill-mesurer` sur les corrections 🔴.

## Comment contribuer (à deux, sans se marcher dessus)
1. Toujours partir de `main` à jour : `git checkout main && git pull`.
2. Une branche par sujet, au nom explicite : `git checkout -b regle-cache-http`. Jamais de commit direct sur `main`.
3. Avant de pousser : `python3 evals/run_evals.py` doit afficher `✓ OK` (la CI le relance sur chaque PR).
   Une nouvelle règle du scanner = un cas dans `evals/cas/` + sa ligne dans `evals/attendus.json`.
4. Pousser la branche, ouvrir une **petite** pull request (un sujet), la faire relire par l'autre, puis fusionner.
5. Si `main` a bougé pendant ce temps : `git pull origin main` dans la branche, résoudre les conflits, repousser.
   Pas de `push --force` sur une branche que l'autre utilise.
6. Répartition conseillée pour éviter les conflits : un seul de nous modifie `greenscan.py` à la fois ;
   les fiches `references/*.md` sont indépendantes et se modifient en parallèle sans risque.

## Commandes utiles
```bash
python3 skills/greenskill-analyser/scripts/greenscan.py exemples/avant                 # 34 pistes (🔴 9, 🟠 17, 🟢 8)
python3 skills/greenskill-analyser/scripts/greenscan.py exemples/apres --fail-on forte  # 1 piste 🟢, code 0
python3 evals/run_evals.py                                                       # rappel / précision
python3 exemples/bench/bench_demo.py                                             # gains chiffrés
python3 skills/greenskill-mesurer/scripts/greenmesure.py \
  --avant "python3 exemples/bench/bench_demo.py --version avant" \
  --apres "python3 exemples/bench/bench_demo.py --version apres" -n 5
```

## Sources
- creedengo / ecoCode (Green Code Initiative) : https://github.com/green-code-initiative
- Matrice des règles ecoCode : https://cychop.github.io/ecoCode-docs/ecocode/1.6.x/rules/rules-techno-support-matrix.html
- RGESN 2024 (Arcep, ARCOM, DINUM, ADEME) : https://ecoresponsable.numerique.gouv.fr/docs/2024/rgesn-mai2024/referentiel_general_ecoconception_des_services_numeriques_version_2024.pdf
- 115 bonnes pratiques d'écoconception web (collectif Green IT)
- Bonnes pratiques d'écriture de skills (Anthropic) : https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
