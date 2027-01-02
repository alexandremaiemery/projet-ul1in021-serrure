"""
Commande de la Grove Chainable RGB LED v2.0 (puce P9813).

Le module contient la classe LedRgb, qui envoie une couleur à la LED par
deux fils (horloge et données), et la fonction calculer_prefixe, qui
calcule l'octet de contrôle placé avant chaque couleur. La LED signale le
résultat d'une tentative : vert si accepté, rouge si refusé (F5).

Branchement : port numérique D26 du Grove Base HAT, câble côté IN de la LED
(fil jaune = horloge, broche 26 ; fil blanc = données, broche 27). La LED
fonctionne en 3,3 V sur le module testé le 15 décembre 2026, en dehors des
valeurs de la fiche technique (5 V).
Documentation : wiki Seeed et bibliothèque ChainableLED (protocole) :
https://wiki.seeedstudio.com/Grove-Chainable_RGB_LED/
https://github.com/pjpmarques/ChainableLED
Auteur : Alexandre MAI--EMERY
"""

import time

from RPi import GPIO

# Broches BCM du port D26 : fil jaune (CI, horloge) et fil blanc (DI,
# données).
BROCHE_HORLOGE: int = 26
BROCHE_DONNEES: int = 27
# Pause entre deux changements d'état des broches, en secondes.
PAUSE: float = 0.0001


def calculer_prefixe(rouge: int, vert: int, bleu: int) -> int:
    """
    Calcule l'octet de contrôle envoyé avant une couleur.

    Paramètres :
    - rouge : intensité du rouge ;
    - vert : intensité du vert ;
    - bleu : intensité du bleu.
    Hypothèses : rouge, vert et bleu sont des entiers entre 0 et 255.
    Retourne : l'octet de contrôle, entre 192 et 255 : deux bits à 1, puis
    l'inverse des deux bits de poids fort du bleu, du vert et du rouge.
    """
    # 192 correspond aux deux bits à 1 du début de l'octet.
    # (255 - x) // 64 donne l'inverse des deux bits de poids fort de x, sous
    # la forme d'un nombre entre 0 et 3 ; on le place ensuite au bon rang
    # en multipliant par 16 (bleu), par 4 (vert) ou par 1 (rouge).
    return (
        192
        + ((255 - bleu) // 64) * 16
        + ((255 - vert) // 64) * 4
        + (255 - rouge) // 64
    )


class LedRgb:
    """
    Grove Chainable RGB LED v2.0 branchée sur un port numérique du HAT.

    Hypothèses : le câble côté IN de la LED est branché sur le port D26
    (broches 26 et 27) et la LED est alimentée par ce port.
    """

    def __init__(
        self, horloge: int = BROCHE_HORLOGE, donnees: int = BROCHE_DONNEES
    ) -> None:
        """
        Configure les broches de l'horloge et des données de la LED.

        Paramètres :
        - horloge : numéro BCM de la broche de l'horloge (fil jaune, CI) ;
        - donnees : numéro BCM de la broche des données (fil blanc, DI).
        Hypothèses : les deux broches sont celles du port où le câble IN de la
        LED est branché.
        Retourne : rien.
        """
        # Mémorise les numéros de broches pour les autres méthodes.
        self.horloge = horloge
        self.donnees = donnees
        # Configure les broches tout de suite, pour que la LED soit prête.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure les deux broches en sortie.

        Hypothèses : le reste du programme utilise aussi la numérotation BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur, ceux
        # imprimés sur le HAT (26 et 27 pour D26).
        GPIO.setmode(GPIO.BCM)
        # Déclare les deux broches en sortie : le Pi envoie à la LED
        # 1 (3,3 V) ou 0 (0 V).
        GPIO.setup(self.horloge, GPIO.OUT)
        GPIO.setup(self.donnees, GPIO.OUT)

    def _envoyer_bit(self, bit: int) -> None:
        """
        Envoie un bit à la LED.

        Paramètres :
        - bit : valeur du bit à envoyer.
        Hypothèses : bit vaut 0 ou 1 ; les broches sont configurées en sortie.
        Retourne : rien.
        """
        # Pose le bit sur le fil de données ; la LED ne le lit pas encore.
        GPIO.output(self.donnees, bool(bit))
        # Descend l'horloge pour préparer le top suivant.
        GPIO.output(self.horloge, GPIO.LOW)
        # Laisse les signaux se stabiliser.
        time.sleep(PAUSE)
        # Remonte l'horloge : ce passage de 0 à 1 fait lire le bit à la LED.
        GPIO.output(self.horloge, GPIO.HIGH)
        time.sleep(PAUSE)

    def _envoyer_octet(self, octet: int) -> None:
        """
        Envoie un octet à la LED, bit de poids fort en premier.

        Paramètres :
        - octet : valeur de l'octet à envoyer.
        Hypothèses : octet est un entier entre 0 et 255 ; les broches sont
        configurées en sortie.
        Retourne : rien.
        """
        # Parcourt les 8 bits, du rang 7 (poids fort) au rang 0.
        for rang in range(7, -1, -1):
            # octet // 2**rang décale l'octet vers la droite ; % 2 garde
            # le bit de ce rang.
            self._envoyer_bit((octet // 2**rang) % 2)

    def afficher(self, rouge: int, vert: int, bleu: int) -> None:
        """
        Allume la LED avec la couleur donnée.

        Paramètres :
        - rouge : intensité du rouge ;
        - vert : intensité du vert ;
        - bleu : intensité du bleu.
        Hypothèses : rouge, vert et bleu sont des entiers entre 0 et 255 ; les
        broches sont configurées en sortie.
        Retourne : rien.
        """
        # Début de trame : 4 octets à 0.
        for _ in range(4):
            self._envoyer_octet(0)
        # Couleur : octet de contrôle, puis bleu, vert et rouge (ordre de la
        # puce P9813).
        self._envoyer_octet(calculer_prefixe(rouge, vert, bleu))
        self._envoyer_octet(bleu)
        self._envoyer_octet(vert)
        self._envoyer_octet(rouge)
        # Fin de trame : 4 octets à 0 ; la LED affiche alors la couleur.
        for _ in range(4):
            self._envoyer_octet(0)

    def eteindre(self) -> None:
        """
        Éteint la LED.

        Hypothèses : les broches sont configurées en sortie.
        Retourne : rien.
        """
        self.afficher(0, 0, 0)

    def fermer(self) -> None:
        """
        Libère les deux broches de la LED.

        Hypothèses : les broches ont été configurées par __init__. La LED
        garde sa dernière couleur après la fermeture (constat sur le Pi) :
        appeler eteindre() avant pour l'éteindre.
        Retourne : rien.
        """
        # Remet seulement nos deux broches en entrée, sans toucher à celles
        # des autres éléments (bouton, buzzer, servomoteur).
        GPIO.cleanup([self.horloge, self.donnees])
