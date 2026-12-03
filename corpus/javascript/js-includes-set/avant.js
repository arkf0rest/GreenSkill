const a = Array.from({ length: 8000 }, (_, i) => i * 2);
const b = Array.from({ length: 8000 }, (_, i) => i * 3);
const res = a.filter(x => b.includes(x));
console.log(res.length, res.reduce((s, x) => s + x, 0));
