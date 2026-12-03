#!/usr/bin/env python3
"""Démo GreenSkill en une commande (Windows, Mac, Linux ; Python 3.8+, sans dépendance).

    python3 demo/lancer_demo.py

1. crée la base de démonstration (3 000 baux) ;
2. lance le scanner GreenSkill sur la version d'origine ;
3. exécute les deux versions et vérifie que leurs fichiers de sortie sont identiques ;
4. compte requêtes SQL et appels au service distant, puis mesure temps et mémoire.
"""
import filecmp
import os
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
PY = sys.executable


def etape(titre):
    print(f"\n=== {titre} " + "=" * max(0, 60 - len(titre)))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    tmp = tempfile.mkdtemp(prefix="greenskill_")
    db = os.path.join(tmp, "gestion.db")

    etape("1. Données de démonstration")
    subprocess.run([PY, os.path.join(ICI, "preparer_donnees.py"), "--db", db], check=True)

    etape("2. Scanner GreenSkill sur la version d'origine")
    subprocess.run([PY, os.path.join(RACINE, "skills", "greenskill-analyser", "scripts", "greenscan.py"),
                    os.path.join(ICI, "avant"), "--min-gravite", "moyenne"])

    etape("3. Exécution des deux versions")
    compteurs = {}
    for version in ("avant", "apres"):
        sortie = os.path.join(tmp, version)
        r = subprocess.run([PY, os.path.join(ICI, version, "gestion_locative.py"), "--db", db, "--sortie", sortie],
                           capture_output=True, text=True, check=True)
        compteurs[version] = r.stderr.strip()
        print(f"{version:>6} : {compteurs[version]}")
    identiques = all(filecmp.cmp(os.path.join(tmp, "avant", f), os.path.join(tmp, "apres", f), shallow=False)
                     for f in ("releve.csv", "journal.log", "synthese.json"))
    print(f"Fichiers produits identiques (relevé, journal, synthèse) : {'OUI' if identiques else 'NON'}")

    etape("4. Mesure (médiane de 3 exécutions)")
    cmd = lambda v: f'"{PY}" "{os.path.join(ICI, v, "gestion_locative.py")}" --db "{db}" --sortie "{os.path.join(tmp, v)}"'
    subprocess.run([PY, os.path.join(RACINE, "skills", "greenskill-mesurer", "scripts", "greenmesure.py"),
                    "--avant", cmd("avant"), "--apres", cmd("apres"), "-n", "3"])
    etape("5. Énergie et CO₂ estimés (CodeCarbon, optionnel)")
    try:
        import codecarbon  # noqa: F401
        subprocess.run([PY, os.path.join(ICI, "mesure_carbone.py"), "-n", "3", "--duree-min", "10"])
    except ImportError:
        print("CodeCarbon absent : `pip install codecarbon` puis relancer, ou voir demo/RESULTATS_ENERGIE.md")
    sys.exit(0 if identiques else 1)


if __name__ == "__main__":
    main()
