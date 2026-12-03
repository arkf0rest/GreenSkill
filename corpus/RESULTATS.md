# Résultats du corpus

Corpus GreenSkill : 21 cas exécutés, 21 avec sorties identiques, 21 sans réserve, 0 non exécutés. Médiane de 3 exécutions par version, ordre alterné.

| Cas | Langage | Sorties identiques | Métrique (avant → après) | Temps (avant → après) | Statut |
|---|---|---|---|---|---|
| `java-concat-stringbuilder` | java | oui | boucle_ms : 610 → 1 | 0.933 s → 0.440 s (-53 %) | ok |
| `java-contains-hashset` | java | oui | boucle_ms : 194 → 7 | 0.759 s → 0.565 s (-26 %) | ok |
| `java-findbyid-boucle` | java | oui | requetes_sql : 1500 → 1 | 0.424 s → 0.496 s (+17 %) | ok |
| `java-pattern-boucle` | java | oui | boucle_ms : 103 → 53 | 0.647 s → 0.542 s (-16 %) | ok |
| `js-dom-innerhtml` | javascript | oui | octets_reanalyses : 1.9103e+07 → 25890 | 0.023 s → 0.028 s (+22 %) | ok |
| `js-fetch-boucle` | javascript | oui | appels_api : 1500 → 1 | 0.031 s → 0.028 s (-8 %) | ok |
| `js-includes-set` | javascript | oui | — | 0.068 s → 0.025 s (-63 %) | ok |
| `js-json-clone` | javascript | oui | — | 0.182 s → 0.162 s (-11 %) | ok |
| `js-lecture-sync-boucle` | javascript | oui | lectures_fichier : 4000 → 1 | 0.033 s → 0.024 s (-27 %) | ok |
| `php-count-boucle` | php | oui | — | 0.027 s → 0.026 s (-6 %) | ok |
| `php-in-array-flip` | php | oui | — | 0.037 s → 0.028 s (-26 %) | ok |
| `php-n-plus-1-sqlite` | php | oui | requetes_sql : 1501 → 1 | 0.026 s → 0.023 s (-14 %) | ok |
| `py-appartenance-liste` | python | oui | — | 0.052 s → 0.012 s (-77 %) | ok |
| `py-calcul-repete` | python | oui | executions_cout : 2500 → 5 | 0.197 s → 0.021 s (-89 %) | ok |
| `py-concatenation-chaine` | python | oui | — | 3.994 s → 0.024 s (-99 %) | ok |
| `py-concatenation-locale` | python | oui | — | 0.016 s → 0.018 s (+10 %) | ok |
| `py-fichier-ouvert-boucle` | python | oui | ouvertures_fichier : 3000 → 1 | 0.034 s → 0.021 s (-38 %) | ok |
| `py-lecture-integrale` | python | oui | pic_memoire_ko : 13169 → 21 | 0.159 s → 0.108 s (-32 %) | ok |
| `py-liste-intermediaire` | python | oui | pic_memoire_ko : 15714 → 0 | 0.315 s → 0.226 s (-28 %) | ok |
| `py-n-plus-1` | python | oui | requetes_sql : 2001 → 1 | 0.021 s → 0.019 s (-7 %) | ok |
| `py-requetes-unitaires` | python | oui | appels_api : 1500 → 1 | 0.013 s → 0.012 s (-10 %) | ok |

Temps mesurés sur un conteneur partagé : à lire comme des ordres de grandeur ; les compteurs (requêtes, appels, ouvertures, mémoire) sont déterministes.
