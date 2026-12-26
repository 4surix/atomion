# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

"""Dictionnaire des couples acide/base et oxydo-reduction."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple, Union

from . import exception
from . import objets
from . import utile
from .utile import oxydo_etats


# Points d'entrée publics liés à l'oxydo-réduction (aussi exportés par le paquet).
nombre_oxydation = oxydo_etats.nombre_oxydation
bornes_oxydation = oxydo_etats.bornes_oxydation
role_oxydation = oxydo_etats.role_oxydation


couples: dict[str, list[tuple[Any, Any]]] = {}

def __maj() -> None:
    """Initialise le dictionnaire des couples acide/base et oxydo-reduction."""

    global couples

    couples = {
        'oxydoreduction': [
            (
                utile.convertie_notation(e1),
                utile.convertie_notation(e2)
            )
            for e1, e2 in [
                # Source listant les couples :
                #  https://guy-chaumeton.pagesperso-orange.fr/site2004/oxydantreducteur.html
                ('F2', '{F -}'),
                ('PbO2', 'PbSO4'),
                ('{MnO4 -}', '{Mn 2+}'),
                ('{Au 3+}', 'Au'),
                ('{Ag +}', 'Ag'),
                ('{ClO4 -}', '{Cl -}'),
                ('Cl2', '{Cl -}'),
                ('HNO2', 'N2O'),
                ('{Cr2O7 2-}', '{Cr 3+}'),
                ('O2', 'H2O'),
                ('MnO2', '{Mn 2+}'),
                ('Br2', '{Br -}'),
                ('{Fe 2+}', 'Fe'),
            ]
        ],
        'acide/base': [
            (
                utile.convertie_notation(e1),
                utile.convertie_notation(e2)
            )
            for e1, e2 in [
                # Source listant les couples :
                #  https://fr.wikipedia.org/wiki/R%C3%A9action_acido-basique#Quelques_couples_acide-base
                ('{H3O +}', 'H2O'),
                ('H2O', '{HO -}'),
                ('C2O4H2', '{HC2O4 -}'),
                ('{HC2O4 -}', '{C2O4 2-}'),
                ('H3PO4', '{H2PO4 -}'),
                ('{H2PO4 -}', '{HPO4 2-}'),
                ('CO2(H2O)', '{CO2(HO) -}'),
                ('{CO2(HO) -}', '{CO3 2-}'),
                ('H2SO4', '{HSO4 -}'),
                ('{HSO4 -}', '{SO4 2-}'),
                ('SO2(H2O)', '{SO2(HO) -}'),
                ('{SO2(HO) -}', '{SO3 2-}'),
                ('{NH3(OH) +}', 'NH2O'),

                ('{NH4 +}', 'NH3'),
                ('H3BO3', '{H2BO3 -}'),
                ('HCIO', '{CIO -}'),
                ('C2H5COOH', '{C2H5COO -}'),
                ('CH3COOH', '{CH3COO -}'),
                ('HCOOH', '{HCOO -}'),
                ('HF', '{F -}'),
            ]
        ]
    }


def _couple_atomes(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> List[objets.Atome]:
    """Retourne la liste des atomes d'une espèce (copie)."""
    return utile.atomes_espece(utile.convertir_espece(espece))


