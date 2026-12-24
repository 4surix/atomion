# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

"""Gestion des réactions acido-basiques."""

from __future__ import annotations

from typing import Union

from .. import couples, exception, objets
from . import utile
from .equation import (
    Equation,
    _afficher_elements_etapes,
    _formater_etat
)


def _afficher_etapes_acido(
        reactif_1:Union[objets.Atome, objets.Ion, objets.Molecule],
        reactif_2:Union[objets.Atome, objets.Ion, objets.Molecule],
        demi_equation_1:Equation,
        demi_equation_2:Equation,
        equation:Equation,
        titre: str = 'Réaction acido-basique'
    ) -> None:
    """Affiche le détail d'une réaction acido-basique."""
    profil = utile.affichage

    elements = [
        profil.sans_accents(titre),
        profil.sans_accents(
            '{} réagit avec {}'.format(
                utile.notation_espece(reactif_1),
                utile.notation_espece(reactif_2)
            )
        ),
        ''
    ]

    for index, demi_equation in enumerate(
            (demi_equation_1, demi_equation_2)
        ):
        elements.append(
            profil.sans_accents(
                'Demi-équation n°{}'.format(index + 1)
            )
        )

        for etape_index, etat in enumerate(demi_equation.etapes):
            gauche, droite = _formater_etat(etat)
            elements.append(('  {}. '.format(etape_index), gauche, droite))

        elements.append('')

    elements.append(profil.sans_accents('Résultat'))

    gauche, droite = _formater_etat(
        (
            equation.reactifs,
            equation.produits,
            equation.coefficients
        )
    )
    elements.append(('  ', gauche, droite))

    _afficher_elements_etapes(elements)


def _acido_construire_scenario(
        reactif_1:Union[objets.Atome, objets.Ion, objets.Molecule],
        produit_1:Union[objets.Atome, objets.Ion, objets.Molecule],
        reactif_2:Union[objets.Atome, objets.Ion, objets.Molecule],
        produit_2:Union[objets.Atome, objets.Ion, objets.Molecule],
        role_1:str,
        afficher:bool = False
    ):
    """Construit et équilibre un scénario acido-basique complet."""

    demi_equation_1 = Equation(
        reactifs=[reactif_1],
        produits=[produit_1],
        demi_equation='acide/base'
    )
    demi_equation_2 = Equation(
        reactifs=[reactif_2],
        produits=[produit_2],
        demi_equation='acide/base'
    )

    demi_equation_1.equilibrer(enregistrer=afficher)
    demi_equation_2.equilibrer(enregistrer=afficher)

    if role_1 == 'acide':
        demi_equation_don = demi_equation_1
        demi_equation_gain = demi_equation_2
    else:
        demi_equation_don = demi_equation_2
        demi_equation_gain = demi_equation_1

    equation = Equation(
        reactifs=(
            demi_equation_don.reactifs + demi_equation_gain.reactifs[:-1]
        ),
        produits=(
            demi_equation_don.produits[:-1] + demi_equation_gain.produits
        ),
        is_equilibre=True
    )

    return (
        demi_equation_1,
        demi_equation_2,
        demi_equation_don,
        demi_equation_gain,
        equation
    )


class AcidoBasique:
    """Gestion d'une réaction acido-basique entre deux réactifs."""

    def __init__(
            self,
            reactif_1:Union[objets.Atome, objets.Ion, objets.Molecule],
            reactif_2:Union[objets.Atome, objets.Ion, objets.Molecule],
            afficher: bool = False
        ):

        reactif_1 = utile.convertir_espece(reactif_1)
        reactif_2 = utile.convertir_espece(reactif_2)

        produits_1 = couples.get_produit(reactif_1, 'acide/base')
        produits_2 = couples.get_produit(reactif_2, 'acide/base')

        candidats = []
        un_role_oppose_existe = False

        for role_1, produit_1 in produits_1:
            for role_2, produit_2 in produits_2:
                if role_1 == role_2:
                    continue

                un_role_oppose_existe = True

                if not couples.scenario_valide(
                        reactif_1,
                        role_1,
                        produit_1,
                        reactif_2,
                        role_2,
                        produit_2
                    ):
                    continue

                reactif_acide = (
                    reactif_1 if role_1 == 'acide' else reactif_2
                )
                score = couples.score_acide(reactif_acide)

                candidats.append((
                    score,
                    role_1,
                    produit_1,
                    role_2,
                    produit_2
                ))

        # Si les deux réactifs jouent le même rôle
        #  (acide/acide ou base/base), aucune réaction acido-basique
        #  n'est possible.
        if not un_role_oppose_existe:
            raise exception.ValeurIncorrecte(
                "Les deux réactifs de la réaction acido-basique"
                + " jouent le même rôle, un acide et une base sont nécessaires."
            )

        if not candidats:
            raise exception.ValeurIncorrecte(
                "Impossible de déterminer le couple acide/base conjugué de"
                + " {} et {} : aucun équilibre stable n'a pu être déduit."
                .format(
                    utile.notation_espece(reactif_1),
                    utile.notation_espece(reactif_2)
                )
            )

        meilleur_score = min(candidat[0] for candidat in candidats)

        # À score égal,
        #  le scénario où le premier réactif est l'acide est prioritaire
        #  (scénario A de la spécification).
        candidats.sort(
            key=lambda candidat: (
                candidat[0],
                0 if candidat[1] == 'acide' else 1
            )
        )

        scenarios = []
        notations_vues = []

        for score, role_1, produit_1, _role_2, produit_2 in candidats:
            if score != meilleur_score:
                continue

            scenario = _acido_construire_scenario(
                reactif_1,
                produit_1,
                reactif_2,
                produit_2,
                role_1,
                afficher=afficher
            )

            notation = str(scenario[4])

            if notation in notations_vues:
                continue

            notations_vues.append(notation)
            scenarios.append(scenario)

        scenario_principal = scenarios[0]


        ### Attributs
        #

        self._scenarios = scenarios
        self.demi_equation_don = self.don = scenario_principal[2]
        self.demi_equation_gain = self.gain = scenario_principal[3]
        self.equation = scenario_principal[4]
        self.equilibres_possibles = [
            scenario[4]
            for scenario in scenarios
        ]
        self.ambigue = len(self.equilibres_possibles) > 1

        if afficher:
            _afficher_etapes_acido(
                reactif_1,
                reactif_2,
                scenario_principal[0],
                scenario_principal[1],
                scenario_principal[4]
            )

            for scenario in scenarios[1:]:
                print()
                _afficher_etapes_acido(
                    reactif_1,
                    reactif_2,
                    scenario[0],
                    scenario[1],
                    scenario[4],
                    titre='Autre équilibre possible'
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

        resultat = (
                     'Don : ' + str(self.demi_equation_don)
            + '\n' + 'Gain: ' + str(self.demi_equation_gain)
            + '\n      ' + '─' * longueur
            + '\n      ' + equation
        )

        if self.ambigue:
            for equilibre in self.equilibres_possibles[1:]:
                resultat += (
                    '\n\nAutre équilibre possible :'
                    + '\n      ' + str(equilibre)
                )

        return resultat
