#!/usr/bin/env python3
"""GreenSkill - mesure avant/après d'une correction d'éco-conception.

Lance deux commandes (version avant / version après) plusieurs fois, chacune dans un
processus neuf, en ALTERNANT l'ordre (A,B puis B,A…) pour neutraliser les effets de
position, et compare : temps réel, temps CPU, pic mémoire (RSS) et, si la machine l'expose
(Linux + RAPL lisible), l'énergie consommée par le processeur.

Usage :
    python3 greenmesure.py --avant "python3 avant.py" --apres "python3 apres.py"
                           [-n 5] [--json series.json] [--markdown rapport.md]
                           [--timeout 120] [--memoire-max 2048] [--fichier-max 512]

Sécurité (les commandes exécutent du code du projet : ne les lancer qu'avec l'accord de
l'utilisateur) :
  - environnement minimal : seules PATH, HOME, LANG, LC_*, TMP*, SYSTEMROOT, PYTHON* et
    JAVA_HOME sont transmises ; jetons, mots de passe et variables de proxy sont retirés ;
  - durée bornée (--timeout), et sous Unix : mémoire (--memoire-max), taille des fichiers
    écrits (--fichier-max), nombre de processus ; sortie standard ignorée, erreurs tronquées ;
  - pas de shell : la commande est découpée en arguments (shlex), sans redirection ni pipe ;
  - nombre de répétitions borné (1 à 50).
Ce n'est pas un bac à sable complet : l'accès aux fichiers et au réseau reste celui de
l'utilisateur. Pour du code non fiable, lancer la mesure dans un conteneur.

Sans dépendance externe. Les chiffres sont des médianes ; --json publie toutes les séries.
"""
import argparse
import glob
import json
import os
import platform
import re
import shlex
import statistics
import subprocess
import sys
import threading
import time

try:
    import resource  # Unix uniquement
except ImportError:  # Windows
    resource = None

ENV_AUTORISE = re.compile(r"^(PATH|HOME|USER|LANG|LC_\w+|TZ|TMP|TEMP|TMPDIR|SYSTEMROOT|WINDIR|COMSPEC|PATHEXT|"
                          r"PYTHONPATH|PYTHONHASHSEED|PYTHONIOENCODING|VIRTUAL_ENV|JAVA_HOME|NODE_PATH)$", re.I)
MAX_STDERR = 4000


def env_minimal():
    return {k: v for k, v in os.environ.items() if ENV_AUTORISE.match(k)}


def lire_rapl():
    """Énergie cumulée des paquets CPU en microjoules, ou None si indisponible."""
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


def limites(memoire_mo, fichier_mo):
    """Fonction exécutée dans le processus enfant (Unix) pour borner ses ressources."""
    def appliquer():
        if resource is None:
            return
        for lim, val in ((getattr(resource, "RLIMIT_AS", None), memoire_mo * 1024 * 1024),
                         (getattr(resource, "RLIMIT_FSIZE", None), fichier_mo * 1024 * 1024),
                         (getattr(resource, "RLIMIT_NPROC", None), 256)):
            if lim is None:
                continue
            try:
                resource.setrlimit(lim, (val, val))
            except (ValueError, OSError):
                pass
    return appliquer


def decouper(cmd):
    args = shlex.split(cmd, posix=(os.name != "nt"))
    if not args:
        raise SystemExit("[greenmesure] commande vide")
    interdits = [a for a in args if a in ("|", "||", "&&", ";", ">", ">>", "<", "&")]
    if interdits:
        raise SystemExit(f"[greenmesure] opérateurs de shell refusés dans « {cmd} » : {' '.join(interdits)}")
    return args


def executer(args, a):
    """Exécute la commande une fois ; renvoie un dict de mesures (rusage propre à ce processus)."""
    e0 = lire_rapl()
    t0 = time.perf_counter()
    proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                            env=env_minimal(),
                            preexec_fn=limites(a.memoire_max, a.fichier_max) if os.name != "nt" else None)
    erreurs = []
    lecteur = threading.Thread(target=lambda: erreurs.append(proc.stderr.read()[-MAX_STDERR:]), daemon=True)
    lecteur.start()
    cpu = rss = None
    if hasattr(os, "wait4"):
        while True:
            pid, statut, ru = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            if time.perf_counter() - t0 > a.timeout:
                proc.kill()
                os.wait4(proc.pid, 0)
                raise SystemExit(f"[greenmesure] délai de {a.timeout} s dépassé pour « {' '.join(args)} »")
            time.sleep(0.002)
        code = os.waitstatus_to_exitcode(statut) if hasattr(os, "waitstatus_to_exitcode") else statut
        proc.returncode = code
        cpu = ru.ru_utime + ru.ru_stime
        rss = ru.ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)  # macOS : octets
    else:
        try:
            proc.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            raise SystemExit(f"[greenmesure] délai de {a.timeout} s dépassé pour « {' '.join(args)} »")
    duree = time.perf_counter() - t0
    e1 = lire_rapl()
    lecteur.join(timeout=5)
    if proc.returncode != 0:
        err = erreurs[0].decode(errors="replace") if erreurs else ""
        raise SystemExit(f"[greenmesure] « {' '.join(args)} » a échoué (code {proc.returncode}) :\n{err}")
    energie = (e1 - e0) / 1e6 if e0 is not None and e1 is not None and e1 >= e0 else None
    return {"temps_s": duree, "cpu_s": cpu, "rss_mo": rss, "energie_j": energie}


