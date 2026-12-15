"""
Vérifie que la norme de l'accélération est proche de 1 g quand la boîte est immobile.
Ce script se lance sur le Raspberry Pi.
"""

import time

from src.capteurs.accelerometre import Accelerometre

accelerometre = Accelerometre()

try:
    for _ in range(10):
        x, y, z = accelerometre.lire()
        print(f"x : {x}, y : {y}, z : {z}")
        print(f"Norme : {(x**2 + y**2 + z**2) ** (1 / 2)}")
        time.sleep(0.1)
finally:
    accelerometre.fermer()
