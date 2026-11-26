# -*- coding: utf-8 -*-
"""
minigame.py - Mini-jeu "deviner le mot de passe".

Bytou pense a un mot de passe de 4 lettres choisi dans une liste.
Le joueur a 3 essais. Apres chaque essai, Bytou donne un indice :
le nombre de lettres bien placees.

La fonction accepte en parametres les fonctions d'entree et de sortie
(lire et ecrire). Par defaut ce sont input et print, mais les tests peuvent
fournir leurs propres fonctions pour jouer sans clavier.
"""

import random

# Des mots de 4 lettres sur le theme informatique.
MOTS_DE_PASSE = [
    "code", "byte", "ping", "root", "hack",
    "data", "loop", "bash", "hash", "node",
]

LONGUEUR_MOT = 4
NB_ESSAIS = 3


def lettres_bien_placees(proposition, secret):
    """Compte les lettres de la proposition qui sont a la bonne place."""
    total = 0
    for position in range(len(secret)):
        if position < len(proposition) and proposition[position] == secret[position]:
            total = total + 1
    return total


def saisie_valide(texte):
    """Vrai si le texte est bien un mot de 4 lettres de l'alphabet."""
    return len(texte) == LONGUEUR_MOT and texte.isalpha()


def jouer_mot_de_passe(lire=input, ecrire=print, secret=None):
    """Lance une partie du mini-jeu.

    Renvoie True si le joueur a trouve le mot de passe, False sinon.
    Une saisie invalide ne consomme PAS d'essai.
    """
    if secret is None:
        secret = random.choice(MOTS_DE_PASSE)

    ecrire("")
    ecrire("  --- Deviner le mot de passe ---")
    ecrire("  Bytou pense a un mot de passe de " + str(LONGUEUR_MOT) + " lettres.")
    ecrire("  Tu as " + str(NB_ESSAIS) + " essais. Indice : lettres bien placees.")
    ecrire("")

    essais_restants = NB_ESSAIS
    while essais_restants > 0:
        proposition = lire("  Ton essai (" + str(essais_restants)
                           + " restant(s)) : ").strip().lower()

        if not saisie_valide(proposition):
            # Saisie refusee proprement : on ne retire pas d'essai.
            ecrire("  [!] Entre un mot de " + str(LONGUEUR_MOT)
                   + " lettres, sans chiffre ni espace.")
            continue

        if proposition == secret:
            ecrire("  Acces autorise ! Le mot de passe etait bien \""
                   + secret + "\".")
            return True

        bien_places = lettres_bien_placees(proposition, secret)
        ecrire("  Acces refuse. " + str(bien_places)
               + " lettre(s) bien placee(s).")
        essais_restants = essais_restants - 1

    ecrire("  Plus d'essais. Le mot de passe etait \"" + secret + "\".")
    return False
