import re
import requests
from .models import Bail, Quittance


def generer_rapport(ids_biens_actifs):
    texte = ""
    for bail in Bail.objects.all():
        if bail.bien_id in ids_biens_actifs:  # ids_biens_actifs est une liste
            locataire = bail.locataire.nom                  # N+1 (FK non préchargée)
            nb = Quittance.objects.filter(bail=bail).count()  # 1 requête par bail
            motif = re.compile(r"\d{5}")
            cp = motif.search(bail.adresse)
            meteo = requests.get(f"https://api.exemple.fr/indice?cp={cp.group()}").json()
            texte += f"{locataire};{nb};{meteo['indice']}\n"
            with open("rapport.log", "a") as f:
                f.write(locataire + "\n")
    return texte
