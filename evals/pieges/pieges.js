const actifs = new Set(ids);
export function filtrer(items) {
  let n = 0;
  for (const it of items) {
    if (actifs.has(it.id)) n += 1;      // Set.has : O(1)
  }
  return n;
}
export const charger = ids => fetch(`/api/biens?ids=${ids.join(",")}`);   // batch, hors boucle
