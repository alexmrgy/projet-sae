# -*- coding: utf-8 -*-
"""
save.py - Sauvegarde et chargement de la partie au format JSON.

Regles demandees par le sujet :
  - fichier absent    -> nouvelle partie, sans message d'erreur
  - fichier corrompu  -> message d'erreur puis nouvelle partie, sans plantage
  - valeurs hors bornes -> ramenees entre 0 et 100
"""

import json
import os

import pet

FICHIER_SAUVEGARDE = "save.json"


def sauvegarder(bytou, chemin=FICHIER_SAUVEGARDE):
    """Ecrit l'etat de Bytou dans un fichier JSON.

    Renvoie (True, message) si tout s'est bien passe, (False, message) sinon.
    """
    try:
        with open(chemin, "w", encoding="utf-8") as fichier:
            json.dump(bytou.vers_dictionnaire(), fichier, indent=2)
        return True, "Partie sauvegardee dans " + chemin + "."
    except OSError as erreur:
        # OSError couvre les problemes de disque, de droits, de dossier absent.
        return False, "Impossible d'ecrire la sauvegarde : " + str(erreur)


def _entier_borne(donnees, cle, defaut):
    """Lit une valeur numerique du fichier et la ramene entre 0 et 100.

    Si la cle est absente ou si la valeur n'est pas un nombre, on prend le defaut.
    """
    valeur = donnees.get(cle, defaut)
    # bool est un sous-type de int en Python : on l'exclut explicitement.
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
        return defaut
    return pet.borner(int(valeur))


def _booleen(donnees, cle):
    """Lit un booleen du fichier ; toute autre valeur devient False."""
    return donnees.get(cle) is True


def charger(chemin=FICHIER_SAUVEGARDE):
    """Charge une partie depuis un fichier JSON.

    Renvoie un couple (bytou, message) :
      - (None, "")        : pas de sauvegarde, il faut commencer une partie
      - (None, message)   : sauvegarde illisible, il faut commencer une partie
      - (bytou, message)  : partie chargee
    """
    if not os.path.exists(chemin):
        return None, ""

    try:
        with open(chemin, "r", encoding="utf-8") as fichier:
            donnees = json.load(fichier)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, "Sauvegarde illisible (fichier corrompu) : nouvelle partie."
    except OSError as erreur:
        return None, "Sauvegarde inaccessible (" + str(erreur) + ") : nouvelle partie."

    # Le JSON est valide mais ce n'est peut-etre pas un dictionnaire
    # (ce serait le cas pour un fichier contenant juste "42" ou "[]").
    if not isinstance(donnees, dict):
        return None, "Sauvegarde invalide (mauvais format) : nouvelle partie."

    # On reconstruit la creature champ par champ, en verifiant chaque valeur.
    nom = donnees.get("nom")
    if not isinstance(nom, str) or nom.strip() == "":
        nom = "Bytou"

    bytou = pet.Bytou(nom.strip()[:15])
    bytou.donnees = _entier_borne(donnees, "donnees", 20)
    bytou.batterie = _entier_borne(donnees, "batterie", 80)
    bytou.humeur = _entier_borne(donnees, "humeur", 70)
    bytou.memoire = _entier_borne(donnees, "memoire", 80)
    bytou.integrite = _entier_borne(donnees, "integrite", 100)

    age = donnees.get("age", 0)
    if isinstance(age, bool) or not isinstance(age, (int, float)) or age < 0:
        age = 0
    bytou.age = int(age)

    bytou.endormi = _booleen(donnees, "endormi")
    bytou.bug = _booleen(donnees, "bug")

    # Le compteur de degats est purement informatif : on le relit s'il est sain.
    degats = donnees.get("degats")
    if isinstance(degats, dict):
        for cle in bytou.degats:
            valeur = degats.get(cle, 0)
            if not isinstance(valeur, bool) and isinstance(valeur, (int, float)):
                bytou.degats[cle] = max(0, int(valeur))

    # Dernier filet de securite : l'age peut avoir change le plafond d'integrite.
    bytou.borner_toutes()
    return bytou, "Partie chargee depuis " + chemin + "."


def supprimer(chemin=FICHIER_SAUVEGARDE):
    """Supprime le fichier de sauvegarde, utilise quand Bytou meurt."""
    try:
        if os.path.exists(chemin):
            os.remove(chemin)
    except OSError:
        # Si on n'y arrive pas, ce n'est pas grave : on ne fait pas planter le jeu.
        pass
