# -*- coding: utf-8 -*-
"""
main.py - Point d'entree du jeu Bytou.

Ce fichier s'occupe de la boucle de jeu et des saisies du joueur :
  1. il affiche l'ecran,
  2. il demande une action,
  3. si l'action est acceptee, il fait passer UN tour,
  4. il recommence jusqu'a la mort de Bytou ou jusqu'a ce que le joueur quitte.

Toute saisie invalide est refusee proprement et ne fait PAS passer de tour.
"""

import display
import minigame
import pet
import save

LONGUEUR_NOM_MAX = 15


def pause():
    """Attend que le joueur appuie sur Entree, pour qu'il puisse lire l'ecran."""
    input("  Appuie sur Entree pour continuer...")


def demander_nom():
    """Demande un nom valide au joueur (1 a 15 caracteres, pas que des espaces)."""
    while True:
        saisie = input("  Quel nom donnes-tu a ton virus ? ").strip()
        if saisie == "":
            display.afficher_erreur("Le nom ne peut pas etre vide.")
            continue
        if len(saisie) > LONGUEUR_NOM_MAX:
            display.afficher_erreur("Le nom ne doit pas depasser "
                                    + str(LONGUEUR_NOM_MAX) + " caracteres.")
            continue
        return saisie


def nouvelle_partie():
    """Cree une nouvelle creature apres avoir demande son nom."""
    display.effacer_ecran()
    print(display.CYAN + "  Nouveau virus a apprivoiser !" + display.RESET)
    print()
    return pet.Bytou(demander_nom())


def choisir_fichier(ecrire=print):
    """Sous-menu de l'action Nourrir : le joueur choisit un type de fichier.

    Renvoie l'extension choisie, ou None si la saisie est invalide
    (dans ce cas l'action est annulee et aucun tour ne passe).
    Le parametre ecrire permet aux tests de jouer sans rien afficher.
    """
    # On fige l'ordre des extensions pour que les numeros soient toujours les memes.
    extensions = [".txt", ".jpg", ".mp3", ".exe"]
    descriptions = {
        ".txt": "leger, tres sain",
        ".jpg": "nourrissant, prend de la place",
        ".mp3": "Bytou adore ca",
        ".exe": "tres nourrissant, mais risque de BUG",
    }

    ecrire("  Quel fichier veux-tu donner a Bytou ?")
    for numero, extension in enumerate(extensions, start=1):
        ecrire("    " + str(numero) + ". " + extension
               + "  (" + descriptions[extension] + ")")
    ecrire("")

    saisie = input("  Ton choix (1-4) : ").strip()
    if not saisie.isdigit():
        return None
    numero = int(saisie)
    if numero < 1 or numero > len(extensions):
        return None
    return extensions[numero - 1]


def executer_action(bytou, choix):
    """Execute l'action choisie dans le menu.

    Renvoie un triplet (accepte, message, quitter) :
      - accepte : True si un tour doit passer
      - message : texte a afficher
      - quitter : True si le joueur veut arreter la partie
    """
    if choix == 1:
        extension = choisir_fichier()
        if extension is None:
            return False, "Choix de fichier invalide : action annulee.", False
        accepte, message = bytou.nourrir(extension)
        return accepte, message, False

    if choix == 2:
        # On verifie d'abord que jouer est possible : inutile de lancer le
        # mini-jeu si Bytou dort ou n'a plus de batterie.
        possible, refus = bytou.peut_jouer()
        if not possible:
            return False, refus, False
        reussi = minigame.jouer_mot_de_passe()
        accepte, message = bytou.jouer(reussi)
        pause()
        return accepte, message, False

    if choix == 3:
        accepte, message = bytou.nettoyer_cache()
        return accepte, message, False

    if choix == 4:
        accepte, message = bytou.basculer_veille()
        return accepte, message, False

    if choix == 5:
        accepte, message = bytou.lancer_antivirus()
        return accepte, message, False

    if choix == 6:
        accepte, message = bytou.ne_rien_faire()
        return accepte, message, False

    if choix == 7:
        ok, message = save.sauvegarder(bytou)
        print()
        print("  " + message)
        return False, message, ok

    # Ne doit jamais arriver : le choix est verifie avant d'arriver ici.
    return False, "Action inconnue.", False


def lire_choix():
    """Lit le numero d'action du joueur.

    Renvoie un entier entre 1 et 7, ou None si la saisie est invalide.
    """
    saisie = input("  Ton choix (1-7) : ").strip()
    if not saisie.isdigit():
        return None
    choix = int(saisie)
    if choix < 1 or choix > 7:
        return None
    return choix


def boucle_de_jeu(bytou, messages):
    """Boucle principale : un tour de jeu par action acceptee."""
    while not bytou.est_mort():
        display.afficher_ecran(bytou, messages)
        display.afficher_menu()

        choix = lire_choix()
        if choix is None:
            # Saisie invalide : on previent et on recommence, sans passer de tour.
            display.afficher_erreur("Saisie invalide : entre un nombre de 1 a 7.")
            pause()
            continue

        accepte, message, quitter = executer_action(bytou, choix)

        if quitter:
            return  # la partie est sauvegardee, on sort du jeu

        if not accepte:
            # Action refusee : aucun tour ne passe.
            display.afficher_erreur(message)
            pause()
            continue

        # L'action a eu lieu : le temps avance d'un tour.
        messages = [message] + bytou.passer_tour()

    # Sortie de boucle : l'integrite est tombee a 0.
    display.ecran_de_fin(bytou)
    # La partie est perdue : la sauvegarde n'a plus de sens, on l'efface.
    save.supprimer()
    pause()


def main():
    """Prepare la partie (chargement ou creation) puis lance la boucle."""
    display.activer_couleurs()

    bytou, message = save.charger()
    messages = []
    if bytou is None:
        if message != "":
            # Sauvegarde absente ou corrompue : on le dit et on repart de zero.
            display.effacer_ecran()
            display.afficher_erreur(message)
            print()
            pause()
        bytou = nouvelle_partie()
    else:
        messages = [message]

    boucle_de_jeu(bytou, messages)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C ou fin d'entree : on sort proprement, sans trace d'erreur.
        print()
        print("  Partie interrompue.")
