import _ from "lodash";

export async function chargerBiens(ids, favoris) {
  const biens = [];
  for (const id of ids) {
    const b = await fetch(`/api/biens/${id}`).then(r => r.json());
    if (favoris.includes(b.id)) b.favori = true;
    biens.push(b);
  }
  const liste = document.getElementById("liste");
  biens.forEach(b => {
    liste.innerHTML += `<li><img src="${b.photo}"> ${b.nom}</li>`;
  });
  setInterval(() => fetch("/api/notifications"), 2000);
  return JSON.parse(JSON.stringify(biens));
}
