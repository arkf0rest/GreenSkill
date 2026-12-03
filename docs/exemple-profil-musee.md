# Exemple de profil GreenSkill : site statique de musée (HTML / CSS / JS)

**Exemple seulement.** Rien n'est imposé à l'équipe : elle choisit sa stack. Si elle fait un site statique,
ce fichier montre ce que `profil_projet.py` produit et comment le compléter. Pour l'utiliser : copier le
contenu dans `skills/greenskill-analyser/references/projet.md` (ou laisser le script le générer, puis compléter).

Généré par `python3 skills/greenskill-analyser/scripts/profil_projet.py <racine>` sur un mini-site de
test (1 page, 1 CSS, 1 JS, 1 image), puis complété à la main.

## Stack détectée
- Langages : JavaScript, HTML, CSS. Pas de manifeste, pas de base de données, pas d'ORM.
- Fiches à charger : `references/front-web.md` (et `references/javascript-typescript.md` si du JS métier).
  `references/sql-orm.md` n'est utile que si un backend est ajouté.

## Idiomes à privilégier (site de musée)
- **Images** : formats modernes (WebP/AVIF), `width`/`height`, `loading="lazy"` hors écran initial, `srcset`
  pour la taille réelle affichée. Les salles et œuvres sont le principal poste d'octets transférés.
- **Vidéo / audio** : pas de lecture automatique, `preload="none"`, miniature d'abord.
- **Listes d'œuvres** : construire le HTML en une fois (`map().join('')` ou `DocumentFragment`), jamais
  `innerHTML +=` dans une boucle ; paginer ou charger par salle plutôt que tout le catalogue.
- **Données** : un JSON par salle plutôt qu'un fichier unique de tout le musée ; `Cache-Control` long avec
  nom de fichier versionné pour les ressources stables.
- **JS** : pas de framework si une page statique suffit ; pas de `setInterval` qui interroge un serveur.
- **Polices** : une ou deux, `font-display: swap`, ou polices système.

## Contrôles automatiques utiles
`python3 skills/greenskill-analyser/scripts/greenscan.py <site> --fail-on forte`. Sur le mini-site de test,
le scanner signale 2 pistes : `innerHTML +=` dans une boucle (🟠) et `<img>` sans `loading="lazy"` (🟢).

## À compléter par l'équipe
- **Écrans critiques** : accueil, liste des salles, page d'une œuvre.
- **Volumes réalistes** : nombre de salles, d'œuvres, poids moyen d'une image.
- **Conventions** : arborescence, outil de build s'il y en a un.
- **Faux positifs connus** : à marquer `greenskill: ignore` dans le code.
- **Hors périmètre** : bibliothèques tierces copiées dans le dépôt.
