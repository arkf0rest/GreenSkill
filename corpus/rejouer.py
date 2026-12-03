#!/usr/bin/env python3
"""Rejoue le corpus GreenSkill : chaque cas a un programme `avant` et un programme `apres`.

    python3 corpus/rejouer.py [--langage python] [--cas py-n-plus-1] [-n 3] [--json corpus/resultats.json]
                              [--markdown corpus/RESULTATS.md]

Pour chaque cas : exécute avant et après (ordre alterné, 1 chauffe + n mesures), vérifie que
la sortie standard est IDENTIQUE, lit les lignes `METRIQUE nom=valeur` écrites sur stderr
(requêtes, appels, ouvertures, mémoire…), mesure le temps (médiane) et publie toutes les séries.

Un cas dont l'interpréteur est absent est « non exécuté », jamais compté comme réussi.
Code de sortie 1 si une sortie diffère, ou si un cas `gain_attendu: fort` ne montre ni
amélioration de sa métrique principale ni gain de temps d'au moins 20 %.
"""
import argparse
import glob
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
METRIQUE = re.compile(r"^METRIQUE (\w+)=(-?\d+(?:\.\d+)?)\s*$", re.M)
COMMANDES = {"python": lambda f: [sys.executable, f], "javascript": lambda f: ["node", f],
             "java": lambda f: ["java", f], "php": lambda f: ["php", f]}
BINAIRES = {"python": sys.executable, "javascript": "node", "java": "java", "php": "php"}
ENV_JAVA = {"JAVA_TOOL_OPTIONS": ""}  # silence le message « Picked up JAVA_TOOL_OPTIONS » ; la sortie standard reste comparée telle quelle


def executer(lang, fichier):
    env = dict(os.environ)
    if lang == "java":
        env.update(ENV_JAVA)
    t0 = time.perf_counter()
    r = subprocess.run(COMMANDES[lang](fichier), capture_output=True, text=True, env=env, timeout=120,
                       stdin=subprocess.DEVNULL)
    duree = time.perf_counter() - t0
    if r.returncode != 0:
        raise RuntimeError(f"{fichier} a échoué ({r.returncode}) :\n{r.stderr[-800:]}")
    metriques = {k: float(v) for k, v in METRIQUE.findall(r.stderr)}
    return {"stdout": r.stdout, "temps_s": duree, "metriques": metriques}


