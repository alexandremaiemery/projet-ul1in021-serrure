---
title: Serrure à frappes
subtitle: Rapport final
date: 2027-01-07
author: Alexandre MAI--EMERY, Tony VAN HYFTE, Wojciech LYSZKOWSKI-ZACHAREK, Axel GOURBILLEAU
---

# Serrure à frappes

## Rapport final

**Auteurs :** Alexandre MAI--EMERY, Tony VAN HYFTE, Wojciech LYSZKOWSKI-ZACHAREK, Axel GOURBILLEAU

UL1IN021 (éléments de programmation), Sorbonne Université, 2026-2027, groupe MI7-A

<!-- DÉBUT DU MODE D'EMPLOI : à supprimer avant le rendu -->

> [!CAUTION]
> **MODE D'EMPLOI POUR LE GROUPE (bloc à supprimer avant le rendu)**
>
> Rapport à rendre sur Moodle le jeudi 7 janvier 2027. Pour trouver vos parties : Ctrl + F (Cmd + F sur Mac), puis `À COMPLÉTER : ` suivi de votre prénom en majuscules, par exemple `À COMPLÉTER : TONY`. `À COMPLÉTER : GROUPE` concerne tout le monde.
>
> Une fois la partie écrite, supprimez le bloc orange ou la mention dans le tableau. N'écrivez que ce qui est vraiment fait et testé.
>
> | Membre | Parties à écrire |
> | --- | --- |
> | Tony | 2.4 (comptes), 3.2, 4.1 (F3, F5, F6, F7, F8, F9, F10), 4.3, 5.2, 6.4, 7 |
> | Wojciech | 1.3 (boîte), 3.2, 4.1 (F7, F8, F15), 4.4, 5.2, 6.4, 7 |
> | Axel | 3.2, 4.1 (F11, F13, F14, F16, F21), 4.5, 5.2, 6.4, 7 |
> | Alexandre | 4.1 (F1, F2, F4, F12, F20), 4.2 (essais dans la boîte), 6.1, 6.4 |
> | Groupe | 5.3 (tests d'intégration), 6.1 à 6.3 |

<!-- FIN DU MODE D'EMPLOI -->

---

## 1. Introduction

### 1.1 Description générale

Notre projet est une **serrure à frappes** : une boîte dont le couvercle ne s'ouvre que si l'on frappe dessus un rythme enregistré à l'avance. Un accéléromètre détecte les frappes. Un Raspberry Pi mesure les intervalles de temps entre elles et les compare à ceux des rythmes enregistrés, avec une marge de tolérance. Si le rythme correspond, la LED RGB s'allume en vert et un servomoteur déverrouille le couvercle. Sinon, la LED s'allume en rouge, un buzzer sonne et la boîte reste verrouillée. Chaque tentative est enregistrée dans une base de données. Un site web permet de gérer les rythmes, de consulter le journal des événements et de voir l'état de la boîte.

C'est un **démonstrateur** à but ludique, pas un moyen de verrouillage fiable : un rythme peut se deviner en écoutant, et nous ne cherchons pas à l'empêcher.

### 1.2 Objectifs

Les objectifs sont ceux de l'analyse fonctionnelle ([analyse.md](analyse.md)). Le projet est réussi si, pendant la démonstration :

1. le super-administrateur peut ajouter et supprimer des rythmes depuis le site ;
2. frapper un rythme enregistré déverrouille la boîte (ou, en version minimale, allume la LED en vert) ;
3. un mauvais rythme laisse la boîte verrouillée ;
4. les tentatives, réussies ou refusées, se lisent dans le journal du site.

### 1.3 Précisions ajoutées depuis l'analyse

**Conditions d'utilisation.** La boîte doit rester immobile et posée sur un support stable, car le programme repère une frappe par rapport à une mesure faite au repos. Elle n'a pas besoin d'être parfaitement droite : cette mesure est refaite à chaque retour à l'état verrouillé.

**Durée d'une tentative.** Un rythme dure au plus 10 secondes. L'écoute se termine donc 10,5 secondes après la première frappe. Le résultat n'est donné qu'à ce moment-là.

**Réalisation de la boîte.** L'analyse prévoyait une boîte conçue avec l'aide de l'IA. Finalement, Wojciech la conçoit lui-même, pour une impression en 3D.

> [!WARNING]
> **À COMPLÉTER : WOJCIECH** (boîte)
>
> Conception, impression, état final de la boîte, place du Raspberry Pi, de l'accéléromètre, du servomoteur et du bouton. Si la boîte n'est pas finie, dire quelle solution de repli est utilisée pour la démonstration.

---

## 2. Schéma général du projet

### 2.1 Le dispositif

![Schéma général du dispositif final](images/schema_final.png)

*Figure 1 : schéma général du dispositif final*

1. La personne frappe sur la boîte ou appuie sur le bouton.
2. L'accéléromètre et le bouton sont lus par le programme de la serrure.
3. Le programme lit les rythmes et les demandes d'ouverture, puis écrit le journal et l'état de la boîte.
4. Il commande le servomoteur, la LED RGB et le buzzer.
5. Le site lit et écrit les rythmes, lit le journal et l'état de la boîte, et dépose les demandes d'ouverture.
6. Le super-administrateur utilise le site avec un navigateur, sur le réseau local.

Deux programmes séparés tournent sur le Raspberry Pi : celui de la **serrure** (`src/serrure/`) et le **site** (`src/site_web/`). Ils ne s'appellent jamais directement : ils échangent par la base SQLite. Nous avons fait ce choix pour trois raisons :

- la serrure lit le capteur en continu ; réunir les deux programmes aurait demandé des notions que nous n'avons pas vues en cours (threads ou programmation asynchrone) ;
- le site n'utilise pas les bibliothèques du matériel, donc il peut se lancer sur nos ordinateurs, y compris sous Windows ;
- si le site s'arrête, la boîte continue de fonctionner.

### 2.2 Mise en œuvre des contraintes

| Contrainte | Mise en œuvre |
| --- | --- |
| Au moins un capteur et un actionneur via un Raspberry Pi | Capteurs : accéléromètre ADXL345 (frappes) et bouton. Sorties : servomoteur FS90 (verrou), LED RGB et buzzer |
| Enregistrement des données dans une base | Base SQLite. Chaque tentative, ouverture depuis le site et refermeture est écrite dans la table `journal` avec sa date et son résultat. L'état de la boîte est dans la table `etat` |
| Site web | Site FastAPI avec des pages HTML et CSS : rythmes, journal, état de la boîte, paramètres |
| Interaction avec un humain | Frappes sur la boîte, appui sur le bouton, couleur de la LED, son du buzzer, mouvement du verrou, actions sur le site |

### 2.3 Changements par rapport à l'analyse fonctionnelle

| Sujet | Analyse fonctionnelle | Projet final | Raison |
| --- | --- | --- | --- |
| Échange entre le site et la serrure | Échange direct pour l'ouverture depuis le site et l'écoute spéciale | Échange par la base : le site écrit une demande dans la table `commandes`, la serrure la lit environ toutes les secondes quand elle attend | Deux programmes séparés, plus simples à écrire et à tester |
| Tables de la base | Rythmes, comptes, journal | Tables `commandes` et `etat` ajoutées | Conséquence de l'échange par la base |
| Détection d'une frappe | « Repère chaque frappe », sans méthode | Comparaison de la norme de l'accélération à une référence mesurée au repos | Une seule valeur à surveiller, méthode testée sur le Pi |
| Capteur de frappes | Accéléromètre, avec trois solutions de repli | Accéléromètre seul | 48 frappes détectées sur 50 pendant les premiers essais |
| Buzzer (F20) | Double le signal de la LED | Sonne seulement quand une tentative est refusée | Il était disponible et déjà programmé, il serait resté inutilisé |
| Conception de la boîte | Avec l'aide de l'IA | Conçue par Wojciech | Initiative de Wojciech |
| Connexion au site (F11) | Combinaison frappée, ou mot de passe | Adresse mail et mot de passe ; la combinaison frappée est reportée | Ne pas ajouter de travail juste avant la démonstration |

### 2.4 La base de données

Les tables sont créées automatiquement au démarrage de chaque programme (`src/base_de_donnees/creation.py`). Le fichier de la base n'est jamais dans le dépôt.

| Table | Contenu | Écrite par | Lue par |
| --- | --- | --- | --- |
| `rythmes` | Nom, BPM, nombre de mesures, positions des frappes, tolérance | Site | Site, serrure |
| `journal` | Date et heure, type d'événement, résultat, nom du rythme reconnu | Serrure, site | Site |
| `commandes` | Demandes d'ouverture, « en attente » puis « faite » | Site | Serrure |
| `etat` | État de la boîte, verrouillée ou ouverte | Serrure | Site |

Les positions des frappes sont comptées en doubles-croches depuis le début du rythme, avec 16 doubles-croches par mesure : `0,4,8,12` représente quatre frappes, une sur chaque temps de la première mesure. Les intervalles en millisecondes se calculent ensuite avec le BPM.

> [!WARNING]
> **À COMPLÉTER : TONY** (comptes)
>
> Table des comptes et protection du mot de passe, si elles sont dans la version finale. Ajouter la ligne correspondante dans le tableau.

---

## 3. Scénarios d'usage et interface humain-machine

### 3.1 Sur la boîte

| Scénario | Ce que fait la personne | Ce qui se passe |
| --- | --- | --- |
| 1. Déverrouiller la boîte | Elle frappe un rythme enregistré | LED verte, le verrou s'ouvre |
| 2. Tentative refusée | Elle frappe un rythme inconnu | LED rouge et un bip, la boîte reste verrouillée |
| 3. Refermer la boîte | Elle appuie sur le bouton | Le verrou se referme |

La LED éteinte indique que la boîte est prête à écouter. Chacun de ces événements est écrit dans le journal. Les numéros des scénarios sont ceux de l'analyse fonctionnelle.

### 3.2 Sur le site

Le site contient une page pour les rythmes, le journal, l'état de la boîte, les paramètres et la connexion. Les pages ont été faites par Wojciech, d'après la maquette de l'analyse ([maquette_rythme.html](images/maquette_rythme.html)). Alexandre a ajouté les pages du journal, de la boîte et du premier lancement.

> [!WARNING]
> **À COMPLÉTER : WOJCIECH**
>
> Une ou deux captures d'écran (à mettre dans `images/`) et, en quelques phrases, ce qui a changé entre la maquette et la page finale.

> [!WARNING]
> **À COMPLÉTER : TONY**, **À COMPLÉTER : WOJCIECH**, **À COMPLÉTER : AXEL**
>
> Une ligne par scénario réalisé sur le site.
>
> | Scénario | Ce que fait la personne | Ce qui se passe |
> | --- | --- | --- |
> | Créer, modifier ou supprimer un rythme (Wojciech, Tony) | | |
> | Premier lancement (Tony) | | |
> | Se connecter, consulter le journal, ouvrir la boîte (Axel) | | |

---

## 4. Réalisations

### 4.1 Tableau des fonctionnalités

Une importance inférieure ou égale à 3 est indispensable.

| n° | Fonctionnalité | Importance | Membre | État | Test |
| --- | --- | --- | --- | --- | --- |
| 1 | Détecter les frappes | 1 | Alexandre | 🟠 **À COMPLÉTER : ALEXANDRE** | `test_detection`, `essai_frappes` : 48 frappes détectées sur 50 |
| 2 | Mesurer le rythme | 1 | Alexandre | 🟠 **À COMPLÉTER : ALEXANDRE** | `test_mesure` |
| 3 | Comparer le rythme | 1 | Tony | 🟠 **À COMPLÉTER : TONY** | 🟠 |
| 4 | Commander le verrou | 4 | Alexandre | 🟠 **À COMPLÉTER : ALEXANDRE** | `test_servomoteur`, `essai_servomoteur`, `essai_boite` |
| 5 | Signaler le résultat | 2 | Tony (commande de la LED : Alexandre) | 🟠 **À COMPLÉTER : TONY** | LED seule : `test_led_rgb`, `essai_led`. Signal du résultat : 🟠 |
| 6 | Enregistrer le journal | 2 | Tony | 🟠 **À COMPLÉTER : TONY** | 🟠 |
| 7 | Créer un rythme | 2 | Wojciech et Tony | 🟠 **À COMPLÉTER : WOJCIECH**, **À COMPLÉTER : TONY** | 🟠 |
| 8 | Modifier ou supprimer un rythme | 2 | Wojciech et Tony | 🟠 **À COMPLÉTER : WOJCIECH**, **À COMPLÉTER : TONY** | 🟠 |
| 9 | Refuser un rythme trop proche | 3 | Tony | 🟠 **À COMPLÉTER : TONY** | 🟠 |
| 10 | Créer le compte super-administrateur | 3 | Tony | 🟠 **À COMPLÉTER : TONY** | 🟠 |
| 11 | Se connecter | 3 | Axel | 🟠 **À COMPLÉTER : AXEL** | 🟠 |
| 12 | Gérer le statut de la boîte | 3 | Alexandre | 🟠 **À COMPLÉTER : ALEXANDRE** | `test_statut`, `test_etat`, `essai_boite` |
| 13 | Consulter le journal | 3 | Axel | 🟠 **À COMPLÉTER : AXEL** | 🟠 |
| 14 | Jouer le rythme | 4 | Axel | 🟠 **À COMPLÉTER : AXEL** | 🟠 |
| 15 | Régler la tolérance | 4 | Wojciech | 🟠 **À COMPLÉTER : WOJCIECH** | 🟠 |
| 16 | Ouvrir depuis le site | 4 | Axel (côté serrure : Alexandre) | 🟠 **À COMPLÉTER : AXEL** | Côté serrure : `test_demandes`. Côté site : 🟠 |
| 17 | Créer un compte | 5 | | Non réalisée, prévue pour une version ultérieure | |
| 18 | Gérer ses propres rythmes | 5 | | Non réalisée, prévue pour une version ultérieure | |
| 19 | Supprimer un compte | 5 | | Non réalisée, prévue pour une version ultérieure | |
| 20 | Retour sonore | 5 | Alexandre | 🟠 **À COMPLÉTER : ALEXANDRE** | `essai_buzzer` |
| 21 | Modifier son mot de passe et sa combinaison | 5 | Axel | 🟠 **À COMPLÉTER : AXEL** | 🟠 |

Nous avons deux sortes de tests, dans le dossier `tests/` :

- les fichiers `test_*.py` sont des **tests automatiques** avec `assert`, sur les fonctions de calcul et sur la base. Ils ne demandent aucun matériel branché ;
- les fichiers `essai_*.py` sont des **essais du matériel**, à lancer sur le Raspberry Pi et à vérifier à l'œil ou à l'oreille.

### 4.2 Capteurs, actionneurs et programme de la serrure (Alexandre)

#### F1 : détecter les frappes

**Fonctionnement.** L'accéléromètre donne l'accélération sur trois axes, 100 fois par seconde. Le programme calcule la norme de ces trois valeurs, qui vaut environ 1 g quand la boîte ne bouge pas, à cause de la gravité. Il procède en trois temps (`src/serrure/detection.py`) :

1. il mesure la boîte au repos pendant 2 secondes ; la moyenne des normes est la **référence** ;
2. il calcule le **seuil** : 5 fois le plus grand écart à la référence pendant ce repos, sans descendre sous 0,02 g ;
3. il lit le capteur en continu ; une frappe commence quand l'écart à la référence dépasse le seuil, après plus de 0,08 seconde sans dépassement.

Le délai de 0,08 seconde évite de compter la vibration d'une frappe comme une deuxième frappe. Il doit rester plus court que le plus petit intervalle possible, une double-croche à 120 BPM, soit 0,125 seconde. Notre premier essai utilisait 0,15 seconde, ce qui aurait fait perdre des frappes dans les rythmes rapides.

Nous n'utilisons que l'**instant** des frappes, pas leur force : pendant les essais, des frappes que l'on voulait identiques donnaient des pics variant d'un facteur 6.

**Test automatique.** `tests/test_detection.py` donne à la fonction une suite de mesures écrites à la main, dont une vibration longue qui ne doit compter que pour une frappe. Il vérifie aussi le calcul du seuil et la fin de l'écoute.

**Essai sur le matériel.** Le 15 décembre 2026, avec l'accéléromètre scotché sous le couvercle d'une boîte à chaussures (`tests/essai_frappes.py`, avec l'ancien délai de 0,15 seconde) :

| Série | Frappes faites | Frappes détectées |
| --- | --- | --- |
| Frappes moyennes | 7 | 7 |
| Frappes moyennes, autre zone | 10 | 10 |
| Frappes légères | 5 | 4 |
| Aucune frappe pendant 10 secondes | 0 | 0 |
| Frappes légères, second essai | 28 | 27 |
| **Total** | **50** | **48** |

Les deux frappes manquées étaient légères. L'essai refait le 21 décembre avec le délai de 0,08 seconde a détecté toutes les frappes. Le 30 décembre, la fonction d'écoute du programme final a tourné 30 secondes sur la boîte au repos sans aucune fausse frappe.

#### F2 : mesurer le rythme

**Fonctionnement.** `mesurer_intervalles` (`src/serrure/mesure.py`) transforme les instants des frappes en intervalles, en millisecondes. On compare des intervalles et non des instants, car l'instant dépend du moment où la personne commence à frapper.

**Test.** `tests/test_mesure.py` vérifie que des frappes à 1,0 s, 1,5 s, 1,75 s et 2,75 s donnent 500, 250 et 1000 ms, et que zéro ou une frappe donne une liste vide.

#### F4 : commander le verrou

**Fonctionnement.** Le verrou est un servomoteur FS90. Sa position dépend de la durée des impulsions envoyées 50 fois par seconde : de 0,9 à 2,1 ms pour environ 120 degrés. `calculer_rapport_cyclique` (`src/actionneurs/servomoteur.py`) convertit l'angle voulu et ramène un angle trop grand ou trop petit à la limite, pour ne pas forcer le moteur. `ouvrir_verrou` et `verrouiller_au_demarrage` (`src/serrure/boite.py`) placent le verrou, puis enregistrent le nouvel état dans la base.

**Tests.** `tests/test_servomoteur.py` vérifie la conversion pour les limites, le milieu et des angles hors limites. Sur le Raspberry Pi, le 16 décembre 2026, le servomoteur seul a atteint les positions demandées, puis a tourné d'environ un quart de tour entre 10 et 110 degrés. Ces deux angles sont provisoires : ils seront réglés avec la boîte.

#### F12 : gérer le statut de la boîte

**Fonctionnement.** La boîte est « verrouillée » ou « ouverte ». Au démarrage, le programme place toujours le verrou en position fermée. La règle est dans `calculer_statut` (`src/serrure/statut.py`), séparée du matériel pour pouvoir être testée : seul un appui sur le bouton quand la boîte est ouverte change le statut. Le servomoteur ne bouge que si le statut change.

**Tests.** `tests/test_statut.py` vérifie les quatre cas :

| Statut | Bouton | Nouveau statut |
| --- | --- | --- |
| Verrouillée | Relâché | Verrouillée |
| Verrouillée | Appuyé | Verrouillée |
| Ouverte | Relâché | Ouverte |
| Ouverte | Appuyé | Verrouillée |

`tests/test_etat.py` vérifie l'enregistrement du statut dans une base temporaire. Le bouton seul a été essayé sur le Raspberry Pi le 16 décembre 2026 : lu toutes les 0,1 seconde, il manquait les appuis très brefs ; lu toutes les 0,01 seconde, il les voit.

#### F20 : retour sonore

Le buzzer sonne une demi-seconde quand une tentative est refusée. Il sonne avant la nouvelle mesure au repos, pour que sa vibration ne la fausse pas. Le buzzer seul a été essayé sur le Raspberry Pi avec `tests/essai_buzzer.py` : bips réguliers, arrêt avec le programme.

#### F16 : ouvrir depuis le site, côté serrure

`ouverture_demandee` (`src/serrure/demandes.py`) lit les demandes en attente et les marque toutes comme faites. `tests/test_demandes.py` ajoute deux demandes à la suite et vérifie qu'elles n'ouvrent la boîte qu'une fois. Les demandes faites pendant que le programme est arrêté ou que la boîte est déjà ouverte sont ignorées, pour qu'elle ne s'ouvre pas toute seule plus tard. Une demande faite pendant que quelqu'un frappe attend la fin de l'écoute et la nouvelle mesure au repos, soit environ 14 secondes au pire (calcul, non mesuré).

#### Travail en dehors du tableau des fonctionnalités

- **Commande de la LED RGB** (`src/actionneurs/led_rgb.py`), utilisée par F5. La bibliothèque Grove n'a pas de module pour cette LED : nous envoyons les bits un par un sur deux fils, d'après la documentation de sa puce. Essai du 15 décembre 2026 : vert, rouge, puis éteinte, comme prévu.
- **Programme principal** (`src/serrure/principal.py`), qui relie les capteurs, les actionneurs, la base et la comparaison. Une fonction gère la boîte verrouillée, une autre la boîte ouverte, et chacune donne le statut suivant. Il a été vérifié hors du Raspberry Pi, avec un matériel simulé et une vraie base : refus, rythme accepté, bouton, demande du site et ancienne demande ignorée.
- **Squelette du site** (`src/site_web/application.py`), configuration commune et création des tables de la base. `tests/test_creation_base.py` vérifie la création des tables.
- **Mise en service du Raspberry Pi** : accès à distance, script de mise à jour `scripts/maj.sh` et démarrage automatique du site avec systemd. Essais : le site répond depuis un autre ordinateur du réseau local, et le script refuse de s'exécuter en dehors de la branche `main`.
- **Documentation** : [README.md](README.md) et [doc/fonctionnement.md](doc/fonctionnement.md).

> [!WARNING]
> **À COMPLÉTER : ALEXANDRE** (après les essais dans la boîte)
>
> - Programme complet sur le Raspberry Pi : rythme accepté, rythme refusé, bouton, demande du site.
> - Détection dans la boîte définitive : frappes faites et détectées, rythmes rapides.
> - Angles définitifs du verrou, et tenue du servomoteur sous l'effort.
> - Résultat de tous les tests automatiques, relancés sur la version finale.
> - Colonne « État » du tableau 4.1 et partie 6.1.

### 4.3 Comparaison, journal, LED et comptes (Tony)

> [!WARNING]
> **À COMPLÉTER : TONY**
>
> Pour F3, F5, F6, F9, F10 et la partie base de F7 et F8 : comment la fonction marche, en quelques lignes, puis au moins un test avec son résultat.

### 4.4 Pages du site et boîte (Wojciech)

> [!WARNING]
> **À COMPLÉTER : WOJCIECH**
>
> Pour les pages de F7, F8 et F15 : comment elles marchent, en quelques lignes, puis au moins un test, par exemple un scénario fait dans le navigateur. Ajouter la conception et l'impression de la boîte.

### 4.5 Connexion, journal, lecture et ouverture depuis le site (Axel)

> [!WARNING]
> **À COMPLÉTER : AXEL**
>
> Pour F11, F13, F14, F16 (côté site) et F21 : comment la fonction marche, en quelques lignes, puis au moins un test avec son résultat. Dire ce qui n'est pas réalisé. Si du JavaScript est ajouté, le dire aussi dans la partie 2.2.

---

## 5. Planning prévisionnel et planning réalisé

### 5.1 Planning prévisionnel

![Planning prévisionnel](images/planning_previsionnel.png)

*Figure 2 : planning prévisionnel de l'analyse fonctionnelle (généré par IA)*

L'analyse prévoyait environ 10 jours de travail par personne, puis 3 jours de tests d'intégration en groupe.

### 5.2 Planning réalisé

Nous n'avons pas relevé le temps passé sur chaque tâche. Le planning réalisé donne donc les dates, d'après l'historique du dépôt et notre journal de projet.

**Alexandre**

| Période | Travail réalisé | Prévu dans l'analyse |
| --- | --- | --- |
| 24 au 29 novembre | Mise en service du Raspberry Pi, script de mise à jour, service systemd | Non |
| 15 au 17 décembre | Commande de l'accéléromètre, de la LED, du bouton, du buzzer et du servomoteur ; premiers essais de frappes ; revue du code | En partie (F1, F4, F12) |
| 21 au 24 décembre | Squelette du site, création des tables, démarrage automatique du site | Non |
| 28 décembre | Pages journal, boîte et premier lancement | Non |
| 29 et 30 décembre | F1 : détection des frappes | Oui, 3 jours |
| 30 décembre | F2 : mesure des intervalles | Oui, 2 jours |
| 31 décembre | F12 : statut de la boîte | Oui, 2 jours |
| 1er et 2 janvier | F4 : ouverture du verrou | Oui, 3 jours |
| 2 janvier | Programme principal, F20, documentation et revue du code | Non |

> [!WARNING]
> **À COMPLÉTER : TONY**, **À COMPLÉTER : WOJCIECH**, **À COMPLÉTER : AXEL**
>
> Chacun ajoute son tableau, avec ses propres dates (`git log --author="votre nom"` les donne).
>
> | Période | Travail réalisé | Prévu dans l'analyse |
> | --- | --- | --- |
> | | | |

### 5.3 Différences et explications

**Pour la partie d'Alexandre :**

- **L'ordre prévu a été respecté** : F1, F2, F12, puis F4. Mais ces algorithmes ont été écrits à la fin du mois de décembre, après la commande de tous les éléments matériels. Il fallait d'abord savoir si l'accéléromètre voyait bien les frappes, car tout le projet en dépendait.
- **Une part importante du travail n'était pas dans le planning** : mise en service du Raspberry Pi, squelette du site, création des tables et programme principal. L'analyse découpait le travail par fonctionnalité et oubliait ce qui les relie.
- **Les essais dans la boîte ont été décalés** à partir du 3 janvier, car la boîte n'était pas encore disponible. Les calculs ont été testés séparément en attendant.

> [!WARNING]
> **À COMPLÉTER : GROUPE**
>
> - Différences pour les parties de Tony, Wojciech et Axel.
> - Tests d'intégration : dates réelles et personnes présentes.
> - Changement de répartition du 28 décembre : JavaScript confié à Axel, base de données à Tony, boîte à Wojciech.

---

## 6. Bilans et conclusion

### 6.1 Conclusion : ce qu'il reste à faire et améliorations

> [!WARNING]
> **À COMPLÉTER : ALEXANDRE**, **À COMPLÉTER : GROUPE**
>
> Ce qu'il reste à faire dans la version finale : serrure, site, base et boîte.

Améliorations possibles :

- lire l'accéléromètre plus souvent : à 100 mesures par seconde, l'instant d'une frappe est connu à 10 ms près, soit autant que la plus petite tolérance proposée par le site ;
- alimenter le servomoteur séparément : bloqué, il peut demander environ 700 mA, et il utilise aujourd'hui le 5 V du Raspberry Pi ;
- se connecter au site avec une combinaison frappée sur la boîte, comme le prévoyait l'analyse.

> [!WARNING]
> **À COMPLÉTER : GROUPE**
>
> Améliorations possibles pour le site, la base et la boîte. Terminer par une phrase de conclusion : lesquels des quatre objectifs de la partie 1.2 sont atteints ?

### 6.2 Bilan du groupe : ce qui a posé problème

**Sur la partie matérielle :**

- **Le bouton.** La fonction fournie par la bibliothèque Grove provoquait une erreur sur notre Raspberry Pi, sans doute à cause d'une incompatibilité avec la version récente du système. Nous lisons donc directement l'état de la broche, à intervalle court.
- **Le servomoteur.** Son connecteur ne correspond pas aux ports Grove, qui ne fournissent d'ailleurs que 3,3 V alors qu'il lui faut au moins 4,8 V. Nous avons changé l'ordre des fils dans le connecteur pour le brancher sur les broches du Raspberry Pi.
- **La boîte.** Comme elle n'était pas disponible, les essais complets n'ont pu commencer que peu de temps avant la démonstration.

**Sur l'organisation :**

- Nous avions décidé que chaque modification serait relue par un autre membre avant d'être fusionnée. Les premières classes du matériel ont été fusionnées sans cette relecture, et nous avons supprimé la règle le 16 décembre pour ne pas bloquer le travail.

> [!WARNING]
> **À COMPLÉTER : GROUPE**
>
> Relire ce qui précède et ajouter les problèmes rencontrés sur le site, la base, la boîte et l'organisation.

### 6.3 Bilan du groupe : ce qui a été plus simple que prévu, et leçons

**Plus simple que prévu**

- **La LED RGB** : sa documentation demande 5 V alors que nos ports en donnent 3,3. Nous pensions devoir ajouter une alimentation, mais elle a fonctionné directement sur notre module.
- **La détection des frappes** : les premiers essais ont détecté 48 frappes sur 50, donc aucun capteur de repli n'a été nécessaire.

**Leçons pour un prochain travail en groupe**

- Prévoir dans le planning le travail qui relie les parties entre elles, et nommer quelqu'un pour le faire.
- Se mettre d'accord très tôt sur ce que les parties s'échangent. Une fois les tables et les mots communs écrits dans un document, chacun a pu avancer de son côté.
- Séparer les calculs du matériel : une grande partie du code a pu être testée sans la boîte.

> [!WARNING]
> **À COMPLÉTER : GROUPE**
>
> Relire ces propositions, retirer celles avec lesquelles vous n'êtes pas d'accord et ajouter les vôtres.

### 6.4 Bilans personnels

Chacun écrit le sien : la partie dont il est le plus fier, et celle qui lui a posé le plus de problèmes.

#### Alexandre MAI--EMERY

> [!WARNING]
> **À COMPLÉTER : ALEXANDRE**
>
> - La partie dont je suis le plus fier, et pourquoi :
> - La partie qui m'a posé le plus de problèmes, et comment je l'ai résolue :

#### Tony VAN HYFTE

> [!WARNING]
> **À COMPLÉTER : TONY**
>
> - La partie dont je suis le plus fier, et pourquoi :
> - La partie qui m'a posé le plus de problèmes, et comment je l'ai résolue :

#### Wojciech LYSZKOWSKI-ZACHAREK

> [!WARNING]
> **À COMPLÉTER : WOJCIECH**
>
> - La partie dont je suis le plus fier, et pourquoi :
> - La partie qui m'a posé le plus de problèmes, et comment je l'ai résolue :

#### Axel GOURBILLEAU

> [!WARNING]
> **À COMPLÉTER : AXEL**
>
> - La partie dont je suis le plus fier, et pourquoi :
> - La partie qui m'a posé le plus de problèmes, et comment je l'ai résolue :

---

## 7. Bibliographie

**Matériel**

- Analog Devices, fiche technique de l'accéléromètre ADXL345 : <https://www.analog.com/media/en/technical-documentation/data-sheets/adxl345.pdf>
- Seeed Studio, Grove Base HAT for Raspberry Pi : <https://wiki.seeedstudio.com/Grove_Base_Hat_for_Raspberry_Pi/>
- Seeed Studio, Grove Button : <https://wiki.seeedstudio.com/Grove-Button/>
- Seeed Studio, Grove Buzzer : <https://wiki.seeedstudio.com/Grove-Buzzer/>
- Seeed Studio, Grove Chainable RGB LED : <https://wiki.seeedstudio.com/Grove-Chainable_RGB_LED/>
- Bibliothèque ChainableLED, pour le protocole de la LED : <https://github.com/pjpmarques/ChainableLED>
- Pololu, servomoteur FEETECH FS90 : <https://www.pololu.com/product/2818>

**Python et système**

- Documentation de smbus2 : <https://smbus2.readthedocs.io/>
- Documentation de RPi.GPIO : <https://sourceforge.net/p/raspberry-gpio-python/wiki/PWM/>
- Erreur de détection d'événements de RPi.GPIO avec les noyaux récents : <https://github.com/raspberrypi/linux/issues/6037>
- Documentation Python, module sqlite3 : <https://docs.python.org/3/library/sqlite3.html>
- PEP 8, style du code Python : <https://peps.python.org/pep-0008/>
- PEP 257, docstrings : <https://peps.python.org/pep-0257/>

**Site web et base de données**

- Documentation de FastAPI : <https://fastapi.tiangolo.com/tutorial/>
- Documentation de SQLite, verrous et accès simultanés : <https://www.sqlite.org/lockingv3.html>

> [!WARNING]
> **À COMPLÉTER : TONY**, **À COMPLÉTER : WOJCIECH**, **À COMPLÉTER : AXEL**
>
> Ajouter les sites et documents qui vous ont vraiment servi.

---

## 8. Annexes

### Annexe A : branchements

| Élément | Rôle | Branchement |
| --- | --- | --- |
| Accéléromètre Grove ADXL345 (±16 g) | Détecte les frappes | Port I2C, adresse 0x53 |
| Grove Chainable RGB LED v2.0 | Signale le résultat | Port D26, côté IN |
| Grove Button v1.2 | Referme la boîte | Port D24 |
| Grove Buzzer v1.2 | Sonne en cas de refus | Port D22 |
| Servomoteur FS90 | Verrou | Broche 4 (5 V, fil rouge), broche 6 (masse, fil marron), broche 8 (GPIO 14, fil orange) |

### Annexe B : code et tests

Le code est dans le dépôt GitHub : <https://github.com/alexandremaiemery/projet-ul1in021-serrure>. L'installation et le lancement sont expliqués dans [README.md](README.md), et le fonctionnement interne dans [doc/fonctionnement.md](doc/fonctionnement.md).

Pour lancer un test, depuis la racine du dépôt :

    python -m tests.test_detection

Pour lancer un essai du matériel, sur le Raspberry Pi :

    python -m tests.essai_frappes

### Annexe C : autres documents

> [!NOTE]
> Facultatif, **à compléter par le groupe** : plans ou photos de la boîte, captures d'écran supplémentaires. Supprimer cette annexe si elle reste vide.
