import sqlite3, sys
db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE client(id INTEGER PRIMARY KEY, nom TEXT);"
                 "CREATE TABLE commande(id INTEGER PRIMARY KEY, client_id INTEGER, total INTEGER);")
db.executemany("INSERT INTO client VALUES(?,?)", [(i, f"client{i}") for i in range(200)])
db.executemany("INSERT INTO commande VALUES(?,?,?)", [(i, i % 200, (i * 37) % 1000) for i in range(2000)])
n = [0]
db.set_trace_callback(lambda s: n.__setitem__(0, n[0] + 1))
out = []
for cid, total in db.execute("SELECT client_id, total FROM commande ORDER BY id").fetchall():
    nom = db.execute("SELECT nom FROM client WHERE id = ?", (cid,)).fetchone()[0]
    out.append(f"{nom};{total}")
print("\n".join(out))
print(f"METRIQUE requetes_sql={n[0]}", file=sys.stderr)
