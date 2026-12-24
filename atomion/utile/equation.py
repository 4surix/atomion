# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

"""Gestion des équations et réactions chimiques."""

from __future__ import annotations

from typing import Dict, List, Tuple, Union, Optional

from .. import couples, exception, objets
from . import utile
from .utile import *


def analyse(
        partie:List[ Union[objets.Molecule, objets.Atome, objets.Ion] ]
    ) -> List[Dict[str, int]]:
    """Retourne le nombre de chaque élément dans une liste d'espèces.

    Args:
        partie: Liste d'espèces chimiques (Molecule, Atome ou Ion).

    Returns:
        Liste de dictionnaires {symbole: nombre} pour chaque espèce.
    """
    # Retourne le nombre de chaque élément.

    info = []

    for element in partie:

        nombre_atomes = {}

        for espece in (
                element.atomes if isinstance(element, objets.Molecule)
                else
                    element.ions if isinstance(element, objets.IonPolyAtomique)
                    else
                        [element]
            ):

            # Les électrons n'ont pas de symbole atomique
            #  et n'entrent pas dans le décompte des atomes.
            if isinstance(espece, objets.Electron):
                continue

            symbole = espece.symbole

            if symbole not in nombre_atomes:
                nombre_atomes[symbole] = 1
            else:
                nombre_atomes[symbole] += 1

        info.append(nombre_atomes)

    return info


def analyse_charges(
        partie:List[ Union[objets.Molecule, objets.Atome, objets.Ion] ]
    ) -> List[ Tuple[int, objets.Ion, int] ]:
    # Retourne la charge de chaque espèce.
    # Si l'espèce n'est pas un ion il est ignoré
    #   vu que ça charge est égal à zéro.

    info = []

    for index, element in enumerate(partie):

        if isinstance(element, (objets.IonPolyAtomique, objets.IonMonoAtomique)):

            if element.charge == '+':
                charge = element.diff
            elif element.charge == '-':
                charge = - element.diff
            else:
                # Charge nulle (notée '?').
                charge = 0

            info.append((index, element, charge))

    return info


def _charge_totale(
        especes:List[ Union[objets.Molecule, objets.Atome, objets.Ion] ],
        coefficients:List[List[int]]
    ) -> int:
    """Calcule la charge totale d'un membre d'équation, électrons inclus."""
    total = 0

    for espece, coefficient in zip(especes, coefficients):
        if isinstance(espece, objets.Electron):
            total -= coefficient
        elif isinstance(
                espece, (objets.IonPolyAtomique, objets.IonMonoAtomique)
            ):
            if espece.charge == '+':
                total += espece.diff * coefficient
            elif espece.charge == '-':
                total -= espece.diff * coefficient

    return total


def _formater_membre(
        especes:List[Union[objets.Molecule, objets.Atome, objets.Ion]],
        coefficients:List[List[int]]
    ) -> str:
    """Formate un membre d'équation avec ses coefficients.

    Args:
        especes: Liste d'espèces chimiques.
        coefficients: Coefficients stœchiométriques associés.

    Returns:
        Membre d'équation formaté (ex. 2 H2O + 3 O2).
    """
    return ' + '.join(
        '{}{}'.format(
            '' if coefficient == 1 else '{} '.format(coefficient),
            espece.notation_symbole(A=False, Z=False)
        )
        for espece, coefficient in zip(especes, coefficients)
    )


def _formater_etat(
        etat:Tuple[
            List[Union[objets.Molecule, objets.Atome, objets.Ion]],
            List[Union[objets.Molecule, objets.Atome, objets.Ion]],
            List[List[int]]
        ]
    ) -> Tuple[str, str]:
    """Formate un état d'équilibrage en deux membres (gauche, droite)."""
    reactifs, produits, coefficients = etat
    return (
        _formater_membre(reactifs, coefficients[0]),
        _formater_membre(produits, coefficients[1])
    )


