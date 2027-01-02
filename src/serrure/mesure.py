"""
Mesure du rythme à partir des instants des frappes.

Le module calcule les intervalles entre les frappes détectées par
src/serrure/detection.py, pour les comparer à un rythme enregistré.

Branchement : aucun, le module ne fait que des calculs.
Documentation : type range de Python.
https://docs.python.org/3/library/stdtypes.html#range
Auteur : Alexandre MAI--EMERY
"""

MILLISECONDES_PAR_SECONDE: int = 1000


def mesurer_intervalles(instants: list[float]) -> list[float]:
    """
    Calcule les intervalles de temps entre les frappes successives.

    Paramètres :
    - instants : instants des frappes, en secondes.
    Hypothèses : instants est dans l'ordre croissant.
    Retourne : la liste des intervalles en millisecondes, vide s'il y a moins
    de deux frappes.
    """
    intervalles: list[float] = []
    for i in range(1, len(instants)):
        intervalle = instants[i] - instants[i - 1]
        intervalles.append(intervalle * MILLISECONDES_PAR_SECONDE)
    return intervalles
