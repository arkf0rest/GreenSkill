# Matrice de conformité GreenSkill

Audit du 3 décembre 2026 sur `Tibxla/greenskill@108f1586d5b6f09855818423a5da7ba866319181`. `R` désigne la racine `plugins/greenskill/skills/greenskill-analyser/regles/`. `S` désigne `plugins/greenskill/skills/`. `M` désigne `S/greenskill-mesurer/scripts/mesurer.py`. Les références T renvoient à [TEST_RESULTS.md](TEST_RESULTS.md), les références GS à [ISSUES.md](ISSUES.md).

**PASS** signifie vérifié indépendamment au niveau précis de la ligne. **PARTIAL** indique une couverture ou une validation incomplète. **FAIL** indique un manque observé ou un résultat contraire à l’attendu. **UNVERIFIED** indique une vérification impossible dans l’environnement. **NOT APPLICABLE** indique une exclusion justifiée.

## Exigences de Salvia Développement

L’énoncé désigne une commande « de type » `/greenskill-analyser`. Le nom qualifié est compatible avec cette formulation si la commande charge effectivement le skill. Les exemples C# et HTTP illustrent les attentes. [Énoncé officiel](https://www.nuitdelinfo.com/defis/01a21f23-42c9-7c60-89c8-11ec0c8b6ee4)

| ID | Exigence | Emplacement | Preuve et résultat | Statut |
|---|---|---|---|---|
| O-01 | Livrer un ou plusieurs skills Claude réutilisables sous forme de fichiers | `S/*/SKILL.md`, `.claude-plugin/marketplace.json`, `plugins/greenskill/.claude-plugin/plugin.json` | Trois composants présents avec métadonnées et ressources embarquées, T01–T02 | PASS |
| O-02 | Détecter et corriger des structures coûteuses en CPU, mémoire, E/S et réseau | `S`, `R`, `corpus/` | 33 cas sur quatre langages, 26 paires rejouées avec sorties identiques. Déclenchement, correction autonome et mesure native à vérifier, T08–T10 et T12–T15 | PARTIAL |
| O-03 | Appliquer la compétence au code du sujet national | Cockpit Namib PR nº 13, `JOURNAL.md:29–34` | Tag et PR vérifiés, rapport et scripts manquants, régression reproduite, T04 et T07 | PARTIAL |
| O-04 | Activer via une demande naturelle | `S/greenskill-analyser/SKILL.md:2–7,59–68` | Phrase et chaînage déclarés, preuves résumées, T12 non rejoué | PARTIAL |
| O-05 | Activer via commande explicite | `README.md:22–40`, `S/*/SKILL.md` | Chemin de commande qualifiée identifié. Parcours publié divergent de la doc Anthropic, T03. Rejeu T13 indisponible | PARTIAL |

## Inspection et intégration Claude

