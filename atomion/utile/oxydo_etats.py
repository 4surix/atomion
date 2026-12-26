# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

"""
Nombre d'oxydation, états d'oxydation stables dans l'eau et potentiels E°.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Union

from .. import exception, objets
from ..elements import elements
from . import utile


CATEGORIES_METAUX: Tuple[str, ...] = (
    'actinide',
    'alkali metal',
    'alkaline earth metal',
    'lanthanide',
    'post-transition metal',
    'transition metal',
    'unknown, probably post-transition metal',
    'unknown, probably transition metal'
)

# Le fichier unique pour calculatrice ne contient qu'une seule langue :
#  la catégorie y est une chaîne (et non un dictionnaire {'en': ..., 'fr': ...}).
CATEGORIES_FR_VERS_EN: Dict[str, str] = {
    'actinide': 'actinide',
    'diatomique non-metal': 'diatomic nonmetal',
    'gaz noble': 'noble gas',
    'inconnu': 'unknown',
    'lanthanide': 'lanthanide',
    'métal alcalin': 'alkali metal',
    'métal alcalino-terreux': 'alkaline earth metal',
    'métal de transition': 'transition metal',
    'métal post-transitionnel': 'post-transition metal',
    'métalloïde': 'metalloid',
    'polyatomique non-metal': 'polyatomic nonmetal'
}

# États d'oxydation stables dans l'eau : (ON, notation de l'espèce).
# Seuls les états les plus courants sont référencés.
# https://fr.wikipedia.org/wiki/Corrosion_aqueuse
ETATS_STABLES: Dict[str, Tuple[Tuple[int, str], ...]] = {
    'Cr': (
        (3, '{Cr 3+}'),
        (6, '{Cr2O7 2-}')
    ),
    'Mn': (
        (2, '{Mn 2+}'),
        (4, 'MnO2'),
        (7, '{MnO4 -}')
    ),
    'Fe': (
        (0, 'Fe'),
        (2, '{Fe 2+}'),
        (3, '{Fe 3+}')
    ),
    'F': (
        (-1, '{F -}'),
        (0, 'F2')
    ),
    'Cl': (
        (-1, '{Cl -}'),
        (0, 'Cl2')
    ),
    'Br': (
        (-1, '{Br -}'),
        (0, 'Br2')
    ),
    'I': (
        (-1, '{I -}'),
        (0, 'I2')
    ),
    'C': (
        (-4, 'CH4'),
        (0, 'C'),
        (2, 'CO'),
        (4, 'CO2')
    )
}

# Potentiels standard E° (volts) des couples usuels (oxydant / réducteur).
# Source : tables de potentiels standard (échelle de l'hydrogène).
# https://fr.wikipedia.org/wiki/Potentiel_d%27oxydor%C3%A9duction
POTENTIELS: Dict[Tuple[str, str], float] = {
    ('F2', '{F -}'): 2.87,
    ('PbO2', 'PbSO4'): 1.69,
    ('{MnO4 -}', '{Mn 2+}'): 1.51,
    ('{MnO4 -}', 'MnO2'): 1.69,
    ('{Au 3+}', 'Au'): 1.50,
    ('{ClO4 -}', '{Cl -}'): 1.39,
    ('Cl2', '{Cl -}'): 1.36,
    ('{Cr2O7 2-}', '{Cr 3+}'): 1.33,
    ('O2', 'H2O'): 1.23,
    ('MnO2', '{Mn 2+}'): 1.23,
    ('HNO2', 'N2O'): 1.59,
    ('Br2', '{Br -}'): 1.07,
    ('{Ag +}', 'Ag'): 0.80,
    ('{Fe 3+}', '{Fe 2+}'): 0.77,
    ('I2', '{I -}'): 0.54,
    ('{Cu 2+}', 'Cu'): 0.34,
    ('{Fe 2+}', 'Fe'): -0.44,
    ('{Zn 2+}', 'Zn'): -0.76,
    ('{Al 3+}', 'Al'): -1.66
}

_POTENTIELS_PAR_CLE: Optional[
    Dict[Tuple[Tuple[str, int], Tuple[str, int]], float]
] = None


### Utilitaires

def _element_brut(symbole: str) -> Optional[Dict[str, Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]]]:
    """Retourne l'entrée du tableau périodique pour un symbole."""
    for element in elements:
        if element['symbol'] == symbole:
            return element
    return None


