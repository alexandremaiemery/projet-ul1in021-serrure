"""
Détection des frappes au fil des lectures de l'accéléromètre.

Le module contient la fonction analyser_mesure, qui traite une lecture à la
fois et dit si une nouvelle frappe commence.

Branchement : aucun, la fonction ne fait que des calculs.
Documentation : règle reprise de detecter_frappes (tests/essai_frappes.py).
Auteur : Alexandre MAI--EMERY
"""


def analyser_mesure(
    instant: float,
    ecart: float,
    seuil: float,
    delai: float,
    dernier_depassement: float,
) -> tuple[bool, float]:
    """
    Indique si une lecture de l'accéléromètre commence une nouvelle frappe.

    Une frappe commence par un écart supérieur au seuil, après plus de delai
    secondes sans écart supérieur au seuil. L'instant du dernier dépassement
    est mis à jour à chaque dépassement, pour qu'une vibration qui dure ne
    compte pas comme une seconde frappe.

    Hypothèses : instant est en secondes et augmente d'un appel à l'autre ;
    ecart est l'écart en g, positif ou nul, entre la norme lue et la norme au
    repos ; seuil et delai sont strictement positifs ; dernier_depassement
    est la valeur rendue par l'appel précédent, ou un nombre inférieur à
    -delai au premier appel.
    Retourne : un tuple (nouvelle frappe, instant du dernier dépassement).
    """
    if ecart > seuil:
        if instant - dernier_depassement > delai:
            return (True, instant)
        return (False, instant)
    return (False, dernier_depassement)
