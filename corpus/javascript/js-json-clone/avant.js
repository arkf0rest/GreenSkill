const base = { id: 1, tags: ["a", "b", "c"], lignes: Array.from({ length: 200 }, (_, i) => ({ i, nom: "x" + i, prix: i * 1.5 })) };
let total = 0;
for (let k = 0; k < 3000; k++) {
  const c = JSON.parse(JSON.stringify(base));
  total += c.lignes.length + c.tags.length;
}
console.log(total);
