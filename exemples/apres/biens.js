// import _ from "lodash";  // supprimé : non utilisé dans ce module (≈70 Ko min. de moins dans le bundle)

const LOT_REQUETES = 10; // requêtes simultanées max : évite de saturer le serveur

export async function chargerBiens(ids, favoris) {
  const setFavoris = new Set(favoris);                     // O(1) par test au lieu de O(m)
  const biens = [];
  // Idéal : un endpoint batch (GET /api/biens?ids=1,2,3) → 1 requête au lieu de n.
  // À défaut : parallélisme borné, ordre des résultats conservé.
  for (let i = 0; i < ids.length; i += LOT_REQUETES) {
    const lot = await Promise.all(
      ids.slice(i, i + LOT_REQUETES).map(id => fetch(`/api/biens/${id}`).then(r => r.json())) // greenskill: ignore (en attente de GET /api/biens?ids=)
    );
    for (const b of lot) {
      if (setFavoris.has(b.id)) b.favori = true;
      biens.push(b);
    }
  }
  const liste = document.getElementById("liste");
  // Une seule écriture DOM au lieu d'un re-parsing + reflow par bien
  liste.innerHTML += biens
    .map(b => `<li><img src="${b.photo}" loading="lazy" width="160" height="120"> ${b.nom}</li>`)
    .join("");
  setInterval(() => fetch("/api/notifications"), 2000);   // à valider : voir rapport (SSE / backoff)
  return structuredClone(biens);                          // à valider : voir rapport (dates)
}
