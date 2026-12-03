import os, sys, tempfile, tracemalloc
d = tempfile.mkdtemp()
chemin = os.path.join(d, "gros.txt")
with open(chemin, "w") as f:
    for i in range(150000):
        f.write(f"ligne numero {i} avec un peu de texte\n")
tracemalloc.start()
with open(chemin) as f:
    total = sum(len(l) for l in f.readlines())
pic = tracemalloc.get_traced_memory()[1]
print(total)
print(f"METRIQUE pic_memoire_ko={pic // 1024}", file=sys.stderr)
