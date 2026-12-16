import time

from RPi import GPIO

BROCHE_BUZZER = 22


class Buzzer:
    """
    Représente un buzzer branché sur un port numérique du HAT.
    Hypothèse : le fil du buzzer est branché sur le port numérique D22 du HAT
    (broche 22) ; le buzzer est alimenté.
    Retourne : un objet qui permet de faire sonner le buzzer avec biper().
    """

    def __init__(self, broche: int = BROCHE_BUZZER) -> None:
        """
        Initialise le buzzer avec la broche GPIO spécifiée.
        Hypothèse : le numéro de la broche GPIO est celui d'un port numérique
        du HAT et le fil du buzzer y est branché.
        Retourne : rien.
        """
        # Mémorise le numéro de broche pour les autres méthodes.
        self.broche = broche
        # Configure la broche tout de suite, pour que le buzzer soit prêt.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure la broche GPIO en sortie, pour commander le buzzer.
        Hypothèse : aucune autre partie du programme n'utilise une autre
        numérotation que BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur,
        # ceux imprimés sur le HAT (22 pour D22).
        GPIO.setmode(GPIO.BCM)
        # Déclare la broche en sortie : le Pi envoie le signal au buzzer,
        # 1 (3,3 V) ou 0 (0 V).
        GPIO.setup(self.broche, GPIO.OUT)
        GPIO.output(self.broche, GPIO.LOW)  # Buzzer éteint par défaut.

    def biper(self, duree: float = 0.5) -> None:
        """
        Fait sonner le buzzer pendant la durée spécifiée.
        Hypothèse : la broche a été configurée en sortie par __init__ ; le
        buzzer est branché sur cette broche, sonne quand elle est à HIGH (1)
        et se tait quand elle est à LOW (0) ; duree est en secondes et
        positive.
        Retourne : rien.
        """
        # Active le buzzer.
        GPIO.output(self.broche, GPIO.HIGH)
        # Attend la durée spécifiée.
        time.sleep(duree)
        # Désactive le buzzer.
        GPIO.output(self.broche, GPIO.LOW)

    def fermer(self) -> None:
        """
        Libère la broche GPIO utilisée par le buzzer.
        Hypothèse : la broche a été configurée en sortie par __init__.
        Retourne : rien.
        """
        GPIO.cleanup(self.broche)
