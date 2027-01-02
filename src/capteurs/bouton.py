"""
Lecture du Grove Button v1.2 (bouton poussoir).

Le module contient la classe Bouton, qui lit l'état du bouton sur un port
numérique du HAT. Le bouton sert à refermer la boîte (F12).

Branchement : port numérique D24 du Grove Base HAT (fil jaune = signal,
broche 24).
Documentation : le signal vaut HIGH quand le bouton est appuyé :
https://wiki.seeedstudio.com/Grove-Button/
Auteur : Alexandre MAI--EMERY
"""

from RPi import GPIO

# Broche BCM du fil de signal (port D24).
BROCHE_BOUTON: int = 24


class Bouton:
    """
    Bouton poussoir branché sur un port numérique du HAT.

    Hypothèses : le fil de signal du bouton est branché sur le port D24
    (broche 24) et le bouton est alimenté par ce port.
    """

    def __init__(self, broche: int = BROCHE_BOUTON) -> None:
        """
        Configure la broche du bouton.

        Paramètres :
        - broche : numéro BCM de la broche du fil de signal du bouton.
        Hypothèses : aucune.
        Retourne : rien.
        """
        # Mémorise le numéro de broche pour les autres méthodes.
        self.broche = broche
        # Configure la broche tout de suite, pour que le bouton soit prêt.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure la broche en entrée, sans résistance de tirage interne.

        Hypothèses : le reste du programme utilise aussi la numérotation BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur, ceux
        # imprimés sur le HAT (24 pour D24).
        GPIO.setmode(GPIO.BCM)
        # Déclare la broche en entrée : le Pi lit le signal du bouton,
        # 1 (3,3 V) ou 0 (0 V).
        GPIO.setup(self.broche, GPIO.IN)

    def est_appuye(self) -> bool:
        """
        Indique si le bouton est appuyé au moment de la lecture.

        Hypothèses : la broche a été configurée en entrée par __init__ ; le
        bouton donne HIGH (1) quand il est appuyé et LOW (0) quand il est
        relâché.
        Retourne : True si le bouton est appuyé, False sinon.
        """
        return GPIO.input(self.broche) == GPIO.HIGH

    def fermer(self) -> None:
        """
        Libère la broche du bouton.

        Hypothèses : la broche a été configurée par __init__.
        Retourne : rien.
        """
        GPIO.cleanup(self.broche)