def _categorie(info: dict) -> str:
    """Retourne la catégorie anglaise canonique d'une entrée d'élément."""
    categorie = info['category']

    if isinstance(categorie, dict):
        return categorie.get('en', '')

    if categorie in CATEGORIES_FR_VERS_EN:
        return CATEGORIES_FR_VERS_EN[categorie]

    return categorie


def _symbole(element: Union[str, objets.Atome, Any]) -> str:
    """Normalise un élément (symbole, atome ou numéro atomique)."""
    if isinstance(element, str):
        symbole = element.strip()
    elif hasattr(element, 'symbole'):
        symbole = element.symbole
    else:
        try: symbole = objets.Atome(element).symbole
        except (exception.ValeurIncorrecte, exception.Instable, TypeError) as exc:
            raise exception.ValeurIncorrecte(
                "Impossible de reconnaître l'élément '{}'.".format(element)
            ) from exc

    if _element_brut(symbole) is None:
        raise exception.ValeurIncorrecte(
            "Impossible de reconnaître l'élément '{}'.".format(symbole)
        )

    return symbole


def _est_metal(symbole: str) -> bool:
    """Indique si un élément est un métal d'après le tableau périodique."""
    info = _element_brut(symbole)

    if info is None:
        return False

    return _categorie(info) in CATEGORIES_METAUX


