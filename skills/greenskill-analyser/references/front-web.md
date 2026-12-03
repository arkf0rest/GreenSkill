# Front web : motifs énergivores

Côté navigateur, la consommation vient surtout des **octets transférés**, du **CPU du terminal**
(parsing JS, rendu) et de la **durée de vie du matériel** : un site lourd pousse à renouveler les appareils.
Référentiels utiles : RGESN (référentiel général d'écoconception de services numériques, Arcep/ARCOM),
les 115 bonnes pratiques Green IT, EcoIndex.

## FW1 🔴 Images
- Image affichée plus petite que sa taille réelle → redimensionner, `srcset`/`sizes`.
- Formats lourds (PNG photo, JPEG non compressé) → WebP/AVIF, compression.
- Images hors écran → `loading="lazy"` + `width`/`height` (évite les décalages de mise en page).
- Icônes en images → SVG ou police d'icônes réduite à ce qui est utilisé.
- Vidéo en lecture automatique / GIF animé → `preload="none"`, pas d'autoplay, vidéo courte compressée.

## FW2 🔴 JavaScript
- Bundle unique énorme → découpage par route (`import()` dynamique), tree shaking, minification.
- Bibliothèques lourdes pour un usage minime (jQuery pour 3 sélecteurs, moment.js) → natif.
- Scripts tiers (trackers, widgets, chat) → les limiter, chargement différé (`defer`, `async`).
- Pages statiques rendues entièrement en JS → HTML statique ou rendu serveur.

## FW3 🟠 CSS et polices
- Frameworks CSS entiers pour quelques classes → purge (Tailwind JIT, PurgeCSS).
- Polices : limiter familles et graisses, WOFF2, sous-ensemble de caractères, `font-display: swap`,
  ou police système.
- Animations en JS (`setInterval` qui change `top`/`left`) → CSS `transform`/`opacity`,
  respecter `prefers-reduced-motion`.

## FW4 🟠 Réseau et cache
- Pas d'en-têtes de cache sur les ressources statiques → `Cache-Control: max-age=31536000, immutable`
  + noms de fichiers versionnés.
- Pas de compression → gzip/Brotli côté serveur.
- API qui renvoie des objets complets alors que l'écran affiche 3 champs → réponse réduite, pagination,
  GraphQL/sélection de champs, `ETag`/`304`.
- Requêtes dupliquées (même ressource demandée par plusieurs composants) → cache client
  (React Query/SWR, store) et déduplication.
- Polling → SSE/WebSocket ou intervalle long, pause quand l'onglet est caché.

## FW5 🟠 DOM et rendu
- Manipulation DOM dans une boucle (lecture puis écriture alternées → « layout thrashing ») → regrouper
  lectures puis écritures, `requestAnimationFrame`.
- Listes de milliers d'éléments → pagination ou virtualisation.
- Écouteurs `scroll`/`resize` lourds → `IntersectionObserver`, `ResizeObserver`, `passive`, throttle.

## FW6 🟢 Sobriété fonctionnelle
L'éco-conception commence par la fonctionnalité : le gain le plus fort est souvent de ne pas faire.
Signaler (sans les supprimer) : carrousels automatiques, scroll infini sans fin, fonctionnalités jamais
utilisées, export généré à chaque affichage au lieu d'à la demande, mode sombre absent (gain sur OLED).
