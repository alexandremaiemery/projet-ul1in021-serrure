import time

from RPi import GPIO

BROCHE_SERVOMOTEUR = 14
FREQUENCE = 50


class Servomoteur:
    """
    Représente un servomoteur FS90 dont le fil de commande est sur un GPIO.
    Hypothèse : le fil orange est branché sur la broche GPIO 14 (broche
    physique 8) ; le servomoteur est alimenté en 5 V et relié à la masse.
    Retourne : un objet qui permet d'orienter le servomoteur avec aller_a().
    """

    def __init__(self, broche: int = BROCHE_SERVOMOTEUR) -> None:
        """
        Initialise le servomoteur avec la broche GPIO spécifiée.
        Hypothèse : le numéro de broche est un numéro GPIO (BCM) et le fil de
        commande du servomoteur y est branché.
        Retourne : rien.
        """
        # Mémorise le numéro de broche pour les autres méthodes.
        self.broche = broche
        # Configure la broche tout de suite, pour être prêt à l'emploi.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure la broche GPIO en sortie et prépare le signal PWM.
        Hypothèse : aucune autre partie du programme n'utilise une autre
        numérotation que BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur,
        # pas les numéros physiques des broches (GPIO 14 = broche 8).
        GPIO.setmode(GPIO.BCM)
        # Déclare la broche en sortie : le Pi envoie le signal au
        # servomoteur, 1 (3,3 V) ou 0 (0 V).
        GPIO.setup(self.broche, GPIO.OUT)
        GPIO.output(self.broche, GPIO.LOW)  # Aucun signal par défaut.
        # Crée le signal PWM une seule fois, à 50 Hz (période de 20 ms).
        self.pwm = GPIO.PWM(self.broche, FREQUENCE)
        # Rapport cyclique 0 : aucune impulsion, le servo ne bouge pas.
        self.pwm.start(0)

    def aller_a(self, angle: int) -> None:
        """
        Fait tourner le servomoteur à l'angle spécifié.
        Hypothèse : l'angle est un entier compris entre 0 et 120.
        Retourne : rien.
        """
        # 0 degré = 4,5 % (0,9 ms) ; 120 degrés = 10,5 % (2,1 ms).
        rapport_cyclique = 4.5 + angle / 20
        self.pwm.ChangeDutyCycle(rapport_cyclique)
        time.sleep(0.5)  # Attend que le servomoteur atteigne la position.
        self.pwm.ChangeDutyCycle(0)  # Arrête les impulsions.

    def fermer(self) -> None:
        """
        Libère la broche GPIO utilisée par le servomoteur.
        Hypothèse : la broche a été configurée en sortie par __init__.
        Retourne : rien.
        """
        self.pwm.stop()
        GPIO.cleanup(self.broche)