def cle_espece(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> Tuple[str, int]:
    """Retourne une clé canonique (formule, charge) pour une espèce."""
    espece = utile.convertir_espece(espece)
    comptes = utile.analyse([espece])[0]
    formule = ''.join(
        '{}{}'.format(
            symbole,
            '' if comptes[symbole] == 1 else comptes[symbole]
        )
        for symbole in sorted(comptes)
    )

    return formule, utile.charge_espece(espece)


### Bornes, rôles et nombre d'oxydation

def bornes_oxydation(element: Union[str, objets.Atome]) -> Tuple[int, int]:
    """Retourne les bornes (ON minimal, ON maximal) d'un élément.

    Les bornes sont déduites de la position dans le tableau périodique
     et des électrons de valence (dernières couches de l'atome).
    """
    symbole = _symbole(element)
    info = _element_brut(symbole)
    couches = info['shells']
    categorie = _categorie(info)

    if symbole == 'H':
        return -1, 1

    if symbole == 'O':
        return -2, 2

    if categorie == 'noble gas':
        return 0, 0

    if _est_metal(symbole):
        valence = couches[-1]

        if (
            'transition' in categorie
            or categorie == 'lanthanide'
            or categorie == 'actinide'
        ):
            # Électrons des couches d et f :
            #  les couches internes non pleines (au-delà de 8 électrons)
            #  participent aux états d'oxydation.
            electrons_d = 0

            if len(couches) >= 4 and couches[-2] > 8:
                electrons_d = couches[-2] - 8

            maximum = valence + electrons_d

            if categorie == 'lanthanide' or categorie == 'actinide':
                maximum = 3

            return 0, min(maximum, 8)

        return 0, valence

    valence = couches[-1]

    if valence <= 4:
        return -valence, valence

    return valence - 8, valence


def element_central(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> Optional[str]:
    """Détermine l'élément central d'une espèce (pour le calcul d'ON)."""
    espece = utile.convertir_espece(espece)

    if isinstance(espece, objets.Electron):
        raise exception.ValeurIncorrecte(
            "Impossible de calculer un nombre d'oxydation pour un électron."
        )

    atomes = utile.atomes_espece(espece)

    if not atomes:
        raise exception.ValeurIncorrecte(
            "Impossible de déterminer l'élément central de {} :"
            " aucun atome trouvé.".format(utile.notation_espece(espece))
        )

    ordre: List[str] = []

    for atome in atomes:
        if atome.symbole not in ordre:
            ordre.append(atome.symbole)

    for symbole in ordre:
        if symbole in ETATS_STABLES:
            return symbole

    for symbole in ordre:
        if symbole not in ('H', 'O'):
            return symbole

    if 'O' in ordre:
        return 'O'

    if 'H' in ordre:
        return 'H'

    return ordre[0]


def _est_peroxyde(comptes: Dict[str, int], charge: int) -> bool:
    """Détecte sommairement un peroxyde (O₂²⁻, H₂O₂, HO₂⁻, M₂O₂)."""
    o = comptes.get('O', 0)

    if o != 2:
        return False

    h = comptes.get('H', 0)

    if h == 2 and len(comptes) == 2 and charge == 0:
        return True

    if h == 1 and len(comptes) == 2 and charge == -1:
        return True

    if len(comptes) == 1:
        return charge == -2

    if h == 0 and len(comptes) == 2:
        autres = [
            symbole
            for symbole in comptes
            if symbole != 'O'
        ]

        if len(autres) == 1:
            symbole = autres[0]
            info = _element_brut(symbole)

            if info is not None:
                categorie = _categorie(info)
                nombre = comptes[symbole]

                if (
                    charge == 0
                    and nombre == 2
                    and categorie == 'alkali metal'
                ):
                    return True

                if (
                    charge == 0
                    and nombre == 1
                    and categorie == 'alkaline earth metal'
                ):
                    return True

    return False


def _est_hydrure(comptes: Dict[str, int]) -> bool:
    """Détecte sommairement un hydrure métallique (NaH, CaH₂, ...)."""
    if comptes.get('H', 0) == 0:
        return False

    autres = [
        symbole
        for symbole in comptes
        if symbole != 'H'
    ]

    if not autres:
        return False

    return all(_est_metal(symbole) for symbole in autres)


def _regles_autres(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        cible: str,
        comptes: Dict[str, int],
        charge: int
    ) -> Tuple[Dict[str, int], List[str]]:
    """Détermine les ON connus des éléments autres que la cible.

    Retourne `(valeurs, inconnus)` où :
     `valeurs` associe un symbole à son nombre d'oxydation
     et `inconnus` liste les symboles non résolus.
    """
    valeurs: Dict[str, int] = {}
    inconnus: List[str] = []

    peroxyde = _est_peroxyde(comptes, charge)
    hydrure = _est_hydrure(comptes)

    for symbole in comptes:
        if symbole == cible:
            continue

        if symbole == 'O':
            if peroxyde:
                valeurs[symbole] = -1
            elif (
                comptes.get('F', 0) > 0
                and len(comptes) == 2
                and comptes.get('O', 0) == 1
            ):
                # OF₂ : le fluor est plus électronégatif que l'oxygène.
                valeurs[symbole] = 2
            else:
                valeurs[symbole] = -2

        elif symbole == 'H':
            valeurs[symbole] = -1 if hydrure and cible != 'H' else 1

        elif symbole == 'F' or symbole in ('Cl', 'Br', 'I'):
            valeurs[symbole] = -1

        elif symbole in ('Li', 'Na', 'K', 'Rb', 'Cs', 'Fr'):
            valeurs[symbole] = 1

        elif symbole in ('Be', 'Mg', 'Ca', 'Sr', 'Ba', 'Ra'):
            valeurs[symbole] = 2

        elif symbole in ('Al', 'Ga', 'In'):
            valeurs[symbole] = 3

        elif symbole in ('Zn', 'Cd'):
            valeurs[symbole] = 2

        elif symbole == 'Ag':
            valeurs[symbole] = 1

        elif symbole in ('S', 'Se', 'Te') and comptes.get('O', 0) == 0:
            valeurs[symbole] = -2

        elif symbole in ('N', 'P', 'As') and comptes.get('O', 0) == 0:
            valeurs[symbole] = -3

        elif symbole == 'C' and comptes.get('O', 0) == 0:
            valeurs[symbole] = -4

        elif _est_metal(symbole):
            inconnus.append(symbole)

        else:
            inconnus.append(symbole)

    return valeurs, inconnus


def _signe_on(valeur: int) -> str:
    """Formate un nombre d'oxydation avec son signe (ex. +6, -2)."""
    if valeur > 0:
        return '+{}'.format(valeur)
    return str(valeur)


def _afficher_nombre_oxydation(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        symbole: str,
        charge: int,
        nombre: int,
        on: int,
        contributions: List[Tuple[str, int, int]]
    ) -> None:
    """Affiche le détail du calcul d'un nombre d'oxydation."""
    profil = utile.affichage
    lignes = [
        profil.sans_accents(
            "Nombre d'oxydation de {} dans {}".format(
                symbole,
                utile.notation_espece(espece)
            )
        ),
        profil.sans_accents(
            '  Charge globale : {}'.format(_signe_on(charge))
        )
    ]

    for autre, compte, on_autre in contributions:
        lignes.append(
            profil.sans_accents(
                '  {} : {} x ({}) = {}'.format(
                    autre,
                    compte,
                    _signe_on(on_autre),
                    _signe_on(compte * on_autre)
                )
            )
        )

    if contributions:
        somme = sum(
            compte * on_autre
            for _autre, compte, on_autre in contributions
        )
        lignes.append(
            profil.sans_accents(
                '  {} x ON({}) + ({}) = {}'.format(
                    nombre,
                    symbole,
                    _signe_on(somme),
                    _signe_on(charge)
                )
            )
        )
        lignes.append(
            profil.sans_accents(
                '  {} x ON({}) = {}'.format(
                    nombre,
                    symbole,
                    _signe_on(charge - somme)
                )
            )
        )

    lignes.append(
        profil.sans_accents(
            '  ON({}) = {}'.format(symbole, _signe_on(on))
        )
    )
    print('\n'.join(lignes))


def nombre_oxydation(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        element: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ] = None,
        afficher: bool = False
    ) -> int:
    """Calcule le nombre d'oxydation (ON) d'un élément dans une espèce.

    Règles fixes :
     `ON(O) = -2` (sauf peroxydes),
     `ON(H) = +1` (sauf hydrures)
    et somme des ON égale à la charge globale de l'espèce.

    Args:
        espece: Espèce chimique (Atome, Ion, Molecule ou notation texte).
        element: Symbole (ou Atome) de l'élément à considérer. Par défaut,
            l'élément central de l'espèce est utilisé.
        afficher: Si `True`, imprime le détail du calcul.

    Returns:
        Le nombre d'oxydation entier de l'élément.

    Raises:
        ValeurIncorrecte: Si l'élément est absent, si l'ON n'est pas entier
            ou si les autres états d'oxydation ne peuvent pas être établis.
    """
    espece = utile.convertir_espece(espece)

    if isinstance(espece, objets.Electron):
        raise exception.ValeurIncorrecte(
            "Impossible de calculer un nombre d'oxydation pour un électron."
        )

    if element is None:
        element = element_central(espece)

        if element is None:
            raise exception.ValeurIncorrecte(
                "Impossible de déterminer l'élément central de {} pour le"
                " calcul du nombre d'oxydation.".format(
                    utile.notation_espece(espece)
                )
            )

    symbole = _symbole(element)
    comptes = utile.analyse([espece])[0]

    if comptes.get(symbole, 0) == 0:
        raise exception.ValeurIncorrecte(
            "Impossible de calculer le nombre d'oxydation de {} dans {} :"
            " l'élément n'est pas présent dans l'espèce.".format(
                symbole,
                utile.notation_espece(espece)
            )
        )

    charge = utile.charge_espece(espece)
    nombre = comptes[symbole]
    contributions: List[Tuple[str, int, int]] = []

    # Espèce homonucléaire : ON = charge / nombre d'atomes.
    if len(comptes) == 1:
        if charge % nombre != 0:
            raise exception.ValeurIncorrecte(
                "Le nombre d'oxydation de {} dans {} n'est pas entier"
                " (charge {} répartie sur {} atomes).".format(
                    symbole,
                    utile.notation_espece(espece),
                    _signe_on(charge),
                    nombre
                )
            )

        on = charge // nombre
    else:
        valeurs, inconnus = _regles_autres(
            espece, symbole, comptes, charge
        )

        if inconnus:
            raise exception.ValeurIncorrecte(
                "Impossible de calculer le nombre d'oxydation de {} dans {} :"
                " état d'oxydation indéterminé pour {}.".format(
                    symbole,
                    utile.notation_espece(espece),
                    ', '.join(inconnus)
                )
            )

        contributions = [
            (autre, comptes[autre], valeurs[autre])
            for autre in comptes
            if autre != symbole
        ]

        somme = sum(
            compte * on_autre
            for _autre, compte, on_autre in contributions
        )
        reste = charge - somme

        if reste % nombre != 0:
            raise exception.ValeurIncorrecte(
                "Le nombre d'oxydation de {} dans {} n'est pas entier"
                " ({} x ON({}) = {}).".format(
                    symbole,
                    utile.notation_espece(espece),
                    nombre,
                    symbole,
                    _signe_on(reste)
                )
            )

        on = reste // nombre

    if afficher:
        _afficher_nombre_oxydation(
            espece, symbole, charge, nombre, on, contributions
        )

    return on


def role_oxydation(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        element: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ] = None
    ) -> str:
    """Retourne le rôle redox d'une espèce : oxydant, réducteur ou amphotère."""
    espece = utile.convertir_espece(espece)

    if element is None:
        element = element_central(espece)

    if element is None:
        raise exception.ValeurIncorrecte(
            "Impossible de déterminer le rôle redox de {} :"
            " aucun élément central trouvé.".format(
                utile.notation_espece(espece)
            )
        )

    symbole = _symbole(element)
    on = nombre_oxydation(espece, symbole)

    if symbole in ETATS_STABLES:
        valeurs = [
            on_etat
            for on_etat, _notation in ETATS_STABLES[symbole]
        ]
        minimum = min(valeurs)
        maximum = max(valeurs)
    else:
        minimum, maximum = bornes_oxydation(symbole)

    if on <= minimum:
        return 'reducteur'

    if on >= maximum:
        return 'oxydant'

    return 'amphotere'


