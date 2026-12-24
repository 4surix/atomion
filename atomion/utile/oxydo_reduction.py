# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

from __future__ import annotations

from typing import Union

from .. import couples, exception, objets
from . import utile
from .equation import (
    Equation,
    _formater_etat,
    _formater_ligne_etape,
    _largeur_lignes_etapes
)


def _notation_espece_oxydo(espece) -> str:
    """Retourne la notation d'une espèce pour l'affichage des étapes."""
    return espece.notation_symbole(A=False, Z=False)


def _etat_multiplie(etat, facteur: int):
    """Multiplie les coefficients d'un snapshot par un facteur entier."""
    reactifs, produits, coefficients = etat
    return (
        reactifs,
        produits,
        [
            [coefficient * facteur for coefficient in coefficients[0]],
            [coefficient * facteur for coefficient in coefficients[1]]
        ]
    )


def _etat_sans_electrons(etat, facteur: int):
    """Retire les électrons d'un snapshot et applique le facteur aux coeffs."""
    reactifs, produits, coefficients = etat

    nouveaux_reactifs = []
    nouveaux_coeff_reactifs = []

    for espece, coefficient in zip(reactifs, coefficients[0]):
        if isinstance(espece, objets.Electron):
            continue
        nouveaux_reactifs.append(espece)
        nouveaux_coeff_reactifs.append(coefficient * facteur)

    nouveaux_produits = []
    nouveaux_coeff_produits = []

    for espece, coefficient in zip(produits, coefficients[1]):
        if isinstance(espece, objets.Electron):
            continue
        nouveaux_produits.append(espece)
        nouveaux_coeff_produits.append(coefficient * facteur)

    return (
        nouveaux_reactifs,
        nouveaux_produits,
        [nouveaux_coeff_reactifs, nouveaux_coeff_produits]
    )


def _afficher_etapes_oxydo(
        reactif_1,
        reactif_2,
        produit_1,
        produit_2,
        demi_equation_1,
        demi_equation_2,
        electrons_1,
        electrons_2,
        facteur_1,
        facteur_2
    ) -> None:
    """Affiche le détail d'une réaction d'oxydo-réduction."""
    profil = utile.affichage

    elements = [
        profil.sans_accents('Couples :'),
        '  1. {} / {}'.format(
            _notation_espece_oxydo(reactif_1), _notation_espece_oxydo(produit_1)
        ),
        '  2. {} / {}'.format(
            _notation_espece_oxydo(reactif_2), _notation_espece_oxydo(produit_2)
        ),
        '',
        profil.sans_accents(
            '{} réagit avec {}'.format(
                _notation_espece_oxydo(reactif_1),
                _notation_espece_oxydo(reactif_2)
            )
        ),
        ''
    ]

    couples = (
        (demi_equation_1, facteur_1),
        (demi_equation_2, facteur_2)
    )

    for index, (equation, _facteur) in enumerate(couples):
        elements.append(
            profil.sans_accents(
                'Demi-équation couple n°{}'.format(index + 1)
            )
        )

        for etape_index, etat in enumerate(equation.etapes):
            gauche, droite = _formater_etat(etat)
            elements.append(('  {}. '.format(etape_index), gauche, droite))

        elements.append('')

    notation_electron = objets.Electron().notation_symbole(A=False, Z=False)

    elements.append(profil.sans_accents('Électrons échangés'))
    elements.append(
        '  Couple 1: {} {}'.format(electrons_1, notation_electron)
    )
    elements.append(
        '  Couple 2: {} {}'.format(electrons_2, notation_electron)
    )
    elements.append('')

    elements.append(profil.sans_accents('Équilibre des électrons'))

    for equation, facteur in couples:
        etat = _etat_multiplie(equation.etapes[-1], facteur)
        gauche, droite = _formater_etat(etat)
        elements.append(('  ', gauche, droite))

    elements.append('')

    elements.append(profil.sans_accents('Résultat'))

    etat_1 = _etat_sans_electrons(demi_equation_1.etapes[-1], facteur_1)
    etat_2 = _etat_sans_electrons(demi_equation_2.etapes[-1], facteur_2)

    etat_resultat = (
        etat_1[0] + etat_2[0],
        etat_1[1] + etat_2[1],
        [
            etat_1[2][0] + etat_2[2][0],
            etat_1[2][1] + etat_2[2][1]
        ]
    )

    gauche, droite = _formater_etat(etat_resultat)
    elements.append(('  ', gauche, droite))

    lignes_etapes = [
        element
        for element in elements
        if isinstance(element, tuple)
    ]
    largeur = _largeur_lignes_etapes(lignes_etapes)

    rendu = []
    for element in elements:
        if isinstance(element, tuple):
            prefixe, gauche, droite = element
            rendu.append(
                _formater_ligne_etape(prefixe, gauche, droite, largeur)
            )
        else:
            rendu.append(element)

    print('\n'.join(rendu))


