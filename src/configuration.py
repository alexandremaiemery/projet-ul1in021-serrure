"""
Réglages communs de la serrure et du site web.

Description : regroupe en un seul endroit les valeurs réglables du projet
(adresse du site, chemins des dossiers et de la base). Les chemins sont
relatifs : les programmes se lancent depuis la racine du dépôt.
Branchement : aucun.
Documentation : https://fastapi.tiangolo.com/advanced/templates/
Auteur : Alexandre MAI--EMERY
"""

# 0.0.0.0 : le site est joignable depuis le réseau local (jour de la démo)
# et par Tailscale. Toute personne sur le même réseau peut l'ouvrir.
ADRESSE_SITE: str = "0.0.0.0"
PORT_SITE: int = 8000

DOSSIER_PAGES: str = "src/site_web/templates"
DOSSIER_STATIQUE: str = "src/site_web/static"

CHEMIN_BASE: str = "data/serrure.db"

# Temps entre deux lectures des commandes du site par la serrure, en secondes.
# Pendant ce temps, la serrure attend une première frappe.
INTERVALLE_COMMANDES: float = 1.0
