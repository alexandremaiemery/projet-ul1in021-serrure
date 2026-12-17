#!/usr/bin/env bash
# Met à jour le projet sur le Raspberry Pi : récupère main depuis GitHub,
# installe les dépendances dans le .venv, puis redémarre le service.
# Lancement sur le Pi, depuis la racine du dépôt : ./scripts/maj.sh
# Le script refuse de tourner si la branche courante n'est pas main.
# Auteur : Alexandre MAI--EMERY

# Arrête le script à la première erreur (-e) ou variable inconnue (-u).
set -eu

dossier_projet="/home/raspi/projet-ul1in021-serrure"
nom_service="serrure.service"

cd "$dossier_projet"

# Le Pi ne se met à jour que depuis main, la branche stable.
branche=$(git branch --show-current)
if [ "$branche" != "main" ]; then
    echo "Arrêt : la branche courante est '$branche', pas 'main'."
    exit 1
fi

echo "Récupération du code depuis GitHub..."
git pull --ff-only

# Installe les dépendances listées dans requirements.txt dans le .venv.
echo "Installation des dépendances..."
.venv/bin/pip install -r requirements.txt

if systemctl cat "$nom_service" > /dev/null 2>&1; then
    echo "Redémarrage du service $nom_service..."
    sudo systemctl restart "$nom_service"
    systemctl status "$nom_service" --no-pager
else
    echo "Service $nom_service introuvable : redémarrage ignoré."
fi
