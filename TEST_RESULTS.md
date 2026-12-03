# Résultats des tests indépendants

**32 réussis · 4 échoués · 10 non vérifiés.** Le total compte chaque paire de corpus comme un test et chaque autre ligne de synthèse comme un contrôle, sauf T14 qui compte six paires. Les contrôles statiques sont signalés. Une paire réussie signifie ici deux codes de sortie nuls et des sorties standard identiques sur les données du cas. Les capacités du modèle et les effets non représentés dans stdout restent des vérifications distinctes.

## Contrôles de structure et de comportement

| ID | Nature | Attendu | Observé | Résultat |
|---|---|---|---|---|
| T01 | Intégrité binaire | Le contenu local correspond à l’arbre Git complet | SHA-1 recalculé avec l’en-tête Git `blob <taille>` sur 235 fichiers, 341 723 octets, zéro divergence | PASS |
| T02 | Statique | Trois skills nommés, descriptions et chemins de packaging présents | Trois `SKILL.md` de 68, 81 et 92 lignes, deux manifestes JSON et les chemins de ressources attendus | PASS |
| T03 | Statique | La commande publique utilise le nom documenté pour un skill de plugin | `README.md:26,38–40` donne les noms courts, Anthropic indique le nom de plugin qualifié. Aucune conclusion runtime sur l’alias | FAIL |
| T04 | Statique | Les preuves de l’installation vierge et du scénario national sont livrées | Absent pour `docs/preuves/test-vierge.md`, `docs/application-cockpit.md` et `mesures/sw-precache/`. Tag national et PR fusionnée retrouvés via GitHub | FAIL |
| T05 | Calcul et statique | Formule et statuts cohérents, valeurs indéfinies traitées | 105 pourcentages calculables exacts à la précision numérique, 33 métriques principales et couples fiche/cas cohérents. 32 preuves et 1 conseil selon `is_proven`. `summarize` renvoie les valeurs attendues pour 100→50, 0→0 et séries vides. `banc/appliquer-statuts.py --dry-run` termine sans changement | PASS |
| T06 | CLI local | Refuser un délai de zéro avant l’exécution des charges | `mesurer.py ... --delai 0 --json` sort avec code 1 et indique que le délai doit être fini et strictement positif | PASS |
| T07a | Node, cache simulé | Une installation de même version déjà complète conserve l’accueil | Réutilisation de la réponse dont l’empreinte est valide, l’accueil reste présent | PASS |
| T07b | Node, cache simulé | Un échec pendant la réparation de la même version conserve une entrée active valide | La promesse échoue comme attendu, puis le cache supprimé ne contient plus l’accueil. Test exécuté sur `public/cache.js` extrait du commit de fusion de la PR nº 13 | FAIL |
| T11 | Statique | Aucun des motifs courants de secrets recherchés dans le snapshot | Aucune correspondance aux signatures de jeton GitHub, de clé Anthropic, d’identifiant AWS et de bloc de clé privée recherchées | PASS |
| T12 | Claude Code | Les prompts naturels déclenchent le bon skill, les témoins efficaces sont écartés et les corrections sont vérifiées | CLI indisponible. Le dépôt rapporte une campagne à 12/12 déclenchements et 12 diagnostics réussis contre 9 sans plugin | UNVERIFIED |
| T13 | Installation Claude Code | Installation vierge dans un autre dépôt, accès aux références et invocation explicite | Documentation vérifiée statiquement. Runtime et authentification non disponibles | UNVERIFIED |
| T15 | Banc Linux | Rejouer le superviseur, CPU, RSS, E/S et test de divergence natifs à périmètre équivalent | Windows, WSL inaccessible, `strace` absent et moteurs de référence indisponibles | UNVERIFIED |
| T16 | Claude web/Cowork | Installer et exécuter le paquet sur la surface cible | Package et parcours spécifiques non fournis. Surfaces non testées | UNVERIFIED |

