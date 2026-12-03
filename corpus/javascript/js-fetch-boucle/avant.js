let appels = 0;
const fetchBien = async id => { appels++; await null; return { id, prix: (id * 13) % 97 }; };
(async () => {
  let total = 0;
  for (let id = 0; id < 1500; id++) {
    total += (await fetchBien(id)).prix;
  }
  console.log(total);
  console.error(`METRIQUE appels_api=${appels}`);
})();