| ID | Exigence | Emplacement | Preuve et résultat | Statut |
|---|---|---|---|---|
| A-01 | Inspecter récursivement et identifier l’architecture, les dépendances et les rôles | Arbre Git, `S`, `banc/`, `corpus/`, `docs/` | 235 blobs vérifiés, dépendances principales et architecture documentées, T01 | PASS |
| A-02 | Relever services manquants, répétitions ou artefacts inutiles | `README.md:72`, `S`, `M:303–331` | Preuves absentes et lectures/mesures répétées identifiées, GS-03 et GS-09. Aucun fichier mort démontré | PARTIAL |
| A-03 | Vérifier le frontmatter des skills et les manifestes | `S/*/SKILL.md`, deux manifestes JSON | Noms alignés, descriptions renseignées, dossiers présents, T02 | PASS |
| A-04 | Installer et valider sur Claude Code | `README.md:7–30` | Syntaxe `--marketplace` et version minimale confirmées par Anthropic. Installation et validation interactive sans preuve indépendante, T12–T13 | PARTIAL |
| A-05 | Compatibilité Claude hors Claude Code | `S/*/SKILL.md` | Du contenu Markdown est réutilisable en théorie. `${CLAUDE_PLUGIN_ROOT}`, commandes et outil local sont documentés pour Claude Code. Aucun paquet Claude web testé, T16 | UNVERIFIED |
| A-06 | Résoudre les références et scripts depuis un autre projet | `S/greenskill-analyser/SKILL.md:21–27`, `S/greenskill-mesurer/SKILL.md:37–50` | Chemins relatifs au plugin cohérents dans l’arbre. Accès effectif en profil vierge T13 non rejoué | PARTIAL |
| A-07 | Charger progressivement les instructions | `S/greenskill-analyser/SKILL.md:21–27`, trois `SKILL.md` | Instructions compactes et catalogue séparé. Toutes les fiches du langage demandées et aucun coût de contexte mesuré | PARTIAL |
| A-08 | Exécuter les scripts livrés et gérer leurs erreurs | `M`, `banc/lancer.py`, `banc/tests/verifier.py` | Contrôle d’un délai invalide et helpers vérifiés. Superviseur Linux/strace non rejoué, T05–T06 et T15 | PARTIAL |
| A-09 | Installation et réemploi entre projets | `README.md`, analyseur `:14–18` | Périmètres fichier, dossier et dépôt prévus. Absence d’un test installé hors dépôt, T04 et T13 | PARTIAL |
| A-10 | Documentation exacte et preuves de version | `README.md:22–40,72`, `docs/methode.md:102–107` | Commande, liens et seuil attribué au défi à rectifier, T03–T04 | FAIL |

## Couverture fonctionnelle

Le rejeu du corpus compare les transformations écrites à l’avance et leur sortie. La capacité de Claude à repérer et appliquer la règle est une vérification distincte.

| ID | Exigence | Emplacement | Preuve et résultat | Statut |
|---|---|---|---|---|
| F-01 | Algorithmes inefficaces | `R/python/py-appartenance-liste-boucle.md`, règle TS et cas Java homologues | Sorties identiques, mesure de temps répétée sur le cas Python, T08–T10 | PARTIAL |
| F-02 | Calculs redondants | `py-calcul-pur-repete`, `ts-json-parse-repete`, `java-motif-recompile` | Paires rejouées, temps mesuré sur JSON, T08–T10 | PARTIAL |
| F-03 | Allocations excessives | `py-somme-liste-intermediaire`, `java-entiers-emballes`, `ts-fichier-entier-en-memoire` | Équivalence de stdout locale. RSS de campagne sans rejeu indépendant, T08–T10 et T15 | PARTIAL |
| F-04 | Fuites de mémoire | `R/typescript/ts-ecouteur-apres-demontage.md` et corpus | Écouteur retiré, sortie identique. Rétention réelle navigateur et pic RSS non mesurés en audit, T09 | PARTIAL |
| F-05 | Requêtes réseau redondantes | `ts-requete-identique`, `py-requetes-http-unitaires`, `java-requetes-unitaires`, `cs-requete-http-par-element` | Rejeu de compteurs Python, TS et Java. C# et détection Claude indisponibles, T08–T10 et T14 | PARTIAL |
| F-06 | Requêtes de base de données inefficaces | Catalogue `R`, `docs/sources.md:42` | Aucune fiche et paire SQL consacrées au cas, GS-08 | FAIL |
| F-07 | Entrées/sorties inutiles | `py-relecture-fichier-invariant`, `ts-ecriture-ligne-par-ligne`, `java-lecture-octet-par-octet` | Sorties identiques. Compteurs système indisponibles, T08–T10 et T15 | PARTIAL |
| F-08 | Rendements du frontend | `R/typescript/ts-liste-rendue-en-entier.md` | Cas Node sur fragments HTML réussi. Aucun chronométrage DOM en navigateur, T09 | PARTIAL |
| F-09 | Ressources Web trop lourdes | `docs/sources.md:39–41`, catalogue `R` | Conseil documentaire sans fiche ni cas de charge Web dédié, GS-08 | FAIL |
| F-10 | Caches sans borne | `docs/sources.md:75–76`, catalogue `R` | Règle externe citée. Aucun cas GreenSkill consacré à une borne et à une éviction, GS-08 | FAIL |
| F-11 | Polling excessif | `R/typescript/ts-polling-page-masquee.md` et corpus | Même séquence affichée dans le scénario simulé, 960→480 requêtes, T09 | PARTIAL |
| F-12 | Concaténation de chaînes répétée | `py-concatenation-chaine-boucle`, `cs-concatenation-chaine-boucle` | Python stdout identique et résultat dépendant du moteur. Exemple C# présent, T08 et T14 | PARTIAL |
| F-13 | Écarter les faux positifs | `S/greenskill-analyser/SKILL.md:35–44`, `evals/java-flux-tamponne` | Conditions et témoin d’éval présents. Aucun rejeu du modèle, T12 | PARTIAL |
| F-14 | Conserver le comportement fonctionnel | Correcteur `:29–70`, `corpus/`, Cockpit `public/cache.js:62–75` | 26 sorties identiques, cache actif supprimé sur un scénario limite, T07–T10 | FAIL |
| F-15 | Décider d’une correction quand le gain est défavorable ou absent | Correcteur `:56–81` | Verdict rendu sans règle de conservation ou d’annulation dans ces cas, GS-04 | FAIL |

