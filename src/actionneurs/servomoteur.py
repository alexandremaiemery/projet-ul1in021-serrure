"""
Commande du servomoteur FS90 (FEETECH), qui servira de verrou (F4).

Le module contient la classe Servomoteur, qui oriente le servomoteur par un
signal PWM à 50 Hz, et la fonction calculer_rapport_cyclique, qui convertit
un angle en rapport cyclique.

Branchement : par les broches du HAT, fil orange (commande) sur la broche
physique 8 (GPIO 14), fil rouge sur la broche 4 (5 V), fil marron sur la
broche 6 (masse). Essai à vide validé le 16 décembre 2026.
Documentation : impulsions de 0,9 à 2,1 ms pour environ 120 degrés :
https://www.pololu.com/product/2818
Auteur : Alexandre MAI--EMERY
"""

import time

from RPi import GPIO

# Broche BCM du fil de commande (broche physique 8).
BROCHE_SERVOMOTEUR = 14
# Fréquence du signal PWM, en hertz : une impulsion toutes les 20 ms.
FREQUENCE = 50
# Angles extrêmes acceptés, en degrés.
ANGLE_MINIMUM = 0
ANGLE_MAXIMUM = 120
# Temps laissé au servomoteur pour atteindre une position, en secondes.
DUREE_MOUVEMENT = 0.5


def calculer_rapport_cyclique(angle: int) -> float:
    """
    Convertit un angle en rapport cyclique du signal PWM.

    Hypothèses : angle est un entier, en degrés ; un angle hors de
    ANGLE_MINIMUM à ANGLE_MAXIMUM est ramené à la limite la plus proche,
    pour ne pas pousser le servomoteur contre sa butée.
    Retourne : le rapport cyclique en pourcentage, entre 4,5 (0 degré,
    impulsion de 0,9 ms) et 10,5 (120 degrés, impulsion de 2,1 ms).
    """
    # Ramène l'angle dans les limites : max garde au moins ANGLE_MINIMUM,
    # min garde au plus ANGLE_MAXIMUM.
    angle = max(angle, ANGLE_MINIMUM)
    angle = min(angle, ANGLE_MAXIMUM)
    # Sur une période de 20 ms, 0,9 ms vaut 4,5 % ; chaque degré ajoute
    # 0,01 ms, soit 0,05 % (1 / 20).
    return 4.5 + angle / 20


class Servomoteur:
    """
    Servomoteur FS90 dont le fil de commande est branché sur un GPIO.

    Hypothèses : le fil de commande est sur la broche GPIO 14 ; le
    servomoteur est alimenté en 5 V et relié à la masse du Pi.
    """

    def __init__(self, broche: int = BROCHE_SERVOMOTEUR) -> None:
        """
        Configure la broche du servomoteur et prépare le signal PWM.

        Hypothèses : broche est le numéro BCM de la broche où le fil de
        commande du servomoteur est branché.
        Retourne : rien.
        """
        # Mémorise le numéro de broche pour les autres méthodes.
        self.broche = broche
        # Configure la broche tout de suite, pour que le servomoteur soit
        # prêt.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure la broche en sortie et démarre un signal PWM sans impulsion.

        Hypothèses : le reste du programme utilise aussi la numérotation BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur, pas
        # les numéros physiques des broches (GPIO 14 = broche 8).
        GPIO.setmode(GPIO.BCM)
        # Déclare la broche en sortie : le Pi envoie au servomoteur 1 (3,3 V)
        # ou 0 (0 V).
        GPIO.setup(self.broche, GPIO.OUT)
        # Aucun signal tant que le PWM n'a pas démarré.
        GPIO.output(self.broche, GPIO.LOW)
        # Crée le signal PWM une seule fois, à 50 Hz.
        self.pwm = GPIO.PWM(self.broche, FREQUENCE)
        # Rapport cyclique de 0 : aucune impulsion, le servomoteur ne bouge
        # pas.
        self.pwm.start(0)

    def aller_a(self, angle: int) -> None:
        """
        Fait tourner le servomoteur jusqu'à l'angle donné.

        Hypothèses : angle est un entier, en degrés, ramené entre 0 et 120
        s'il en sort ; le signal PWM a été créé par __init__.
        Retourne : rien.
        """
        self.pwm.ChangeDutyCycle(calculer_rapport_cyclique(angle))
        # Attend que le servomoteur atteigne la position.
        time.sleep(DUREE_MOUVEMENT)
        # Arrête les impulsions : le servomoteur ne tremble plus, mais il ne
        # maintient plus activement sa position.
        self.pwm.ChangeDutyCycle(0)

    def fermer(self) -> None:
        """
        Arrête le signal PWM et libère la broche du servomoteur.

        Hypothèses : la broche et le signal PWM ont été créés par __init__.
        Retourne : rien.
        """
        self.pwm.stop()
        GPIO.cleanup(self.broche)
