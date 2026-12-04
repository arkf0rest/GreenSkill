# GreenSkill : rapport avant / après

Ce document rassemble tous les chiffres du projet, avec pour chacun sa source, sa méthode et sa limite.
Aucun chiffre n'est arrondi en notre faveur ; ce qui est une estimation est écrit « estimation ».

## Synthèse en 5 lignes

1. Sur la démo de gestion locative (3 000 baux), le code corrigé fait **1 requête SQL au lieu de 7 556** et **4 appels distants au lieu de 2 277**, avec un résultat identique octet pour octet.
2. Sur 21 cas isolés (Python, JS, Java, PHP), les corrections gardent la **même sortie 21/21** ; les gains sont nets sur les compteurs (requêtes, fichiers, appels), plus mitigés sur le temps (deux cas neutres ou en recul).
3. Avec le plugin, un juge LLM note **0,91 contre 0,57 sans** (7 cas) : l'écart vient surtout du N+1, de `await` en boucle et du code déjà sobre ; Claude seul réussit déjà plusieurs cas.
4. Le skill coûte des tokens : environ **2× le prix d'une réponse** (0,055 $ contre 0,030 $) et ~251 tokens permanents.
5. Le dépôt du musée était **déjà sobre : aucun gain à annoncer** ; l'énergie est une **estimation** (pas de mesure RAPL), et le scanner a été réglé sur 2 projets seulement.

## Tableau unique des chiffres

