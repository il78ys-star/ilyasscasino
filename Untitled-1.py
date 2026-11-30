#!/usr/bin/env python3
"""Blackjack de casino en console.

Règles :
- Le croupier tire jusqu'à 17 et s'arrête dessus.
- Le blackjack naturel paie 3 pour 2.
- Tu peux Tirer (t), Rester (r) ou Doubler (d, uniquement sur les 2 premières cartes).
"""

import random
import time

COULEURS = ["♠", "♥", "♦", "♣"]
RANGS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "V", "D", "R", "A"]
NB_PAQUETS = 6
JETONS_DEPART = 1000


class Sabot:
    def __init__(self, nb_paquets=NB_PAQUETS):
        self.nb_paquets = nb_paquets
        self.cartes = []
        self.melanger()

    def melanger(self):
        self.cartes = [(r, c) for _ in range(self.nb_paquets) for c in COULEURS for r in RANGS]
        random.shuffle(self.cartes)
        print("\n🔀 Le croupier mélange le sabot...\n")

    def tirer(self):
        # On remélange quand il reste moins d'un quart du sabot
        if len(self.cartes) < self.nb_paquets * 52 * 0.25:
            self.melanger()
        return self.cartes.pop()


def valeur_main(main):
    """Retourne (total, est_souple)."""
    total = 0
    as_ = 0
    for rang, _ in main:
        if rang == "A":
            total += 11
            as_ += 1
        elif rang in ("V", "D", "R"):
            total += 10
        else:
            total += int(rang)
    while total > 21 and as_:
        total -= 10
        as_ -= 1
    return total, as_ > 0


def est_blackjack(main):
    return len(main) == 2 and valeur_main(main)[0] == 21


def affiche_carte(carte):
    return f"[{carte[0]}{carte[1]}]"


def affiche_main(main, cacher_deuxieme=False):
    if cacher_deuxieme:
        return affiche_carte(main[0]) + " [??]"
    return " ".join(affiche_carte(c) for c in main)


def montre_table(joueur, croupier, cacher=True):
    print("\n" + "─" * 40)
    if cacher:
        print(f"Croupier : {affiche_main(croupier, True)}")
    else:
        print(f"Croupier : {affiche_main(croupier)}  → {valeur_main(croupier)[0]}")
    total, souple = valeur_main(joueur)
    print(f"Toi      : {affiche_main(joueur)}  → {total}{' (souple)' if souple else ''}")
    print("─" * 40)


def demande_mise(jetons):
    while True:
        saisie = input(f"\n💰 Jetons : {jetons} — Ta mise (ou 'q' pour quitter) : ").strip().lower()
        if saisie in ("q", "quit", "quitter"):
            return None
        if not saisie.isdigit():
            print("Entre un nombre entier.")
            continue
        mise = int(saisie)
        if mise < 1:
            print("La mise minimum est de 1.")
        elif mise > jetons:
            print("Tu n'as pas assez de jetons.")
        else:
            return mise


def tour_joueur(sabot, joueur, croupier, mise, jetons):
    """Retourne (mise_finale, a_sauté)."""
    premier_choix = True
    while True:
        total, _ = valeur_main(joueur)
        if total >= 21:
            return mise, total > 21

        options = "[t]irer, [r]ester"
        peut_doubler = premier_choix and jetons >= mise * 2
        if peut_doubler:
            options += ", [d]oubler"
        choix = input(f"Que fais-tu ? {options} : ").strip().lower()

        if choix in ("t", "tirer"):
            joueur.append(sabot.tirer())
            premier_choix = False
            montre_table(joueur, croupier)
        elif choix in ("r", "rester"):
            return mise, False
        elif choix in ("d", "doubler") and peut_doubler:
            mise *= 2
            joueur.append(sabot.tirer())
            montre_table(joueur, croupier)
            print(f"Mise doublée à {mise}. Une seule carte pour toi !")
            return mise, valeur_main(joueur)[0] > 21
        else:
            print("Choix invalide.")


def jouer_manche(sabot, jetons):
    mise = demande_mise(jetons)
    if mise is None:
        return jetons, False

    joueur = [sabot.tirer(), sabot.tirer()]
    croupier = [sabot.tirer(), sabot.tirer()]
    montre_table(joueur, croupier)

    # Blackjacks naturels
    bj_joueur, bj_croupier = est_blackjack(joueur), est_blackjack(croupier)
    if bj_joueur or bj_croupier:
        montre_table(joueur, croupier, cacher=False)
        if bj_joueur and bj_croupier:
            print("🤝 Double blackjack : égalité, mise rendue.")
        elif bj_joueur:
            gain = int(mise * 1.5)
            print(f"🃏 BLACKJACK ! Tu gagnes {gain} jetons (3 pour 2).")
            jetons += gain
        else:
            print("😬 Le croupier a un blackjack. Tu perds ta mise.")
            jetons -= mise
        return jetons, True

    mise, saute = tour_joueur(sabot, joueur, croupier, mise, jetons)
    if saute:
        montre_table(joueur, croupier, cacher=False)
        print(f"💥 Tu as sauté ! Tu perds {mise} jetons.")
        return jetons - mise, True

    # Tour du croupier
    montre_table(joueur, croupier, cacher=False)
    while valeur_main(croupier)[0] < 17:
        time.sleep(0.8)
        croupier.append(sabot.tirer())
        print(f"Le croupier tire : {affiche_carte(croupier[-1])}")
    total_c = valeur_main(croupier)[0]
    total_j = valeur_main(joueur)[0]
    montre_table(joueur, croupier, cacher=False)

    if total_c > 21:
        print(f"🎉 Le croupier saute ! Tu gagnes {mise} jetons.")
        jetons += mise
    elif total_j > total_c:
        print(f"🎉 Tu gagnes {mise} jetons !")
        jetons += mise
    elif total_j < total_c:
        print(f"😞 Le croupier gagne. Tu perds {mise} jetons.")
        jetons -= mise
    else:
        print("🤝 Égalité (push) : mise rendue.")
    return jetons, True


def main():
    print("=" * 40)
    print("   ♠ ♥  BLACKJACK CASINO  ♦ ♣")
    print("=" * 40)
    print(__doc__)

    jetons = JETONS_DEPART
    sabot = Sabot()

    while jetons > 0:
        jetons, continuer = jouer_manche(sabot, jetons)
        if not continuer:
            break
        if jetons <= 0:
            break
        if input("\nUne autre manche ? [Entrée = oui / n = non] ").strip().lower() in ("n", "non"):
            break

    print("\n" + "=" * 40)
    if jetons <= 0:
        print("💸 Tu n'as plus de jetons. La maison gagne cette fois !")
    else:
        bilan = jetons - JETONS_DEPART
        signe = "+" if bilan >= 0 else ""
        print(f"Tu repars avec {jetons} jetons ({signe}{bilan}). À bientôt !")
    print("=" * 40)


if __name__ == "__main__":
    main()