"""
Commande de la boîte et de son verrou (F4 et F12).

Le module verrouille la boîte au démarrage, l'ouvre à la demande et la
referme quand le bouton est appuyé, avec la règle de src/serrure/statut.py.
Chaque changement de statut est enregistré dans la base.

Branchement : bouton et servomoteur, voir src/capteurs/bouton.py et
src/actionneurs/servomoteur.py.
Documentation : instruction if de Python.
https://docs.python.org/3/reference/compound_stmts.html#if
Auteur : Alexandre MAI--EMERY
"""

from src.actionneurs.servomoteur import Servomoteur
from src.base_de_donnees.etat import changer_statut
from src.capteurs.bouton import Bouton
from src.serrure.statut import (
    STATUT_OUVERTE,
    STATUT_VERROUILLEE,
    calculer_statut,
)

# Angle du verrou fermé, en degrés, à régler avec la boîte.
ANGLE_VERROUILLE: int = 10
# Angle du verrou ouvert, en degrés, à régler avec la boîte.
ANGLE_OUVERT: int = 110


def verrouiller_au_demarrage(servomoteur: Servomoteur) -> str:
    """
    Place le verrou en position fermée au démarrage.

    Paramètres :
    - servomoteur : servomoteur qui tient le verrou.
    Hypothèses : le servomoteur est déjà configuré et la base préparée
    (preparer_base).
    Retourne : le statut de la boîte après verrouillage.
    """
    servomoteur.aller_a(ANGLE_VERROUILLE)
    changer_statut(STATUT_VERROUILLEE)
    return STATUT_VERROUILLEE


def ouvrir_verrou(servomoteur: Servomoteur) -> str:
    """
    Place le verrou en position ouverte.

    Paramètres :
    - servomoteur : servomoteur qui tient le verrou.
    Hypothèses : le servomoteur est déjà configuré et la base préparée
    (preparer_base) ; l'appelant a déjà vérifié que l'ouverture est autorisée.
    Retourne : le statut de la boîte après ouverture.
    """
    servomoteur.aller_a(ANGLE_OUVERT)
    # Enregistré après le mouvement, pour que la base n'annonce pas trop tôt
    # une boîte ouverte.
    changer_statut(STATUT_OUVERTE)
    return STATUT_OUVERTE


def appliquer_bouton(
    statut: str, bouton: Bouton, servomoteur: Servomoteur
) -> str:
    """
    Lit le bouton et referme la boîte s'il le faut.

    Paramètres :
    - statut : statut actuel de la boîte ;
    - bouton : bouton qui referme la boîte ;
    - servomoteur : servomoteur qui tient le verrou.
    Hypothèses : statut vaut STATUT_VERROUILLEE ou STATUT_OUVERTE ; le bouton
    et le servomoteur sont déjà configurés et la base préparée.
    Retourne : le nouveau statut de la boîte.
    """
    bouton_appuye = bouton.est_appuye()
    nouveau_statut = calculer_statut(statut, bouton_appuye)
    if nouveau_statut != statut:
        servomoteur.aller_a(ANGLE_VERROUILLE)
        changer_statut(STATUT_VERROUILLEE)
    return nouveau_statut
