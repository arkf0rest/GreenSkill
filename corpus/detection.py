#!/usr/bin/env python3
"""Le scanner voit-il le problème du corpus ? Rappel sur `avant`, fausses alertes sur `apres`.

    python3 corpus/detection.py        # code 1 si une fausse alerte apparaît sur un `apres`
"""
import glob, json, os, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__))
SCAN = os.path.join(ICI, "..", "skills", "greenskill-analyser", "scripts", "greenscan.py")
vus = tot = 0
manques, fausses = [], []
for cj in sorted(glob.glob(os.path.join(ICI, "*", "*", "cas.json"))):
    cas = json.load(open(cj, encoding="utf-8")); dossier = os.path.dirname(cj); regle = cas["regle_scanner"]
    if not regle:
        continue
    for v in ("avant", "apres"):
        f = glob.glob(os.path.join(dossier, v + ".*"))[0]
        sortie = json.loads(subprocess.run([sys.executable, SCAN, f, "--json"], capture_output=True, text=True).stdout)
        regles = {c["regle"] for c in sortie["constats"]}
        if v == "avant":
            tot += 1; vus += regle in regles
            if regle not in regles: manques.append(cas["id"])
        elif regle in regles:
            fausses.append(cas["id"])
print(f"Corpus : rappel {vus}/{tot} = {vus * 100 // max(tot, 1)} %, fausses alertes sur le code corrigé : {len(fausses)}")
for m in manques: print("  manqué    ", m)
for x in fausses: print("  fausse alerte", x)
sys.exit(1 if fausses else 0)
