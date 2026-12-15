import time

import smbus2

ADRESSE_I2C = 0x53
REGISTRE_BW_RATE = 0x2C
REGISTRE_POWER_CTL = 0x2D
REGISTRE_DATA_FORMAT = 0x31
REGISTRE_DONNEES = 0x32

VALEUR_MODE_MESURE = 0x08
VALEUR_PLEINE_RESOLUTION_16G = 0x0B
VALEUR_FREQUENCE_100_HZ = 0x0A
G_PAR_UNITE = 0.0039


def assembler_deux_octets(octet_bas: int, octet_haut: int) -> int:
    """
    Assemble deux octets en un entier signé sur 16 bits.
    Hypothèses : octet_bas et octet_haut sont des entiers entre 0 et 255.
    Retourne : l'entier signé, entre -32768 et 32767, formé par les deux octets.
    """
    # Comme en base 10, pour obtenir le nombre 1234, on aurait 34 + 100 * 12.
    valeur = octet_bas + 256 * octet_haut
    # La moitié des valeurs sont des valeurs négatives (entiers signés sur 16 bits).
    if valeur >= 256 * 256 // 2:
        valeur = valeur - 256 * 256
    return valeur


class Accelerometre:
    """
    Représente l'accéléromètre ADXL345 branché sur le bus I2C.
    Hypothèses : le capteur est branché sur le bus I2C et alimenté.
    Retourne : un objet qui permet de lire les trois axes avec lire().
    """

    def __init__(self, numero_bus: int = 1, adresse: int = ADRESSE_I2C) -> None:
        """
        Initialise l'accéléromètre.
        Hypothèses : l'accéléromètre est branché sur le bus I2C et est alimenté.
        Retourne : rien.
        """
        self.adresse = adresse
        self.bus = smbus2.SMBus(numero_bus)
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure l'accéléromètre pour la lecture des données.
        Hypothèses : l'accéléromètre est branché sur le bus I2C et est alimenté.
        Retourne : rien.
        """
        # Active le mode mesure en écrivant sa valeur dans le registre POWER_CTL.
        self.bus.write_byte_data(self.adresse, REGISTRE_POWER_CTL, VALEUR_MODE_MESURE)
        # Configure le format des données en pleine résolution, avec une plage de ±16 g.
        self.bus.write_byte_data(
            self.adresse, REGISTRE_DATA_FORMAT, VALEUR_PLEINE_RESOLUTION_16G
        )
        # Configure la fréquence d'échantillonnage à 100 Hz dans le registre BW_RATE.
        self.bus.write_byte_data(
            self.adresse, REGISTRE_BW_RATE, VALEUR_FREQUENCE_100_HZ
        )
        time.sleep(0.1)

    def lire(self) -> tuple[float, float, float]:
        """
        Lit les données de l'accéléromètre.
        Hypothèses : l'accéléromètre est configuré et alimenté.
        Retourne : un tuple (x, y, z) contenant les valeurs des axes en g.
        """
        octets = self.bus.read_i2c_block_data(self.adresse, REGISTRE_DONNEES, 6)
        x = assembler_deux_octets(octets[0], octets[1])
        y = assembler_deux_octets(octets[2], octets[3])
        z = assembler_deux_octets(octets[4], octets[5])
        return x * G_PAR_UNITE, y * G_PAR_UNITE, z * G_PAR_UNITE

    def fermer(self) -> None:
        """
        Ferme la connexion avec l'accéléromètre.
        Hypothèses : le bus n'a pas déjà été fermé.
        Retourne : rien.
        """
        self.bus.close()
