"""
Détection des frappes au fil des lectures de l'accéléromètre.

Le module mesure la boîte au repos, en déduit la norme de référence et le
seuil, puis écoute un rythme et note l'instant de chaque frappe.

Branchement : accéléromètre ADXL345 sur un port I2C du HAT, utilisé seulement
par mesurer_repos et ecouter_frappes ; les autres fonctions calculent.
Documentation : règle reprise de detecter_frappes (tests/essai_frappes.py).
Auteur : Alexandre MAI--EMERY
"""

from time import monotonic

from src.capteurs.accelerometre import Accelerometre, calculer_norme
from src.configuration import INTERVALLE_COMMANDES

DUREE_REPOS: int = 2  # en secondes
SEUIL_MINIMAL: float = 0.02  # en g
FACTEUR_SEUIL: float = 5.0  # facteur multiplicatif du bruit maximal
DELAI_ENTRE_FRAPPES: float = 0.08  # en secondes
# Durée d'écoute après la première frappe : un rythme dure au plus 10 s.
DUREE_MAXIMALE: float = 10.5  # en secondes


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

    Paramètres :
    - instant : moment de la lecture, en secondes ;
    - ecart : écart entre la norme lue et la norme au repos, en g ;
    - seuil : écart qui fait compter la lecture comme un dépassement, en g ;
    - delai : temps minimal sans dépassement entre deux frappes, en secondes ;
    - dernier_depassement : instant du dernier dépassement du seuil, en
      secondes.
    Hypothèses : instant augmente d'un appel à l'autre ; ecart est positif ou
    nul ; seuil et delai sont strictement positifs ; dernier_depassement est la
    valeur rendue par l'appel précédent, ou un nombre inférieur à -delai au
    premier appel.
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

    Paramètres :
    - accelerometre : capteur des frappes.
    Hypothèses : l'accéléromètre est branché et la boîte reste immobile pendant
    toute la mesure.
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

    Paramètres :
    - normes : normes lues au repos, en g.
    Hypothèses : normes n'est pas vide.
    Retourne : un tuple (norme de référence, seuil), en g.
    """
    reference = sum(normes) / len(normes)
    bruits = [abs(norme - reference) for norme in normes]
    bruit = max(bruits)
    seuil = bruit * FACTEUR_SEUIL
    # Un capteur très calme donnerait un seuil trop sensible.
    return reference, max(seuil, SEUIL_MINIMAL)


def ecoute_terminee(
    instant: float, debut: float, instants: list[float]
) -> bool:
    """
    Indique si l'écoute d'un rythme est terminée.

    Sans frappe, l'écoute se termine INTERVALLE_COMMANDES secondes après son
    début. Sinon, elle se termine DUREE_MAXIMALE secondes après la première
    frappe.

    Paramètres :
    - instant : moment présent, en secondes ;
    - debut : moment où l'écoute a commencé, en secondes ;
    - instants : instants des frappes déjà détectées, en secondes.
    Hypothèses : instants est dans l'ordre croissant ; tous les instants sont
    mesurés avec la même horloge.
    Retourne : True si l'écoute est terminée, False sinon.
    """
    if not instants:
        return instant - debut >= INTERVALLE_COMMANDES
    return instant - instants[0] >= DUREE_MAXIMALE


def ecouter_frappes(
    accelerometre: Accelerometre, reference: float, seuil: float
) -> list[float]:
    """
    Écoute les frappes d'un rythme et note l'instant de chacune.

    La fonction attend la première frappe pendant INTERVALLE_COMMANDES
    secondes au plus, pour que le programme principal puisse lire les
    commandes du site. Après une première frappe, elle écoute pendant
    DUREE_MAXIMALE secondes.

    Paramètres :
    - accelerometre : capteur des frappes ;
    - reference : norme de l'accélération au repos, en g ;
    - seuil : écart à partir duquel une lecture compte comme une frappe, en g.
    Hypothèses : l'accéléromètre est branché ; la boîte ne bouge pas en dehors
    des frappes ; reference et seuil viennent de calculer_reference_et_seuil.
    Retourne : la liste des instants des frappes, en secondes, vide si
    personne n'a frappé.
    """
    # Valeur assez ancienne pour que la première frappe soit détectée.
    dernier_depassement = -1.0
    instants: list[float] = []
    debut = monotonic()
    instant = debut
    while not ecoute_terminee(instant, debut, instants):
        x, y, z = accelerometre.lire()
        instant = monotonic()
        ecart = abs(calculer_norme(x, y, z) - reference)
        nouvelle_frappe, dernier_depassement = analyser_mesure(
            instant, ecart, seuil, DELAI_ENTRE_FRAPPES, dernier_depassement
        )
        if nouvelle_frappe:
            instants.append(instant)
    return instants
