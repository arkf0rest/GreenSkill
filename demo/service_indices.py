"""Service distant simulé : indice de référence des loyers (IRL) par année.

Simule la latence d'un appel HTTP (2 ms) et compte les appels, pour rendre visible le coût
des appels réseau répétés. Les valeurs sont fictives.
"""
import time

APPELS = {"n": 0}
_IRL = {2022: 136.27, 2023: 141.03, 2024: 144.51, 2025: 146.68}
IRL_REFERENCE = 146.68


def indice_irl(annee):
    APPELS["n"] += 1
    time.sleep(0.002)  # latence réseau simulée
    return _IRL[annee]