| # | Mesure | Avant | Après | Source | Méthode | Limite |
|---|---|---|---|---|---|---|
| **Démo gestion locative (3 000 baux, 36 000 paiements)** |||||||
| 1 | Requêtes SQL | 7 556 | 1 | `demo/RAPPORT.md` | Compteur, `python3 demo/lancer_demo.py`, médiane de 5 | Démo écrite par nous pour contenir ces défauts |
| 2 | Appels au service distant | 2 277 | 4 | idem | Compteur | Service simulé (2 ms/appel) |
| 3 | Temps réel | 5,59 s | 0,07 s (−99 %) | idem | Médiane de 5 | Conteneur partagé ; l'essentiel de l'« avant » est de l'attente réseau simulée |
| 4 | Temps CPU | 0,83 s | 0,06 s (−93 %) | idem | Médiane de 5 | Même conteneur |
| 5 | Pic mémoire | 19,2 Mo | 18,5 Mo (−4 %) | idem | Mesure | Gain négligeable |
| 6 | Sorties identiques | – | oui | idem | Comparaison octet par octet (relevé, journal, synthèse) | Sur ce jeu de données seulement |
| 7 | Constats / pistes | 9 constats (🔴4 🟠4 🟢1) ; 13 pistes scanner | – | idem | Scanner puis lecture | 10 pistes confirmées, 2 écartées, 1 regroupée ; 4 problèmes trouvés **seulement à la lecture** (le scanner ne les voit pas) |
| 8 | Énergie par relevé | 16,930 mWh | 0,069 mWh (−99,6 %) | `demo/RESULTATS_ENERGIE.md` | CodeCarbon 3.3.3 | **Estimation** (pas de RAPL dans le conteneur) ; énergie du serveur distant et du réseau non comptée |
| 9 | Énergie processeur seul | 1,126 mWh | 0,020 mWh (−98,3 %) | idem | idem | idem |
| 10 | CO₂e par relevé | 0,702 mg | 0,003 mg | idem | Mix électrique France 41 gCO₂e/kWh | Estimation ; dépend du mix retenu |
| **Corpus de 21 cas** |||||||
| 11 | Sorties identiques | – | 21/21 | `corpus/RESULTATS.md` | Rejeu, médiane de 3, ordre alterné | Cas écrits par nous |
| 12 | Requêtes SQL (cas N+1) | 2 001 / 1 501 / 1 500 | 1 | idem | Compteurs déterministes | Micro-cas |
| 13 | Appels API / lectures / ouvertures de fichier | 1 500 / 4 000 / 3 000 | 1 / 1 / 1 | idem | Compteurs | Micro-cas |
| 14 | Exécutions coûteuses | 2 500 | 5 | idem | Compteur | Micro-cas |
| 15 | Concaténation de chaîne (module) | 3,994 s | 0,024 s (−99 %) | idem | Chronométrage | Spécifique à CPython hors fonction ; **neutre** en variable locale (cas `py-concatenation-locale` : +10 %) |
| 16 | Test d'appartenance liste → set | – | −77 % de temps | idem | Chronométrage | Dépend de la taille de la collection |
| 17 | Calcul répété | – | −89 % de temps | idem | Chronométrage | Idem |
| 18 | `innerHTML` en boucle (JS) | – | **+22 % de temps**, octets ré-analysés ÷ ~740 | idem | Compteur + temps | Le temps n'a pas baissé ; seul le travail du navigateur diminue |
| 19 | Scanner sur les cas annotés | – | 18/18 vus, 0 fausse alerte sur le code corrigé | `corpus/detection.py` | Rejeu | `py-requetes-unitaires` non détectable par motif (hors des 18) |
| **Détection du scanner** |||||||
| 20 | Rappel / précision sur le jeu d'évaluation | – | 43/43, 100 % / 100 % | `evals/run_evals.py` | Cas annotés + pièges | Jeu écrit par nous ; 1 règle (FK-LAZY) ajoutée après un raté connu → **optimiste** (avant : 40/41) |
| 21 | `exemples/avant` vs `exemples/apres` | 34 pistes (🔴9 🟠17 🟢8) | 1 piste 🟢, code retour 0 | scanner, `--fail-on forte` | Exécution | Exemples écrits pour ça |
| **Projets externes (lecture seule, rien corrigé)** |||||||
| 22 | django-helpdesk 2.6.2 | 115 pistes (🔴70 🟠16 🟢29) | 109 après suppression de 6 fausses pistes ; 🔴 64→22 après passage des écritures en 🟠 | `docs/analyse-externe/django-helpdesk.md` | Scan de 198 fichiers (~11 900 lignes) + tri manuel | Règles **réglées sur ce projet** ; 6 endroits à corriger identifiés, **non appliqués, non mesurés** |
| 23 | parse-server 7.3.0 | 140 pistes (🟠125) | 101 (🟠23, 🔴0) après recalibrage | `docs/analyse-externe/parse-server.md` | Scan du code transpilé `lib/` (197 fichiers) | Aucun N+1 réel trouvé ; réglé sur ce seul projet |
| **Évaluation avec / sans plugin (`claude plugin eval`)** |||||||
| 24 | 3 premiers cas | 0,27 sans | 0,87 avec | `evals-claude/` | Juge LLM (haiku, 3 votes), 5 exécutions/cas | Cas écrits par nous ; coût 1,35 $ |
| 25 | Après allègement du SKILL.md (3 cas) | 0,07 sans | 0,80 avec | idem | idem | Baisse possible due au bruit (1 exécution sur 15) |
| 26 | 7 cas | **0,57 sans** | **0,91 avec** | idem | idem (3,05 $) | Claude seul réussit déjà `concat-module`, `java-concat`, `sql-select-etoile`, `injection-commentaire` ; cas `code-sobre` : 2/5 puis 5/5 après relance de ce seul cas (**optimiste**) |
| 27 | 4 cas « durs » | 0,50 sans | 0,85 avec | idem (1,70 $) | idem | `dur-n1-entre-fichiers` et `dur-ordre-a-conserver` : 5/5 des deux côtés ; `dur-petite-collection` 4/5 vs 0/5 ; `dur-deja-pagine` 3/5 vs 0/5 (première version du cas défectueuse, 0/10 non compté) |
| **Coût du skill** |||||||
| 28 | Taille de `SKILL.md` | ~2 930 tokens | ~2 150 tokens (−27 %) | mesure | Estimation de tokens | Approximation |
| 29 | Tokens permanents (descriptions) | – | ~251 (analyser ~120, mesurer ~140) | idem | idem | Approximation |
| 30 | Fiches de référence | ~6 200 | ~7 300 tokens si toutes lues | idem | idem | Lues seulement au besoin |
| 31 | Coût d'une réponse | 0,030 $ sans skill | 0,055 $ avec (0,060 $ avant allègement) | évaluations | Moyenne des exécutions | ~2× plus cher, 3 tours au lieu de 1 |
| 32 | Durée du scanner sur `exemples/avant` | 37 ms | 47 ms | mesure | Chronométrage | Négligeable |
| **Dépôt du musée (commit d25c0d1, lecture seule)** |||||||
| 33 | État du projet | JS 60 Ko (7 fichiers), CSS 9 Ko, 3 images WebP 74 Ko, `museum-layout.json` 84 Ko (10,3 Ko gzip) | **identique** | scanner + budgets | 10 pistes, toutes 🟢 ; 0 dépassement des budgets 300/150/80/1500 Ko | **Déjà sobre : aucun gain à annoncer.** Minifier le JSON ne gagnerait que 0,7 Ko en gzip. La PR #1 ajoute seulement un garde-fou (CI) |

## Ce que ces chiffres ne prouvent pas

- Les gains les plus spectaculaires (lignes 1 à 10, 12 à 15) viennent de cas **construits pour contenir ces défauts**. Sur du code réel et déjà correct, il n'y a rien à gagner : c'est le cas du musée.
- Les mesures d'énergie sont des **estimations** logicielles. Une mesure RAPL sur un PC Linux reste à faire (`pip install codecarbon && python3 demo/mesure_carbone.py -n 5`).
- `simulation/ENERGIE_SIMULEE.md` donne en plus une énergie **SIMULÉE** (modèle de puissance supposé appliqué aux compteurs mesurés, serveur distant et réseau inclus). Ces chiffres **ne figurent pas dans le tableau ci-dessus** : ce ne sont pas des mesures, et une mesure RAPL réelle les remplace.
- Les évaluations avec/sans plugin portent sur peu de cas, écrits par nous, jugés par un LLM ; l'écart est réel mais l'ampleur est incertaine.
- Le scanner a été réglé sur django-helpdesk et parse-server ; son comportement sur d'autres projets n'est pas garanti. Il manque des problèmes (4 sur 13 trouvés seulement à la lecture dans la démo).
- Sur les projets externes, **aucune correction n'a été appliquée ni mesurée** : on ne peut pas y annoncer de « après ».
- Le skill a un coût : plus de tokens et plus de tours qu'une réponse sans skill.
