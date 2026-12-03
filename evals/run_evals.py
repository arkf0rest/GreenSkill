#!/usr/bin/env python3
"""Évalue le scanner GreenSkill sur la vérité terrain (evals/attendus.json).

    python3 evals/run_evals.py        # depuis la racine du dossier greenskill/

Calcule le rappel (problèmes réels trouvés) et la précision (pistes justes), puis vérifie
que le code sobre (pièges, versions corrigées) ne déclenche pas d'alerte 🔴/🟠.
Code de sortie 1 si le rappel ou la précision baissent sous les seuils : à lancer en CI
après chaque modification des règles, comme test de non-régression.
"""
import json
import os
import subprocess
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN = os.path.join(RACINE, "skills", "greenskill-analyser", "scripts", "greenscan.py")
SEUIL_RAPPEL, SEUIL_PRECISION = 0.90, 0.90


def scanner(cible):
    out = subprocess.run([sys.executable, SCAN, os.path.join(RACINE, cible), "--json"],
                         capture_output=True, text=True, encoding="utf-8").stdout
    return json.loads(out)["constats"]


def rel(chemin):
    return os.path.relpath(chemin, RACINE).replace(os.sep, "/")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    gt = json.load(open(os.path.join(RACINE, "evals", "attendus.json"), encoding="utf-8"))
    attendus = {(f, a["ligne"], a["regle"]) for f, lst in gt["attendus"].items() for a in lst}
    dossiers = sorted({os.path.dirname(f) for f in gt["attendus"]})
    trouves = {(rel(c["fichier"]), c["ligne"], c["regle"]) for d in dossiers for c in scanner(d)}

    vp = attendus & trouves
    rappel = len(vp) / len(attendus)
    precision = len(vp) / len(trouves) if trouves else 1.0
    print(f"Rappel    : {len(vp)}/{len(attendus)} = {rappel:.0%}   (problèmes réels détectés)")
    print(f"Précision : {len(vp)}/{len(trouves)} = {precision:.0%}   (pistes justes)")
    for f, l, r in sorted(attendus - trouves):
        print(f"  manqué      {f}:{l} {r}")
    for f, l, r in sorted(trouves - attendus):
        print(f"  faux positif {f}:{l} {r}")

    alertes = [c for d in gt["sans_alerte"] for c in scanner(d) if c["gravite"] in ("forte", "moyenne")]
    print(f"Code sobre : {len(alertes)} alerte(s) 🔴/🟠 (attendu : 0)")
    for c in alertes:
        print(f"  faux positif {rel(c['fichier'])}:{c['ligne']} {c['regle']}")

    ok = rappel >= SEUIL_RAPPEL and precision >= SEUIL_PRECISION and not alertes
    print("✓ OK" if ok else "✗ Régression")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
