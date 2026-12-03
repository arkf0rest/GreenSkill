#!/usr/bin/env python3
"""Estimation de l'énergie et du CO₂ de la démo, avant/après, avec CodeCarbon.

    pip install codecarbon
    python3 demo/mesure_carbone.py [-n 5] [--pays FRA] [--markdown demo/RESULTATS_ENERGIE.md]

Exécute n relevés avec chaque version, dans ce processus, sous un OfflineEmissionsTracker
(pas d'appel réseau, mix électrique du pays choisi). CodeCarbon lit les compteurs RAPL quand
la machine les expose (Linux sur matériel réel) et sinon ESTIME la puissance à partir de la
charge CPU et d'un TDP de référence : ce sont des ordres de grandeur, pas des mesures au wattmètre.
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import tempfile
import time
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)  # paramètres dépréciés selon les versions de CodeCarbon

ICI = os.path.dirname(os.path.abspath(__file__))


def charger(version):
    spec = importlib.util.spec_from_file_location(f"gestion_{version}", os.path.join(ICI, version, "gestion_locative.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def mesurer(version, db, sortie, n, pays, duree_min):
    import sqlite3
    from codecarbon import OfflineEmissionsTracker
    module = charger(version)
    tracker = OfflineEmissionsTracker(country_iso_code=pays, measure_power_secs=1, save_to_file=False,
                                      log_level="error", tracking_mode="process")
    tracker.start()
    t0 = time.perf_counter()
    faits = 0
    while faits < n or time.perf_counter() - t0 < duree_min:  # assez long pour que l'échantillonnage (1 s) soit fiable
        faits += 1
        os.makedirs(sortie, exist_ok=True)
        journal = os.path.join(sortie, "journal.log")
        if os.path.exists(journal):
            os.remove(journal)
        conn = sqlite3.connect(db)
        if version == "avant":
            conn.row_factory = sqlite3.Row
        module.releve(conn, sortie)
        conn.close()
    duree = time.perf_counter() - t0
    tracker.stop()
    d = tracker.final_emissions_data
    n = faits
    return {"n": n, "duree_s": duree / n, "energie_mwh": d.energy_consumed * 1e6 / n, "cpu_mwh": d.cpu_energy * 1e6 / n,
            "ram_mwh": d.ram_energy * 1e6 / n, "co2_mg": d.emissions * 1e6 / n,
            "cpu": d.cpu_model, "intensite": d.emissions / d.energy_consumed * 1000 if d.energy_consumed else None}


def fmt(v, nd=2):
    return f"{v:,.{nd}f}".replace(",", " ").replace(".", ",")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser()
    p.add_argument("-n", type=int, default=5, help="relevés exécutés par version")
    p.add_argument("--duree-min", type=float, default=20, help="durée minimale de mesure par version (s)")
    p.add_argument("--pays", default="FRA", help="code ISO du mix électrique (FRA, DEU, USA…)")
    p.add_argument("--markdown", help="écrire le tableau dans ce fichier")
    a = p.parse_args()
    try:
        import codecarbon  # noqa: F401
    except ImportError:
        sys.exit("CodeCarbon n'est pas installé : pip install codecarbon")

    tmp = tempfile.mkdtemp(prefix="greenskill_co2_")
    db = os.path.join(tmp, "gestion.db")
    subprocess.run([sys.executable, os.path.join(ICI, "preparer_donnees.py"), "--db", db], check=True,
                   stdout=subprocess.DEVNULL)
    res = {v: mesurer(v, db, os.path.join(tmp, v), a.n, a.pays, a.duree_min) for v in ("avant", "apres")}
    av, ap = res["avant"], res["apres"]
    var = lambda k: f"−{(1 - ap[k] / av[k]) * 100:.1f} %".replace(".", ",") if av[k] else "n/d"
    an = lambda r, k: r[k] * 365
    lignes = [
        f"Estimation CodeCarbon {__import__('codecarbon').__version__} · mix électrique : {a.pays}"
        + (f" ({av['intensite']:.0f} gCO₂e/kWh)" if av["intensite"] else "")
        + f" · relevés mesurés : {av['n']} avant, {ap['n']} après · CPU : {av['cpu']}", "",
        "| Par relevé (3 000 baux) | Avant | Après | Variation |", "|---|---|---|---|",
        f"| Durée (s) | {fmt(av['duree_s'], 3)} | {fmt(ap['duree_s'], 3)} | {var('duree_s')} |",
        f"| Énergie totale (mWh) | {fmt(av['energie_mwh'], 3)} | {fmt(ap['energie_mwh'], 3)} | {var('energie_mwh')} |",
        f"| dont processeur (mWh) | {fmt(av['cpu_mwh'], 3)} | {fmt(ap['cpu_mwh'], 3)} | {var('cpu_mwh')} |",
        f"| dont mémoire vive (mWh) | {fmt(av['ram_mwh'], 3)} | {fmt(ap['ram_mwh'], 3)} | {var('ram_mwh')} |",
        f"| CO₂e (mg) | {fmt(av['co2_mg'], 3)} | {fmt(ap['co2_mg'], 3)} | {var('co2_mg')} |",
        f"| Extrapolation : 1 relevé par nuit pendant 1 an (Wh) | {fmt(an(av, 'energie_mwh') / 1000, 2)} | {fmt(an(ap, 'energie_mwh') / 1000, 3)} | {var('energie_mwh')} |",
        "", "Ce sont des **estimations** : sans compteur RAPL, CodeCarbon calcule la puissance du processeur à partir "
        "de sa charge et d'un TDP de référence, et celle de la mémoire à partir de sa taille. L'énergie du serveur "
        "distant simulé (2 ms d'attente par appel, 2 277 appels avant contre 4 après) n'est pas comptée ici.",
    ]
    texte = "\n".join(lignes)
    print(texte)
    if a.markdown:
        with open(a.markdown, "w", encoding="utf-8") as f:
            f.write("# Énergie et CO₂ de la démo (CodeCarbon)\n\n" + texte + "\n")


if __name__ == "__main__":
    main()
