from .models import Bail


def noms_locataires():
    noms = []
    for bail in Bail.objects.all():
        noms.append(bail.locataire.nom)
    return noms
