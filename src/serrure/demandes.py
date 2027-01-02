"""
Lecture des demandes d'ouverture faites sur le site (F16, côté serrure).

Le site ajoute une commande dans la base ; le programme principal appelle
ouverture_demandee pour savoir s'il doit ouvrir la boîte.

Branchement : aucun.
Documentation : instruction for de Python.
https://docs.python.org/3/reference/compound_stmts.html#for
Auteur : Alexandre MAI--EMERY
"""

from src.base_de_donnees.commandes import (
    lire_commandes_en_attente,
    marquer_commande_faite,
)
from src.configuration import CHEMIN_BASE

# Type de commande écrit par le site (voir doc/fonctionnement.md).
COMMANDE_OUVRIR: str = "ouvrir"


def ouverture_demandee(chemin: str = CHEMIN_BASE) -> bool:
    """
    Indique si le site a demandé d'ouvrir la boîte.

    Toutes les demandes lues sont marquées comme faites : chacune ne compte
    qu'une fois.

    Paramètres :
    - chemin : fichier de la base, CHEMIN_BASE par défaut.
    Hypothèses : la base et ses tables existent (preparer_base).
    Retourne : True s'il y avait au moins une demande, False sinon.
    """
    demandee = False
    commandes = lire_commandes_en_attente(chemin)
    for commande in commandes:
        if commande["type"] == COMMANDE_OUVRIR:
            marquer_commande_faite(commande["id"], chemin)
            demandee = True
    return demandee