### Prédiction des couples et potentiels

def _choisir_etat(
        symbole: str,
        on: int,
        direction: str,
        comptes: Dict[str, int]
    ) -> Optional[Tuple[int, str]]:
    """Choisit l'état stable voisin (plus bas ou plus haut) d'un élément."""
    etats = ETATS_STABLES.get(symbole)

    if not etats:
        return None

    if direction == 'bas':
        candidats = [
            (on_etat, notation)
            for on_etat, notation in etats
            if on_etat < on
        ]
    else:
        candidats = [
            (on_etat, notation)
            for on_etat, notation in etats
            if on_etat > on
        ]

    if not candidats:
        return None

    if direction == 'bas':
        # En milieu acide (demi-équations avec H⁺),
        #  un oxoanion métallique
        #  revient préférentiellement à un cation simple sans oxygène.
        if symbole in ('Cr', 'Mn') and comptes.get('O', 0) > 0:
            sans_oxygene = []

            for on_etat, notation in candidats:
                espece_etat = utile.convertie_notation(notation)
                comptes_etat = utile.analyse([espece_etat])[0]

                if comptes_etat.get('O', 0) == 0:
                    sans_oxygene.append((on_etat, notation))

            if sans_oxygene:
                candidats = sans_oxygene

        on_choisi = max(on_etat for on_etat, _notation in candidats)
    else:
        on_choisi = min(on_etat for on_etat, _notation in candidats)

    for on_etat, notation in candidats:
        if on_etat == on_choisi:
            return on_etat, notation

    return None


