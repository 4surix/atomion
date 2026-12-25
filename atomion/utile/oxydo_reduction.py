# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

from __future__ import annotations

from typing import List, Tuple, Union

from .. import couples, exception, objets
from . import oxydo_etats, utile
from .equation import (
    Equation,
    _afficher_elements_etapes,
    _formater_etat
)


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
        reactif_1: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        reactif_2: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        produit_1: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        produit_2: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        demi_equation_1: Equation,
        demi_equation_2: Equation,
        electrons_1: int,
        electrons_2: int,
        facteur_1: float,
        facteur_2: float
    ) -> None:
    """Affiche le détail d'une réaction d'oxydo-réduction."""
    profil = utile.affichage

    elements = [
        profil.sans_accents('Couples :'),
        '  1. {} / {}'.format(
            utile.notation_espece(reactif_1),
            utile.notation_espece(produit_1)
        ),
        '  2. {} / {}'.format(
            utile.notation_espece(reactif_2),
            utile.notation_espece(produit_2)
        ),
        '',
        profil.sans_accents(
            '{} réagit avec {}'.format(
                utile.notation_espece(reactif_1),
                utile.notation_espece(reactif_2)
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

    reactifs_resultat, coefficients_reactifs = _fusionner_membres(
        etat_1[0] + etat_2[0],
        etat_1[2][0] + etat_2[2][0]
    )
    produits_resultat, coefficients_produits = _fusionner_membres(
        etat_1[1] + etat_2[1],
        etat_1[2][1] + etat_2[2][1]
    )
    (
        reactifs_resultat,
        coefficients_reactifs,
        produits_resultat,
        coefficients_produits
    ) = _annuler_especes_communes(
        reactifs_resultat,
        coefficients_reactifs,
        produits_resultat,
        coefficients_produits
    )

    etat_resultat = (
        reactifs_resultat,
        produits_resultat,
        [
            coefficients_reactifs,
            coefficients_produits
        ]
    )

    gauche, droite = _formater_etat(etat_resultat)
    elements.append(('  ', gauche, droite))

    _afficher_elements_etapes(elements)


def _annuler_especes_communes(
        reactifs: List[Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]],
        coefficients_reactifs: List[int],
        produits: List[Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]],
        coefficients_produits: List[int]
    ) -> Tuple[
        List[Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]],
        List[int],
        List[Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]],
        List[int]
    ]:
    """Annule les espèces présentes des deux côtés (spectatrices)."""
    index = 0

    while index < len(reactifs):
        cle = utile.notation_espece(reactifs[index])
        index_produit = None

        for position, produit in enumerate(produits):
            if utile.notation_espece(produit) == cle:
                index_produit = position
                break

        if index_produit is None:
            index += 1
            continue

        commun = min(
            coefficients_reactifs[index],
            coefficients_produits[index_produit]
        )
        coefficients_reactifs[index] -= commun
        coefficients_produits[index_produit] -= commun

        if coefficients_produits[index_produit] == 0:
            del produits[index_produit]
            del coefficients_produits[index_produit]

        if coefficients_reactifs[index] == 0:
            del reactifs[index]
            del coefficients_reactifs[index]
        else:
            index += 1

    return reactifs, coefficients_reactifs, produits, coefficients_produits


def _fusionner_membres(
        especes: List[Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]],
        coefficients: List[int]
    ) -> Tuple[
        List[Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]],
        List[int]
    ]:
    """Fusionne les espèces identiques d'un membre en additionnant leurs coeffs."""
    especes_uniques = []
    coefficients_uniques = []
    cles = []

    for espece, coefficient in zip(especes, coefficients):
        cle = utile.notation_espece(espece)

        if cle in cles:
            index = cles.index(cle)
            coefficients_uniques[index] += coefficient
        else:
            cles.append(cle)
            especes_uniques.append(espece)
            coefficients_uniques.append(coefficient)

    return especes_uniques, coefficients_uniques


def _type_electrons(equation:Equation) -> Tuple[str, int]:
    """Retourne ('don'|'gain'|None, nombre d'électrons) d'une demi-équation."""
    if equation.produits and isinstance(
        equation.produits[-1], objets.Electron
    ):
        return 'don', equation.coefficients[1][-1]

    if equation.reactifs and isinstance(
        equation.reactifs[-1], objets.Electron
    ):
        return 'gain', equation.coefficients[0][-1]

    return None, 0


def _evaluer_scenario(
        reactif_1: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        produit_1: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        role_1: str,
        reactif_2: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        produit_2: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        role_2: str
    ) -> Tuple[bool, float]:
    """Évalue si un scénario redox est favorable (règle du gamma / E°).

    Retourne `(favorable, score)`.
    Si un potentiel manque dans la table,
     le scénario est accepté avec un score nul.
    S'il est connu et négatif, il est rejeté.
    """
    if role_1 == 'oxydant':
        potentiel_1 = oxydo_etats.potentiel_standard(reactif_1, produit_1)
    else:
        potentiel_1 = oxydo_etats.potentiel_standard(produit_1, reactif_1)

    if role_2 == 'oxydant':
        potentiel_2 = oxydo_etats.potentiel_standard(reactif_2, produit_2)
    else:
        potentiel_2 = oxydo_etats.potentiel_standard(produit_2, reactif_2)

    if role_1 == 'oxydant':
        e_oxydant = potentiel_1
        e_reducteur = potentiel_2
    else:
        e_oxydant = potentiel_2
        e_reducteur = potentiel_1

    if e_oxydant is None or e_reducteur is None:
        return True, 0.0

    delta = e_oxydant - e_reducteur

    if delta > 0:
        return True, delta

    return False, delta


