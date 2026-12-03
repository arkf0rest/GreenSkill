#!/usr/bin/env python3
"""Crée la base SQLite de démonstration d'un gestionnaire locatif (données fictives, déterministes).

    python3 demo/preparer_donnees.py [--db /tmp/gestion.db] [--baux 3000]

12 agences (dont 3 fermées), un bien et un locataire par bail, 12 paiements par bail.
Montants en centimes (entiers) pour que les calculs soient exacts et comparables.
"""
import argparse
import os
import random
import sqlite3

VILLES = [("75011", "Paris"), ("93430", "Villetaneuse"), ("69003", "Lyon"), ("33000", "Bordeaux"),
          ("59000", "Lille"), ("13001", "Marseille"), ("31000", "Toulouse"), ("44000", "Nantes")]
NOMS = ["Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand", "Leroy", "Moreau"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="/tmp/greenskill_demo.db")
    p.add_argument("--baux", type=int, default=3000)
    a = p.parse_args()
    if os.path.exists(a.db):
        os.remove(a.db)
    rnd = random.Random(2026)
    db = sqlite3.connect(a.db)
    db.executescript("""
        CREATE TABLE agence (id INTEGER PRIMARY KEY, nom TEXT, active INTEGER);
        CREATE TABLE bien (id INTEGER PRIMARY KEY, agence_id INTEGER, adresse TEXT, surface REAL,
                           description TEXT, photo BLOB);
        CREATE TABLE locataire (id INTEGER PRIMARY KEY, nom TEXT, email TEXT, notes TEXT);
        CREATE TABLE bail (id INTEGER PRIMARY KEY, bien_id INTEGER, locataire_id INTEGER,
                           loyer_cts INTEGER, charges_cts INTEGER, annee_revision INTEGER);
        CREATE TABLE paiement (id INTEGER PRIMARY KEY, bail_id INTEGER, mois TEXT, montant_cts INTEGER);
        CREATE INDEX ix_paiement_bail ON paiement(bail_id);
        CREATE INDEX ix_bail_bien ON bail(bien_id);
    """)
    db.executemany("INSERT INTO agence VALUES (?, ?, ?)",
                   [(i, f"Agence {i}", 0 if i in (3, 7, 11) else 1) for i in range(12)])
    biens, locs, baux, paiements = [], [], [], []
    for i in range(a.baux):
        cp, ville = rnd.choice(VILLES)
        biens.append((i, rnd.randrange(12), f"{rnd.randint(1, 120)} rue des Lilas {cp} {ville}",
                      rnd.uniform(15, 140), "Bel appartement lumineux. " * 40, b"\x00" * 2048))
        locs.append((i, f"{rnd.choice(NOMS)} {i}", f"locataire{i}@exemple.fr", "RAS " * 50))
        loyer = rnd.randint(450, 1800) * 100
        baux.append((i, i, i, loyer, rnd.randint(30, 150) * 100, rnd.choice([2022, 2023, 2024, 2025])))
        for m in range(1, 13):
            paye = loyer if rnd.random() > 0.08 else rnd.randint(0, loyer)
            paiements.append((i, f"2026-{m:02d}", paye))
    db.executemany("INSERT INTO bien VALUES (?, ?, ?, ?, ?, ?)", biens)
    db.executemany("INSERT INTO locataire VALUES (?, ?, ?, ?)", locs)
    db.executemany("INSERT INTO bail VALUES (?, ?, ?, ?, ?, ?)", baux)
    db.executemany("INSERT INTO paiement (bail_id, mois, montant_cts) VALUES (?, ?, ?)", paiements)
    db.commit()
    print(f"Base créée : {a.db} ({a.baux} baux, {len(paiements)} paiements)")


if __name__ == "__main__":
    main()
