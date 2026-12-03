# Code sobre qui ressemble à du code énergivore : le scanner ne doit rien signaler de 🔴/🟠.
JOURS = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]
TAUX = {"FR": 0.2, "BE": 0.21}


def total_ttc(lignes, pays):
    total = 0
    for l in lignes:
        total += l["ht"] * (1 + TAUX.get(pays, 0.2))   # dict.get n'est pas une requête
    return total


def ouverts(horaires):
    ids_ouverts = set(h["id"] for h in horaires if h["ouvert"])
    return [j for j in JOURS if j in ids_ouverts]         # set : O(1)
