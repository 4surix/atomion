# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

"""Gestion des réactions acido-basiques."""

from __future__ import annotations

from typing import List, Tuple, Union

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


def _acido_elargir_produits(
        reactif: Union[objets.Atome, objets.Ion, objets.Molecule],
        produits: List[Tuple[str, Union[objets.Atome, objets.Ion, objets.Molecule]]]
    ) -> List[Tuple[str, Union[objets.Atome, objets.Ion, objets.Molecule]]]:
    """Ajoute les conjugués successifs d'un acide polyprotique."""
    resultat = list(produits)

    for role, _produit in produits:
        if role != 'acide':
            continue

        for conjugue, _nombre_protons in couples.deduire_conjugues_acides(reactif):
            notation = utile.notation_espece(conjugue)

            if any(
                utile.notation_espece(existant) == notation
                for _role, existant in resultat
            ):
                continue

            resultat.append((role, conjugue))

    return resultat


def _est_h_plus(espece: Union[objets.Atome, objets.Ion, objets.Molecule]) -> bool:
    """Indique si une espèce est l'ion H+."""
    return (
        isinstance(espece, objets.IonMonoAtomique)
        and espece.symbole == 'H'
    )


def _coefficient_h_plus(
        especes: List[Union[objets.Atome, objets.Ion, objets.Molecule]],
        coefficients: List[int]
    ) -> int:
    """Retourne le coefficient de H+ dans un membre d'équation."""
    for espece, coefficient in zip(especes, coefficients):
        if _est_h_plus(espece):
            return coefficient

    return 0


def _sans_h_plus(
        especes: List[Union[objets.Atome, objets.Ion, objets.Molecule]],
        coefficients: List[int]
    ) -> Tuple[
        List[Union[objets.Atome, objets.Ion, objets.Molecule]],
        List[int]
    ]:
    """Retourne un membre d'équation sans son éventuel ion H+."""
    especes_sans = []
    coefficients_sans = []

    for espece, coefficient in zip(especes, coefficients):
        if _est_h_plus(espece):
            continue

        especes_sans.append(espece)
        coefficients_sans.append(coefficient)

    return especes_sans, coefficients_sans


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

    protons_don = _coefficient_h_plus(
        demi_equation_don.produits,
        demi_equation_don.coefficients[1]
    )
    protons_gain = _coefficient_h_plus(
        demi_equation_gain.reactifs,
        demi_equation_gain.coefficients[0]
    )

    # Pour un polyacide, plusieurs H+ sont libérés par l'acide :
    #  il faut multiplier la demi-équation de la base en conséquence.
    facteur_don = protons_gain if protons_gain else 1
    facteur_gain = protons_don if protons_don else 1

    reactifs_don, coefficients_don_reactifs = _sans_h_plus(
        demi_equation_don.reactifs,
        demi_equation_don.coefficients[0]
    )
    produits_don, coefficients_don_produits = _sans_h_plus(
        demi_equation_don.produits,
        demi_equation_don.coefficients[1]
    )
    reactifs_gain, coefficients_gain_reactifs = _sans_h_plus(
        demi_equation_gain.reactifs,
        demi_equation_gain.coefficients[0]
    )
    produits_gain, coefficients_gain_produits = _sans_h_plus(
        demi_equation_gain.produits,
        demi_equation_gain.coefficients[1]
    )

    equation = Equation(
        reactifs=reactifs_don + reactifs_gain,
        produits=produits_don + produits_gain,
        coefficients=[
            [
                coefficient * facteur_don
                for coefficient in coefficients_don_reactifs
            ] + [
                coefficient * facteur_gain
                for coefficient in coefficients_gain_reactifs
            ],
            [
                coefficient * facteur_don
                for coefficient in coefficients_don_produits
            ] + [
                coefficient * facteur_gain
                for coefficient in coefficients_gain_produits
            ]
        ],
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

        produits_1 = _acido_elargir_produits(reactif_1, produits_1)
        produits_2 = _acido_elargir_produits(reactif_2, produits_2)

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
                produit_acide = (
                    produit_1 if role_1 == 'acide' else produit_2
                )
                reactif_base = (
                    reactif_2 if role_1 == 'acide' else reactif_1
                )
                protons_echanges = (
                    utile.analyse([reactif_acide])[0].get('H', 0)
                    - utile.analyse([produit_acide])[0].get('H', 0)
                )
                score = couples.score_acide(reactif_acide)
                priorite = (
                    score,
                    -protons_echanges
                    if couples.rang_base(reactif_base) >= 5
                    else protons_echanges
                )

                candidats.append((
                    priorite,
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