def rejouer(dossier, lang, n):
    cas = json.load(open(os.path.join(dossier, "cas.json"), encoding="utf-8"))
    ext = {"python": "py", "javascript": "js", "java": "java", "php": "php"}[lang]
    avant, apres = (os.path.join(dossier, f"{v}.{ext}") for v in ("avant", "apres"))
    executer(lang, avant), executer(lang, apres)  # chauffe
    series = {"avant": [], "apres": []}
    ordre = []
    for i in range(n):
        for v, f in (("avant", avant), ("apres", apres)) if i % 2 == 0 else (("apres", apres), ("avant", avant)):
            series[v].append(executer(lang, f))
            ordre.append(v)
    identiques = all(series["avant"][i]["stdout"] == series["apres"][j]["stdout"]
                     for i in range(n) for j in range(n))
    med = lambda v: statistics.median(r["temps_s"] for r in series[v])
    metriques = {}
    for nom in series["avant"][0]["metriques"]:
        metriques[nom] = (series["avant"][-1]["metriques"][nom], series["apres"][-1]["metriques"].get(nom))
    t_av, t_ap = med("avant"), med("apres")
    gain_temps = (1 - t_ap / t_av) if t_av else 0
    principale = cas["metrique_principale"]
    gain_metrique = None
    if principale in metriques and metriques[principale][0]:
        gain_metrique = 1 - metriques[principale][1] / metriques[principale][0]
    ok_gain = (gain_temps >= 0.20) or (gain_metrique is not None and gain_metrique > 0)
    statut = "ok" if identiques else "SORTIES DIFFÉRENTES"
    if identiques and cas["gain_attendu"] == "fort" and not ok_gain:
        statut = "GAIN ABSENT"
    return {"cas": cas, "statut": statut, "sorties_identiques": identiques, "ordre": ordre,
            "temps_median_s": {"avant": t_av, "apres": t_ap}, "gain_temps": gain_temps,
            "metriques": {k: {"avant": a, "apres": b} for k, (a, b) in metriques.items()},
            "series_temps_s": {v: [r["temps_s"] for r in series[v]] for v in series}}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser()
    p.add_argument("--langage", choices=list(COMMANDES))
    p.add_argument("--cas", help="identifiant d'un cas")
    p.add_argument("-n", type=int, default=3)
    p.add_argument("--json")
    p.add_argument("--markdown")
    a = p.parse_args()

    resultats, absents = [], []
    for d in sorted(glob.glob(os.path.join(ICI, "*", "*", "cas.json"))):
        dossier = os.path.dirname(d)
        lang = os.path.basename(os.path.dirname(dossier))
        if (a.langage and lang != a.langage) or (a.cas and os.path.basename(dossier) != a.cas):
            continue
        if shutil.which(BINAIRES[lang]) is None:
            absents.append((os.path.basename(dossier), lang))
            continue
        try:
            resultats.append(rejouer(dossier, lang, a.n))
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            print(f"✗ {os.path.basename(dossier)} : {e}", file=sys.stderr)
            resultats.append({"cas": json.load(open(d, encoding="utf-8")), "statut": "ERREUR", "sorties_identiques": False,
                              "temps_median_s": {"avant": 0, "apres": 0}, "gain_temps": 0, "metriques": {},
                              "series_temps_s": {}, "ordre": []})

    fmt = lambda x: f"{x:g}"
    lignes = ["| Cas | Langage | Sorties identiques | Métrique (avant → après) | Temps (avant → après) | Statut |",
              "|---|---|---|---|---|---|"]
    for r in resultats:
        c = r["cas"]
        m = r["metriques"].get(c["metrique_principale"])
        mt = f"{c['metrique_principale']} : {fmt(m['avant'])} → {fmt(m['apres'])}" if m else "—"
        lignes.append(f"| `{c['id']}` | {c['langage']} | {'oui' if r['sorties_identiques'] else '**non**'} | {mt} | "
                      f"{r['temps_median_s']['avant']:.3f} s → {r['temps_median_s']['apres']:.3f} s "
                      f"({-r['gain_temps'] * 100:+.0f} %) | {r['statut']} |")
    for cid, lang in absents:
        lignes.append(f"| `{cid}` | {lang} | — | — | — | non exécuté ({BINAIRES[lang]} absent) |")
    total = len(resultats)
    ok = sum(1 for r in resultats if r["statut"] == "ok")
    ident = sum(1 for r in resultats if r["sorties_identiques"])
    entete = [f"Corpus GreenSkill : {total} cas exécutés, {ident} avec sorties identiques, {ok} sans réserve, "
              f"{len(absents)} non exécutés. Médiane de {a.n} exécutions par version, ordre alterné.", ""]
    texte = "\n".join(entete + lignes)
    print(texte)
    if a.markdown:
        with open(a.markdown, "w", encoding="utf-8") as f:
            f.write("# Résultats du corpus\n\n" + texte + "\n\nTemps mesurés sur un conteneur partagé : à lire comme des ordres "
                    "de grandeur ; les compteurs (requêtes, appels, ouvertures, mémoire) sont déterministes.\n")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"provenance": {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "python": platform.python_version(),
                                      "systeme": platform.platform()}, "n": a.n, "resultats": resultats,
                       "non_executes": absents}, f, ensure_ascii=False, indent=1)
    sys.exit(0 if all(r["statut"] in ("ok",) or (r["sorties_identiques"] and r["cas"]["gain_attendu"] != "fort")
                      for r in resultats) else 1)


if __name__ == "__main__":
    main()
