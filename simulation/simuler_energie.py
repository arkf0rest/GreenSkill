#!/usr/bin/env python3
"""SIMULATION d'énergie avant/après — PAS une mesure RAPL.

    python3 simulation/simuler_energie.py            # écrit simulation/ENERGIE_SIMULEE.md et .json

Entrées MESURÉES (déjà dans le dépôt) : temps CPU / temps médian et compteurs (requêtes SQL,
appels API, accès fichiers) de demo/RAPPORT.md et corpus/resultats.json.
Entrées SUPPOSÉES : le modèle de puissance de simulation/hypotheses.json.

Formule (par scénario et par version) :
    E_cpu    = P_cpu × t_cpu
    E_ram    = P_ram_par_Go × mémoire_Go × t_mur
    E_distant = N_sql × c_sql + N_api × c_api + N_fichier × c_fichier
    E_total  = E_cpu + E_ram + E_distant          (joules ; 1 mWh = 3,6 J)

Toute valeur produite ici est étiquetée « SIMULÉ ». Si une mesure RAPL réelle existe
(demo/mesure_carbone.py sur un PC Linux), elle remplace ces chiffres.
"""
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
ETIQUETTE = "SIMULÉ — estimation par modèle, pas une mesure RAPL"

# Entrées mesurées de la démo (source : demo/RAPPORT.md et docs/RAPPORT_AVANT_APRES.md, lignes 1 à 4).
DEMO = {
    "id": "demo-gestion-locative",
    "titre": "Démo gestion locative, 1 relevé de 3 000 baux",
    "source": "demo/RAPPORT.md",
    "avant": {"t_cpu_s": 0.83, "t_mur_s": 5.59, "requetes_sql": 7556, "appels_api": 2277, "acces_fichier": 2277},
    "apres": {"t_cpu_s": 0.06, "t_mur_s": 0.07, "requetes_sql": 1, "appels_api": 4, "acces_fichier": 1},
}
COMPTEURS = {"requetes_sql": "requetes_sql", "appels_api": "appels_api",
             "lectures_fichier": "acces_fichier", "ouvertures_fichier": "acces_fichier"}


def charger_hypotheses(chemin=os.path.join(ICI, "hypotheses.json")):
    with open(chemin, encoding="utf-8") as f:
        brut = json.load(f)
    return {k: v["valeur"] for k, v in brut.items() if isinstance(v, dict) and "valeur" in v}, brut


def scenarios_corpus():
    with open(os.path.join(RACINE, "corpus", "resultats.json"), encoding="utf-8") as f:
        donnees = json.load(f)
    for r in donnees["resultats"]:
        if r.get("statut") != "ok":
            continue
        sc = {"id": r["cas"]["id"], "titre": r["cas"]["titre"], "source": "corpus/resultats.json"}
        for v in ("avant", "apres"):
            t = r["temps_median_s"][v]  # temps réel médian, utilisé comme temps CPU (programme mono-thread, sans attente)
            e = {"t_cpu_s": t, "t_mur_s": t, "requetes_sql": 0, "appels_api": 0, "acces_fichier": 0}
            for m, cle in COMPTEURS.items():
                if m in r.get("metriques", {}):
                    e[cle] += r["metriques"][m][v]
            sc[v] = e
        yield sc


def energie(e, h, facteur=1.0):
    cpu = h["puissance_cpu_w"] * facteur * e["t_cpu_s"]
    ram = h["puissance_ram_w_par_go"] * facteur * h["memoire_residente_go"] * e["t_mur_s"]
    distant = facteur * (e["requetes_sql"] * h["cout_requete_sql_j"] + e["appels_api"] * h["cout_appel_api_j"]
                         + e["acces_fichier"] * h["cout_acces_fichier_j"])
    return {"cpu_j": cpu, "ram_j": ram, "distant_j": distant, "total_j": cpu + ram + distant}


def simuler(h):
    sortie = []
    for sc in [DEMO, *scenarios_corpus()]:
        res = {"id": sc["id"], "titre": sc["titre"], "source_mesures": sc["source"], "etiquette": ETIQUETTE,
               "entrees_mesurees": {"avant": sc["avant"], "apres": sc["apres"]}}
        for v in ("avant", "apres"):
            res[v] = energie(sc[v], h)
            res[v]["fourchette_total_j"] = [energie(sc[v], h, h_f)["total_j"] for h_f in (FOURCHETTE["basse"], FOURCHETTE["haute"])]
            res[v]["co2e_mg"] = res[v]["total_j"] / 3.6e6 * h["intensite_carbone_g_par_kwh"] * 1000
        a, b = res["avant"]["total_j"], res["apres"]["total_j"]
        res["variation"] = (b - a) / a if a else None
        # Cas le plus défavorable : « avant » avec les hypothèses basses, « après » avec les hautes.
        a_bas, b_haut = res["avant"]["fourchette_total_j"][0], res["apres"]["fourchette_total_j"][1]
        res["variation_defavorable"] = (b_haut - a_bas) / a_bas if a_bas else None
        sortie.append(res)
    return sortie


def pct(x):
    return f"{x*100:+.1f} %".replace(".", ",").replace("-", "−")


def fr(x, nd=3):
    if abs(x) >= 1000:
        nd = 0
    elif abs(x) < 0.01 and x:
        return f"{x:.2e}".replace(".", ",")
    return f"{x:,.{nd}f}".replace(",", " ").replace(".", ",")


