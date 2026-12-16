"""
Test du buzzer branché sur le HAT.
Hypothèse : le fil du buzzer est branché sur le port numérique D22 du HAT
(broche 22) ; le buzzer est alimenté.
Ce test répète un bip de 0,5 seconde suivi d'un silence de 0,5 seconde.
Pour arrêter le test, appuyer sur Ctrl+C.
Retourne : rien.
"""

import time

from src.actionneurs.buzzer import Buzzer

buzzer = Buzzer()

try:
    while True:
        buzzer.biper(0.5)
        # Silence entre deux bips, sinon le buzzer semble sonner sans arrêt.
        time.sleep(0.5)
finally:
    buzzer.fermer()
