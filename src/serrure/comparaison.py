"""
Comparaison de deux rythmes à partir de leurs intervalles (F3).

Le module calcule les intervalles d'un rythme enregistré, puis les compare à
d'autres intervalles avec une tolérance. La serrure s'en sert pour
reconnaître un rythme frappé, et le site pour refuser un rythme trop proche
d'un autre (F9).

Branchement : aucun, le module ne fait que des calculs.
Documentation : fonction abs de Python.
https://docs.python.org/3/library/functions.html#abs
Auteur : Tony VAN HYFTE
"""

MILLISECONDES_PAR_MINUTE: int = 60000
DOUBLES_CROCHES_PAR_TEMPS: int = 4


def calculer_intervalles(bpm: int, frappes: str) -> list[float]:
    """
    Calcule les intervalles entre les frappes d'un rythme enregistré.

    Paramètres :
    - bpm : tempo du rythme, en battements par minute ;
    - frappes : positions des frappes en doubles-croches, comme dans la table
      rythmes.
    Hypothèses : bpm est strictement positif ; frappes liste des positions dans
    l'ordre croissant, séparées par des virgules ("0,4,8,12").
    Retourne : la liste des intervalles en millisecondes, vide s'il y a moins
    de deux frappes.
    """
    duree = MILLISECONDES_PAR_MINUTE / bpm / DOUBLES_CROCHES_PAR_TEMPS
    positions = [int(texte) for texte in frappes.split(",") if texte != ""]
    intervalles: list[float] = []
    for i in range(1, len(positions)):
        ecart = positions[i] - positions[i - 1]
        intervalles.append(ecart * duree)
    return intervalles


def comparer_intervalles(
    intervalles_1: list[float],
    intervalles_2: list[float],
    tolerance_ms: float,
) -> bool:
    """
    Indique si deux rythmes sont les mêmes, à la tolérance près.

    Paramètres :
    - intervalles_1 : intervalles du premier rythme, en millisecondes ;
    - intervalles_2 : intervalles du second rythme, en millisecondes ;
    - tolerance_ms : écart accepté pour chaque intervalle, en millisecondes.
    Hypothèses : la tolérance est positive ou nulle.
    Retourne : True si les deux listes ont la même longueur et si chaque
    écart est inférieur ou égal à la tolérance, False sinon.
    """
    if len(intervalles_1) != len(intervalles_2):
        return False
    for i, intervalle in enumerate(intervalles_1):
        if abs(intervalle - intervalles_2[i]) > tolerance_ms:
            return False
    return True
