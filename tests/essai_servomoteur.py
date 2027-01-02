"""
Essai du servomoteur FS90 : enchaîne les positions 60, 40 et 80 degrés.

Branchement : fil de commande sur la broche GPIO 14 (broche physique 8),
servomoteur alimenté en 5 V (broches 4 et 6).
Documentation : voir src/actionneurs/servomoteur.py.
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt,
python -m tests.essai_servomoteur ; arrêt avec Ctrl + C.
Résultat attendu : le servomoteur tourne de 20 degrés dans un sens, encore
20 degrés, puis revient de 40 degrés dans l'autre sens, en boucle.
"""

import time

from src.actionneurs.servomoteur import Servomoteur

# Positions essayées, en degrés, et pause entre deux séries, en secondes.
POSITIONS: list[int] = [60, 40, 80]
PAUSE_ENTRE_SERIES: float = 0.5


def lancer_essai() -> None:
    """
    Envoie le servomoteur sur chaque position de POSITIONS, en boucle.

    Hypothèses : le servomoteur est branché et alimenté ; l'essai tourne
    jusqu'à Ctrl + C.
    Retourne : rien.
    """
    servomoteur = Servomoteur()
    try:
        while True:
            for angle in POSITIONS:
                servomoteur.aller_a(angle)
            # Pause pour repérer la fin d'une série de positions.
            time.sleep(PAUSE_ENTRE_SERIES)
    finally:
        # Arrête le signal même quand l'essai est arrêté par Ctrl + C.
        servomoteur.fermer()


lancer_essai()
