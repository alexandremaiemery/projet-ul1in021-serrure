"""
Commande du Grove Buzzer v1.2.

Le module contient la classe Buzzer, qui fait sonner le buzzer en mettant
la broche de signal à HIGH (commande en tout ou rien, sans PWM). Le buzzer
sonne quand une tentative est refusée, en plus de la LED RGB (F20).

Branchement : port numérique D22 du Grove Base HAT (fil jaune = signal,
broche 22).
Documentation : le buzzer sonne quand le signal vaut HIGH :
https://wiki.seeedstudio.com/Grove-Buzzer/
Auteur : Alexandre MAI--EMERY
"""

import time

from RPi import GPIO

# Broche BCM du fil de signal (port D22).
BROCHE_BUZZER: int = 22
# Durée d'un bip par défaut, en secondes.
DUREE_BIP: float = 0.5


class Buzzer:
    """
    Buzzer branché sur un port numérique du HAT.

    Hypothèses : le fil de signal du buzzer est branché sur le port D22
    (broche 22) et le buzzer est alimenté par ce port.
    """

    def __init__(self, broche: int = BROCHE_BUZZER) -> None:
        """
        Configure la broche du buzzer.

        Paramètres :
        - broche : numéro BCM de la broche du fil de signal du buzzer.
        Hypothèses : aucune.
        Retourne : rien.
        """
        # Mémorise le numéro de broche pour les autres méthodes.
        self.broche = broche
        # Configure la broche tout de suite, pour que le buzzer soit prêt.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure la broche en sortie, buzzer éteint.

        Hypothèses : le reste du programme utilise aussi la numérotation BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur, ceux
        # imprimés sur le HAT (22 pour D22).
        GPIO.setmode(GPIO.BCM)
        # Déclare la broche en sortie : le Pi envoie au buzzer 1 (3,3 V) ou
        # 0 (0 V).
        GPIO.setup(self.broche, GPIO.OUT)
        # Le buzzer reste silencieux tant qu'on ne demande pas de bip.
        GPIO.output(self.broche, GPIO.LOW)

    def biper(self, duree: float = DUREE_BIP) -> None:
        """
        Fait sonner le buzzer pendant la durée donnée.

        Paramètres :
        - duree : temps pendant lequel le buzzer sonne, en secondes.
        Hypothèses : duree est positive ; la broche a été configurée en sortie
        par __init__.
        Retourne : rien.
        """
        # Allume le buzzer, attend, puis l'éteint.
        GPIO.output(self.broche, GPIO.HIGH)
        time.sleep(duree)
        GPIO.output(self.broche, GPIO.LOW)

    def fermer(self) -> None:
        """
        Libère la broche du buzzer.

        Hypothèses : la broche a été configurée par __init__.
        Retourne : rien.
        """
        GPIO.cleanup(self.broche)