def _couple_comptes(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> Dict[str, int]:
    """Retourne le nombre de chaque symbole atomique d'une espèce."""
    return utile.analyse([utile.convertir_espece(espece)])[0]


def _couple_charge(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> int:
    """Retourne la charge signée d'une espèce (0 pour les espèces neutres)."""
    return utile.charge_espece(espece)


def _couple_h_adjacent_heteroatome(
        atomes: List[objets.Atome],
        heteroatomes: Tuple[str, ...]
    ) -> bool:
    """Heuristique d'ordre de formule : un H est-il voisin d'un hétéroatome ?

    Sans graphe de liaisons,
     on s'appuie sur l'ordre des atomes conservé par le parseur de notation.
    Par exemple
     `N(CH3)4` donne `[N, C, H, H, H, ...]` (aucun H voisin de N)
     alors que `C2H5NH3` donne `[..., N, H, H, H]` (H voisins de N).
    """
    for index, atome in enumerate(atomes):
        if atome.symbole != 'H':
            continue

        if index > 0 and atomes[index - 1].symbole in heteroatomes:
            return True

        if index + 1 < len(atomes) and atomes[index + 1].symbole in heteroatomes:
            return True

    return False


def _couple_roles_uniques(roles: List[str]) -> List[str]:
    """Supprime les doublons de rôles en conservant l'ordre."""
    resultat: List[str] = []

    for role in roles:
        if role not in resultat:
            resultat.append(role)

    return resultat


def _couple_roles_neutre(
        atomes: List[objets.Atome],
        comptes: Dict[str, int]
    ) -> List[str]:
    """Détermine les rôles acide/base possibles d'une espèce neutre."""
    h = comptes.get('H', 0)

    if h == 0:
        return []

    c = comptes.get('C', 0)
    o = comptes.get('O', 0)
    n = comptes.get('N', 0)
    s = comptes.get('S', 0)
    p = comptes.get('P', 0)
    halogenes = sum(
        comptes.get(symbole, 0)
        for symbole in ('F', 'Cl', 'Br', 'I')
    )

    if c > 0:
        roles: List[str] = []

        if o >= 2:
            roles.append('acide')

        if n > 0:
            roles.append('base')

        if o == 1 and s == 0 and p == 0:
            roles.append('acide')
            roles.append('base')

        if s > 0 and o == 0 and n == 0 and p == 0:
            roles.append('acide')

        if p > 0 and o > 0:
            roles.append('acide')

        return _couple_roles_uniques(roles)

    if o > 0:
        if n > 0 or s > 0 or p > 0 or halogenes > 0:
            return ['acide']

        if h == 2 and o == 1:
            return ['acide', 'base']

        if h > 0:
            return ['acide']

        return []

    if n > 0:
        return ['base'] if h > 0 else []

    if s > 0 or p > 0:
        return ['acide'] if h > 0 else []

    if halogenes > 0:
        return ['acide'] if h > 0 else []

    return []


def _couple_roles_anion(
        atomes: List[objets.Atome],
        comptes: Dict[str, int]
    ) -> List[str]:
    """Détermine les rôles acide/base possibles d'un anion."""
    h = comptes.get('H', 0)

    if h == 0:
        return ['base']

    c = comptes.get('C', 0)
    o = comptes.get('O', 0)
    n = comptes.get('N', 0)
    s = comptes.get('S', 0)
    p = comptes.get('P', 0)
    halogenes = sum(
        comptes.get(symbole, 0)
        for symbole in ('F', 'Cl', 'Br', 'I')
    )

    if c == 0 and o == 0 and n == 0 and s == 0 and p == 0 and halogenes == 0:
        return []

    if c > 0:
        if o >= 3:
            return ['acide', 'base']
        return ['base']

    if n > 0 and o == 0 and s == 0 and p == 0:
        return ['base']

    if o == 1 and h == 1 and s == 0 and p == 0:
        return ['base']

    if o > 0 or s > 0 or p > 0:
        return ['acide', 'base']

    return ['base']


def _couple_roles_cation(
        atomes: List[objets.Atome],
        comptes: Dict[str, int]
    ) -> List[str]:
    """Détermine les rôles acide/base possibles d'un cation."""
    h = comptes.get('H', 0)

    if h == 0:
        return []

    c = comptes.get('C', 0)

    if c == 0:
        return ['acide']

    if _couple_h_adjacent_heteroatome(
            atomes,
            ('N', 'O', 'S', 'P', 'F', 'Cl', 'Br', 'I')
        ):
        return ['acide']

    return []


def roles_acide_base(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> List[str]:
    """Retourne les rôles acido-basiques possibles d'une espèce.

    Retourne une liste parmi :
     `['acide']`,
     `['base']`,
     `['acide', 'base']` (amphotère)
     ou `[]` (espèce spectatrice ou indéterminée).
    La détection est heuristique et mono-protique.
    """
    espece = utile.convertir_espece(espece)
    atomes = _couple_atomes(espece)
    comptes = _couple_comptes(espece)
    charge = _couple_charge(espece)

    if charge < 0:
        roles = _couple_roles_anion(atomes, comptes)
    elif charge > 0:
        roles = _couple_roles_cation(atomes, comptes)
    else:
        roles = _couple_roles_neutre(atomes, comptes)

    return _couple_roles_uniques(roles)


def est_spectatrice(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> bool:
    """Indique si une espèce est spectatrice en acido-basique."""
    return not roles_acide_base(espece)


def _couple_construire(atomes: List[objets.Atome], charge: int) -> Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]:
    """Construit une espèce conjuguée à partir d'atomes et d'une charge."""

    if len(atomes) == 1:
        atome = atomes[0]

        if charge == 0:
            return objets.Atome(atome)

        try: return objets.IonMonoAtomique(atome, charge=charge)
        except (exception.ValeurIncorrecte, exception.Instable) as exc:
            raise exception.ValeurIncorrecte(
                "Impossible de déterminer le couple acide/base conjugué :"
                " l'espèce conjuguée '{}' est impossible à construire."
                .format(atome.symbole)
            ) from exc

    if charge == 0:
        return objets.Molecule(atomes, verif_stable=False)

    try: return objets.IonPolyAtomique(objets.Molecule(atomes, verif_stable=False), charge=charge)
    except (exception.ValeurIncorrecte, exception.Instable) as exc:
        raise exception.ValeurIncorrecte(
            "Impossible de déterminer le couple acide/base conjugué :"
            " l'espèce conjuguée est impossible à construire."
        ) from exc


def _couple_retirer_h(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]:
    """Retourne le conjugué basique d'un acide (perte de H+)."""
    atomes = _couple_atomes(espece)
    indice = None

    for index, atome in enumerate(atomes):
        if atome.symbole == 'H':
            # Le dernier H est choisi par convention (souvent le H acide
            #  dans les formules écrites à la française, ex. HCOOH).
            indice = index

    if indice is None:
        return None

    del atomes[indice]

    if not atomes:
        return None

    return _couple_construire(atomes, _couple_charge(espece) - 1)


def _couple_ajouter_h(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]:
    """Retourne le conjugué acide d'une base (gain de H+)."""
    atomes = _couple_atomes(espece)
    contient_h = any(atome.symbole == 'H' for atome in atomes)
    atome_h = objets.Atome('H')

    if contient_h:
        atomes.append(atome_h)
    else:
        atomes.insert(0, atome_h)

    return _couple_construire(atomes, _couple_charge(espece) + 1)


def deduire_conjugues_acides(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> List[Tuple[Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ], int]]:
    """Retourne les conjugués acides successifs d'une espèce.

    Chaque élément retourné est un couple `(produit, nombre_de_protons)`.
    """
    espece = utile.convertir_espece(espece)

    if 'acide' not in roles_acide_base(espece):
        return []

    nombre_max = _couple_nombre_h_acides(espece)
    atomes = _couple_atomes(espece)
    charge = _couple_charge(espece)
    resultats = []

    for nombre_protons in range(1, nombre_max + 1):
        atomes_produit = atomes[:]
        retires = 0

        while retires < nombre_protons:
            indice = None

            for index in range(len(atomes_produit) - 1, -1, -1):
                if atomes_produit[index].symbole == 'H':
                    indice = index
                    break

            if indice is None:
                break

            del atomes_produit[indice]
            retires += 1

        if retires < nombre_protons or not atomes_produit:
            break

        try:
            produit = _couple_construire(
                atomes_produit,
                charge - nombre_protons
            )
        except exception.ValeurIncorrecte:
            break

        resultats.append((produit, nombre_protons))

    return resultats


def _couple_nombre_h_acides(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> int:
    """Estime le nombre de protons acides échangeables d'une espèce."""
    comptes = _couple_comptes(espece)
    charge = _couple_charge(espece)
    h = comptes.get('H', 0)

    if h == 0:
        return 0

    if charge > 0:
        return 1

    c = comptes.get('C', 0)
    o = comptes.get('O', 0)
    p = comptes.get('P', 0)
    s = comptes.get('S', 0)
    n = comptes.get('N', 0)
    halogenes = sum(
        comptes.get(symbole, 0)
        for symbole in ('F', 'Cl', 'Br', 'I')
    )

    if c > 0:
        if o >= 4 and h >= 2:
            return min(h, 2)
        if c == 1 and o >= 3 and h >= 2:
            return 2
        if o >= 2:
            return 1
        return 1

    if p > 0 and o >= 3:
        if o >= 4:
            return min(h, 3)
        return min(h, 2)

    if s > 0 and o >= 3:
        return min(h, 2)

    if n > 0 and o >= 2:
        return 1

    if halogenes > 0:
        return 1

    if o == 1 and h == 2:
        return 1

    if o > 0:
        return min(h, 1)

    if n > 0 or s > 0:
        return 1

    return 0


def deduire_conjugue(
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
    """Déduit les partenaires conjugués d'une espèce.

    Retourne une liste de `(role, partenaire)` où `role` vaut
     `'acide'` ou `'base'`,
     dans le même format que :func:`get_produit`.
    Retourne une liste vide si l'espèce est spectatrice ou indéterminée.
    """
    espece = utile.convertir_espece(espece)
    resultats: List[Tuple[str, Any]] = []
    roles = roles_acide_base(espece)

    if 'acide' in roles:
        try:
            conjugue = _couple_retirer_h(espece)
        except exception.ValeurIncorrecte:
            conjugue = None

        if conjugue is not None:
            resultats.append(('acide', conjugue))

    if 'base' in roles:
        try:
            conjugue = _couple_ajouter_h(espece)
        except exception.ValeurIncorrecte:
            conjugue = None

        if conjugue is not None:
            resultats.append(('base', conjugue))

    return resultats


def _couple_est_oxyde_double_charge(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> bool:
    """Détecte un oxyde monoatomique doublement chargé (O2-)."""
    atomes = _couple_atomes(espece)

    return (
        len(atomes) == 1
        and atomes[0].symbole == 'O'
        and _couple_charge(espece) <= -2
    )


def _couple_est_carbonate_double_charge(
        espece: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> bool:
    """Détecte l'ion carbonate CO32-."""
    atomes = _couple_atomes(espece)
    comptes = _couple_comptes(espece)

    return (
        _couple_charge(espece) <= -2
        and comptes.get('C', 0) == 1
        and comptes.get('O', 0) == 3
        and len(atomes) == 4
    )


def _couple_rang_base(
        espece: Union[
            objets.Electron,
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> int:
    """Classe approximativement la force d'une base (5 fort, 4 faible)."""
    comptes = _couple_comptes(espece)
    c = comptes.get('C', 0)
    o = comptes.get('O', 0)
    n = comptes.get('N', 0)
    h = comptes.get('H', 0)

    if _couple_charge(espece) < 0:
        if c == 0 and o == 1 and n == 0 and h == 1:
            return 5
        if c > 0 and o == 1 and n == 0:
            return 5
        if c == 0 and o == 0 and n > 0 and h > 0:
            return 5

    return 4


def rang_base(
        espece: Union[
            objets.Electron,
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> int:
    """Classe approximativement la force d'une base (5 fort, 4 faible)."""
    return _couple_rang_base(espece)


def score_acide(
        espece: Union[
            objets.Electron,
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> int:
    """Retourne le rang pKa approximatif d'un acide (1 fort -> 5 faible).

    Utilisé pour départager deux scénarios acido-basiques concurrents :
     le rang le plus petit impose son rôle acide.
    """
    espece = utile.convertir_espece(espece)
    atomes = _couple_atomes(espece)
    comptes = _couple_comptes(espece)
    charge = _couple_charge(espece)

    c = comptes.get('C', 0)
    h = comptes.get('H', 0)
    o = comptes.get('O', 0)
    n = comptes.get('N', 0)
    s = comptes.get('S', 0)
    p = comptes.get('P', 0)

    halogenes = sum(
        comptes.get(symbole, 0)
        for symbole in ('F', 'Cl', 'Br', 'I')
    )

    if charge > 0 and c == 0 and h > 0:
        if len(atomes) == 1 and h == 1:
            return 1
        if o == 1 and h == 3 and n == 0:
            return 1
        if n > 0:
            return 2
        return 2

    if charge > 0 and c > 0:
        return 2

    if charge < 0:
        if s > 0 and o >= 4:
            return 2
        if p > 0:
            return 2
        if c > 0 and o >= 3:
            return 4
        if s > 0:
            return 4
        return 5

    if halogenes > 0 and c == 0:
        if comptes.get('F', 0) > 0:
            return 2
        return 1

    if c == 0 and o > 0 and (s > 0 or n > 0 or p > 0 or halogenes > 0):
        if (s > 0 and h == 2 and o == 4) or (n > 0 and o == 3):
            return 1
        if halogenes > 0 and o >= 3:
            return 1
        return 2

    if c > 0 and o >= 2 and h > 0:
        return 2

    if c > 0 and s > 0 and o == 0 and h > 0:
        return 2

    if c == 0 and s > 0 and h > 0:
        return 2

    if c > 0 and o == 1 and h > 0:
        return 3

    if c == 0 and o == 1 and h == 2:
        return 3

    return 5


def scenario_valide(
        reactif_1: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        role_1: str,
        produit_1: Union[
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
        role_2: str,
        produit_2: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ]
    ) -> bool:
    """Valide un scénario acido-basique heuristique.

    Rejette les scénarios qui produisent O2-
     ou carbonate avec une base faible,
     ou qui ne respectent pas la variation de charge (-1 côté acide, +1 côté base).
    """
    if role_1 == 'acide' and role_2 == 'base':
        reactif_acide, produit_acide = reactif_1, produit_1
        reactif_base, produit_base = reactif_2, produit_2
    elif role_2 == 'acide' and role_1 == 'base':
        reactif_acide, produit_acide = reactif_2, produit_2
        reactif_base, produit_base = reactif_1, produit_1
    else:
        return False

    protons_echanges = (
        _couple_comptes(reactif_acide).get('H', 0)
        - _couple_comptes(produit_acide).get('H', 0)
    )

    if protons_echanges < 1:
        return False

    if (
        _couple_charge(produit_acide)
        != _couple_charge(reactif_acide) - protons_echanges
    ):
        return False

    if _couple_charge(produit_base) != _couple_charge(reactif_base) + 1:
        return False

    if _couple_est_oxyde_double_charge(produit_acide):
        return False

    return not (
        _couple_est_carbonate_double_charge(produit_acide)
        and _couple_rang_base(reactif_base) < 5
    )


def get_produit(
        element: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        categorie: str
    ) -> List[Tuple[str, Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]]]:
    """Retourne la liste des couples associés à un élément.

    Chaque couple est un tuple `(role, partenaire)` :
    - pour 'acide/base', le rôle est 'acide' ou 'base'
    - pour les autres catégories (dont 'oxydoreduction'),
        le rôle est 'oxydant' ou 'reducteur'

    Lève `ValeurIncorrecte` si aucun couple ne comporte cet élément.
    """

    if not couples:
        __maj()

    if categorie not in couples:
        raise exception.ValeurIncorrecte(
            "La catégorie de couple '{}' n'existe pas.".format(categorie)
        )

    element = utile.convertir_espece(element)

    if categorie == 'acide/base':
        role_1, role_2 = 'acide', 'base'
    else:
        role_1, role_2 = 'oxydant', 'reducteur'

    produits = _couple_produits_connus(
        element, categorie, role_1, role_2
    )

    if not produits:
        if categorie == 'acide/base':
            if est_spectatrice(element):
                raise exception.ValeurIncorrecte(
                    "L'espèce {} est spectatrice dans les réactions"
                    " acido-basiques : elle ne peut pas jouer le rôle"
                    " d'acide ou de base ; le couple n'est pas connu du"
                    " module et ne peut pas être déduit, n'hésitez pas à"
                    " l'ajouter manuellement si nécessaire.".format(
                        repr(element)
                    )
                )

            conjugues = deduire_conjugue(element)

            if conjugues:
                return conjugues

            raise exception.ValeurIncorrecte(
                "Impossible de déterminer le couple acide/base conjugué de {}."
                .format(repr(element))
                + " Le couple n'est pas connu du module et n'a pas pu être"
                + " déduit automatiquement."
                + " N'hésitez pas à l'ajouter manuellement."
            )

        if categorie == 'oxydoreduction':
            try: conjugues = oxydo_etats.deduire_conjugue_oxydo(element)
            except exception.ValeurIncorrecte as exc:
                raise exception.ValeurIncorrecte(
                    "Le couple d'oxydo-réduction comportant {}"
                    " n'est pas connu du module et n'a pas pu être déduit automatiquement : {}"
                    " N'hésitez pas à l'ajouter manuellement si nécessaire.".format(
                        repr(element),
                        exc
                    )
                ) from exc

            if conjugues:
                return conjugues

            raise exception.ValeurIncorrecte(
                "Le couple d'oxydo-réduction comportant {} n'est pas connu du module."
                " N'hésitez pas à l'ajouter.".format(repr(element))
            )

        raise exception.ValeurIncorrecte(
            "Le couple comportant l'élément {} n'est pas connu du module."
            " N'hésitez pas à l'ajouter.".format(repr(element))
        )

    return produits


def _couple_produits_connus(
        element: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome
        ],
        categorie: str,
        role_1: str,
        role_2: str
    ) -> List[Tuple[str, Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]]]:
    """Retourne les couples explicitement référencés pour une espèce."""
    return [
        (role_1, e2) if e1 == element
        else
            (role_2, e1)
        for e1, e2 in couples[categorie]
        if e1 == element or e2 == element
    ]


def produits_oxydoreduction(
        element: Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.IonMonoAtomique,
            objets.Atome,
            str
        ]
    ) -> List[Tuple[str, Union[
        objets.Molecule,
        objets.IonPolyAtomique,
        objets.IonMonoAtomique,
        objets.Atome
    ]]]:
    """
    Retourne tous les partenaires redox possibles d'une espèce.

    Les couples explicitement référencés restent prioritaires;
     les états d'oxydation stables sont ajoutés ensuite
     (notamment pour les espèces amphotères comme Fe²⁺).
    Sert à départager les scénarios dans `atomion.utile.oxydo_reduction.OxydoReduction`.
    """
    if not couples:
        __maj()

    element = utile.convertir_espece(element)
    produits = _couple_produits_connus(
        element, 'oxydoreduction', 'oxydant', 'reducteur'
    )

    try: deduits = oxydo_etats.deduire_conjugue_oxydo(element)
    except exception.ValeurIncorrecte:
        deduits = []

    if not produits and not deduits:
        # Conserve le message d'erreur détaillé de `get_produit`.
        return get_produit(element, 'oxydoreduction')

    cles = [
        (role, oxydo_etats.cle_espece(partenaire))
        for role, partenaire in produits
    ]

    for role, partenaire in deduits:
        cle = (role, oxydo_etats.cle_espece(partenaire))

        if cle not in cles:
            cles.append(cle)
            produits.append((role, partenaire))

    return produits
