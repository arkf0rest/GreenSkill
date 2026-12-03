#!/usr/bin/env python3
"""Relevé annuel des impayés d'un gestionnaire locatif (version corrigée par GreenSkill).

    python3 demo/apres/gestion_locative.py --db /tmp/greenskill_demo.db --sortie /tmp/apres

Mêmes fichiers produits, octet pour octet, que demo/avant/gestion_locative.py.
"""
import argparse
import json
import os
import re
import sqlite3
import sys
from functools import lru_cache

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from service_indices import APPELS, IRL_REFERENCE, indice_irl  # noqa: E402

CODE_POSTAL = re.compile(r"\b\d{5}\b")  # [5] compilée une seule fois


@lru_cache(maxsize=None)  # [4] 1 appel au service par année (4 au lieu d'un par bail) ; l'IRL d'une année passée ne change plus
def indice_annee(annee):
    return indice_irl(annee)


def loyer_revise(loyer_cts, annee):
    return round(loyer_cts * IRL_REFERENCE / indice_annee(annee))


# [1][2][3] une seule requête : jointures au lieu de 3 requêtes par bail, filtre des agences actives
# et somme des paiements faits par la base, seulement les colonnes utiles (pas de description ni de photo).
REQUETE = """
    SELECT b.id, b.loyer_cts, b.charges_cts, b.annee_revision, bi.adresse, l.nom,
           COALESCE((SELECT SUM(p.montant_cts) FROM paiement p WHERE p.bail_id = b.id), 0) AS paye
    FROM bail b
    JOIN bien bi ON bi.id = b.bien_id
    JOIN agence a ON a.id = bi.agence_id AND a.active = 1
    JOIN locataire l ON l.id = b.locataire_id
    ORDER BY b.id
"""


def releve(conn, dossier):
    lignes, journal, debiteurs = [], [], []
    total_du = 0
    for bail_id, loyer, charges, annee, adresse, nom, paye in conn.execute(REQUETE):  # [8] curseur, pas de fetchall
        du_annuel = 12 * (loyer_revise(loyer, annee) + charges)
        reste = du_annuel - paye
        cp = CODE_POSTAL.search(adresse).group()
        lignes.append(f"{bail_id};{nom};{cp};{du_annuel};{paye};{reste}\n")
        journal.append(f"bail {bail_id} traité\n")
        if reste > 0:
            debiteurs.append({"bail": bail_id, "nom": nom, "reste": reste})
        total_du += reste
    with open(os.path.join(dossier, "journal.log"), "a") as f:  # [6] fichier ouvert une fois
        f.writelines(journal)
    with open(os.path.join(dossier, "releve.csv"), "w") as f:
        f.write("bail;locataire;cp;du_cts;paye_cts;reste_cts\n")
        f.writelines(lignes)
    debiteurs.sort(key=lambda d: (-d["reste"], d["bail"]))  # [7] un seul tri au lieu d'un par débiteur
    synthese = {"total_reste_cts": total_du, "top10": debiteurs[:10]}  # [9] pas de copie JSON inutile
    with open(os.path.join(dossier, "synthese.json"), "w") as f:
        json.dump(synthese, f, ensure_ascii=False, indent=1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="/tmp/greenskill_demo.db")
    p.add_argument("--sortie", default="/tmp/greenskill_apres")
    a = p.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    if os.path.exists(os.path.join(a.sortie, "journal.log")):
        os.remove(os.path.join(a.sortie, "journal.log"))
    conn = sqlite3.connect(a.db)
    n = [0]
    conn.set_trace_callback(lambda sql: n.__setitem__(0, n[0] + 1))
    releve(conn, a.sortie)
    print(f"requetes_sql={n[0]} appels_api={APPELS['n']}", file=sys.stderr)


if __name__ == "__main__":
    main()
