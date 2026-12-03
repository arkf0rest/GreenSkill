#!/usr/bin/env python3
"""GreenSkill - mesure avant/après d'une correction d'éco-conception.

Lance deux commandes (version avant / version après) plusieurs fois, chacune dans un
processus neuf, et compare : temps réel, temps CPU, pic mémoire (RSS) et, si la machine
l'expose (Linux + Intel/AMD RAPL lisible), l'énergie consommée par le processeur.

Usage :
    python3 greenmesure.py --avant "python3 avant.py" --apres "python3 apres.py" [-n 5] [--json]
                           [--markdown rapport.md]

Sans dépendance externe. Les chiffres sont des médianes sur n exécutions (après 1 exécution
de chauffe). L'énergie RAPL mesure tout le processeur : fermer les autres programmes.
"""
import argparse
import glob
import json
import os
import shlex
import statistics
import subprocess
import sys
import time

try:
    import resource  # Unix uniquement
except ImportError:  # Windows
    resource = None


def lire_rapl():
    """Énergie cumulée du paquet CPU en microjoules, ou None si indisponible."""
    total, trouve = 0, False
    for f in glob.glob("/sys/class/powercap/intel-rapl:*/energy_uj"):
        if f.count(":") != 1:  # paquets seulement, pas les sous-domaines
            continue
        try:
            with open(f) as h:
                total += int(h.read().strip())
                trouve = True
        except (OSError, ValueError):
            pass
    return total if trouve else None


def executer(cmd):
    """Exécute la commande une fois ; renvoie un dict de mesures."""
    e0 = lire_rapl()
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd if os.name == "nt" else shlex.split(cmd),
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if resource is not None and hasattr(os, "wait4"):
        _, statut, ru = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(statut) if hasattr(os, "waitstatus_to_exitcode") else statut
        cpu = ru.ru_utime + ru.ru_stime
        rss_ko = ru.ru_maxrss / (1024 if sys.platform == "darwin" else 1)  # macOS : octets
    else:
        proc.wait()
        cpu, rss_ko = None, None
    duree = time.perf_counter() - t0
    e1 = lire_rapl()
    erreur = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
    if proc.returncode != 0:
        raise SystemExit(f"[greenmesure] « {cmd} » a échoué (code {proc.returncode}) :\n{erreur}")
    energie = (e1 - e0) / 1e6 if e0 is not None and e1 is not None and e1 >= e0 else None
    return {"temps_s": duree, "cpu_s": cpu, "rss_mo": rss_ko / 1024 if rss_ko else None, "energie_j": energie}


def mesurer(cmd, n):
    executer(cmd)  # chauffe (cache disque, JIT, imports)
    runs = [executer(cmd) for _ in range(n)]
    res = {}
    for k in runs[0]:
        vals = [r[k] for r in runs if r[k] is not None]
        res[k] = statistics.median(vals) if vals else None
    return res


def variation(a, b):
    if a in (None, 0) or b is None:
        return "n/d"
    return f"{(b - a) / a * 100:+.0f} %"


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="GreenSkill : mesure avant/après")
    p.add_argument("--avant", required=True, help="commande de la version d'origine")
    p.add_argument("--apres", required=True, help="commande de la version corrigée")
    p.add_argument("-n", type=int, default=5, help="nombre d'exécutions mesurées (médiane)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--markdown", help="écrire aussi le tableau dans ce fichier")
    a = p.parse_args()

    av, ap = mesurer(a.avant, a.n), mesurer(a.apres, a.n)
    if a.json:
        json.dump({"avant": av, "apres": ap, "n": a.n}, sys.stdout, indent=2)
        print()
        return
    libelles = [("temps_s", "Temps réel (s)", "{:.3f}"), ("cpu_s", "Temps CPU (s)", "{:.3f}"),
                ("rss_mo", "Pic mémoire (Mo)", "{:.1f}"), ("energie_j", "Énergie CPU RAPL (J)", "{:.2f}")]
    lignes = [f"Mesure GreenSkill : médiane de {a.n} exécutions (+1 de chauffe)", "",
              "| Indicateur | Avant | Après | Variation |", "|---|---|---|---|"]
    for k, lib, fmt in libelles:
        f = lambda v: fmt.format(v) if v is not None else "n/d"
        lignes.append(f"| {lib} | {f(av[k])} | {f(ap[k])} | {variation(av[k], ap[k])} |")
    if av["energie_j"] is None:
        lignes += ["", "Énergie : RAPL non disponible ici (machine virtuelle, Mac, Windows ou droits). "
                   "Le temps CPU reste le meilleur indicateur de l'énergie consommée par le code."]
    texte = "\n".join(lignes)
    print(texte)
    if a.markdown:
        with open(a.markdown, "w", encoding="utf-8") as f:
            f.write(texte + "\n")


if __name__ == "__main__":
    main()
