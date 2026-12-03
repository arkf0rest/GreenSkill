import re
import requests
from django.db.models import Count
from .models import Bail

MOTIF_CP = re.compile(r"\d{5}")  # compilée une seule fois


def generer_rapport(ids_biens_actifs):
    ids_actifs = set(ids_biens_actifs)                       # O(1) par test au lieu de O(m)
    baux = (Bail.objects
            .filter(bien_id__in=ids_actifs)                  # filtre en SQL, pas en Python
            .select_related("locataire")                     # plus de N+1 sur le locataire
            .annotate(nb_quittances=Count("quittances"))     # comptage en SQL
            .only("adresse", "locataire__nom"))
    baux = list(baux)
    codes_postaux = {MOTIF_CP.search(b.adresse).group() for b in baux}
    with requests.Session() as http:                         # 1 appel batch au lieu de n
        indices = http.get("https://api.exemple.fr/indices",
                           params={"cp": ",".join(sorted(codes_postaux))}).json()
    lignes = []
    for b in baux:
        cp = MOTIF_CP.search(b.adresse).group()
        lignes.append(f"{b.locataire.nom};{b.nb_quittances};{indices[cp]}")
    with open("rapport.log", "a") as f:                     # fichier ouvert une seule fois
        f.writelines(f"{b.locataire.nom}\n" for b in baux)
    return "\n".join(lignes) + ("\n" if lignes else "")
