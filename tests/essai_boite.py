"""
Essai de la boîte : ouvre le verrou puis le referme avec le bouton.

L'essai verrouille la boîte comme au démarrage, l'ouvre, puis attend un
appui sur le bouton. Il écrit le statut dans la base du projet.

Branchement : bouton sur le port D24 du HAT, servomoteur sur le GPIO 14.
Documentation : instruction try de Python.
https://docs.python.org/3/reference/compound_stmts.html#try
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt,
python -m tests.essai_boite ; arrêt possible avec Ctrl + C.
Résultat attendu : le verrou se ferme, puis s'ouvre ; après un appui sur
le bouton, il se referme et l'essai se termine.
"""

import time

from src.actionneurs.servomoteur import Servomoteur
from src.base_de_donnees.creation import preparer_base
from src.capteurs.bouton import Bouton
from src.serrure.boite import (
    appliquer_bouton,
    ouvrir_verrou,
    verrouiller_au_demarrage,
)
from src.serrure.statut import STATUT_OUVERTE

# Pause entre deux lectures du bouton, en secondes.
PAUSE_ENTRE_LECTURES: float = 0.01


def lancer_essai() -> None:
    """
    Ouvre la boîte puis attend que le bouton la referme.

    Hypothèses : le bouton et le servomoteur sont branchés.
    Retourne : rien.
    """
    preparer_base()
    bouton = Bouton()
    servomoteur = Servomoteur()
    try:
        statut = verrouiller_au_demarrage(servomoteur)
        print("Boîte verrouillée.")
        # Ouvre, pour que le bouton ait quelque chose à refermer.
        statut = ouvrir_verrou(servomoteur)
        print("Boîte ouverte, appuie sur le bouton.")
        while statut == STATUT_OUVERTE:
            statut = appliquer_bouton(statut, bouton, servomoteur)
            time.sleep(PAUSE_ENTRE_LECTURES)
        print("Boîte verrouillée, essai terminé.")
    finally:
        # Libère les broches même quand l'essai est arrêté par Ctrl + C.
        bouton.fermer()
        servomoteur.fermer()


lancer_essai()