def _largeur_lignes_etapes(lignes: List[Tuple[str, str, str]]) -> int:
    """Calcule la largeur d'alignement de la colonne des membres gauches."""
    largeur = 32

    for prefixe, gauche, _droite in lignes:
        if len(prefixe) + len(gauche) + 2 > largeur:
            largeur = len(prefixe) + len(gauche) + 2

    return largeur


def _formater_ligne_etape(
        prefixe: str,
        gauche: str,
        droite: str,
        largeur: int
    ) -> str:
    """Formate une ligne d'étape avec le signe ``=`` aligné."""
    espaces = largeur - len(prefixe) - len(gauche)
    return prefixe + gauche + ' ' * espaces + '= ' + droite


def _formater_lignes_etapes(
        lignes: List[Tuple[str, str, str]],
        largeur: Optional[int] = None
    ) -> str:
    """Formate une suite de lignes d'étapes d'équilibrage."""
    if largeur is None:
        largeur = _largeur_lignes_etapes(lignes)

    return '\n'.join(
        _formater_ligne_etape(prefixe, gauche, droite, largeur)
        for prefixe, gauche, droite in lignes
    )


def DemiEquation(
        reactif:Union[str, objets.Atome, objets.Molecule, objets.Ion],
        produit:Union[str, objets.Atome, objets.Molecule, objets.Ion] = None
    ):

    if isinstance(reactif, str):
        reactif = utile.convertie_notation(reactif)

    if isinstance(produit, str):
        produit = utile.convertie_notation(produit)

    if produit is None:
        produit = couples.get_produit(reactif, 'oxydoreduction')[0][1]

    return Equation(
        reactifs = [reactif],
        produits = [produit],
        demi_equation = 'oxydoreduction'
    )