def mediane(series, k):
    vals = [r[k] for r in series if r[k] is not None]
    return statistics.median(vals) if vals else None


def ecart(series, k):
    vals = [r[k] for r in series if r[k] is not None]
    return statistics.stdev(vals) if len(vals) > 1 else None


def variation(a, b):
    if a in (None, 0) or b is None:
        return "n/d"
    return f"{(b - a) / a * 100:+.0f} %"


def commit_git():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              timeout=5).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="GreenSkill : mesure avant/après (voir l'en-tête pour la sécurité)")
    p.add_argument("--avant", required=True, help="commande de la version d'origine (sans shell)")
    p.add_argument("--apres", required=True, help="commande de la version corrigée (sans shell)")
    p.add_argument("-n", type=int, default=5, help="exécutions mesurées par version, 1 à 50 (médiane)")
    p.add_argument("--timeout", type=float, default=120, help="durée max d'une exécution (s)")
    p.add_argument("--memoire-max", type=int, default=2048, help="mémoire virtuelle max par exécution (Mo, Unix)")
    p.add_argument("--fichier-max", type=int, default=512, help="taille max d'un fichier écrit (Mo, Unix)")
    p.add_argument("--json", nargs="?", const="-", help="séries brutes en JSON (fichier, ou stdout sans valeur)")
    p.add_argument("--markdown", help="écrire aussi le tableau dans ce fichier")
    a = p.parse_args()
    if not 1 <= a.n <= 50:
        raise SystemExit("[greenmesure] -n doit être entre 1 et 50")
    cmds = {"avant": decouper(a.avant), "apres": decouper(a.apres)}

    for v in ("avant", "apres"):  # chauffe (cache disque, imports), non comptée
        executer(cmds[v], a)
    series = {"avant": [], "apres": []}
    ordre = []
    for i in range(a.n):
        paire = ("avant", "apres") if i % 2 == 0 else ("apres", "avant")  # contrebalancement
        for v in paire:
            r = executer(cmds[v], a)
            r["rang"] = len(ordre)
            series[v].append(r)
            ordre.append(v)
    resume = {v: {k: mediane(series[v], k) for k in ("temps_s", "cpu_s", "rss_mo", "energie_j")} for v in series}
    disp = {v: {k: ecart(series[v], k) for k in ("temps_s", "cpu_s")} for v in series}

    resultat = {
        "outil": "greenmesure", "n": a.n, "ordre": ordre, "commandes": {v: cmds[v] for v in cmds},
        "series": series, "medianes": resume, "ecarts_types": disp,
        "provenance": {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "python": platform.python_version(),
                       "systeme": platform.platform(), "processeur": platform.processor() or platform.machine(),
                       "commit": commit_git(), "rapl": lire_rapl() is not None},
        "limites": {"timeout_s": a.timeout, "memoire_max_mo": a.memoire_max, "fichier_max_mo": a.fichier_max,
                    "environnement": "minimal"},
    }
    if a.json:
        texte_json = json.dumps(resultat, ensure_ascii=False, indent=1)
        if a.json == "-":
            print(texte_json)
            return
        with open(a.json, "w", encoding="utf-8") as f:
            f.write(texte_json + "\n")

    av, ap = resume["avant"], resume["apres"]
    fmt = lambda v, f: f.format(v) if v is not None else "n/d"
    sd = lambda v, k: f" ± {disp[v][k]:.3f}" if disp[v][k] is not None else ""
    lignes = [f"Mesure GreenSkill : médiane de {a.n} exécutions par version, ordre alterné (+1 chauffe chacune)", "",
              "| Indicateur | Avant | Après | Variation |", "|---|---|---|---|",
              f"| Temps réel (s) | {fmt(av['temps_s'], '{:.3f}')}{sd('avant', 'temps_s')} | "
              f"{fmt(ap['temps_s'], '{:.3f}')}{sd('apres', 'temps_s')} | {variation(av['temps_s'], ap['temps_s'])} |",
              f"| Temps CPU (s) | {fmt(av['cpu_s'], '{:.3f}')}{sd('avant', 'cpu_s')} | "
              f"{fmt(ap['cpu_s'], '{:.3f}')}{sd('apres', 'cpu_s')} | {variation(av['cpu_s'], ap['cpu_s'])} |",
              f"| Pic mémoire (Mo) | {fmt(av['rss_mo'], '{:.1f}')} | {fmt(ap['rss_mo'], '{:.1f}')} | "
              f"{variation(av['rss_mo'], ap['rss_mo'])} |",
              f"| Énergie CPU RAPL (J) | {fmt(av['energie_j'], '{:.2f}')} | {fmt(ap['energie_j'], '{:.2f}')} | "
              f"{variation(av['energie_j'], ap['energie_j'])} |"]
    if av["energie_j"] is None:
        lignes += ["", "Énergie : RAPL non disponible ici (machine virtuelle, Mac, Windows ou droits). "
                   "Le temps CPU reste le meilleur indicateur de l'énergie consommée par le code."]
    if a.json and a.json != "-":
        lignes += ["", f"Séries brutes, ordre et provenance : {a.json}"]
    texte = "\n".join(lignes)
    print(texte)
    if a.markdown:
        with open(a.markdown, "w", encoding="utf-8") as f:
            f.write(texte + "\n")


if __name__ == "__main__":
    main()
