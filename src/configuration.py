"""
Réglages communs de la serrure et du site web.

Description : regroupe en un seul endroit les valeurs réglables du projet
(adresse du site, chemins des dossiers et de la base). Les chemins sont
relatifs : les programmes se lancent depuis la racine du dépôt.
Branchement : aucun.
Documentation : https://fastapi.tiangolo.com/advanced/templates/
Auteur : Alexandre MAI--EMERY
"""

ADRESSE_SITE: str = "127.0.0.1"
PORT_SITE: int = 8000

DOSSIER_PAGES: str = "src/site_web/templates"
DOSSIER_STATIQUE: str = "src/site_web/static"

CHEMIN_BASE: str = "data/serrure.db"

# Pause du programme de la serrure entre deux lectures des commandes, en
# secondes.
INTERVALLE_COMMANDES: float = 1.0
