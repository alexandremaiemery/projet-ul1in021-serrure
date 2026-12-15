"""
Essai de la LED RGB sur le Raspberry Pi : vert 2 s, rouge 2 s, puis éteinte.
Hypothèses : la LED est branchée sur le port D26 du HAT ; le test se lance
depuis la racine du dépôt avec python -m tests.essai_led.
Retourne : rien (le résultat se constate sur la LED).
"""

import time

from src.actionneurs.led_rgb import LedRgb

led = LedRgb()
try:
    led.afficher(0, 255, 0)  # Allume la LED en vert
    time.sleep(2)
    led.afficher(255, 0, 0)  # Allume la LED en rouge
    time.sleep(2)
finally:
    led.eteindre()
    led.fermer()
