"""
Création des tables de la base SQLite du projet.

Le module contient les instructions SQL des cinq tables (rythmes,
journal, commandes, etat, comptes) et les fonctions qui les créent. Le site
et le programme de la serrure échangent par ces tables : le site écrit les
commandes, la serrure les lit et écrit le journal et l'état de la boîte.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/sqlite3.html
Auteur : Alexandre MAI--EMERY
"""

import os
import sqlite3

from src.configuration import CHEMIN_BASE

# Un rythme : « frappes » est un texte qui liste les positions des frappes
# en doubles-croches depuis le début, séparées par des virgules ("0,4,8"),
# avec 16 doubles-croches par mesure.
CREATION_RYTHMES = """
CREATE TABLE IF NOT EXISTS rythmes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    bpm INTEGER NOT NULL,
    nombre_mesures INTEGER NOT NULL,
    frappes TEXT NOT NULL,
    tolerance_ms INTEGER NOT NULL
)
"""

# Le journal : une ligne par événement (F6).
CREATION_JOURNAL = """
CREATE TABLE IF NOT EXISTS journal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_heure TEXT NOT NULL,
    type_evenement TEXT NOT NULL,
    resultat TEXT NOT NULL,
    nom_rythme TEXT
)
"""

# Les commandes : écrites par le site, lues par la serrure. Le statut vaut
# "en_attente" puis "faite".
CREATION_COMMANDES = """
CREATE TABLE IF NOT EXISTS commandes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL,
    date_heure TEXT NOT NULL,
    statut TEXT NOT NULL
)
"""

# L'état de la boîte : écrit par la serrure, lu par le site. Par exemple
# la ligne ("statut_boite", "verrouillee").
CREATION_ETAT = """
CREATE TABLE IF NOT EXISTS etat (
    nom TEXT PRIMARY KEY,
    valeur TEXT NOT NULL
)
"""

# Les comptes : le mot de passe n'est jamais enregistré, seulement son
# empreinte et le sel qui a servi à la calculer (F10).
CREATION_COMPTES = """
CREATE TABLE IF NOT EXISTS comptes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    adresse_mail TEXT NOT NULL UNIQUE,
    empreinte TEXT NOT NULL,
    sel TEXT NOT NULL
)
"""

INSTRUCTIONS_CREATION = (
    CREATION_RYTHMES,
    CREATION_JOURNAL,
    CREATION_COMMANDES,
    CREATION_ETAT,
    CREATION_COMPTES,
)


def creer_tables(connexion: sqlite3.Connection) -> None:
    """
    Crée les cinq tables dans la base reliée à la connexion.

    Les tables qui existent déjà ne sont pas modifiées.

    Hypothèses : la connexion est ouverte ; l'appelant fait le commit et
    ferme la connexion.
    Retourne : rien.
    """
    for instruction in INSTRUCTIONS_CREATION:
        connexion.execute(instruction)


def preparer_base(chemin: str = CHEMIN_BASE) -> None:
    """
    Crée le dossier de la base s'il manque, puis les tables.

    Hypothèses : le chemin commence par un dossier (par exemple
    "data/serrure.db").
    Retourne : rien.
    """
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    connexion = sqlite3.connect(chemin)
    creer_tables(connexion)
    connexion.commit()
    connexion.close()
