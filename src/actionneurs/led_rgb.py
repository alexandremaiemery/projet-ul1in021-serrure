import time

from RPi import GPIO

# Numéros BCM des broches du port D26 du HAT : fil jaune du câble (CI, horloge) et fil blanc (DI, données).
BROCHE_HORLOGE = 26
BROCHE_DONNEES = 27
PAUSE = 0.0001  # Pause entre les changements d'état des broches GPIO


class LedRgb:
    """
    Représente la Grove chainable RGB LED v2.0 branchée sur un port numérique du HAT.
    Hypothèses : le câble côté IN de la LED est branché sur le port numérique D26 du HAT (broches 26 et 27) ; la LED est alimentée.
    Retourne : un objet qui permet de contrôler la couleur de la LED avec afficher().
    """

    def __init__(
        self, horloge: int = BROCHE_HORLOGE, donnees: int = BROCHE_DONNEES
    ) -> None:
        """
        Initialise la LED RGB avec les broches GPIO spécifiées pour l'horloge et les données.
        Hypothèse : les numéros des broches GPIO sont ceux d'un port numérique du HAT et le câble IN de la LED y est branché.
        Retourne : rien.
        """
        # Mémorise les numéros de broches pour les autres méthodes.
        self.horloge = horloge
        self.donnees = donnees
        # Configure les broches tout de suite, pour que la LED soit prête.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure les broches GPIO pour la sortie.
        Hypothèse : aucune autre partie du programme n'utilise une autre numérotation que BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur, ceux imprimés sur le HAT (26 et 27 pour D26).
        GPIO.setmode(GPIO.BCM)
        # Déclare les deux broches en sortie : le Pi doit pouvoir y envoyer un signal 0 ou 1 (3,3 V ou 0 V) vers la LED.
        GPIO.setup(self.horloge, GPIO.OUT)
        GPIO.setup(self.donnees, GPIO.OUT)

    def envoyer_bit(self, bit: int) -> None:
        """
        Envoie un bit à la LED sur le fil de données.
        Hypothèses : bit vaut 0 ou 1 ; les broches ont été configurées en sortie par __init__.
        Retourne : rien.
        """
        # Pose le bit (0 ou 1) sur le fil de données ; la LED ne le lit pas encore.
        GPIO.output(self.donnees, bool(bit))
        # Descend l'horloge à 0 : prépare le « top » de l'étape suivante.
        GPIO.output(self.horloge, 0)
        # Court instant pour que les signaux se stabilisent.
        time.sleep(PAUSE)
        # Remonte l'horloge à 1 : ce passage de 0 à 1 est le « top » qui fait lire à la LED le bit posé sur le fil de données.
        GPIO.output(self.horloge, 1)
        time.sleep(PAUSE)

    def envoyer_octet(self, octet: int) -> None:
        """
        Envoie un octet à la LED sur le fil de données.
        Hypothèses : octet est un entier entre 0 et 255 ; les broches ont été configurées en sortie par __init__.
        Retourne : rien.
        """
        # Un octet a 8 bits : du plus fort (rang 7) au plus faible (rang 0).
        for rang in range(7, -1, -1):
            # Bit de ce rang : octet // 2**rang, puis % 2 garde le dernier chiffre en binaire.
            self.envoyer_bit((octet // 2**rang) % 2)

    def afficher(self, r: int, g: int, b: int) -> None:
        """
        Allume la LED RGB avec la couleur spécifiée.
        Hypothèse : La LED RGB est correctement configurée et alimentée, et les valeurs r, g, b sont des entiers entre 0 et 255.
        Retourne : rien.
        """
        # Octet de contrôle de la puce : deux bits à 1 (192), puis l'inverse des deux bits de poids fort de chaque couleur. (255 - x) // 64 donne cet inverse pour la valeur x.
        prefixe = (
            192 + ((255 - b) // 64) * 16 + ((255 - g) // 64) * 4 + ((255 - r) // 64)
        )
        # Début de trame : 4 octets à 0 (32 bits à 0).
        for _ in range(4):
            self.envoyer_octet(0)
        # Couleur de la LED : préfixe, puis bleu, vert, rouge (ordre de la puce P9813).
        self.envoyer_octet(prefixe)
        self.envoyer_octet(b)
        self.envoyer_octet(g)
        self.envoyer_octet(r)
        # Fin de trame : 4 octets à 0. La LED affiche alors la couleur.
        for _ in range(4):
            self.envoyer_octet(0)

    def eteindre(self) -> None:
        """
        Éteint la LED RGB.
        Hypothèse : La LED RGB est branchée et alimentée, et les broches ont été configurées en sortie par __init__.
        Retourne : rien.
        """
        self.afficher(0, 0, 0)

    def fermer(self) -> None:
        """
        Ferme la connexion avec la LED RGB.
        Hypothèses : les broches ont été configurées par __init__ ; la LED garde sa dernière couleur après la fermeture (constat sur le Pi), donc appeler eteindre() avant.
        Retourne : rien.
        """
        # Remet seulement nos deux broches en entrée, sans toucher aux autres (bouton, buzzer, etc.).
        GPIO.cleanup([self.horloge, self.donnees])
