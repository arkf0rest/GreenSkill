import os, sys, tempfile
d = tempfile.mkdtemp()
chemin = os.path.join(d, "journal.log")
ouvertures = 0
for i in range(3000):
    with open(chemin, "a") as f:
        ouvertures += 1
        f.write(f"ligne {i}\n")
print(os.path.getsize(chemin))
print(f"METRIQUE ouvertures_fichier={ouvertures}", file=sys.stderr)