## Banc, sécurité, sobriété et auditabilité

| ID | Exigence | Emplacement | Preuve et résultat | Statut |
|---|---|---|---|---|
| B-01 | Exactitude des unités et compteurs | `M:172–214`, `scripts/executer.py:16–21`, `docs/methode.md:50–60` | Compteur HTTP local vérifié. CPU, RSS et `strace` natifs non rejoués, T15 | PARTIAL |
| B-02 | Charges identiques et référentiel stable | `banc/CONTRAT.md:31–45`, `M:178–200,308–327` | Entrées générées déterministes et stdout comparé. Ordre fixe du banc et invariants secondaires variables | PARTIAL |
| B-03 | Pourcentages et statuts arithmétiques | `M:261–278`, `banc/resultats.json` | 105 pourcentages calculables confirmés, 33 statuts et métriques principales cohérents, T05 | PASS |
| B-04 | Dispersion, provenance et reproductibilité des chiffres publiés | `M:272–278,336–341`, `banc/resultats.json` | Max des écarts types documenté. Aucun échantillon brut dans les 33 lignes, GS-06 | PARTIAL |
| B-05 | Écarter l’hypothèse de résultats fabriqués | `banc/resultats.json`, `docs/resultats.md`, `JOURNAL.md` | Aucune incohérence arithmétique établie. Authenticité des échantillons de la campagne historique invérifiable, T05 et T15 | UNVERIFIED |
| B-06 | Mesurer le surcoût expérimental | `M:303–331`, `README.md:59` | Nombre de passages établi. Temps et biais causés par l’instrumentation native non isolés, GS-09 | PARTIAL |
| B-07 | Distinguer ressources, énergie estimée et carbone | `docs/methode.md:83–91`, `banc/lancer.py:82–85` | Puissance constante déclarée, portée CPU seule. Aucun gain carbone déduit dans ce rapport | PASS |
| B-08 | Rejouer des mesures indépendantes | Corpus et [BENCHMARK_RESULTS.md](BENCHMARK_RESULTS.md) | Temps mur sur moteurs disponibles et requêtes sur serveur de boucle locale. Plateforme et métriques de la campagne originales indisponibles | PARTIAL |
| S-01 | Encadrer l’exécution des programmes et commandes | Correcteur `:29–38`, `M:42–86,172–188,281–306` | Délais, arguments séparés et répertoire temporaire présents. Pas de confinement obligatoire, GS-05 | FAIL |
| S-02 | Traiter le dépôt et les commentaires comme données non fiables | Analyseur `:12–29`, correcteur `:29–38` | Frontière de confiance et consignes face aux instructions du dépôt absentes, GS-05 | FAIL |
| S-03 | Encadrer accès filesystem, écritures et opérations destructives | Correcteur `:39–54`, `M:172–188,293–299` | Retour arrière ciblé prévu, mais contrôle des accès du programme non imposé, GS-05 | PARTIAL |
| S-04 | Prévenir la fuite de secrets | Instantané complet, `M:298–299`, vérificateur `:84–89` | Aucune correspondance aux signatures recherchées. Variables du parent héritées et historique hors périmètre, T11 | PARTIAL |
| S-05 | Borner la consommation et valider les entrées | `M:42–86,281–306,345–360` | Délai et validations présents. Pas de quota mémoire/sortie ni de maximum de répétitions, T06 | PARTIAL |
| S-06 | Gérer les erreurs et régressions | Correcteur `:29–70`, `M:183–203,328–331`, Cockpit `public/cache.js:62–75` | Divergence et métriques indisponibles traitées. Régression cible vérifiée, T07 | PARTIAL |
| E-01 | Limiter la taille des instructions et la charge de contexte | Trois `SKILL.md`, `R` | 68/81/92 lignes. 60 863 octets de catalogue, lecture de toutes les fiches d’une langue | PARTIAL |
| E-02 | Éviter les scans, lectures et appels IA redondants | Analyseur `:14–29`, correcteur `:19–21,36–60` | Cloisonnement par phase, mais absence de relevé des répétitions et de mesure des jetons | PARTIAL |
| E-03 | Évaluer dépendances, fichiers temporaires et architecture | `S/greenskill-mesurer/scripts/`, `banc/`, `plugins/greenskill/evals/` | Bibliothèque standard, fichiers temporaires gérés, traçage externe coûteux et 54 fichiers d’éval emballés dans le plugin | PARTIAL |
| E-04 | Évaluer le bilan carbone complet des gains | `docs/methode.md:83–91` | Aucune donnée énergétique complète ou facteur d’émission. Le cahier demande d’éviter une assimilation | NOT APPLICABLE |
| D-01 | Produire rapport, matrice, tests, mesures, tickets et prompt | Dossier `outputs/audit/` | Six livrables liés et vérifiés | PASS |
| D-02 | Audit en lecture seule, tests isolés, sans commit ni push | Copie locale et exécutions temporaires | Lecture du dépôt au SHA fixé, lectures Cockpit ciblées et créations locales isolées | PASS |

## Critères internes du dépôt

| ID | Exigence interne | Emplacement | Preuve et résultat | Statut |
|---|---|---|---|---|
| I-01 | Minimum du catalogue et preuve par cas | `docs/GOAL.md:49–52`, C3–C5 | 33 fiches sur 4 langues, paires présentes, 32 statuts cohérents. Mesures historiques non intégralement reproduites | PARTIAL |
| I-02 | Au moins 90 % de déclenchement et meilleur score avec plugin | `docs/preuves/evals.json`, C6 | 12/12 déclenchements et 12 contre 9 rapportés. Pas de traces ni rejeu | PARTIAL |
| I-03 | Test vierge à jour | C7 | `docs/preuves/test-vierge.md` absent, T04 | FAIL |
| I-04 | Tag national, PR fusionnée et rapport | C8 | Les deux premiers éléments sont attestés. Rapport absent, T04 | FAIL |
| I-05 | README structuré et journal tenu | C9, C11 | Sections attendues présentes et au moins 15 entrées datées visibles | PASS |
| I-06 | Version et tag de finition | `docs/GOAL.md:70–74`, plugin manifest | `0.1.0`, absence de ref publique `v1.0.0` au relevé | FAIL |