def deduire_conjugue_oxydo(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> List[Tuple[str, Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]]]:
    """Déduit les partenaires redox d'une espèce à partir de sa table d'états.

    Retourne une liste de `(role, partenaire)` où `role` vaut
     'oxydant' (l'espèce peut être réduite)
     ou 'reducteur' (l'espèce peut être oxydée),
     dans le même format que :func:`couples.get_produit`.

    Raises:
        ValeurIncorrecte: Si le nombre d'oxydation ne peut pas être calculé
            ou si aucun état stable n'est référencé pour l'élément.
    """
    espece = utile.convertir_espece(espece)

    if isinstance(espece, objets.Electron):
        raise exception.ValeurIncorrecte(
            "Impossible de déterminer un couple d'oxydo-réduction pour"
            " un électron."
        )

    symbole = element_central(espece)

    if symbole is None:
        raise exception.ValeurIncorrecte(
            "Impossible de déterminer l'élément central de {} pour la"
            " prédiction du couple oxydo-réducteur.".format(
                utile.notation_espece(espece)
            )
        )

    if symbole not in ETATS_STABLES:
        try:
            nombre_oxydation(espece, symbole)
        except exception.ValeurIncorrecte as exc:
            raise exception.ValeurIncorrecte(
                "Impossible de calculer le nombre d'oxydation de {} dans {} :"
                " {}".format(
                    symbole,
                    utile.notation_espece(espece),
                    exc
                )
            ) from exc

        raise exception.ValeurIncorrecte(
            "Aucun état stable (état d'oxydation stable dans l'eau) n'est"
            " référencé pour l'élément {} : le nombre d'oxydation ne peut"
            " pas être prédit.".format(symbole)
        )

    on = nombre_oxydation(espece, symbole)
    comptes = utile.analyse([espece])[0]
    resultats: List[Tuple[str, Any]] = []

    etat_bas = _choisir_etat(symbole, on, 'bas', comptes)

    if etat_bas is not None:
        resultats.append(
            ('oxydant', utile.convertie_notation(etat_bas[1]))
        )

    etat_haut = _choisir_etat(symbole, on, 'haut', comptes)

    if etat_haut is not None:
        resultats.append(
            ('reducteur', utile.convertie_notation(etat_haut[1]))
        )

    if not resultats:
        raise exception.ValeurIncorrecte(
            "Aucun état stable voisin n'a été trouvé pour l'élément {}"
            " (nombre d'oxydation = {}).".format(
                symbole,
                _signe_on(on)
            )
        )

    return resultats


def potentiel_standard(
        oxydant: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        reducteur: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> Optional[float]:
    """Retourne le potentiel standard E° d'un couple, ou `None` si absent."""
    global _POTENTIELS_PAR_CLE

    if _POTENTIELS_PAR_CLE is None:
        table: Dict[
            Tuple[Tuple[str, int], Tuple[str, int]],
            float
        ] = {}

        for (notation_ox, notation_red), valeur in POTENTIELS.items():
            oxydant_table = utile.convertie_notation(notation_ox)
            reducteur_table = utile.convertie_notation(notation_red)
            table[
                (
                    cle_espece(oxydant_table),
                    cle_espece(reducteur_table)
                )
            ] = valeur

        _POTENTIELS_PAR_CLE = table

    cle = (cle_espece(oxydant), cle_espece(reducteur))

    return _POTENTIELS_PAR_CLE.get(cle)
