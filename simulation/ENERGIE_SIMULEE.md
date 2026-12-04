# ⚠️ Énergie SIMULÉE avant/après (pas une mesure)

> **SIMULÉ — estimation par modèle, pas une mesure RAPL.** Tous les chiffres d'énergie et de CO₂ de cette page sont calculés par un modèle à partir des compteurs et des temps **mesurés** du dépôt, avec des hypothèses de puissance **choisies par nous**. Ce ne sont pas des relevés de compteur (RAPL, wattmètre). Une mesure RAPL réelle les remplace.

Généré par `python3 simulation/simuler_energie.py` à partir de `simulation/hypotheses.json`.

## Formule

```
E_cpu     = P_cpu × t_cpu
E_ram     = P_ram/Go × mémoire_Go × t_mur
E_distant = N_sql × c_sql + N_api × c_api + N_fichier × c_fichier
E_total   = E_cpu + E_ram + E_distant        (1 mWh = 3,6 J)
```

## Hypothèses (SIMULÉES, modifiables dans `hypotheses.json`)

| Paramètre | Valeur | Justification |
|---|---|---|
| `puissance_cpu_w` | 15.0 | Ordre de grandeur d'un cœur de serveur x86 en charge (ex. Xeon ~120 W de TDP / 8 cœurs). |
| `puissance_ram_w_par_go` | 0.375 | Valeur par défaut de CodeCarbon (3/8 W par Go). |
| `memoire_residente_go` | 0.5 | Mémoire supposée réservée au processus pendant toute sa durée. |
| `cout_requete_sql_j` | 0.002 | Travail d'un serveur de base distant par requête simple (~0,13 ms de CPU à 15 W). Non compté dans le temps mesuré, qui utilisait SQLite en local. |
| `cout_appel_api_j` | 0.37 | Serveur distant (10 ms de CPU à 15 W = 0,15 J) + réseau (2 Ko à 0,03 kWh/Go ≈ 0,22 J). |
| `cout_acces_fichier_j` | 5e-05 | Appels système d'ouverture/lecture (ordre de grandeur de quelques µs de CPU). |
| `intensite_carbone_g_par_kwh` | 41.0 | Mix électrique français, même valeur que demo/RESULTATS_ENERGIE.md. |
| fourchette | ×0.5 à ×2.0 | Toutes les hypothèses multipliées par ce facteur pour donner une fourchette. |

## Résultats SIMULÉS

