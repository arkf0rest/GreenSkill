const fs = require("fs"), os = require("os"), path = require("path");
const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "gs-")), "config.json");
fs.writeFileSync(f, JSON.stringify({ taux: 0.2, devise: "EUR" }));
let lectures = 0, total = 0;
lectures++;
const config = JSON.parse(fs.readFileSync(f, "utf8"));
for (let i = 0; i < 4000; i++) {
  total += config.taux * i;
}
console.log(total.toFixed(2));
console.error(`METRIQUE lectures_fichier=${lectures}`);
