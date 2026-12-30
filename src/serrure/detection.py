"""
Détection des frappes au fil des lectures de l'accéléromètre.

Le module mesure la boîte au repos, en déduit la norme de référence et le
seuil, puis dit pour chaque lecture si une nouvelle frappe commence.

Branchement : accéléromètre ADXL345 sur un port I2C du HAT, utilisé seulement
par mesurer_repos ; les autres fonctions ne font que des calculs.
Documentation : règle reprise de detecter_frappes (tests/essai_frappes.py).
Auteur : Alexandre MAI--EMERY
"""

from time import monotonic

from src.capteurs.accelerometre import Accelerometre, calculer_norme

DUREE_REPOS: int = 2  # en secondes
SEUIL_MINIMAL: float = 0.02  # en g
FACTEUR_SEUIL: float = 5.0  # facteur multiplicatif du bruit maximal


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


def mesurer_repos(accelerometre: Accelerometre) -> list[float]:
    """
    Lit la norme de l'accélération pendant DUREE_REPOS secondes.

    Hypothèses : l'accéléromètre est branché et la boîte reste immobile
    pendant toute la mesure.
    Retourne : la liste des normes lues, en g.
    """
    fin = monotonic() + DUREE_REPOS
    normes: list[float] = []
    while monotonic() < fin:
        x, y, z = accelerometre.lire()
        norme = calculer_norme(x, y, z)
        normes.append(norme)
    return normes


def calculer_reference_et_seuil(normes: list[float]) -> tuple[float, float]:
    """
    Calcule la norme de référence et le seuil à partir d'une suite de mesures.

    Hypothèses : normes est une liste non vide de normes en g, mesurées au
    repos.
    Retourne : un tuple (norme de référence, seuil), en g.
    """
    reference = sum(normes) / len(normes)
    bruits = [abs(norme - reference) for norme in normes]
    bruit = max(bruits)
    seuil = bruit * FACTEUR_SEUIL
    # Un capteur très calme donnerait un seuil trop sensible.
    return reference, max(seuil, SEUIL_MINIMAL)
