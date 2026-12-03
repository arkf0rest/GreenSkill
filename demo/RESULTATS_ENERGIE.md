# Énergie et CO₂ de la démo (CodeCarbon)

Estimation CodeCarbon 3.3.3 · mix électrique : FRA (41 gCO₂e/kWh) · relevés mesurés : 5 avant, 1377 après · CPU : Intel(R) Xeon(R) Processor @ 2.30GHz

| Par relevé (3 000 baux) | Avant | Après | Variation |
|---|---|---|---|
| Durée (s) | 5,754 | 0,018 | −99,7 % |
| Énergie totale (mWh) | 16,930 | 0,069 | −99,6 % |
| dont processeur (mWh) | 1,126 | 0,020 | −98,3 % |
| dont mémoire vive (mWh) | 15,804 | 0,049 | −99,7 % |
| CO₂e (mg) | 0,702 | 0,003 | −99,6 % |
| Extrapolation : 1 relevé par nuit pendant 1 an (Wh) | 6,18 | 0,025 | −99,6 % |

Ce sont des **estimations** : sans compteur RAPL, CodeCarbon calcule la puissance du processeur à partir de sa charge et d'un TDP de référence, et celle de la mémoire à partir de sa taille. L'énergie du serveur distant simulé (2 ms d'attente par appel, 2 277 appels avant contre 4 après) n'est pas comptée ici.

## Lecture pour le jury
- **Ordre de grandeur, pas mesure exacte.** Ce conteneur cloud n'expose pas de compteur RAPL : CodeCarbon a
  estimé la puissance du processeur (charge CPU × TDP de référence) et celle de la mémoire vive (taille × durée).
- **Pourquoi la mémoire domine « avant » :** CodeCarbon compte la mémoire vive pendant toute la durée du
  programme, y compris l'attente des 2 277 appels au service distant. Cette attente est simulée (2 ms par appel),
  mais elle est réaliste : un programme qui attend le réseau garde sa mémoire et son serveur allumés.
- **Vue la plus prudente, le processeur seul :** 1,126 → 0,020 mWh par relevé, soit **−98 %**, cohérent avec le
  temps CPU mesuré par `greenmesure.py` (−93 à −95 %).
- **Valeurs absolues minuscules, et c'est normal :** un relevé coûte quelques mWh. L'intérêt est le rapport
  avant/après (≈ ×100 à ×250), qui s'applique à chaque exécution, chaque client et chaque serveur. Le CO₂ est
  faible car le mix électrique français est très décarboné (≈ 41 gCO₂e/kWh selon CodeCarbon) ; avec `--pays DEU`
  ou `--pays USA`, le même gain d'énergie pèse plusieurs fois plus de CO₂.
- **Non compté :** l'énergie du serveur distant et du réseau (2 277 requêtes → 4), celle de la base de données
  si elle était sur un autre serveur, et la fabrication du matériel (la majeure partie de l'empreinte du numérique).

Pour une vraie mesure : lancer `python3 demo/mesure_carbone.py` sur un PC Linux (RAPL lu directement).
