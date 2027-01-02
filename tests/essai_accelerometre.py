"""
Essai de l'accéléromètre : affiche 10 lectures et la norme de chacune.

Branchement : accéléromètre sur un port I2C du HAT.
Documentation : voir src/capteurs/accelerometre.py.
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt,
python -m tests.essai_accelerometre
Résultat attendu : capteur immobile, une norme proche de 1 g.
"""

import time

from src.capteurs.accelerometre import Accelerometre, calculer_norme

# Nombre de lectures affichées et pause entre deux lectures, en secondes.
NOMBRE_DE_LECTURES: int = 10
PAUSE_ENTRE_LECTURES: float = 0.1


def lancer_essai() -> None:
    """
    Affiche plusieurs lectures de l'accéléromètre et leur norme.

    Hypothèses : l'accéléromètre est branché et immobile.
    Retourne : rien.
    """
    accelerometre = Accelerometre()
    try:
        for _ in range(NOMBRE_DE_LECTURES):
            x, y, z = accelerometre.lire()
            print(f"x : {x:.3f} g, y : {y:.3f} g, z : {z:.3f} g")
            print(f"Norme : {calculer_norme(x, y, z):.3f} g")
            time.sleep(PAUSE_ENTRE_LECTURES)
    finally:
        # Ferme le bus même si l'essai est interrompu (Ctrl + C).
        accelerometre.fermer()


lancer_essai()
