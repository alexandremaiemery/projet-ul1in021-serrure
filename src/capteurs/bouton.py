from RPi import GPIO

BROCHE_BOUTON = 24


class Bouton:
    """
    Représente un bouton poussoir branché sur un port numérique du HAT.
    Hypothèse : le fil du bouton est branché sur le port numérique D24 du HAT
    (broche 24) ; le bouton est alimenté.
    Retourne : un objet qui permet de lire l'état du bouton avec est_appuye().
    """

    def __init__(self, broche: int = BROCHE_BOUTON) -> None:
        """
        Initialise le bouton avec la broche GPIO spécifiée.
        Hypothèse : le numéro de la broche GPIO est celui d'un port numérique
        du HAT et le fil du bouton y est branché.
        Retourne : rien.
        """
        # Mémorise le numéro de broche pour les autres méthodes.
        self.broche = broche
        # Configure la broche tout de suite, pour que le bouton soit prêt.
        self._configurer()

    def _configurer(self) -> None:
        """
        Configure la broche GPIO en entrée, sans résistance de tirage interne.
        Hypothèse : aucune autre partie du programme n'utilise une autre
        numérotation que BCM.
        Retourne : rien.
        """
        # Choisit la numérotation BCM : les numéros GPIO du processeur,
        # ceux imprimés sur le HAT (24 pour D24).
        GPIO.setmode(GPIO.BCM)
        # Déclare la broche en entrée : le Pi lit le signal du bouton,
        # 1 (3,3 V) ou 0 (0 V).
        GPIO.setup(self.broche, GPIO.IN)

    def est_appuye(self) -> bool:
        """
        Vérifie si le bouton est appuyé.
        Hypothèse : la broche a été configurée en entrée par __init__ ; le
        bouton est branché sur la broche donnée et donne HIGH (1) quand il
        est appuyé et LOW (0) quand il est relâché (wiki Seeed du Grove
        Button).
        Retourne : True si le bouton est appuyé, False sinon.
        """
        # Lit l'état de la broche : 1 si le bouton est appuyé, 0 sinon.
        return GPIO.input(self.broche) == 1

    def fermer(self) -> None:
        """
        Libère la broche GPIO utilisée par le bouton.
        Hypothèse : la broche a été configurée en entrée par __init__.
        Retourne : rien.
        """
        GPIO.cleanup(self.broche)
