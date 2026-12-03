# Mesures indépendantes de GreenSkill

**Les quatre comparaisons chronométrées ont conservé la même sortie.** Le cas TypeScript `ts-requete-identique` passe de 1 152 à 384 requêtes à chacune des sept répétitions. La concaténation Python illustre la dépendance au moteur. La variante `join` réduit fortement le temps mur mesuré sous CPython 3.10 sur Windows, tandis que la campagne GreenSkill relevait davantage de temps CPU et de mémoire sous CPython 3.14 sur Linux. [Données de la campagne GreenSkill](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/banc/resultats.json)

## Protocole reproductible

- Source `Tibxla/greenskill@108f1586d5b6f09855818423a5da7ba866319181`. Chaque paire reprend les deux fichiers `avant` et `apres` sans modification. Les charges sont les entrées déterministes générées par ces fichiers. [Corpus figé](https://github.com/Tibxla/greenskill/tree/108f1586d5b6f09855818423a5da7ba866319181/corpus)
- Windows, processeur Intel x64 (famille 6, modèle 158), CPython 3.10.11 et Node 26.14.0. Pour les contrôles HTTP exploratoires, Java 23.0.2 a aussi été utilisé. Le poste partagé et les caches du système peuvent influencer les durées. Le modèle de processeur précis et la charge concurrente n’ont pas été établis.
- Démarrer `local_server()` de `plugins/greenskill/skills/greenskill-mesurer/scripts/serveur_factice.py` une fois. Pour chaque lancement, créer un répertoire vide et transmettre ce chemin en `BANC_DIR` ainsi que l’adresse de boucle locale du serveur en `BANC_URL`. Lancer `python -B <chemin_absolu>` ou `node <chemin_absolu>` selon le cas. Lire le compteur du serveur sous son verrou avant/après et rejeter tout code de sortie non nul ou stdout différent du premier résultat. Compiler les programmes Java à part avec `javac -encoding UTF-8 -d <dossier> <fichier>`, puis lancer `java -cp <dossier> Main`. [Serveur factice](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-mesurer/scripts/serveur_factice.py)
- Mesurer le temps mur autour de `subprocess.run(..., capture_output=True, timeout=90)` avec `time.perf_counter_ns()`. Faire un lancement de chauffe par version et l’exclure des chiffres. Rejouer sept paires séquentiellement, dans l’ordre avant/après aux tours 1, 3, 5 et 7, puis dans l’ordre inverse aux tours 2, 4 et 6. Calculer séparément les moyennes avant et après, les écarts types d’échantillon et `100 × (avant − après) / avant`. Le tableau affiche le plus grand des deux écarts types, comme le banc du dépôt. Les valeurs sous pilotes système et la création du processus sont incluses dans le temps mur.

## Temps mur indépendant

| Cas | Moteur | Avant (ms) | Après (ms) | Gain relatif | Plus grand σ (ms) |
|---|---|---:|---:|---:|---:|
| `py-appartenance-liste-boucle` | CPython 3.10.11 | 3 076,308 | 520,428 | 83,083 % | 51,956 |
| `py-concatenation-chaine-boucle` | CPython 3.10.11 | 12 255,492 | 584,861 | 95,228 % | 1 191,700 |
| `ts-json-parse-repete` | Node 26.14.0 | 2 226,427 | 371,863 | 83,298 % | 314,355 |
| `ts-requete-identique` | Node 26.14.0 | 1 334,485 | 593,539 | 55,523 % | 170,374 |

### Échantillons bruts en millisecondes

Les listes suivent le numéro du tour. Le point sert de séparateur décimal pour permettre la copie dans un script.

| Cas | Avant | Après |
|---|---|---|
| `py-appartenance-liste-boucle` | `3061.308, 3033.912, 3057.372, 3043.122, 3103.056, 3069.538, 3165.845` | `497.151, 505.544, 488.259, 482.069, 531.345, 632.670, 505.956` |
| `py-concatenation-chaine-boucle` | `13252.125, 11393.365, 11549.015, 11349.765, 12402.380, 11411.293, 14430.498` | `574.008, 667.671, 540.389, 572.489, 582.976, 532.716, 623.779` |
| `ts-json-parse-repete` | `2498.049, 2171.601, 2090.237, 2390.921, 2688.847, 1816.103, 1929.232` | `388.041, 430.117, 339.408, 343.231, 402.038, 348.221, 351.983` |
| `ts-requete-identique` | `1268.319, 1411.148, 1626.809, 1193.997, 1431.027, 1294.184, 1115.912` | `548.833, 580.572, 703.115, 595.350, 504.067, 597.127, 625.708` |

## Requêtes reçues sur la boucle locale

| Cas | Avant | Après | Requêtes évitées | Répétitions | Accord avec les comptes publiés |
|---|---:|---:|---:|---:|---|
| `ts-requete-identique` | 1 152 | 384 | 66,667 % | 7, σ = 0 de chaque côté | Oui |
| `ts-requetes-en-boucle` | 1 440 | 240 | 83,333 % | 1 | Oui |
| `ts-polling-page-masquee` | 960 | 480 | 50,000 % | 1 | Oui |
| `py-requetes-http-unitaires` | 2 048 | 16 | 99,219 % | 1 | Oui |
| `java-requetes-unitaires` | 24 | 1 | 95,833 % | 1 | Oui |

Les quatre lignes à une répétition viennent du rejeu fonctionnel. Le serveur compte les requêtes qu’il reçoit. Le volume transmis, la latence en production et la dépense énergétique ne se déduisent pas de ce compteur.

## Vérification de la campagne publiée

Les 33 lignes de résultats comportent toutes sept répétitions au niveau résumé. Le calcul à partir des moyennes confirme 105 gains calculables, ainsi que l’absence de pourcentage quand la base est nulle. L’alignement des 33 métriques principales, des fiches et des cas est cohérent. Le passage de 32 règles au statut `prouvée` respecte le code du seuil à partir de ces agrégats. Les séries d’origine ne sont pas dans l’instantané, ce qui empêche de recalculer la dispersion historique ou d’établir l’authenticité de chaque échantillon. Aucune incohérence arithmétique n’a été observée. [Données](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/banc/resultats.json) · [Calcul du banc](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py#L261-L278)

Les deux versions tournent dans un nouveau processus à chaque passage. La chauffe bénéficie surtout aux caches du système et ne donne pas une JVM déjà chaude aux passes suivantes. Le banc source exécute systématiquement avant puis après, ce qui peut introduire un effet d’ordre. Il ajoute deux passages `strace` par échantillon d’E/S, tous deux séparés des mesures CPU/RSS. L’audit n’a pas quantifié l’effet du superviseur ni celui de `strace`. Sept passages renseignent la dispersion de cette charge et de cette machine. Ils ne constituent pas une validation portable du seuil de preuve. [Méthode](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/docs/methode.md#L36-L74)

La mesure de concaténation publiée passe de 262,960 à 288,706 ms CPU, avec un RSS moyen passant d’environ 53 951 à 161 236 Kio. Les deux expériences changent simultanément de runtime, de système et de grandeur mesurée. Conserver la règle au statut de conseil pour le runtime de référence et mesurer sur le moteur du projet avant de la proposer. [Résultats d’origine](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/docs/resultats.md#python)

Pour Cockpit Namib, les comptes 7→3 pour une mise à jour et 7→2 à manifeste identique sont déclarés dans la PR nº 13. Le scénario de performance n’a pas été rejoué faute de fichiers de mesure au commit GreenSkill audité. Le test simulé de conservation du cache a été effectué indépendamment. Les valeurs en joules de GreenSkill sont des estimations basées sur le TDP et le temps CPU. L’audit n’en déduit aucun gain carbone. [PR nationale](https://github.com/Tibxla/cockpit-namib/pull/13) · [Hypothèse énergétique](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/docs/methode.md#L83-L91)
