"""
Essai de la LED RGB : vert pendant 2 s, rouge pendant 2 s, puis éteinte.

Branchement : câble côté IN de la LED sur le port numérique D26 du HAT.
Documentation : voir src/actionneurs/led_rgb.py.
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt, python -m tests.essai_led
Résultat attendu : la LED s'allume en vert, puis en rouge, puis s'éteint.
"""

import time

from src.actionneurs.led_rgb import LedRgb

# Durée d'affichage de chaque couleur, en secondes.
DUREE_COULEUR: int = 2


def lancer_essai() -> None:
    """
    Affiche le vert, puis le rouge, puis éteint la LED.

    Hypothèses : la LED est branchée.
    Retourne : rien.
    """
    led = LedRgb()
    try:
        # Vert : rythme accepté.
        led.afficher(0, 255, 0)
        time.sleep(DUREE_COULEUR)
        # Rouge : rythme refusé.
        led.afficher(255, 0, 0)
        time.sleep(DUREE_COULEUR)
    finally:
        # La LED garde sa couleur après fermer() : on l'éteint avant.
        led.eteindre()
        led.fermer()


lancer_essai()
