# Audit technique indépendant de GreenSkill

> **Périmètre de ce dépôt d’archivage.** Cet audit porte sur `Tibxla/greenskill`. Le dépôt privé `arkf0rest/GreenSkill` a été identifié par le propriétaire après l’audit. Les constats, tests et scores ci-dessous concernent uniquement le dépôt et le commit audités.

**3 décembre 2026 · 65/100 · REQUIRES CRITICAL CORRECTIONS**

**46 contrôles** au total, dont 32 réussis, 4 échoués et 10 non vérifiés. Parmi les 33 paires du corpus, 26 ont produit des sorties identiques. Une a échoué sur le Python disponible et les six paires C# attendent un SDK compatible.

L’application au sujet national est attestée par une PR fusionnée. L’audit a toutefois reproduit la perte du cache actif lors d’une réparation de la même version. Le jury risque aussi de ne pas retrouver la commande courte présentée dans le README. Il manque, au commit audité, un essai d’installation vierge et le rapport qui relie le diagnostic de GreenSkill à la correction et à ses mesures sur l’application nationale.

## Périmètre et méthode

- Dépôt identifié par le README et sa référence au défi de Salvia Développement. Branche `main` figée au commit `108f1586d5b6f09855818423a5da7ba866319181`. La copie locale, obtenue par le connecteur après un échec du clonage direct, comprend les 235 blobs de l’arbre. Le SHA Git de chacun a été recalculé et correspond au dépôt. [Dépôt audité](https://github.com/Tibxla/greenskill/tree/108f1586d5b6f09855818423a5da7ba866319181) · [Énoncé officiel](https://www.nuitdelinfo.com/defis/01a21f23-42c9-7c60-89c8-11ec0c8b6ee4)
- Revue de l’arborescence, du plugin, des trois skills, des 33 fiches et paires associées, du banc et de ses tests, des évaluations et de la documentation. Pour Cockpit Namib, le périmètre couvre la PR GreenSkill nº 13 et le code fusionné du précache. Le test de régression a utilisé le code exact de `public/cache.js` avec un stockage simulé sous Node. Au dernier relevé, `public/cache.js` et `public/sw.js` avaient le même contenu sur le `main` de Cockpit Namib. [PR nationale](https://github.com/Tibxla/cockpit-namib/pull/13) · [Cache sur le dernier `main` relevé](https://github.com/Tibxla/cockpit-namib/blob/bfbec437cb823e76454e6fa800d2b6010589d942/public/cache.js#L42-L75)
- Windows avec CPython 3.10.11, Node 26.14.0 et Java 23.0.2. Claude Code, `strace`, un SDK .NET utilisable et l’accès à WSL ont manqué. Les résultats dynamiques sont ceux de la copie isolée et des moteurs disponibles. L’attribution individuelle des défauts à Claude reste indéterminée. Le journal mentionne des interventions de Claude, Codex et Tibxla. [Journal du projet](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/JOURNAL.md#L7-L34)

## Conformité au défi officiel

| Attendu officiel | Verdict | Éléments vérifiés |
|---|---|---|
| Un ou plusieurs skills Claude réutilisables | PASS, structure | Trois `SKILL.md` valides à l’inspection, un manifeste plugin et un marketplace, ressources embarquées et périmètre configurable. |
| Détecter et corriger des surconsommations CPU, mémoire, E/S et réseau | PARTIAL | La conception couvre les quatre ressources. Le corpus valide plusieurs transformations sur les entrées fournies. Le workflow du modèle et la fidélité des corrections en situation réelle restent partiellement établis. |
| Utiliser le skill sur le code de l’application nationale | PARTIAL | PR nº 13 fusionnée, mais piste hors catalogue, preuves locales absentes et régression vérifiée sur le code fusionné. |
| Invocation en langage naturel | PARTIAL | Description explicite, chaînage prévu et résultats rapportés par l’équipe. Rejeu du déclenchement et des trois étapes indisponible. |
| Invocation explicite | PARTIAL | La commande qualifiée découle du packaging et de la documentation Anthropic. Le README donne une commande courte dont la résolution en session vierge reste à démontrer. |

Ces cinq lignes viennent de l’énoncé. Les tests de portabilité, les seuils de preuve, les cas négatifs et la note ci-dessous relèvent du cahier d’audit ou du plan interne du dépôt. [Spécification des skills Anthropic](https://code.claude.com/docs/en/skills#choose-where-skills-load) · [Matrice détaillée](COMPLIANCE_MATRIX.md)

## Évaluation par domaine

| Domaine | Note | Déductions justifiées |
|---|---:|---|
| Conformité officielle | 20/30 | −4 pour l’invocation publiée non démontrée et l’absence de preuve vierge (GS-01), −6 pour la régression et la traçabilité nationale incomplète (GS-02, GS-03). |
| Détection et correction | 17/25 | −3 pour l’absence de décision explicite si le gain est nul ou négatif (GS-04), −3 pour les familles manquantes et l’étroitesse des tests négatifs (GS-08), −2 pour les évaluations qui jugent surtout le diagnostic (GS-07). |
| Mesures expérimentales | 13/20 | −3 pour l’absence de valeurs brutes et de provenance par campagne, −2 pour l’ordre fixe et la portée du seuil, −2 pour le coût de mesure et les compromis peu étudiés sur la cible (GS-06, GS-09). |
| Architecture, sécurité et fiabilité | 5/10 | −4 pour les limites de confiance, d’exécution et de confinement du banc, −1 pour la séparation insuffisante des commandes et du contenu analysé (GS-05). |
| Sobriété de GreenSkill | 6/10 | −2 pour le chargement de toutes les fiches du langage, −2 pour les métriques et suites de tests coûteuses par défaut (GS-09). |
| Documentation et présentation | 4/5 | −1 pour la confusion entre seuil interne et exigence du défi, et les indications de compatibilité à préciser (GS-10). |
| **Total interne** | **65/100** | **Barème demandé dans le cahier des charges.** |

## Architecture, fiabilité et sobriété

L’analyseur combine les consignes, les fiches et le jugement du modèle. Le correcteur relit les conditions d’application, préserve les changements préexistants et demande des tests avant et après. Le mesureur exécute deux programmes autonomes. Le banc Python utilise la bibliothèque standard, des dossiers de travail temporaires, un serveur HTTP de boucle locale et des sous-processus. Le catalogue est structuré et documente les cas où une correction serait contre-productive. L’analyse peut signaler une piste hors catalogue, mais le correcteur écarte explicitement ce type de constat. C’est précisément le statut attribué à la correction du précache dans la PR nº 13. [Analyseur, lignes 21–68](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-analyser/SKILL.md#L21-L68) · [Correcteur, lignes 15–27](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-corriger/SKILL.md#L15-L27) · [PR nº 13](https://github.com/Tibxla/cockpit-namib/pull/13)

Les trois corps d’instructions tiennent en 68, 81 et 92 lignes. Le catalogue pèse 60 863 octets. L’analyseur ne charge que les langues rencontrées, puis demande toutes les fiches de chaque langue. Le corpus et les résultats sont hors du dossier plugin. Les 54 fichiers d’évaluation y sont inclus, sans preuve qu’ils soient chargés pendant un usage courant. Avec `strace`, une mesure à sept répétitions lance 7 passages ordinaires et 14 passages tracés par version, en plus de la chauffe. Les mêmes suites de projet peuvent être rejouées deux fois pour chacun des constats. Aucun relevé de jetons, d’appels au modèle ou de temps du workflow complet ne figure dans les preuves examinées. [Banc, lignes 306–331](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py#L306-L331)

Revue défensive du code et des consignes. Les sous-processus utilisent des arguments séparés et un délai, mais le dossier temporaire et le serveur local ne constituent pas une isolation. Le mode réseau isolé est optionnel, l’environnement est conservé sauf variables proxy et les sorties écrites ne sont pas bornées en taille. Les consignes ne distinguent pas assez clairement les fichiers et commentaires du projet des instructions du plugin ni ne posent de vérification de confiance avant l’exécution des tests. La recherche de signatures communes de secrets n’a relevé aucune correspondance dans l’instantané. Elle ne couvre pas tous les formats de secret ni l’historique Git. [Banc, lignes 172–200 et 281–306](https://github.com/Tibxla/greenskill/blob/108f1586d5b6f09855818423a5da7ba866319181/plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py#L172-L200) · [Constats détaillés](ISSUES.md)

## Décision de remise

Le meilleur argument pour la démo est un exemple reproductible avec sortie identique et compteur précis. Le regroupement des requêtes Java passe de 24 à 1 sur le serveur factice de l’audit. Le catalogue gagne aussi en crédibilité en conservant le cas de concaténation Python qui a empiré sous le moteur de sa campagne et en publiant les hausses secondaires.

Avant la remise, valider l’installation et la commande qualifiée depuis un profil vierge, corriger la conservation du cache actif, puis publier le rapport national avec les scripts de mesure et les résultats du rejeu. Corriger ensuite la décision du correcteur en cas de gain absent et sécuriser les conditions de lancement des programmes. Le reste des améliorations peut suivre dans l’ordre proposé. [Résultats de tests](TEST_RESULTS.md) · [Mesures](BENCHMARK_RESULTS.md) · [Prompt de correction](CLAUDE_FIX_PROMPT.md)
