# JavaScript / TypeScript : motifs énergivores

## JS1 🔴 `await` d'un appel réseau dans une boucle
**Détection** : `for (...) { await fetch(...) }`, `for...of` + `await axios`, `await` + requête ORM
(Prisma, Sequelize, TypeORM) dans une boucle.
**Pourquoi** : n allers-retours séquentiels ; latence et connexions × n.
```js
// Avant
for (const id of ids) {
  const u = await fetch(`/api/users/${id}`).then(r => r.json());
  users.push(u);
}
// Après (1) : endpoint batch si l'API le permet
const users = await fetch(`/api/users?ids=${ids.join(",")}`).then(r => r.json());
// Après (2) : à défaut, en parallèle mais borné (pas 10 000 requêtes simultanées)
const users = [];
for (let i = 0; i < ids.length; i += 10) {
  users.push(...await Promise.all(ids.slice(i, i + 10).map(id => fetch(`/api/users/${id}`).then(r => r.json()))));
}
```
ORM : `prisma.user.findMany({ where: { id: { in: ids } } })`, `include` au lieu d'un `findUnique` par élément.

## JS2 🟠 Recherche linéaire dans une boucle
**Détection** : `.includes`, `.indexOf`, `.find`, `.some`, `.filter` sur un tableau à l'intérieur d'un
`map`/`forEach`/`for`.
```js
// Avant : O(n·m)
const actifs = commandes.filter(c => clientsActifs.includes(c.clientId));
// Après : O(n+m)
const setActifs = new Set(clientsActifs);
const actifs = commandes.filter(c => setActifs.has(c.clientId));
```
Idem : `arr.find(x => x.id === id)` répété → construire une `Map` une fois.

## JS3 🟠 Chaînage de passes sur gros tableaux
`arr.map(...).filter(...).map(...)` alloue un tableau intermédiaire par étape. Sur de gros volumes,
une seule boucle ou `reduce`. Sur petits tableaux : 🟢, préférer la lisibilité.

## JS4 🟠 Concaténation en boucle / construction de DOM
```js
// Avant : reflow à chaque itération
for (const item of items) list.innerHTML += `<li>${item}</li>`;
// Après : une seule écriture DOM
list.innerHTML = items.map(i => `<li>${escapeHtml(i)}</li>`).join("");
// ou DocumentFragment + appendChild
```

## JS5 🟠 Lecture de fichier synchrone ou intégrale (Node)
`fs.readFileSync` dans un handler HTTP bloque la boucle d'événements. Gros fichier lu en entier →
`fs.createReadStream` / `readline`. Fichier de config relu à chaque requête → lire une fois au démarrage.

## JS6 🟠 Polling
`setInterval(() => fetch("/status"), 1000)` → SSE/WebSocket, ou intervalle long avec backoff,
et arrêter quand l'onglet est caché (`document.visibilityState`).

## JS7 🟠 Fuites : écouteurs et timers non nettoyés
`addEventListener`/`setInterval`/abonnements dans un composant sans nettoyage.
React : retourner une fonction de nettoyage dans `useEffect`. Angular : `takeUntilDestroyed`/`async` pipe.
Vue : `onUnmounted`.

## JS8 🟠 Re-rendus inutiles (React / Vue)
- objet/fonction recréé à chaque rendu passé en prop → `useMemo`/`useCallback` *seulement* si
  l'enfant est mémoïsé ou si le calcul est coûteux ;
- calcul coûteux dans le corps du composant → `useMemo` ;
- longues listes → virtualisation (`react-window`, `vue-virtual-scroller`) ;
- `key={index}` sur liste réordonnable → clé stable.
- `useEffect` sans tableau de dépendances qui déclenche un fetch → boucle de requêtes.

## JS9 🟠 Événements à haute fréquence
`scroll`, `resize`, `input` qui déclenchent calcul ou requête à chaque événement →
`debounce`/`throttle`, `IntersectionObserver` au lieu d'écouter `scroll`, `{ passive: true }`.

## JS10 🟠 Regex / objets coûteux recréés
`new RegExp(...)`, `new Intl.NumberFormat(...)`, `JSON.parse(JSON.stringify(x))` (clonage) dans une
boucle → créer une fois hors boucle ; `structuredClone` ou copie ciblée.

## JS11 🟠 Dépendances lourdes
`import _ from "lodash"` (tout le paquet) → `import debounce from "lodash/debounce"` ou natif ;
`moment` → `Intl`/`date-fns`/`dayjs`. Importer à la demande (`import()` dynamique) le code
des écrans rarement visités.

## JS12 🟢 Divers
- `array.length` recalculé : négligeable, ne pas signaler.
- `forEach` + `async` : ne fait pas ce qu'on croit (pas d'attente) ; corriger pour la justesse.
- `console.log` massifs en production → supprimer ou niveau de log.
