# Checklist « le dépôt du sujet existe »

Cases à cocher dans l'ordre. Rien n'est imposé : adapter à la stack choisie par l'équipe.

- [ ] **Installer** le skill dans le dépôt : plugin (`/plugin install greenskill@greenskill`) ou copie de `skills/` dans `.claude/skills/`.
- [ ] **Profil** : `python3 .claude/skills/greenskill-analyser/scripts/profil_projet.py . --ecrire .claude/skills/greenskill-analyser/references/projet.md`, puis compléter « À compléter » (écrans critiques, volumes). Pour un site statique, partir de `docs/exemple-profil-musee.md`.
- [ ] **Garde-fou CI** : copier `ci/greenskill.yml` (ou `ci/greenskill-statique.yml` + `ci/budget_statique.py` pour un site statique) dans `.github/workflows/`.
- [ ] **Première analyse** : `/greenskill-analyser . --rapport` ; garder le rapport (preuve pour le jury).
- [ ] **Corriger** les 🔴 puis les 🟠 « sûrs » ; une PR par correction, avec le tableau avant/après de `/greenskill-mesurer`.
- [ ] **Mesurer** : au moins 2 corrections chiffrées (requêtes, temps CPU, poids de page). Noter les limites (machine, échantillon).
- [ ] **Poids de page** (site web) : images en WebP/AVIF avec `width`/`height` et `loading="lazy"`, JS minimal, pas de police inutile ; `python3 ci/budget_statique.py <site>` vert.
- [ ] **Avant la présentation** : relire `docs/PRESENTATION.md`, remplacer les chiffres de la démo par ceux du vrai projet (garder la démo comme secours).
- [ ] **Honnêteté** : écrire ce qui n'est pas mesuré (énergie estimée, jeu de test petit). Le jury le voit de toute façon.

Si le sujet n'est pas le musée, rien ne change : le skill couvre JS/TS, Python, PHP, C#, Java, SQL et le front web.
