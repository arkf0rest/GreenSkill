const a = Array.from({ length: 8000 }, (_, i) => i * 2);
const b = Array.from({ length: 8000 }, (_, i) => i * 3);
const bs = new Set(b);
const res = a.filter(x => bs.has(x));
console.log(res.length, res.reduce((s, x) => s + x, 0));
