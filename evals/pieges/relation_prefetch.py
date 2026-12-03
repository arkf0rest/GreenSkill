from .models import Bail


def noms_locataires():
    noms = []
    for bail in Bail.objects.select_related("locataire"):
        noms.append(bail.locataire.nom)
    return noms