class OxydoReduction:

    def __init__(
            self,
            reactif_1:Union[objets.Atome, objets.Ion, objets.Molecule],
            reactif_2:Union[objets.Atome, objets.Ion, objets.Molecule],
            afficher: bool = False
        ):

        reactif_1 = utile.convertie_notation(reactif_1.strip()) if isinstance(reactif_1, str) else reactif_1
        reactif_2 = utile.convertie_notation(reactif_2.strip()) if isinstance(reactif_2, str) else reactif_2

        produit_1 = couples.get_produit(reactif_1, 'oxydoreduction')[0][1]
        produit_2 = couples.get_produit(reactif_2, 'oxydoreduction')[0][1]


        ### Définition des demi-équations
        #

        demi_equation_1 = Equation(
            reactifs = [reactif_1],
            produits = [produit_1],
            demi_equation = 'oxydoreduction'
        )

        demi_equation_2 = Equation(
            reactifs = [reactif_2],
            produits = [produit_2],
            demi_equation = 'oxydoreduction'
        )

        demi_equation_1.equilibrer(enregistrer=afficher)
        demi_equation_2.equilibrer(enregistrer=afficher)

        electrons_1 = 0
        electrons_2 = 0

        if type(demi_equation_1.produits[-1]) == objets.Electron:
            electrons_1 = demi_equation_1.coefficients[1][-1]
        elif type(demi_equation_1.reactifs[-1]) == objets.Electron:
            electrons_1 = demi_equation_1.coefficients[0][-1]

        if type(demi_equation_2.produits[-1]) == objets.Electron:
            electrons_2 = demi_equation_2.coefficients[1][-1]
        elif type(demi_equation_2.reactifs[-1]) == objets.Electron:
            electrons_2 = demi_equation_2.coefficients[0][-1]

        if type(demi_equation_1.produits[-1]) == objets.Electron:

            if not (type(demi_equation_2.reactifs[-1]) == objets.Electron):
                raise exception.ValeurIncorrecte(
                    (
                        "Réaction d'oxydo-réduction impossible entre {} et {} :"
                        + " les deux espèces jouent le même rôle"
                        + " (oxydants ou réducteurs)."
                    ).format(
                        _notation_espece_oxydo(reactif_1),
                        _notation_espece_oxydo(reactif_2)
                    )
                )

            demi_equation_1.produits.pop()
            demi_equation_2.reactifs.pop()

            demi_equation_don = demi_equation_1
            demi_equation_gain = demi_equation_2

        elif type(demi_equation_2.produits[-1]) == objets.Electron:

            if not (type(demi_equation_1.reactifs[-1]) == objets.Electron):
                raise exception.ValeurIncorrecte(
                    (
                        "Réaction d'oxydo-réduction impossible entre {} et {} :"
                        + " les deux espèces jouent le même rôle"
                        + " (oxydants ou réducteurs)."
                    ).format(
                        _notation_espece_oxydo(reactif_1),
                        _notation_espece_oxydo(reactif_2)
                    )
                )

            demi_equation_1.reactifs.pop()
            demi_equation_2.produits.pop()

            demi_equation_don = demi_equation_2
            demi_equation_gain = demi_equation_1

        else:
            # Aucune demi-équation ne libère d'électron :
            #  les deux réactifs jouent le même rôle (oxydant/oxydant ou
            #  réducteur/réducteur), il n'y a donc pas de réaction possible.
            raise exception.ValeurIncorrecte(
                (
                    "Aucune réaction d'oxydo-réduction possible entre {} et {} :"
                    + " aucun couple oxydant/réducteur n'est formé."
                ).format(
                    _notation_espece_oxydo(reactif_1),
                    _notation_espece_oxydo(reactif_2)
                )
            )


        ### Equilibre coefficients
        #

        multiple_don = demi_equation_don.coefficients[1].pop()
        multiple_gain = demi_equation_gain.coefficients[0].pop()


        if multiple_don == multiple_gain:
            multiple_don = multiple_gain = 1

        elif multiple_don < multiple_gain:

            if multiple_gain % multiple_don == 0:
                multiple_gain = multiple_gain // multiple_don
                multiple_don = 1

        elif multiple_don > multiple_gain and multiple_don % multiple_gain == 0:
            multiple_don = multiple_don // multiple_gain
            multiple_gain = 1


        facteur_gain = multiple_don
        facteur_don = multiple_gain

        if demi_equation_1 is demi_equation_don:
            facteur_1 = facteur_don
            facteur_2 = facteur_gain
        else:
            facteur_1 = facteur_gain
            facteur_2 = facteur_don

        for coefficients in demi_equation_gain.coefficients:
            for i in range(len(coefficients)):
                coefficients[i] *= multiple_don

        for coefficients in demi_equation_don.coefficients:
            for i in range(len(coefficients)):
                coefficients[i] *= multiple_gain


        ### Attributs
        #

        self.demi_equation_don = self.don = demi_equation_don
        self.demi_equation_gain = self.gain = demi_equation_gain
        self.equation = Equation(
            reactifs = (
                demi_equation_don.reactifs + demi_equation_gain.reactifs
            ),
            produits = (
                demi_equation_don.produits + demi_equation_gain.produits
            ),
            coefficients = [
                demi_equation_don.coefficients[0]
                + demi_equation_gain.coefficients[0]
                ,
                demi_equation_don.coefficients[1]
                + demi_equation_gain.coefficients[1]
            ],
            is_equilibre = True
        )

        if afficher:
            _afficher_etapes_oxydo(
                reactif_1,
                reactif_2,
                produit_1,
                produit_2,
                demi_equation_1,
                demi_equation_2,
                electrons_1,
                electrons_2,
                facteur_1,
                facteur_2
            )

    def __str__(self):

        demi_equation_don = str(self.demi_equation_don)
        demi_equation_gain = str(self.demi_equation_gain)
        equation = str(self.equation)

        longueur = max(
            len(demi_equation_don),
            len(demi_equation_gain),
            len(equation)
        )

        return (
                     'Don : ' + str(self.demi_equation_don)
            + '\n' + 'Gain: ' + str(self.demi_equation_gain)
            + '\n      ' + '─' * longueur
            + '\n      ' + equation
        )
