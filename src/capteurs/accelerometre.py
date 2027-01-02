"""
Lecture de l'accéléromètre Grove 3-Axis Digital Accelerometer (±16 g).

Le module contient la classe Accelerometre, qui lit les trois axes de la
puce ADXL345 sur le bus I2C, et deux fonctions de calcul utilisées pour
interpréter les mesures.

Branchement : port I2C du Grove Base HAT (adresse 0x53).
Documentation : fiche technique ADXL345 (Analog Devices, Rev. G) :
https://www.analog.com/media/en/technical-documentation/data-sheets/adxl345.pdf
Auteur : Alexandre MAI--EMERY
"""

import time

import smbus2

# Adresse de l'accéléromètre sur le bus I2C.
ADRESSE_I2C: int = 0x53
# Registres de la puce utilisés par le programme.
REGISTRE_BW_RATE: int = 0x2C
REGISTRE_POWER_CTL: int = 0x2D
REGISTRE_DATA_FORMAT: int = 0x31
REGISTRE_DONNEES: int = 0x32
# Valeurs écrites dans ces registres.
VALEUR_VEILLE: int = 0x00
VALEUR_MODE_MESURE: int = 0x08
VALEUR_PLEINE_RESOLUTION_16G: int = 0x0B
VALEUR_FREQUENCE_100_HZ: int = 0x0A
# En pleine résolution, une unité de la puce vaut 3,9 mg, soit 0,0039 g.
G_PAR_UNITE: float = 0.0039
# Temps laissé à la puce pour produire ses premières mesures, en secondes.
ATTENTE_DEMARRAGE: float = 0.1


def assembler_deux_octets(octet_bas: int, octet_haut: int) -> int:
    """
    Assemble deux octets en un entier signé sur 16 bits.

    Paramètres :
    - octet_bas : octet de poids faible ;
    - octet_haut : octet de poids fort.
    Hypothèses : octet_bas et octet_haut sont des entiers entre 0 et 255.
    Retourne : l'entier signé formé par les deux octets, entre -32768 et
    32767.
    """
    # Même principe que 1234 = 34 + 100 * 12, avec 256 à la place de 100.
    valeur = octet_bas + 256 * octet_haut
    # La moitié haute des valeurs (32768 à 65535) code les nombres négatifs
    # (complément à deux sur 16 bits).
    if valeur >= 256 * 256 // 2:
        valeur = valeur - 256 * 256
    return valeur


def calculer_norme(x: float, y: float, z: float) -> float:
    """
    Calcule la norme du vecteur d'accélération (x, y, z).

    Paramètres :
    - x : accélération sur l'axe X ;
    - y : accélération sur l'axe Y ;
    - z : accélération sur l'axe Z.
    Hypothèses : x, y et z sont exprimés dans la même unité (le g).
    Retourne : la norme du vecteur, dans la même unité ; environ 1 g quand
    le capteur est immobile.
    """
    return (x**2 + y**2 + z**2) ** (1 / 2)


class Accelerometre:
    """
    Accéléromètre ADXL345 branché sur le bus I2C du Raspberry Pi.

    Hypothèses : le capteur est branché sur un port I2C du HAT, alimenté,
    et répond à l'adresse 0x53.
    """

    def __init__(
        self, numero_bus: int = 1, adresse: int = ADRESSE_I2C
    ) -> None:
        """
        Ouvre le bus I2C et configure l'accéléromètre.

        Paramètres :
        - numero_bus : numéro du bus I2C (1 sur le Raspberry Pi 4) ;
        - adresse : adresse I2C du capteur.
        Hypothèses : aucune.
        Retourne : rien.
        """
        # Mémorise l'adresse pour les autres méthodes.
        self.adresse = adresse
        # Ouvre le bus I2C : toutes les lectures et écritures passent par lui.
        self.bus = smbus2.SMBus(numero_bus)
        # Configure la puce tout de suite, pour qu'elle soit prête à mesurer.
        self._configurer()

    def _configurer(self) -> None:
        """
        Règle le format et la fréquence, puis active le mode mesure.

        Hypothèses : le bus est ouvert et la puce répond à self.adresse.
        Retourne : rien.
        """
        # La fiche technique recommande de tout régler en veille, puis
        # d'activer le mode mesure en dernier.
        self.bus.write_byte_data(
            self.adresse, REGISTRE_POWER_CTL, VALEUR_VEILLE
        )
        # Pleine résolution, avec une plage de ±16 g.
        self.bus.write_byte_data(
            self.adresse, REGISTRE_DATA_FORMAT, VALEUR_PLEINE_RESOLUTION_16G
        )
        # 100 mesures par seconde (valeur par défaut de la puce).
        self.bus.write_byte_data(
            self.adresse, REGISTRE_BW_RATE, VALEUR_FREQUENCE_100_HZ
        )
        # Active le mode mesure.
        self.bus.write_byte_data(
            self.adresse, REGISTRE_POWER_CTL, VALEUR_MODE_MESURE
        )
        # Laisse à la puce le temps de produire ses premières mesures.
        time.sleep(ATTENTE_DEMARRAGE)

    def lire(self) -> tuple[float, float, float]:
        """
        Lit l'accélération sur les trois axes.

        Hypothèses : l'accéléromètre a été configuré par __init__ et le bus
        n'est pas fermé.
        Retourne : un tuple (x, y, z), en g.
        """
        # Lit les six octets d'un seul coup (registres 0x32 à 0x37), pour
        # que les trois axes viennent de la même mesure.
        octets = self.bus.read_i2c_block_data(
            self.adresse, REGISTRE_DONNEES, 6
        )
        # Pour chaque axe : octet bas, puis octet haut.
        x = assembler_deux_octets(octets[0], octets[1])
        y = assembler_deux_octets(octets[2], octets[3])
        z = assembler_deux_octets(octets[4], octets[5])
        # Convertit les unités de la puce en g.
        return x * G_PAR_UNITE, y * G_PAR_UNITE, z * G_PAR_UNITE

    def fermer(self) -> None:
        """
        Ferme le bus I2C.

        Hypothèses : le bus n'a pas déjà été fermé.
        Retourne : rien.
        """
        self.bus.close()
