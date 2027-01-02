"""
Essai du buzzer : un bip de 0,5 s toutes les secondes.

Branchement : buzzer sur le port numérique D22 du HAT.
Documentation : voir src/actionneurs/buzzer.py.
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt,
python -m tests.essai_buzzer ; arrêt avec Ctrl + C.
Résultat attendu : des bips réguliers, qui s'arrêtent avec le programme.
"""

import time

from src.actionneurs.buzzer import Buzzer

# Silence entre deux bips, en secondes : sans lui, le buzzer semble sonner
# sans arrêt.
SILENCE: float = 0.5


def lancer_essai() -> None:
    """
    Fait biper le buzzer en boucle.

    Hypothèses : le buzzer est branché ; l'essai tourne jusqu'à Ctrl + C.
    Retourne : rien.
    """
    buzzer = Buzzer()
    try:
        while True:
            buzzer.biper()
            time.sleep(SILENCE)
    finally:
        # Libère la broche même quand l'essai est arrêté par Ctrl + C.
        buzzer.fermer()


lancer_essai()
