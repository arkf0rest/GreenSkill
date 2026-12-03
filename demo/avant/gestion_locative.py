#!/usr/bin/env python3
"""Relevé annuel des impayés d'un gestionnaire locatif (version d'origine).

    python3 demo/avant/gestion_locative.py --db /tmp/greenskill_demo.db --sortie /tmp/avant
"""
import argparse
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from service_indices import APPELS, IRL_REFERENCE, indice_irl  # noqa: E402


def loyer_revise(loyer_cts, annee):
    indice = indice_irl(annee)
    return round(loyer_cts * IRL_REFERENCE / indice)


def releve(conn, dossier):
    agences_actives = [row["id"] for row in conn.execute("SELECT * FROM agence WHERE active = 1")]
    lignes = ""
    debiteurs = []
    total_du = 0
    for bail in conn.execute("SELECT * FROM bail ORDER BY id").fetchall():
        bien = conn.execute("SELECT * FROM bien WHERE id = ?", (bail["bien_id"],)).fetchone()
        if bien["agence_id"] not in agences_actives:
            continue
        locataire = conn.execute("SELECT * FROM locataire WHERE id = ?", (bail["locataire_id"],)).fetchone()
        paye = 0
        for p in conn.execute("SELECT * FROM paiement WHERE bail_id = ?", (bail["id"],)).fetchall():
            paye += p["montant_cts"]
        du_annuel = 12 * (loyer_revise(bail["loyer_cts"], bail["annee_revision"]) + bail["charges_cts"])
        reste = du_annuel - paye
        cp = re.compile(r"\b\d{5}\b").search(bien["adresse"]).group()
        lignes += f"{bail['id']};{locataire['nom']};{cp};{du_annuel};{paye};{reste}\n"
        with open(os.path.join(dossier, "journal.log"), "a") as journal:
            journal.write(f"bail {bail['id']} traité\n")
        if reste > 0:
            debiteurs.append({"bail": bail["id"], "nom": locataire["nom"], "reste": reste})
            debiteurs = sorted(debiteurs, key=lambda d: (-d["reste"], d["bail"]))
        total_du += reste
    with open(os.path.join(dossier, "releve.csv"), "w") as f:
        f.write("bail;locataire;cp;du_cts;paye_cts;reste_cts\n" + lignes)
    synthese = {"total_reste_cts": total_du, "top10": json.loads(json.dumps(debiteurs[:10]))}
    with open(os.path.join(dossier, "synthese.json"), "w") as f:
        json.dump(synthese, f, ensure_ascii=False, indent=1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="/tmp/greenskill_demo.db")
    p.add_argument("--sortie", default="/tmp/greenskill_avant")
    a = p.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    for f in ("journal.log",):
        if os.path.exists(os.path.join(a.sortie, f)):
            os.remove(os.path.join(a.sortie, f))
    conn = sqlite3.connect(a.db)
    conn.row_factory = sqlite3.Row
    n = [0]
    conn.set_trace_callback(lambda sql: n.__setitem__(0, n[0] + 1))
    releve(conn, a.sortie)
    print(f"requetes_sql={n[0]} appels_api={APPELS['n']}", file=sys.stderr)


if __name__ == "__main__":
    main()
