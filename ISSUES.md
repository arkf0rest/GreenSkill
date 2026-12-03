# Constats et corrections par priorité

Référence GreenSkill `108f1586d5b6f09855818423a5da7ba866319181`. Référence du précache Cockpit Namib `bcded546bd897bf96c0cec3fc57d7fec5ed8b976`. Les constats de sécurité sont issus d’une revue défensive.

## GS-01 · P0 · Le parcours d’installation du jury repose sur une commande courte non démontrée

**Preuve et impact.** `README.md:22–30,38–40` présente les noms courts, et le test lit un répertoire sous un cache d’installation indexé par version. Le packaging définit les skills comme composants de plugin et le chaînage interne utilise les noms qualifiés. Anthropic documente `/plugin-name:skill-name` et confirme la version minimale `2.1.292` pour l’option `--marketplace`. L’indicateur de lecture de fiche des évaluations est indirect et le fichier de preuve d’installation vierge manque. Le comportement de la commande courte et la stabilité du chemin du cache n’ont pas été rejoués. [README](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/README.md#L22-L40) · [Chargement des skills](https://code.claude.com/docs/en/skills#choose-where-skills-load) · [Installation](https://code.claude.com/docs/en/plugins/cli-reference#plugin-install)

**Contrôle.** Comparer le manifeste et les noms inscrits au README, puis vérifier l’absence de `docs/preuves/test-vierge.md`. Pour clore, reproduire l’installation au commit de remise depuis un autre dépôt avec un profil vierge et les versions de Claude Code réellement supportées.

**Correction et acceptation.** Documenter `/greenskill:greenskill-analyser`, `/greenskill:greenskill-corriger` et `/greenskill:greenskill-mesurer`. Retirer la dépendance au chemin interne du cache si le test vierge confirme que les ressources embarquées sont accessibles par `${CLAUDE_PLUGIN_ROOT}`. Conserver un alias court uniquement s’il passe le contrôle en profil vierge et en présence d’un nom concurrent. Capturer la découverte de la commande, la lecture de la fiche installée et le diagnostic de la ligne 5. Exécuter également un test de déclenchement naturel qui atteint la vérification comportementale puis la mesure.

## GS-02 · P1 · Une réparation du précache peut supprimer l’accueil hors ligne actif

**Preuve et impact.** `Tibxla/cockpit-namib/public/cache.js:42–47,62–75` ouvre la destination de même version puis la supprime entièrement si une opération échoue. Le worker actif cherche précisément dans cette destination à `public/sw.js:24–30`. Le journal rapportait déjà ce défaut. Le test indépendant avec CacheStorage simulé a observé la perte de l’accueil valide après un échec de réparation. La PR documente que l’explorateur peut rouvrir la version précédente hors ligne après un échec, et ce scénario limite échappe à cette garantie. [Cache](https://github.com/Tibxla/cockpit-namib/blob/bcded546bd897bf96c0cec3fc57d7fec5ed8b976/public/cache.js#L42-L75) · [Worker](https://github.com/Tibxla/cockpit-namib/blob/bcded546bd897bf96c0cec3fc57d7fec5ed8b976/public/sw.js#L24-L30) · [PR nº 13](https://github.com/Tibxla/cockpit-namib/pull/13)

**Reproduction.** Initialiser un cache actif de version `v1` qui contient l’accueil valide mais auquel il manque un autre fichier. Relancer `installPrecache` pour `v1`, puis simuler un échec de `addAll`. Vérifier que la promesse échoue et que l’accueil reste présent. Le second contrôle échoue sur le commit fusionné. Le témoin à cache complet passe.

**Correction et acceptation.** Préserver le cache préexistant durant la réparation. Rendre la publication du nouveau jeu cohérente en cas de panne et limiter le nettoyage à la destination créée pour l’installation. Tester les échecs réseau et quota sur un cache actif partiel et contrôler une navigation hors ligne réelle. Garder la récupération après échec d’une nouvelle version et rejouer les deux scénarios de gain annoncés.

## GS-03 · P1 · La démonstration nationale ne se rejoue pas depuis le dossier de remise

**Preuve et impact.** `README.md:72` pointe vers `docs/application-cockpit.md`, absent au commit. La PR nº 13 désigne `mesures/sw-precache/`, également absent. `scripts/verifier-goal.sh:72–76` attend le rapport. La cible a bien un tag de départ et une PR fusionnée. L’amélioration est explicitement hors catalogue, et le correcteur écarte les cas hors catalogue à `plugins/greenskill/skills/greenskill-corriger/SKILL.md:23–27`. Le parcours standard reste donc à montrer sur la cible. [README](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/README.md#L68-L72) · [PR nº 13](https://github.com/Tibxla/cockpit-namib/pull/13)

**Reproduction.** Rechercher ces deux chemins dans l’arbre figé et comparer les étapes d’éligibilité du correcteur avec la description de la PR.

**Correction et acceptation.** Relier tag, périmètre, constats, faux positifs, décision hors catalogue, commits exacts, commandes et valeurs. Inclure une paire de benchmarks et, si possible, une trace de l’enchaînement réel sur une règle admissible du code national. Le jury doit pouvoir rejouer les nombres et la préservation des parcours utilisateurs depuis le livrable.

## GS-04 · P1 · Le correcteur peut poursuivre après une mesure sans gain

**Preuve et impact.** `plugins/greenskill/skills/greenskill-corriger/SKILL.md:56–81` impose une décision d’annulation en cas de divergence fonctionnelle, puis demande de consigner le verdict. Il laisse ouverte la décision si la ressource principale augmente, si la mesure manque ou si une métrique secondaire se dégrade fortement. Une optimisation peut ainsi être conservée par le modèle après des tests verts et une mesure défavorable. [Correcteur](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-corriger/SKILL.md#L56-L81)

**Contrôle.** Suivre le protocole à partir d’un verdict `gain_pct < 0`, `prouve: false` ou métrique manquante après une correction fonctionnellement équivalente. Aucune branche explicite ne décide du maintien. Le comportement effectif de Claude reste à tester.

**Correction et acceptation.** Définir les décisions pour un gain établi, une absence de gain, une métrique manquante, un résultat inconclusif et un compromis important. Le cas régressif doit restaurer uniquement le changement concerné par défaut. Toute exception approuvée doit garder le verdict exact et les compromis visibles.

## GS-05 · P1 · Les instructions et le banc donnent trop de confiance au code étudié

**Preuve et impact.** L’analyseur ne qualifie pas le contenu lu comme donnée non fiable à `SKILL.md:12–29`. Le correcteur suggère d’exécuter les tests du dépôt à `SKILL.md:29–38` sans étape de validation de la commande. `mesurer.py:172–188,281–306,345–358` exécute les programmes avant/après, hérite de l’environnement hors proxys, utilise un répertoire temporaire, laisse le confinement réseau en option et ne borne pas le volume des sorties. Les délais et la liste d’arguments sont de bons contrôles partiels. Le dossier temporaire ne limite pas les fichiers accessibles. [Analyseur](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-analyser/SKILL.md#L12-L29) · [Banc](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py#L281-L306)

**Contrôle.** Examiner les permissions, l’environnement transmis, les limites d’exécution et la frontière entre instructions installées et données du projet. Aucun scénario offensif n’a été exécuté.

**Correction et acceptation.** Borner le contexte de confiance. Lire en mode analyse, puis valider les programmes et commandes avant exécution. Définir un environnement minimal, un accès aux fichiers strictement borné, un réseau limité à la boucle locale si nécessaire, et des limites de mémoire, de durée, de sorties et de processus. Les tests de politique doivent confirmer ces limites et le message renvoyé quand la protection est indisponible.

## GS-06 · P2 · Les données publiées ne permettent pas de recalculer la dispersion

**Preuve et impact.** `mesurer.py:261–278,308–341` résume les séries, garde le plus grand écart type et démarre chaque paire dans le même ordre. `banc/resultats.json` contient 33 résumés sans séries brutes. Les pourcentages sont cohérents. La dispersion, les effets de position et les écarts entre campagnes ne sont pas auditables à partir des agrégats. `banc/lancer.py:82–85` publie également une approximation fondée sur le TDP qui ne représente pas une mesure de puissance. [Mesure et preuve](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py#L261-L278) · [Données](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/banc/resultats.json)

**Reproduction.** Recalculer les gains avec les moyennes publiées, puis chercher les observations nécessaires à un recalcul des écarts types. Relever l’ordre de lancement dans la double boucle.

**Correction et acceptation.** Publier les séries brutes, l’ordre, les versions, les paramètres, la provenance et le commit. Contrebalancer l’ordre entre répétitions, décrire la dispersion des différences et qualifier le seuil d’heuristique. Les chiffres et statuts doivent être régénérables depuis ces fichiers. Conserver les joules comme approximation illustrée et ne tirer aucune conclusion carbone.

## GS-07 · P2 · Les évaluations confirment surtout le diagnostic

**Preuve et impact.** `plugins/greenskill/evals/README.md:14–20` décrit le jugement sur le diagnostic et un contrôle de lecture seule. La campagne résumée à `docs/preuves/evals.json:6–10` a un essai par cas et par bras. Les trois résultats annoncés vont de 11 à 12 avec plugin et de 9 à 10 sans. Aucune trace brute correspondante n’est publiée. Les résultats restent compatibles avec un progrès utile, mais ne démontrent ni le chaînage complet ni la robustesse des corrections. [Protocole](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/evals/README.md#L14-L20) · [Résumé](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/docs/preuves/evals.json#L1-L10)

**Reproduction.** Examiner les 12 cas, les critères de jugement, la commande et les artefacts versionnés. Chercher un test complet qui constate la modification, l’équivalence et la mesure ou l’annulation.

**Correction et acceptation.** Ajouter un petit nombre de tests bout en bout avec contrôle du diff, des tests projet, de la mesure et du retour arrière. Inclure des témoins efficaces et plusieurs répétitions dans les deux bras, puis publier des traces expurgées et l’ensemble des scores par campagne.

## GS-08 · P2 · Le catalogue manque trois familles demandées

**Preuve et impact.** Le catalogue sous `plugins/greenskill/skills/greenskill-analyser/regles/` couvre notamment CPU, fuites d’écouteurs, HTTP, E/S et fragments HTML. Il ne contient pas de fiche avec preuve pour le SQL inefficace, les ressources web trop lourdes ou les caches sans borne. `docs/sources.md:39–42,75–76` décrit plusieurs de ces sujets. Une piste hors catalogue est possible, mais la correction ordinaire l’écarte. [Sources](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/docs/sources.md#L39-L42) · [Catalogue](https://github.com/Tibxla/greenskill/tree/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-analyser/regles)

**Reproduction.** Comparer les trois familles à l’inventaire des 33 fiches et à celui des 12 évaluations.

**Correction et acceptation.** Après les blocages de remise, ajouter une famille seulement avec scénario positif et témoin négatif. Préserver transactions et ordre pour le SQL, qualité et conditions de chargement côté Web, invalidation et limites mémoire pour les caches. Garder un statut de conseil jusqu’à mesure.

## GS-09 · P2 · La preuve par défaut lance des opérations évitables

**Preuve et impact.** `skills/greenskill-analyser/SKILL.md:23–26` demande toutes les fiches du langage. `skills/greenskill-corriger/SKILL.md:36–48,58–60` répète les tests par constat. `mesurer.py:303–331` sonde et double le traçage E/S pour toutes les ressources dès que disponible. À sept répétitions, cela représente 14 passages tracés supplémentaires par version. [Analyseur](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-analyser/SKILL.md#L21-L31) · [Banc](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py#L303-L331)

**Reproduction.** Compter les fiches consultables et les passages planifiés par une comparaison CPU à sept répétitions, puis suivre les tests projet pour deux constats successifs.

**Correction et acceptation.** Préfiltrer les fiches candidates par langage et signal. Mesurer la métrique principale et rendre le relevé des autres métriques configurable sans réduire la couverture de la campagne complète. Utiliser des tests ciblés entre corrections et une suite complète aux points de contrôle, en préservant les garanties de régression. Comparer les lectures, appels, jetons et temps avant/après sur le même scénario.

## GS-10 · P3 · La documentation mêle seuil interne, prérequis et exigences officielles

**Preuve et impact.** `docs/methode.md:102–107` attribue au défi un seuil chiffré qui relève de `scripts/verifier-goal.sh:54–60`. `README.md:32` annonce Python 3.9 ou ultérieur pour le banc, puis cite CPython 3.14 pour le corpus. Le cas `corpus/python/py-vidage-tampon-par-ligne/{avant,apres}.py:1` utilise `hashlib.file_digest`, indisponible en 3.10. Le manifeste est à `0.1.0` et le tag `v1.0.0` n’existait pas au relevé, ce qui concerne le plan de finition interne. [Méthode](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/docs/methode.md#L102-L107) · [Vérificateur](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/scripts/verifier-goal.sh#L54-L60)

**Reproduction.** Lire l’énoncé officiel et le vérificateur, puis exécuter les programmes du cas de vidage de tampon avec Python 3.10. Les deux échouent à l’import. Contrôler le manifeste et le tag avant la publication.

**Correction et acceptation.** Préciser le minimum du superviseur Linux et les versions nécessaires pour les campagnes et leurs cas. Indiquer clairement les surfaces Claude prises en charge. Qualifier le seuil de règle interne et vérifier la concordance du manifeste, du tag et des preuves de la version de remise.