def _construire_scenario_oxydo(
        reactif_1: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        produit_1: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        role_1: str,
        reactif_2: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        produit_2: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        role_2: str,
        afficher: bool = False
    ):
    """Construit un scénario redox complet et équilibré."""
    favorable, score = _evaluer_scenario(
        reactif_1,
        produit_1,
        role_1,
        reactif_2,
        produit_2,
        role_2
    )

    if not favorable:
        return None

    demi_equation_1 = Equation(
        reactifs=[reactif_1],
        produits=[produit_1],
        demi_equation='oxydoreduction'
    )
    demi_equation_2 = Equation(
        reactifs=[reactif_2],
        produits=[produit_2],
        demi_equation='oxydoreduction'
    )

    try:
        demi_equation_1.equilibrer(enregistrer=afficher)
        demi_equation_2.equilibrer(enregistrer=afficher)
    except exception.ValeurIncorrecte:
        return None

    type_1, electrons_1 = _type_electrons(demi_equation_1)
    type_2, electrons_2 = _type_electrons(demi_equation_2)

    attendu_1 = 'don' if role_1 == 'reducteur' else 'gain'
    attendu_2 = 'don' if role_2 == 'reducteur' else 'gain'

    if type_1 != attendu_1 or type_2 != attendu_2:
        return None

    if type_1 == 'don':
        demi_equation_1.produits.pop()
        demi_equation_2.reactifs.pop()
        demi_equation_don = demi_equation_1
        demi_equation_gain = demi_equation_2
    else:
        demi_equation_1.reactifs.pop()
        demi_equation_2.produits.pop()
        demi_equation_don = demi_equation_2
        demi_equation_gain = demi_equation_1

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

    reactifs, coefficients_reactifs = _fusionner_membres(
        demi_equation_don.reactifs + demi_equation_gain.reactifs,
        demi_equation_don.coefficients[0]
        + demi_equation_gain.coefficients[0]
    )
    produits, coefficients_produits = _fusionner_membres(
        demi_equation_don.produits + demi_equation_gain.produits,
        demi_equation_don.coefficients[1]
        + demi_equation_gain.coefficients[1]
    )
    (
        reactifs,
        coefficients_reactifs,
        produits,
        coefficients_produits
    ) = _annuler_especes_communes(
        reactifs,
        coefficients_reactifs,
        produits,
        coefficients_produits
    )
    equation = Equation(
        reactifs=reactifs,
        produits=produits,
        coefficients=[
            coefficients_reactifs,
            coefficients_produits
        ],
        is_equilibre=True
    )

    return (
        score,
        (
            demi_equation_1,
            demi_equation_2,
            demi_equation_don,
            demi_equation_gain,
            electrons_1,
            electrons_2,
            facteur_1,
            facteur_2,
            equation,
            produit_1,
            produit_2
        )
    )


class OxydoReduction:

    def __init__(
            self,
            reactif_1:Union[objets.Atome, objets.Ion, objets.Molecule],
            reactif_2:Union[objets.Atome, objets.Ion, objets.Molecule],
            afficher: bool = False
        ):

        reactif_1 = utile.convertir_espece(reactif_1)
        reactif_2 = utile.convertir_espece(reactif_2)

        produits_1 = couples.produits_oxydoreduction(reactif_1)
        produits_2 = couples.produits_oxydoreduction(reactif_2)

        candidats = []
        un_role_oppose_existe = False

        for role_1, produit_1 in produits_1:
            for role_2, produit_2 in produits_2:
                if role_1 == role_2:
                    continue

                un_role_oppose_existe = True

                resultat = _construire_scenario_oxydo(
                    reactif_1,
                    produit_1,
                    role_1,
                    reactif_2,
                    produit_2,
                    role_2,
                    afficher=afficher
                )

                if resultat is not None:
                    candidats.append(resultat)

        if not un_role_oppose_existe:
            raise exception.ValeurIncorrecte(
                (
                    "Réaction d'oxydo-réduction impossible entre {} et {} :"
                    + " les deux espèces jouent le même rôle"
                    + " (oxydants ou réducteurs)."
                ).format(
                    utile.notation_espece(reactif_1),
                    utile.notation_espece(reactif_2)
                )
            )

        if not candidats:
            raise exception.ValeurIncorrecte(
                (
                    "Aucune réaction d'oxydo-réduction thermodynamiquement"
                    + " favorable entre {} et {} : règle du gamma (E°) non"
                    + " respectée."
                ).format(
                    utile.notation_espece(reactif_1),
                    utile.notation_espece(reactif_2)
                )
            )

        candidats.sort(key=lambda candidat: -candidat[0])

        scenarios = []
        notations_vues = []

        for _score, scenario in candidats:
            notation = str(scenario[8])

            if notation in notations_vues:
                continue

            notations_vues.append(notation)
            scenarios.append(scenario)

        (
            demi_equation_1,
            demi_equation_2,
            demi_equation_don,
            demi_equation_gain,
            electrons_1,
            electrons_2,
            facteur_1,
            facteur_2,
            _equation,
            produit_1,
            produit_2
        ) = scenarios[0]


        ### Attributs
        #

        self.demi_equation_don = self.don = demi_equation_don
        self.demi_equation_gain = self.gain = demi_equation_gain
        self.equation = _equation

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