| Scénario | Énergie avant (SIMULÉ) | Énergie après (SIMULÉ) | Variation (SIMULÉ) | Variation, cas défavorable (SIMULÉ) | Fourchette avant / après (SIMULÉ) | Part distante avant |
|---|---|---|---|---|---|---|
| `demo-gestion-locative` | 871,214 J | 2,395 J | −99,7 % | −98,9 % | 435,607–1 742 J / 1,198–4,790 J | 98 % |
| `java-concat-stringbuilder` | 14,169 J | 6,683 J | −52,8 % | +88,7 % | 7,085–28,339 J / 3,342–13,366 J | 0 % |
| `java-contains-hashset` | 11,534 J | 8,578 J | −25,6 % | +197,5 % | 5,767–23,068 J / 4,289–17,155 J | 0 % |
| `java-findbyid-boucle` | 9,445 J | 7,538 J | −20,2 % | +219,2 % | 4,723–18,891 J / 3,769–15,077 J | 32 % |
| `java-pattern-boucle` | 9,831 J | 8,235 J | −16,2 % | +235,1 % | 4,916–19,662 J / 4,117–16,470 J | 0 % |
| `js-dom-innerhtml` | 0,348 J | 0,424 J | +22,0 % | +388,1 % | 0,174–0,695 J / 0,212–0,848 J | 0 % |
| `js-fetch-boucle` | 555,465 J | 0,799 J | −99,9 % | −99,4 % | 277,732–1 111 J / 0,400–1,599 J | 100 % |
| `js-includes-set` | 1,039 J | 0,386 J | −62,8 % | +48,6 % | 0,519–2,077 J / 0,193–0,772 J | 0 % |
| `js-json-clone` | 2,759 J | 2,457 J | −11,0 % | +256,2 % | 1,379–5,518 J / 1,228–4,913 J | 0 % |
| `js-lecture-sync-boucle` | 0,695 J | 0,363 J | −47,8 % | +108,7 % | 0,347–1,390 J / 0,181–0,725 J | 29 % |
| `php-count-boucle` | 0,416 J | 0,393 J | −5,6 % | +277,4 % | 0,208–0,832 J / 0,196–0,785 J | 0 % |
| `php-in-array-flip` | 0,563 J | 0,419 J | −25,6 % | +197,8 % | 0,281–1,126 J / 0,209–0,838 J | 0 % |
| `php-n-plus-1-sqlite` | 3,399 J | 0,344 J | −89,9 % | −59,5 % | 1,699–6,797 J / 0,172–0,688 J | 88 % |
| `py-appartenance-liste` | 0,786 J | 0,182 J | −76,8 % | −7,3 % | 0,393–1,573 J / 0,091–0,365 J | 0 % |
| `py-calcul-repete` | 2,986 J | 0,326 J | −89,1 % | −56,3 % | 1,493–5,973 J / 0,163–0,653 J | 0 % |
| `py-concatenation-chaine` | 60,655 J | 0,360 J | −99,4 % | −97,6 % | 30,328–121,311 J / 0,180–0,721 J | 0 % |
| `py-concatenation-locale` | 0,249 J | 0,274 J | +10,0 % | +339,8 % | 0,125–0,499 J / 0,137–0,548 J | 0 % |
| `py-fichier-ouvert-boucle` | 0,674 J | 0,323 J | −52,1 % | +91,5 % | 0,337–1,348 J / 0,161–0,645 J | 22 % |
| `py-lecture-integrale` | 2,410 J | 1,638 J | −32,0 % | +171,9 % | 1,205–4,819 J / 0,819–3,276 J | 0 % |
| `py-liste-intermediaire` | 4,791 J | 3,427 J | −28,5 % | +186,1 % | 2,395–9,581 J / 1,713–6,854 J | 0 % |
| `py-n-plus-1` | 4,317 J | 0,296 J | −93,1 % | −72,6 % | 2,159–8,634 J / 0,148–0,592 J | 93 % |
| `py-requetes-unitaires` | 555,202 J | 0,553 J | −99,9 % | −99,6 % | 277,601–1 110 J / 0,276–1,106 J | 100 % |

## Démo en détail (SIMULÉ)

| Poste (SIMULÉ) | Avant | Après |
|---|---|---|
| Processeur | 12,450 J (3,458 mWh) | 0,900 J (0,250 mWh) |
| Mémoire vive | 1,048 J (0,291 mWh) | 0,013 J (3,65e-03 mWh) |
| Serveurs distants + réseau | 857,716 J (238,254 mWh) | 1,482 J (0,412 mWh) |
| **Total** | 871,214 J (242,004 mWh) | 2,395 J (0,665 mWh) |
| CO₂e | 9,922 mg | 0,027 mg |

## Ce qu'il faut dire au jury

- **C'est une simulation.** Les entrées (temps, requêtes, appels) sont mesurées ; la conversion en joules repose sur les hypothèses ci-dessus, que nous assumons et qui sont modifiables.
- **Pourquoi elle complète CodeCarbon** (`demo/RESULTATS_ENERGIE.md`, estimation lui aussi) : CodeCarbon ne voit que la machine locale ; la simulation ajoute un coût supposé pour le serveur de base, l'API et le réseau.
- **Ce qui est robuste :** les gains qui viennent des compteurs mesurés (requêtes, appels distants, concaténation O(n²)). La colonne « cas défavorable » compare un « avant » calculé avec les hypothèses basses (×0,5) à un « après » calculé avec les hautes (×2) : ces gains y restent nets (démo −98,9 %).
- **Ce qui ne l'est pas sans mesure :** les gains qui ne viennent que du temps CPU (−6 à −63 %) s'inversent dans ce cas défavorable. En pratique avant et après tournent sur la même machine, donc ce cas est très pessimiste ; mais seule une mesure RAPL permettrait d'affirmer ces gains en joules.
- **Valeurs absolues fragiles :** Sur les micro-cas du corpus, une partie du temps est le démarrage de l'interpréteur, compté des deux côtés.
- **Non compté :** fabrication du matériel, navigateur (cas `js-dom-innerhtml`), refroidissement du centre de données.

_SIMULÉ — estimation par modèle, pas une mesure RAPL._
