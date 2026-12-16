"""
Essai du servomoteur FS90.
Hypothèse : le fil de commande est branché sur la broche GPIO 14 (broche
physique 8) ; le servomoteur est alimenté.
Ce test répète les positions 60, 40 puis 80, suivies d'une pause de 0,5 s.
Pour arrêter le test, appuyer sur Ctrl+C.
Retourne : rien.
"""

import time

from src.actionneurs.servomoteur import Servomoteur

servomoteur = Servomoteur()

try:
    while True:
        servomoteur.aller_a(60)
        servomoteur.aller_a(40)
        servomoteur.aller_a(80)
        # Pause pour repérer la fin d'une série de positions.
        time.sleep(0.5)
finally:
    servomoteur.fermer()
