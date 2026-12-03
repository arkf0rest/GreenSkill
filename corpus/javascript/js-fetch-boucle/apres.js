let appels = 0;
const fetchBiens = async ids => { appels++; await null; return ids.map(id => ({ id, prix: (id * 13) % 97 })); };
(async () => {
  const ids = Array.from({ length: 1500 }, (_, i) => i);
  const biens = await fetchBiens(ids);
  console.log(biens.reduce((s, b) => s + b.prix, 0));
  console.error(`METRIQUE appels_api=${appels}`);
})();