class Equation:
    """Représentation d'une équation chimique."""

    __slots__ = (
        'coefficients',
        'demi_equation',
        'etapes',
        'is_equilibre',
        'notation',
        'produits',
        'reactifs',
        'spectatrices'
    )

    def __init__(
            self,
            notation:Optional[str] = None,
            *,
            demi_equation:bool = False,

            reactifs:Optional[List[Union[objets.Molecule, objets.Atome, objets.Ion]]] = None,
            produits:Optional[List[Union[objets.Molecule, objets.Atome, objets.Ion]]] = None,
            coefficients:Optional[List[List[int]]] = None,
            is_equilibre:bool = False
        ):

        self.demi_equation = demi_equation

        if notation:
            if ' -> ' not in notation:
                raise exception.ValeurIncorrecte(
                    "L'équation doit contenir une flèche ' -> '"
                    + " entre les réactifs et les produits."
                )

            parties = notation.split(' -> ')

            if len(parties) != 2:
                raise exception.ValeurIncorrecte(
                    "L'équation doit contenir une seule flèche ' -> '."
                )

            reactifs, produits = parties

            if not reactifs.strip() or not produits.strip():
                raise exception.ValeurIncorrecte(
                    "Les deux côtés de l'équation doivent contenir"
                    + " au moins une espèce."
                )

        if reactifs is None or produits is None:
            raise exception.ValeurIncorrecte(
                "Merci d'indiquer les réactifs et les produits de l'équation."
            )

        self.etapes = []

        self.reactifs = [
            utile.convertie_notation(notation.strip())
            for notation in reactifs.split(' + ')
        ] if type(reactifs) == str else reactifs

        self.produits = [
            utile.convertie_notation(notation.strip())
            for notation in produits.split(' + ')
        ] if type(produits) == str else produits

        self.spectatrices = []

        self.coefficients = (
            coefficients if coefficients
            else
                [[1] * len(self.reactifs), [1] * len(self.produits)]
        )

        self.maj_notation()

        self.is_equilibre = is_equilibre

    def __str__(self):
        return self.notation

    def __repr__(self):
        return self.notation

    def __eq__(self, obj):
        return self.notation == obj

    def maj_notation(self):

        # X + X -> X
        self.notation = (
            ' + '.join(
                '{}{}'.format(
                    '' if nbr == 1
                    else
                        str(nbr) + ' '
                    ,
                    element.notation_symbole(A=False, Z=False)
                )
                for nbr, element in zip(self.coefficients[0], self.reactifs)
            )
            + ' -> '
            + ' + '.join(
                '{}{}'.format(
                    '' if nbr == 1
                    else
                        str(nbr) + ' '
                    ,
                    element.notation_symbole(A=False, Z=False)
                )
                for nbr, element in zip(self.coefficients[1], self.produits)
            )
        )

    def _copier_etat(self) -> Tuple[
            List[Union[objets.Molecule, objets.Atome, objets.Ion]],
            List[Union[objets.Molecule, objets.Atome, objets.Ion]],
            List[List[int]]
        ]:
        """Retourne une copie indépendante de l'état courant de l'équation."""
        return (
            self.reactifs[:],
            self.produits[:],
            [self.coefficients[0][:], self.coefficients[1][:]]
        )

    def _enregistrer_etape(self) -> None:
        """Ajoute un snapshot de l'état courant aux étapes d'équilibrage."""
        self.etapes.append(self._copier_etat())

    def _lignes_etapes(self) -> List[Tuple[str, str, str]]:
        """Retourne les lignes formatées des étapes enregistrées."""
        lignes = []

        for index, etat in enumerate(self.etapes):
            gauche, droite = _formater_etat(etat)
            lignes.append(('  {}. '.format(index), gauche, droite))

        return lignes

    def _texte_etapes(self) -> str:
        """Retourne le texte formaté des étapes enregistrées."""
        return _formater_lignes_etapes(self._lignes_etapes())

    def _afficher_etapes(self) -> None:
        """Affiche les étapes d'équilibrage dans le terminal."""
        profil = utile.affichage

        titre = (
            'Demi-équation'
            if self.demi_equation
            else
                "Équilibrage de l'équation"
        )

        print(profil.sans_accents(titre))

        if self.etapes:
            print(self._texte_etapes())

        if not self.demi_equation:
            print(profil.sans_accents('Résultat'))
            print('  ' + self.notation)

    def equilibrer(
            self, afficher: bool = False, enregistrer: bool = False
        ) -> Equation:
        """Équilibre l'équation chimique.

        Args:
            afficher: Si ``True``, imprime les étapes d'équilibrage.
            enregistrer: Si ``True``, conserve les étapes dans ``etapes``
                sans les imprimer.

        Returns:
            L'équation équilibrée (``self``).
        """
        collecter = enregistrer or afficher

        if self.is_equilibre:
            if afficher:
                self._afficher_etapes()
            return self

        if collecter:
            self.etapes = []
            self._enregistrer_etape()

        # Info atomes.

        info_atomes_reactifs = analyse(self.reactifs)
        info_atomes_produits = analyse(self.produits)

        # Info charges.

        info_charges_reactifs = analyse_charges(self.reactifs)
        info_charges_produits = analyse_charges(self.produits)

        # Collecte des symboles en retirant les doublons

        symboles_reactifs = []

        for info in info_atomes_reactifs:
            for symbole in info:
                if symbole not in symboles_reactifs:
                    symboles_reactifs.append(symbole)

        symboles_produits = []

        for info in info_atomes_produits:
            for symbole in info:
                if symbole not in symboles_produits:
                    symboles_produits.append(symbole)


        ### Collecte des possibles élements spectateurs.
        #

        if not self.demi_equation:
            # Dans le cas d'une demi-équation, exemple : {Cr2O7 2-} -> {Cr 3+},
            #  certain réactif ne sont pas dans les produits, et vise-versa,
            #  donc le code ci-dessous va les enlever.

            for symbole in symboles_reactifs:

                if symbole not in symboles_produits:

                    element = utile.convertie_notation(symbole)

                    self.spectatrices.append(element)

                    symboles_reactifs.remove(symbole)

                    for element__ in self.reactifs:
                        if not (
                            (
                                isinstance(element__, (objets.IonPolyAtomique, objets.Molecule))
                                and element in element__
                            )
                            or
                            (
                                isinstance(element__, (objets.IonMonoAtomique, objets.Atome))
                                and element == element__
                            )
                        ):
                            self.reactifs.remove(element__)


        ### Equilibrage.
        #

        liste_symboles_atomes = symboles_reactifs

        configuration = self.coefficients

        nbr_symboles = len(liste_symboles_atomes)

        total_equilibre = False

        while (
            not total_equilibre
            # Une demi-équation d'acide base est forcément déséquilibrée
            #  au niveau de ses nombres d'atomes, et pas besoin d'équilibrer
            #  les charges.
            and self.demi_equation != 'acide/base'
        ):

            total_equilibre = True

            nbr_symboles_equilibres = 0

            ### Equilibrage nombre atomes.
            #

            while nbr_symboles_equilibres != nbr_symboles:

                for symbole in liste_symboles_atomes:

                    if (
                        # Dans le cas d'une demi-équation,
                        #  on ne fait pas attention en premier
                        #  à l'hydrogéne et l'oxygéne.
                        self.demi_equation
                        and symbole in ['H', 'O']
                    ):
                        nbr_symboles_equilibres += 1
                        continue

                    nombre_total_p1 = sum(
                        element.get(symbole, 0) * configuration[0][i]
                        for i, element in enumerate(info_atomes_reactifs)
                    )

                    nombre_total_p2 = sum(
                        element.get(symbole, 0) * configuration[1][i]
                        for i, element in enumerate(info_atomes_produits)
                    )

                    if nombre_total_p1 < nombre_total_p2:

                        index = None
                        min_value = 1000000000

                        for i, info in enumerate(info_atomes_reactifs):

                            value = info.get(symbole, 0) * configuration[0][i]

                            if value and value < min_value:
                                index = i
                                min_value = value

                        configuration[0][index] += 1

                        if collecter and not self.demi_equation:
                            self._enregistrer_etape()

                        nbr_symboles_equilibres = 0
                        total_equilibre = False
                        break

                    elif nombre_total_p2 < nombre_total_p1:

                        index = None
                        min_value = 1000000000

                        for i, info in enumerate(info_atomes_produits):

                            value = info.get(symbole, 0) * configuration[1][i]

                            if value and value < min_value:
                                index = i
                                min_value = value

                        configuration[1][index] += 1

                        if collecter and not self.demi_equation:
                            self._enregistrer_etape()

                        nbr_symboles_equilibres = 0
                        total_equilibre = False
                        break

                    else:
                        nbr_symboles_equilibres += 1

            ### Equilibrage nombre charges.
            #

            while True:

                charge_total_p1 = sum(
                    charge * configuration[0][index]
                    for index, element, charge in info_charges_reactifs
                )

                charge_total_p2 = sum(
                    charge * configuration[1][index]
                    for index, element, charge in info_charges_produits
                )

                if (
                    not (
                        # Si les charges des 2 côtés sont toutes les 2
                        #  soit positif soit négatif, impossible de les équilibrer
                        #  en changeant leur coefficients.
                        (charge_total_p1 < 0 and charge_total_p2 < 0)
                        or (charge_total_p1 > 0 and charge_total_p2 > 0)
                    )
                    or charge_total_p1 == charge_total_p2
                ):
                    break

                elif charge_total_p1 < charge_total_p2:

                    min_value = 1000000000

                    for index, _element, _charge in info_charges_reactifs:

                        value = configuration[0][index]

                        if value < min_value:
                            min_value = value
                            index__ = index

                    configuration[0][index__] += 1

                    if collecter and not self.demi_equation:
                        self._enregistrer_etape()

                    total_equilibre = False


                elif charge_total_p2 < charge_total_p1:

                    min_value = 1000000000

                    for index, _element, _charge in info_charges_produits:

                        value = configuration[1][index]

                        if value < min_value:
                            min_value = value
                            index__ = index

                    configuration[1][index__] += 1

                    if collecter and not self.demi_equation:
                        self._enregistrer_etape()

                    total_equilibre = False


        if collecter and self.demi_equation:
            self._enregistrer_etape()

        if self.demi_equation == 'oxydoreduction':

            ### Equilibre de l'oxygéne en rajoutant de l'H2O
            #

            nombre_total_p1 = sum(
                element.get('O', 0) * configuration[0][i]
                for i, element in enumerate(info_atomes_reactifs)
            )

            nombre_total_p2 = sum(
                element.get('O', 0) * configuration[1][i]
                for i, element in enumerate(info_atomes_produits)
            )

            if nombre_total_p1 == nombre_total_p2:
                pass

            elif nombre_total_p1 < nombre_total_p2:
                self.reactifs.append(objets.Molecule('H2O'))
                info_atomes_reactifs.append({'H': 2, 'O': 1})
                configuration[0].append(nombre_total_p2 - nombre_total_p1)

            elif nombre_total_p1 > nombre_total_p2:
                self.produits.append(objets.Molecule('H2O'))
                info_atomes_produits.append({'H': 2, 'O': 1})
                configuration[1].append(nombre_total_p1 - nombre_total_p2)


        if collecter and self.demi_equation:
            self._enregistrer_etape()

        if self.demi_equation in ('oxydoreduction', 'acide/base'):

            ### Equilibre de l'hydrogéne en rajoutant des ions H+
            #

            nombre_total_p1 = sum(
                element.get('H', 0) * configuration[0][i]
                for i, element in enumerate(info_atomes_reactifs)
            )

            nombre_total_p2 = sum(
                element.get('H', 0) * configuration[1][i]
                for i, element in enumerate(info_atomes_produits)
            )

            if nombre_total_p1 == nombre_total_p2:
                pass

            elif nombre_total_p1 < nombre_total_p2:
                ion = objets.Ion('H')
                self.reactifs.append(ion)
                info_atomes_reactifs.append({'H': 1})
                info_charges_reactifs.append(
                    (
                        len(configuration[0]),
                        ion,
                        1
                    )
                )
                configuration[0].append(nombre_total_p2 - nombre_total_p1)

            elif nombre_total_p1 > nombre_total_p2:
                ion = objets.Ion('H')
                self.produits.append(ion)
                info_atomes_produits.append({'H': 1})
                info_charges_produits.append(
                    (
                        len(configuration[1]),
                        ion,
                        1
                    )
                )
                configuration[1].append(nombre_total_p1 - nombre_total_p2)


            if collecter:
                self._enregistrer_etape()

            ### Equilibre des charges
            #

            charge_total_p1 = sum(
                charge * configuration[0][index]
                for index, element, charge in info_charges_reactifs
            )

            charge_total_p2 = sum(
                charge * configuration[1][index]
                for index, element, charge in info_charges_produits
            )

            if charge_total_p1 == charge_total_p2:
                pass

            elif charge_total_p1 > charge_total_p2:
                electron = objets.Electron()
                self.reactifs.append(electron)
                info_charges_reactifs.append(
                    (
                        len(configuration[0]),
                        electron,
                        -1
                    )
                )
                configuration[0].append(charge_total_p1 - charge_total_p2)

            elif charge_total_p1 < charge_total_p2:
                electron = objets.Electron()
                self.produits.append(electron)
                info_charges_produits.append(
                    (
                        len(configuration[1]),
                        electron,
                        -1
                    )
                )
                configuration[1].append(charge_total_p2 - charge_total_p1)

            if collecter:
                self._enregistrer_etape()


        charge_finale_p1 = _charge_totale(self.reactifs, self.coefficients[0])
        charge_finale_p2 = _charge_totale(self.produits, self.coefficients[1])

        if charge_finale_p1 != charge_finale_p2:
            raise exception.ValeurIncorrecte(
                "Impossible d'équilibrer les charges de l'équation :"
                + " charge totale {} côté réactifs contre {} côté produits.".format(
                    charge_finale_p1, charge_finale_p2
                )
            )

        self.is_equilibre = True
        self.maj_notation()

        if afficher:
            self._afficher_etapes()

        return self


