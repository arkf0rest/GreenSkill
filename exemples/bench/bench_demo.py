#!/usr/bin/env python3
"""Démo de mesure GreenSkill : trois corrections, chiffrées.

    python3 bench_demo.py                 # tableau : requêtes SQL, temps, mémoire, résultat identique ?
    python3 bench_demo.py --version avant # charge complète, version d'origine (pour greenmesure.py)
    python3 bench_demo.py --version apres # charge complète, version corrigée

Base SQLite en mémoire : 300 locataires, 3 000 baux, 10 quittances par bail.
"""
import argparse
import sqlite3
import time
import tracemalloc

NB_LOCATAIRES, NB_BAUX, QUITTANCES_PAR_BAIL = 300, 3000, 10


def creer_base():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE locataire (id INTEGER PRIMARY KEY, nom TEXT);
        CREATE TABLE bail (id INTEGER PRIMARY KEY, locataire_id INTEGER, bien_id INTEGER, loyer REAL);
        CREATE TABLE quittance (id INTEGER PRIMARY KEY, bail_id INTEGER, montant REAL);
        CREATE INDEX ix_q_bail ON quittance(bail_id);
    """)
    db.executemany("INSERT INTO locataire VALUES (?, ?)", [(i, f"Locataire {i}") for i in range(NB_LOCATAIRES)])
    db.executemany("INSERT INTO bail VALUES (?, ?, ?, ?)",
                   [(i, i % NB_LOCATAIRES, i, 500 + i % 700) for i in range(NB_BAUX)])
    db.executemany("INSERT INTO quittance (bail_id, montant) VALUES (?, ?)",
                   [(b, 500.0) for b in range(NB_BAUX) for _ in range(QUITTANCES_PAR_BAIL)])
    return db


# --- Cas 1 : N+1 -------------------------------------------------------------
def rapport_avant(db):
    lignes = []
    for bail_id, loc_id in db.execute("SELECT id, locataire_id FROM bail ORDER BY id").fetchall():
        nom = db.execute("SELECT nom FROM locataire WHERE id = ?", (loc_id,)).fetchone()[0]
        nb = db.execute("SELECT COUNT(*) FROM quittance WHERE bail_id = ?", (bail_id,)).fetchone()[0]
        lignes.append((bail_id, nom, nb))
    return lignes


def rapport_apres(db):
    return db.execute("""
        SELECT b.id, l.nom, COUNT(q.id)
        FROM bail b JOIN locataire l ON l.id = b.locataire_id
        LEFT JOIN quittance q ON q.bail_id = b.id
        GROUP BY b.id ORDER BY b.id""").fetchall()


# --- Cas 2 : recherche dans une liste en boucle ---------------------------------
def actifs_avant(biens, ids_actifs):
    return [b for b in biens if b in ids_actifs]          # ids_actifs : list → O(n·m)


def actifs_apres(biens, ids_actifs):
    s = set(ids_actifs)                                   # O(n+m)
    return [b for b in biens if b in s]


# --- Cas 3 : concaténation en boucle ------------------------------------------
def csv_avant(lignes):
    s = ""
    for l in lignes:
        s += f"{l[0]};{l[1]};{l[2]}\n"
    return s


def csv_apres(lignes):
    return "".join(f"{l[0]};{l[1]};{l[2]}\n" for l in lignes)


def mesurer(fn, *args):
    tracemalloc.start()
    t0 = time.perf_counter()
    res = fn(*args)
    duree = time.perf_counter() - t0
    pic = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return res, duree, pic


def compter_requetes(db, fn):
    n = [0]
    db.set_trace_callback(lambda sql: n.__setitem__(0, n[0] + 1))
    res = fn(db)
    db.set_trace_callback(None)
    return res, n[0]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--version", choices=["avant", "apres"])
    a = p.parse_args()
    db = creer_base()
    biens = list(range(20_000))
    ids_actifs = list(range(0, 40_000, 3))

    if a.version:  # charge complète silencieuse, pour greenmesure.py
        rapport = rapport_avant(db) if a.version == "avant" else rapport_apres(db)
        f_act, f_csv = (actifs_avant, csv_avant) if a.version == "avant" else (actifs_apres, csv_apres)
        f_act(biens, ids_actifs)
        f_csv(rapport * 20)
        return

    print(f"{'Cas':<38}{'Avant':>18}{'Après':>18}{'Gain':>9}  Identique")
    r_av, q_av = compter_requetes(db, rapport_avant)
    r_ap, q_ap = compter_requetes(db, rapport_apres)
    (_, t_av, _), (_, t_ap, _) = mesurer(rapport_avant, db), mesurer(rapport_apres, db)
    print(f"{'1. N+1 : requêtes SQL':<38}{q_av:>18}{q_ap:>18}{(1 - q_ap / q_av):>8.0%}  {r_av == r_ap}")
    print(f"{'   N+1 : temps':<38}{t_av * 1000:>15.1f} ms{t_ap * 1000:>15.1f} ms{(1 - t_ap / t_av):>8.0%}")
    (x, t_av, _), (y, t_ap, _) = mesurer(actifs_avant, biens, ids_actifs), mesurer(actifs_apres, biens, ids_actifs)
    print(f"{'2. Recherche liste → set : temps':<38}{t_av * 1000:>15.1f} ms{t_ap * 1000:>15.1f} ms{(1 - t_ap / t_av):>8.0%}  {x == y}")
    gros = r_av * 20
    (x, t_av, m_av), (y, t_ap, m_ap) = mesurer(csv_avant, gros), mesurer(csv_apres, gros)
    print(f"{'3. Concaténation → join : temps':<38}{t_av * 1000:>15.1f} ms{t_ap * 1000:>15.1f} ms{(1 - t_ap / t_av):>8.0%}  {x == y}")
    print(f"{'   Concaténation → join : pic mémoire':<38}{m_av / 1e6:>15.1f} Mo{m_ap / 1e6:>15.1f} Mo{(1 - m_ap / m_av):>8.0%}")


if __name__ == "__main__":
    main()
