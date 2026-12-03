# GreenSkill : skills Claude d'éco-conception du code

Défi **GreenSkill** (Salvia Développement), Nuit de l'info 2026.

Deux skills complémentaires :
- **`greenskill-analyser`** détecte et corrige les structures de code qui surconsomment (CPU, mémoire,
  I/O disque, réseau, base de données, octets envoyés au navigateur) sans changer le comportement.
  Déclenché par « réduis la consommation de … » ou `/greenskill-analyser [cible] [--fix] [--rapport]`.
- **`greenskill-mesurer`** prouve le gain : tableau avant/après (requêtes, temps CPU, pic mémoire,
  énergie RAPL si disponible). Déclenché par « mesure le gain » ou `/greenskill-mesurer`.

## Ce qui le distingue
| | |
|---|---|
| **Détecter** | Scanner sans dépendance (`greenscan.py`, 6 langages + HTML/SQL), puis lecture par Claude qui suit les appels entre fichiers (N+1 cachés) |
| **Corriger** | 8 fiches avant/après par langage, idiomes du framework en place, correction refusée si l'équivalence est douteuse |
| **Prouver** | `greenmesure.py` : médiane sur n exécutions, processus neufs, énergie RAPL ; démo chiffrée dans `exemples/bench/` |
| **Justifier** | Règles reliées à **creedengo** (ex-ecoCode, Green Code Initiative : EC72 SQL en boucle, EC74 `SELECT *`, EC75 concaténation…) et à la thématique **RGESN 2024** |
| **Fiabiliser** | `evals/` : vérité terrain annotée, rappel/précision, pièges anti-faux-positifs, 4 scénarios de test du skill |
| **Protéger** | `--fail-on forte` + GitHub Action + hook pre-commit ; faux positifs assumés avec `greenskill: ignore` |
| **S'adapter** | `profil_projet.py` génère `references/projet.md` (stack, idiomes, comptage des requêtes) en une commande |
| **Rester frugal** | Scanner d'abord, puis seulement les fiches utiles : l'analyse elle-même consomme peu de tokens |

## Résultats sur nos exemples
- Scanner évalué par `evals/run_evals.py` : **rappel 97 % (33/34), précision 100 %, 0 alerte sur le
  code sobre**. Le seul raté (N+1 par accès `bail.locataire.nom`) est laissé à Claude, qui le trouve à
  la lecture. Attention : jeu de test petit et construit par nous ; le vrai test sera le code du sujet national.
- `exemples/bench/bench_demo.py` (SQLite en mémoire, 3 000 baux) :

| Correction | Avant | Après |
|---|---|---|
| N+1 → une requête avec jointure | 6 001 requêtes, 27 ms | 1 requête, 7 ms |
| Recherche dans une liste → `set` | 863 ms | 0,8 ms |
| Concaténation `+=` → `join` (Python) | 109 ms, 1,3 Mo | 97 ms, 5,5 Mo |
| Charge complète (`greenmesure.py`, médiane de 3) | 0,99 s CPU | 0,07 s CPU (−93 %) |

La ligne « concaténation » est volontaire : en CPython, `+=` est déjà optimisé et `join` consomme plus
de mémoire. Le skill classe donc ce motif 🟢 en Python (il reste 🟠 en C#/Java, où il est O(n²)).
**On mesure au lieu de supposer.**

## Contenu
```
greenskill-analyser/              # skill 1
├── SKILL.md
├── references/                   # js-ts, python, php, csharp, java, sql-orm, front-web, mesurer (+ projet.md généré)
└── scripts/
    ├── greenscan.py              # scanner heuristique, --json, --fail-on
    └── profil_projet.py          # génère references/projet.md
greenskill-mesurer/               # skill 2
├── SKILL.md
└── scripts/greenmesure.py        # mesure avant/après
evals/                            # attendus.json, run_evals.py, scenarios.json, pieges/
ci/                               # greenskill.yml (GitHub Action), pre-commit-config.yaml, pre-commit-sans-outil.sh
exemples/                         # avant/, apres/ (5 langages), bench/, GREENSKILL_RAPPORT.md
```

## Installation
- **Dans le dépôt du projet (recommandé)** : copier `greenskill-analyser/` et `greenskill-mesurer/`
  dans `.claude/skills/`, commiter. Toute l'équipe et la CI en profitent.
- **Perso** : copier dans `~/.claude/skills/`.
- **claude.ai** : Paramètres › Capacités › Skills › importer `greenskill-analyser.zip` et `greenskill-mesurer.zip`.

## Le jour J (sujet national connu)
```bash
python3 .claude/skills/greenskill-analyser/scripts/profil_projet.py . \
        --ecrire .claude/skills/greenskill-analyser/references/projet.md   # puis compléter « À compléter »
cp ci/greenskill.yml .github/workflows/                                    # garde-fou CI
```
Puis dans Claude Code : `/greenskill-analyser src/ --rapport`, et `/greenskill-mesurer` sur les corrections 🔴.

## Commandes utiles
```bash
python3 greenskill-analyser/scripts/greenscan.py exemples/avant                 # 33 pistes
python3 greenskill-analyser/scripts/greenscan.py exemples/apres --fail-on forte  # 1 piste 🟢, code 0
python3 evals/run_evals.py                                                       # rappel / précision
python3 exemples/bench/bench_demo.py                                             # gains chiffrés
python3 greenskill-mesurer/scripts/greenmesure.py \
  --avant "python3 exemples/bench/bench_demo.py --version avant" \
  --apres "python3 exemples/bench/bench_demo.py --version apres" -n 5
```

## Sources
- creedengo / ecoCode (Green Code Initiative) : https://github.com/green-code-initiative
- Matrice des règles ecoCode : https://cychop.github.io/ecoCode-docs/ecocode/1.6.x/rules/rules-techno-support-matrix.html
- RGESN 2024 (Arcep, ARCOM, DINUM, ADEME) : https://ecoresponsable.numerique.gouv.fr/docs/2024/rgesn-mai2024/referentiel_general_ecoconception_des_services_numeriques_version_2024.pdf
- 115 bonnes pratiques d'écoconception web (collectif Green IT)
- Bonnes pratiques d'écriture de skills (Anthropic) : https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