def markdown(res, h, brut):
    L = [f"# ⚠️ Énergie SIMULÉE avant/après (pas une mesure)", "",
         f"> **{ETIQUETTE}.** Tous les chiffres d'énergie et de CO₂ de cette page sont calculés par un modèle "
         "à partir des compteurs et des temps **mesurés** du dépôt, avec des hypothèses de puissance **choisies par "
         "nous**. Ce ne sont pas des relevés de compteur (RAPL, wattmètre). Une mesure RAPL réelle les remplace.", "",
         "Généré par `python3 simulation/simuler_energie.py` à partir de `simulation/hypotheses.json`.", "",
         "## Formule", "", "```",
         "E_cpu     = P_cpu × t_cpu",
         "E_ram     = P_ram/Go × mémoire_Go × t_mur",
         "E_distant = N_sql × c_sql + N_api × c_api + N_fichier × c_fichier",
         "E_total   = E_cpu + E_ram + E_distant        (1 mWh = 3,6 J)", "```", "",
         "## Hypothèses (SIMULÉES, modifiables dans `hypotheses.json`)", "",
         "| Paramètre | Valeur | Justification |", "|---|---|---|"]
    for k, v in brut.items():
        if isinstance(v, dict) and "valeur" in v:
            L.append(f"| `{k}` | {v['valeur']} | {v['justification']} |")
    L += [f"| fourchette | ×{FOURCHETTE['basse']} à ×{FOURCHETTE['haute']} | {brut['fourchette']['justification']} |", "",
          "## Résultats SIMULÉS", "",
          "| Scénario | Énergie avant (SIMULÉ) | Énergie après (SIMULÉ) | Variation (SIMULÉ) | Variation, cas défavorable (SIMULÉ) | Fourchette avant / après (SIMULÉ) | Part distante avant |",
          "|---|---|---|---|---|---|---|"]
    for r in res:
        a, b = r["avant"], r["apres"]
        part = a["distant_j"] / a["total_j"] if a["total_j"] else 0
        L.append(f"| `{r['id']}` | {fr(a['total_j'])} J | {fr(b['total_j'])} J | {pct(r['variation'])} | {pct(r['variation_defavorable'])} | "
                 f"{fr(a['fourchette_total_j'][0])}–{fr(a['fourchette_total_j'][1])} J / "
                 f"{fr(b['fourchette_total_j'][0])}–{fr(b['fourchette_total_j'][1])} J | {part*100:.0f} % |")
    d = res[0]
    L += ["", "## Démo en détail (SIMULÉ)", "",
          "| Poste (SIMULÉ) | Avant | Après |", "|---|---|---|"]
    for k, nom in (("cpu_j", "Processeur"), ("ram_j", "Mémoire vive"), ("distant_j", "Serveurs distants + réseau"), ("total_j", "**Total**")):
        L.append(f"| {nom} | {fr(d['avant'][k])} J ({fr(d['avant'][k]/3.6)} mWh) | {fr(d['apres'][k])} J ({fr(d['apres'][k]/3.6)} mWh) |")
    L.append(f"| CO₂e | {fr(d['avant']['co2e_mg'])} mg | {fr(d['apres']['co2e_mg'])} mg |")
    L += ["", "## Ce qu'il faut dire au jury", "",
          "- **C'est une simulation.** Les entrées (temps, requêtes, appels) sont mesurées ; la conversion en joules repose "
          "sur les hypothèses ci-dessus, que nous assumons et qui sont modifiables.",
          "- **Pourquoi elle complète CodeCarbon** (`demo/RESULTATS_ENERGIE.md`, estimation lui aussi) : CodeCarbon ne voit "
          "que la machine locale ; la simulation ajoute un coût supposé pour le serveur de base, l'API et le réseau.",
          "- **Ce qui est robuste :** les gains qui viennent des compteurs mesurés (requêtes, appels distants, "
          "concaténation O(n²)). La colonne « cas défavorable » compare un « avant » calculé avec les hypothèses basses "
          "(×0,5) à un « après » calculé avec les hautes (×2) : ces gains y restent nets (démo −98,9 %).",
          "- **Ce qui ne l'est pas sans mesure :** les gains qui ne viennent que du temps CPU (−6 à −63 %) s'inversent "
          "dans ce cas défavorable. En pratique avant et après tournent sur la même machine, donc ce cas est très "
          "pessimiste ; mais seule une mesure RAPL permettrait d'affirmer ces gains en joules.",
          "- **Valeurs absolues fragiles :** Sur les micro-cas du corpus, une partie du temps est le "
          "démarrage de l'interpréteur, compté des deux côtés.",
          "- **Non compté :** fabrication du matériel, navigateur (cas `js-dom-innerhtml`), refroidissement du centre de données.",
          "", f"_{ETIQUETTE}._", ""]
    return "\n".join(L)


FOURCHETTE = {"basse": 0.5, "haute": 2.0}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    h, brut = charger_hypotheses()
    FOURCHETTE.update({k: brut["fourchette"][k] for k in ("basse", "haute")})
    res = simuler(h)
    with open(os.path.join(ICI, "ENERGIE_SIMULEE.json"), "w", encoding="utf-8") as f:
        json.dump({"etiquette": ETIQUETTE, "hypotheses": brut, "resultats": res}, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ICI, "ENERGIE_SIMULEE.md"), "w", encoding="utf-8") as f:
        f.write(markdown(res, h, brut))
    d = res[0]
    print(f"[{ETIQUETTE}] démo : {fr(d['avant']['total_j'])} J → {fr(d['apres']['total_j'])} J "
          f"({pct(d['variation'])}) ; {len(res)} scénarios écrits dans simulation/ENERGIE_SIMULEE.md")


if __name__ == "__main__":
    main()
