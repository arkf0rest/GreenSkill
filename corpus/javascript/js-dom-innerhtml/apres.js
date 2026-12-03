let ecritures = 0, octets_parses = 0;
const liste = { _h: "", get innerHTML() { return this._h; }, set innerHTML(v) { ecritures++; octets_parses += v.length; this._h = v; } };
const items = [];
for (let i = 0; i < 1500; i++) {
  items.push(`<li>bien ${i}</li>`);
}
liste.innerHTML = items.join("");
console.log(liste.innerHTML.length);
console.error(`METRIQUE ecritures_dom=${ecritures}`);
console.error(`METRIQUE octets_reanalyses=${octets_parses}`);
