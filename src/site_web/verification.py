"""
Vérification des valeurs envoyées par les formulaires du site.

Le navigateur vérifie déjà les formulaires, mais on peut contourner ces
vérifications : le site les refait donc avant d'écrire dans la base.

Branchement : aucun, le module ne fait que des calculs.
Documentation : règles de la partie « Précisions de fonctionnement » de
analyse.md.
Auteur : Tony VAN HYFTE
"""

LONGUEUR_NOM: int = 50
FRAPPES_MINIMUM: int = 2
POSITIONS_PAR_MESURE: int = 16


def verifier_rythme(
    nom: str, bpm: int, nombre_mesures: int, positions: list[int]
) -> str:
    """
    Cherche ce qui empêche d'enregistrer un rythme.

    Un rythme dure 10 s au maximum, donc BPM / 24 mesures au maximum
    (arrondi en dessous).

    Hypothèses : bpm est entre 60 et 120 ; nombre_mesures est supérieur ou
    égal à 1 ; positions contient les positions des frappes en
    doubles-croches depuis le début.
    Retourne : le message d'erreur à afficher, vide si le rythme est valide.
    """
    mesures_maximum = bpm // 24
    if nom == "":
        return "Le rythme doit avoir un nom."
    if len(nom) > LONGUEUR_NOM:
        return f"Le nom est trop long ({LONGUEUR_NOM} caractères maximum)."
    if nombre_mesures > mesures_maximum:
        return f"À {bpm} BPM, il faut {mesures_maximum} mesures au maximum."
    for position in positions:
        if not 0 <= position < nombre_mesures * POSITIONS_PAR_MESURE:
            return "Des frappes étaient placées en dehors des mesures."
    if len(set(positions)) < FRAPPES_MINIMUM:
        return f"Il faut au moins {FRAPPES_MINIMUM} frappes."
    return ""