def _formater_valeur(valeur: Union[int, float]) -> str:
    """Formate une quantité pour le tableau d'avancement.

    Args:
        valeur: Quantité numérique à afficher.

    Returns:
        Représentation textuelle sans décimale inutile.
    """
    if isinstance(valeur, float):
        arrondi = round(valeur, 3)
        if arrondi == int(arrondi):
            return str(int(arrondi))
        return str(arrondi)
    return str(valeur)


class Reaction:

    __slots__ = (
        'equation', 'quantites_reactifs'
    )

    def __init__(self,
            equation:Equation,
            quantites_reactifs:Optional[Dict[Union[objets.Atome, objets.Ion, objets.Molecule], int]] = None,
            *,
            quantites_produits:Optional[Dict[Union[objets.Atome, objets.Ion, objets.Molecule], int]] = None
        ):

        if isinstance(equation, str):
            equation = Equation(equation)

        if isinstance(equation, Equation):
            self.equation = equation.equilibrer()

        else:
            raise exception.ValeurIncorrecte(
                "L'équation doit être un objet de type 'Equation' ou du texte."
            )

        if quantites_produits:

            quantites_reactifs = {}

            if self.equation.produits:

                coefficient = self.equation.coefficients[1][0]
                espece = self.equation.produits[0]

                if espece not in quantites_produits:
                    raise exception.ValeurIncorrecte(
                        "Merci d'indiquer la quantité du produit {}.".format(
                            repr(espece)
                        )
                    )

                for quantite in quantites_produits.values():
                    if (
                        not isinstance(quantite, (int, float))
                        or quantite < 0
                    ):
                        raise exception.ValeurIncorrecte(
                            "Les quantités doivent être des nombres positifs ou nuls."
                        )

                xf = quantites_produits[espece] / coefficient

                for coefficient, espece in zip(
                        self.equation.coefficients[0], self.equation.reactifs
                    ):
                    quantites_reactifs[espece] = round(coefficient * xf, 3)

        if not quantites_reactifs:
            raise exception.ValeurIncorrecte(
                "Merci d'indiquer la quantité de réactif ou de produit."
            )

        for quantite in quantites_reactifs.values():
            if not isinstance(quantite, (int, float)) or quantite < 0:
                raise exception.ValeurIncorrecte(
                    "Les quantités doivent être des nombres positifs ou nuls."
                )

        for espece in self.equation.reactifs:
            if espece not in quantites_reactifs:
                raise exception.ValeurIncorrecte(
                    "Merci d'indiquer la quantité du réactif {}.".format(
                        repr(espece)
                    )
                )

        self.quantites_reactifs = quantites_reactifs

    def initial(self) -> Dict[ Union[objets.Atome, objets.Ion, objets.Molecule], int ]:
        return self.intermediaire(0)

    def intermediaire(self,
            nbr_transformation:Union[int, str] = 'x'
        ) -> Dict[ Union[objets.Atome, objets.Ion, objets.Molecule], Union[int, str] ]:

        info = {}

        for coefficient, espece in zip(
                self.equation.coefficients[0], self.equation.reactifs
            ):
            if isinstance(nbr_transformation, str):
                info[espece] = '{} - {} * {}'.format(
                    self.quantites_reactifs[espece],
                    coefficient,
                    nbr_transformation
                )
            else:
                info[espece] = round(
                    (
                        self.quantites_reactifs[espece]
                        - coefficient * nbr_transformation
                    ),
                    3
                )

        for coefficient, espece in zip(
                self.equation.coefficients[1], self.equation.produits
            ):
            if isinstance(nbr_transformation, str):
                info[espece] = '0 + {} * {}'.format(
                    coefficient,
                    nbr_transformation
                )
            else:
                info[espece] = round(
                    coefficient * nbr_transformation,
                    3
                )

        return info

    def final(self) -> Dict[ Union[objets.Atome, objets.Ion, objets.Molecule], int ]:

        quantité_reactif_limitant = None

        for coefficient, espece in zip(
                self.equation.coefficients[0], self.equation.reactifs
            ):

            quantité = self.quantites_reactifs[espece] / coefficient

            if (
                quantité_reactif_limitant is None
                or quantité < quantité_reactif_limitant
            ):
                quantité_reactif_limitant = quantité

        return self.intermediaire(quantité_reactif_limitant)

    def x_max(self) -> float:
        """Calcule l'avancement maximal de la réaction.

        L'avancement maximal est le plus petit rapport
         quantité de réactif / coefficient
         parmi les réactifs.

        Returns:
            Avancement maximal arrondi à 3 décimales.
        """
        avancement_max = None

        for coefficient, espece in zip(
                self.equation.coefficients[0], self.equation.reactifs
            ):
            quantite = self.quantites_reactifs[espece] / coefficient

            if avancement_max is None or quantite < avancement_max:
                avancement_max = quantite

        return round(avancement_max, 3)

    def reactifs_limitants(self) -> List[ Union[objets.Atome, objets.Ion, objets.Molecule] ]:
        """Retourne le ou les réactifs limitants de la réaction.

        Un réactif est limitant lorsque son rapport
         quantité de réactif / coefficient
         est égal au plus petit rapport.

        Returns:
            Liste des réactifs limitants, dans l'ordre de l'équation.
        """
        rapports = []
        rapport_min = None

        for coefficient, espece in zip(
                self.equation.coefficients[0], self.equation.reactifs
            ):
            rapport = self.quantites_reactifs[espece] / coefficient
            rapports.append((espece, rapport))

            if rapport_min is None or rapport < rapport_min:
                rapport_min = rapport

        return [
            espece
            for espece, rapport in rapports
            if round(rapport, 3) == round(rapport_min, 3)
        ]

    def tableau_avancement(
            self,
            x: Optional[Union[int, float]] = None
        ) -> str:
        """Génère le tableau d'avancement (ICE table) de la réaction.

        Args:
            x: Avancement utilisé pour la ligne numérique de l'état intermédiaire.
             Par défaut, la moitié de l'avancement maximal.

        Returns:
            Tableau d'avancement formaté pour le profil d'affichage actif.
        """
        avancement_max = self.x_max()

        if x is None:
            avancement = avancement_max / 2
        else:
            if not isinstance(x, (int, float)):
                raise exception.ValeurIncorrecte(
                    "L'avancement x doit être un nombre."
                )
            if x < 0 or x > avancement_max:
                raise exception.ValeurIncorrecte(
                    "L'avancement x doit être compris entre 0 et x_max ({}).".format(
                        avancement_max
                    )
                )
            avancement = x

        reactifs = self.equation.reactifs
        produits = self.equation.produits
        especes = reactifs + produits
        coefficients = (
            self.equation.coefficients[0] + self.equation.coefficients[1]
        )
        nbr_reactifs = len(reactifs)

        profil = utile.affichage
        indice_initial = profil.indice_initial()
        indice_max = profil.indice_max()

        noms = [
            espece.notation_symbole(A=False, Z=False)
            for espece in especes
        ]

        quantites_initiales = [
            'n{}({})'.format(indice_initial, nom)
            for nom in noms
        ]

        x_symbole = 'x'
        x_max_symbole = 'x' + indice_max

        symbolique_initial = [
            quantites_initiales[i] if i < nbr_reactifs
            else
                '0'
            for i in range(len(especes))
        ]

        symbolique_intermediaire = [
            '{} - {}{}'.format(
                quantites_initiales[i], coefficients[i], x_symbole
            )
            if i < nbr_reactifs
            else
                '{}{}'.format(coefficients[i], x_symbole)
            for i in range(len(especes))
        ]

        symbolique_final = [
            '{} - {}{}'.format(
                quantites_initiales[i], coefficients[i], x_max_symbole
            )
            if i < nbr_reactifs
            else
                '{}{}'.format(coefficients[i], x_max_symbole)
            for i in range(len(especes))
        ]

        valeurs_initiales = self.initial()
        valeurs_intermediaires = self.intermediaire(avancement)
        valeurs_finales = self.final()

        numerique_initial = [
            _formater_valeur(valeurs_initiales[espece])
            for espece in especes
        ]
        numerique_intermediaire = [
            _formater_valeur(valeurs_intermediaires[espece])
            for espece in especes
        ]
        numerique_final = [
            _formater_valeur(valeurs_finales[espece])
            for espece in especes
        ]

        tokens = [
            '{} {}'.format(coefficient, nom)
            for coefficient, nom in zip(coefficients, noms)
        ]

        largeur_etat = max(
            len('ETAT'), len('INITIAL'), len('INTER.'), len('FINAL')
        ) + 2
        largeur_avancement = max(
            len('AVANCEMENT'), len('0'), len(x_symbole), len(x_max_symbole)
        ) + 2

        largeurs_especes = []

        for index in range(len(especes)):
            contenus = [
                symbolique_initial[index],
                symbolique_intermediaire[index],
                symbolique_final[index],
                numerique_initial[index],
                numerique_intermediaire[index],
                numerique_final[index],
                tokens[index]
            ]
            largeur = 15

            for contenu in contenus:
                if len(contenu) + 2 > largeur:
                    largeur = len(contenu) + 2

            if len(tokens[index]) + 3 > largeur:
                largeur = len(tokens[index]) + 3

            largeurs_especes.append(largeur)

        largeurs = [largeur_etat, largeur_avancement] + largeurs_especes

        total_largeur = 1 + sum(largeurs) + len(largeurs)
        entete = [' '] * total_largeur

        limite = 1 + largeur_etat + 1 + largeur_avancement
        entete[limite] = '|'
        entete[-1] = '|'

        bornes = [limite]
        for largeur in largeurs_especes:
            bornes.append(bornes[-1] + 1 + largeur)

        for index in range(len(especes)):
            depart = bornes[index] + 2
            if index == nbr_reactifs:
                depart += 1
            for decalage, caractere in enumerate(tokens[index]):
                entete[depart + decalage] = caractere

        for index in range(len(especes) - 1):
            borne = bornes[index + 1]
            if index == nbr_reactifs - 1:
                entete[borne - 1] = '-'
                entete[borne] = '-'
                entete[borne + 1] = '>'
            else:
                entete[borne] = '+'

        lignes = [
            ''.join(entete),
            (
                '|'
                + profil.tableau_cellule('ETAT', largeur_etat)
                + '|'
                + profil.tableau_cellule('AVANCEMENT', largeur_avancement)
                + '|'
                + profil.tableau_cellule(
                    'QUANTITE MATIERE',
                    sum(largeurs_especes) + max(len(especes) - 1, 0)
                )
                + '|'
            ),
            profil.tableau_separateur(largeurs)
        ]

        etats = (
            ('INITIAL', '0', symbolique_initial, numerique_initial),
            ('INTER.', x_symbole, symbolique_intermediaire, numerique_intermediaire),
            ('FINAL', x_max_symbole, symbolique_final, numerique_final)
        )

        for libelle, avancement_libelle, symbolique, numerique in etats:
            lignes.append(
                profil.tableau_ligne(
                    [libelle, avancement_libelle] + symbolique,
                    largeurs
                )
            )
            lignes.append(
                profil.tableau_ligne(
                    ['', ''] + numerique,
                    largeurs
                )
            )

        limitants = self.reactifs_limitants()
        noms_limitants = [
            espece.notation_symbole(A=False, Z=False)
            for espece in limitants
        ]

        libelle_limitant = (
            'Réactifs limitants' if len(limitants) > 1
            else
                'Réactif limitant'
        )

        lignes.append(
            profil.sans_accents(
                '{} : {} ({} = {})'.format(
                    libelle_limitant,
                    ', '.join(noms_limitants),
                    x_max_symbole,
                    _formater_valeur(avancement_max)
                )
            )
        )

        return '\n'.join(lignes)
