"""
Commande de la boîte selon son statut (F12).

Le module verrouille la boîte au démarrage et la referme quand le bouton est
appuyé, avec la règle de src/serrure/statut.py, et enregistre le statut
dans la base.

Branchement : bouton et servomoteur, voir src/capteurs/bouton.py et
src/actionneurs/servomoteur.py.
Documentation : instruction if de Python.
https://docs.python.org/3/reference/compound_stmts.html#if
Auteur : Alexandre MAI--EMERY
"""

from src.actionneurs.servomoteur import Servomoteur
from src.base_de_donnees.etat import changer_statut
from src.capteurs.bouton import Bouton
from src.serrure.statut import STATUT_VERROUILLEE, calculer_statut

# Angle du verrou fermé, en degrés, à régler avec la boîte.
ANGLE_VERROUILLE: int = 10


def verrouiller_au_demarrage(servomoteur: Servomoteur) -> str:
    """
    Place le verrou en position fermée au démarrage.

    Hypothèses : le servomoteur est déjà configuré et la base préparée
    (preparer_base).
    Retourne : le statut de la boîte après verrouillage.
    """
    servomoteur.aller_a(ANGLE_VERROUILLE)
    changer_statut(STATUT_VERROUILLEE)
    return STATUT_VERROUILLEE


def appliquer_bouton(
    statut: str, bouton: Bouton, servomoteur: Servomoteur
) -> str:
    """
    Lit le bouton et referme la boîte s'il le faut.

    Hypothèses : statut vaut STATUT_VERROUILLEE ou STATUT_OUVERTE ; le
    bouton et le servomoteur sont déjà configurés et la base préparée.
    Retourne : le nouveau statut de la boîte.
    """
    bouton_appuye = bouton.est_appuye()
    nouveau_statut = calculer_statut(statut, bouton_appuye)
    if nouveau_statut != statut:
        servomoteur.aller_a(ANGLE_VERROUILLE)
        changer_statut(STATUT_VERROUILLEE)
    return nouveau_statut