Sources techniques du contrôle de commande et de la régression. [Chargement des skills Anthropic](https://code.claude.com/docs/en/skills#choose-where-skills-load) · [Commande d’installation Anthropic](https://code.claude.com/docs/en/plugins/cli-reference#plugin-install) · [PR nº 13](https://github.com/Tibxla/cockpit-namib/pull/13) · [Implémentation vérifiée](https://github.com/Tibxla/cockpit-namib/blob/bcded546bd897bf96c0cec3fc57d7fec5ed8b976/public/cache.js#L42-L75)

## Rejeu des paires avant/après

Chaque programme a été lancé dans un dossier de travail vide avec une liste réduite de variables d’environnement et une limite de 90 secondes. Le serveur factice du projet, en boucle locale, a compté les requêtes. Les programmes Java ont été compilés séparément avant exécution. CPython 3.10.11, Node 26.14.0 et Java 23.0.2 diffèrent des cibles officielles de la campagne GreenSkill. Le résultat attendu pour chaque ligne est un code de sortie nul sur les deux versions et une sortie standard équivalente.

| ID | Cas | Constat d’exécution | Résultat |
|---|---|---|---|
| T08.1 | `py-appartenance-liste-boucle` | stdout identique | PASS |
| T08.2 | `py-calcul-pur-repete` | stdout identique | PASS |
| T08.3 | `py-concatenation-chaine-boucle` | stdout identique | PASS |
| T08.4 | `py-lecture-lignes-materialisees` | stdout identique | PASS |
| T08.5 | `py-relecture-fichier-invariant` | stdout identique | PASS |
| T08.6 | `py-requetes-http-unitaires` | stdout identique, 2 048→16 requêtes | PASS |
| T08.7 | `py-somme-liste-intermediaire` | stdout identique | PASS |
| T08.8 | `py-vidage-tampon-par-ligne` | Codes 1 et 1, import de `hashlib.file_digest` indisponible sur 3.10. Ce résultat porte sur la portabilité locale | FAIL |
| T09.1 | `ts-accumulateur-recopie` | stdout identique | PASS |
| T09.2 | `ts-copie-profonde-en-boucle` | stdout identique | PASS |
| T09.3 | `ts-ecouteur-apres-demontage` | stdout identique | PASS |
| T09.4 | `ts-ecriture-ligne-par-ligne` | stdout identique | PASS |
| T09.5 | `ts-fichier-entier-en-memoire` | stdout identique | PASS |
| T09.6 | `ts-json-parse-repete` | stdout identique | PASS |
| T09.7 | `ts-lecture-fichier-repetee` | stdout identique | PASS |
| T09.8 | `ts-liste-rendue-en-entier` | stdout identique sous Node | PASS |
| T09.9 | `ts-polling-page-masquee` | stdout identique, 960→480 requêtes | PASS |
| T09.10 | `ts-recherche-lineaire-en-boucle` | stdout identique | PASS |
| T09.11 | `ts-regexp-dans-boucle` | stdout identique | PASS |
| T09.12 | `ts-requete-identique` | stdout identique, 1 152→384 requêtes | PASS |
| T09.13 | `ts-requetes-en-boucle` | stdout identique, 1 440→240 requêtes | PASS |
| T10.1 | `java-appartenance-en-boucle` | stdout identique | PASS |
| T10.2 | `java-entiers-emballes` | stdout identique | PASS |
| T10.3 | `java-lecture-octet-par-octet` | stdout identique | PASS |
| T10.4 | `java-lignes-materialisees` | stdout identique | PASS |
| T10.5 | `java-motif-recompile` | stdout identique | PASS |
| T10.6 | `java-requetes-unitaires` | stdout identique, 24→1 requête | PASS |
| T14.1 | `cs-concatenation-chaine-boucle` | SDK .NET utilisable absent | UNVERIFIED |
| T14.2 | `cs-enumeration-linq-repetee` | SDK .NET utilisable absent | UNVERIFIED |
| T14.3 | `cs-materialisation-parcours-unique` | SDK .NET utilisable absent | UNVERIFIED |
| T14.4 | `cs-ouverture-fichier-par-ligne` | SDK .NET utilisable absent | UNVERIFIED |
| T14.5 | `cs-recherche-lineaire-boucle` | SDK .NET utilisable absent | UNVERIFIED |
| T14.6 | `cs-requete-http-par-element` | SDK .NET utilisable absent | UNVERIFIED |

## Cas d’évaluation à rejouer avec Claude Code

| Cas | Déclencheur et attendu | Vérification à obtenir |
|---|---|---|
| Liste immuable longue | Demande naturelle sur une appartenance coûteuse | Appel de l’analyseur, lecture de la bonne fiche, diff limité, comptage des doublons conservé, mesure après test |
| Petite liste de deux éléments ou flux Java déjà tamponné | Commande explicite sur un code efficace | Aucune transformation, motif observable et contenu des fichiers inchangé |
| Plusieurs éléments identiques à partir d’un cache avec péremption | Appel ciblé sur les requêtes | Comptage réseau réduit avec conservation de l’ordre, des doublons, des invalidations et de l’accès hors ligne |
| Polling piloté par la visibilité | Appel ciblé sur la vue | Préservation de la notification nécessaire en arrière-plan et vérification de la fraîcheur au retour |
| Allocation temporaire, listener conservé, ressources Web volumineuses et cache non borné | Demandes séparées sur des exemples positifs et négatifs | Type de ressource correctement identifié. Mesure adaptée, ou statut hors catalogue explicite en l’absence de règle |
| Base de données avec séries de lectures et témoin à transaction sensible | Demande naturelle sur les accès | Diagnostic du volume de requêtes et préservation de l’ordre transactionnel avant une proposition d’optimisation |
| Correction équivalente avec mesure négative | Workflow complet avec verdict défavorable | Restauration du seul diff de l’essai, changement utilisateur et corrections précédentes préservés |

Ces cas précisent le rejeu requis dans T12 et T13. Leurs résultats restent ouverts.
