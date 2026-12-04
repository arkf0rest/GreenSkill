# GreenSkill : présentation au jury (5 minutes)

Chronomètre indicatif. Tous les chiffres viennent du dépôt : on peut les rejouer devant le jury.

## 0:00 – 0:30 · Le problème
« Un code qui marche peut gaspiller : une requête par ligne, un fichier relu à chaque appel, une
chaîne recopiée à chaque tour de boucle. Personne ne le voit en test, tout le monde le paie en
serveurs, en batterie et en CO₂. GreenSkill est un skill Claude qui les trouve et les corrige. »

## 0:30 – 1:30 · Démo en direct (2 commandes)
1. Dans Claude Code : `/greenskill-analyser demo/avant` (ou « réduis la consommation de gestion_locative.py »).
2. Montrer le rapport : tableau gravité, catégorie, ligne, correction, **référence creedengo / RGESN**.
3. `python3 demo/lancer_demo.py` : même résultat avant et après, chiffres affichés.

Chiffres de la démo (3 000 baux, `demo/RAPPORT.md`) : **2 277 appels au service distant → 4**, durée
**5,59 s → 0,07 s (−99 %)** (temps CPU 0,83 s → 0,06 s), sortie identique octet pour octet. Le temps réel est
surtout de l'attente réseau simulée : le meilleur indicateur est le nombre d'appels et le temps CPU.

## 1:30 – 2:30 · Pourquoi on peut lui faire confiance
- **Rappel 100 % (43 problèmes sur 43, dont une règle ajoutée après avoir vu le raté), précision 100 %, 0 fausse alerte sur le code sobre** (`evals/`).
- **Corpus de 21 cas** dans 4 langages (Python, JS, Java, PHP) : sorties identiques sur 21/21 ; le scanner voit
  18 cas sur 18 annotés (`corpus/RESULTATS.md`).
- **Honnêteté mesurée** : en Python, `+=` sur une chaîne est inoffensif dans une fonction mais O(n²) au
  niveau module (3,6 s → 0,02 s). Le skill fait la distinction au lieu de promettre un gain partout.

## 2:30 – 3:30 · Avec ou sans le skill ?
`claude plugin eval` rejoue les mêmes demandes **avec et sans** le plugin (`evals-claude/`).
Sans lui, Claude trouve souvent le N+1 mais oublie la gravité, la référence, et propose des réécritures
inutiles sur du code déjà sobre. Résultats sur 7 cas × 5 exécutions : **0,91 avec, 0,57 sans** ; le plugin fait la différence sur le N+1, les appels séquentiels et le code déjà sobre, pas sur le reste (voir `evals-claude/README.md`, échantillon
et limites détaillés). Le skill coûte environ 1,8× en tokens par réponse (3 tours au lieu d'1) : c'est le prix
de la méthode, annoncé tel quel.

## 3:30 – 4:15 · Énergie et CO₂ (estimations, à dire comme telles)
CodeCarbon : **16,9 → 0,07 mWh par relevé (−99,6 %)**, processeur seul **−98 %**. Valeurs absolues minuscules ;
c'est le rapport (×56 sur le processeur seul, ×245 au total) qui compte, multiplié par chaque exécution. Pas de compteur RAPL dans notre
conteneur : chiffres estimés, à refaire sur un PC Linux pour une vraie mesure.

## 4:15 – 5:00 · Sûr, installable, intégré
- **Sécurité** : le code analysé est une donnée, jamais une instruction (test d'injection dans les évals) ;
  commandes du projet seulement avec l'accord de l'utilisateur ; mesure sans shell, mémoire et durée bornées.
- **Installation en 2 lignes** : `/plugin marketplace add arkf0rest/GreenSkill` puis
  `/plugin install greenskill@greenskill` (testé en profil vierge). Coût permanent : ~250 tokens.
- **Dans la CI** : `greenscan.py --fail-on forte --changed-only --sarif` : seulement les lignes de la PR,
  rapport dans l'onglet Code scanning de GitHub.
- **Pour le sujet national « Musée 2026 »** : le site 3D est analysé et mesuré avec les mêmes outils
  (`ci/mesure_apres.py`, budgets en CI). Il était déjà sobre : on n'annonce **aucun gain**, mais un garde-fou
  et des chiffres honnêtes, y compris quand le poids monte (textures HD : 233 → 463 Ko, sous les budgets).

## Questions probables (liste complète : `docs/QUESTIONS_JURY.md`)
- *« Vos chiffres sont-ils fiables ? »* Médianes sur plusieurs exécutions, séries brutes publiées ; temps sur
  conteneur partagé = ordres de grandeur, compteurs (requêtes, appels) déterministes.
- *« Le skill consomme-t-il lui-même ? »* Oui : ~2 150 tokens à l'appel (−27 % après allègement), ~250 en
  permanence. Il vaut le coup quand il évite une requête par ligne sur un vrai volume.
- *« Et si le scanner se trompe ? »* Ce sont des pistes : Claude relit le code ; faux positif assumé avec
  `greenskill: ignore`.
