# Python 3.9
#
# Atomion - manipulation of atoms, ions and molecules.
# Copyright (C) 2026 Asurix
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# ----------------------------------------------------------------------------

"""Calculs de grandeurs physiques : masses, concentrations, pH, énergie."""

from __future__ import annotations

import math
from typing import Optional, Union

from .. import exception, objets
from . import utile


def _log10(valeur: float) -> float:
    """Calcule le logarithme décimal sans dépendre de math.log10."""
    return math.log(valeur) / math.log(10)


def _verifier_positif(valeur:Union[int, float], nom: str) -> float:
    """Vérifie qu'une valeur est un nombre strictement positif."""
    if not isinstance(valeur, (int, float)) or valeur <= 0:
        raise exception.ValeurIncorrecte(
            "La valeur '{}' doit être un nombre strictement positif.".format(nom)
        )
    return float(valeur)


def _verifier_nombre(valeur:Union[int, float], nom: str) -> float:
    """Vérifie qu'une valeur est un nombre."""
    if not isinstance(valeur, (int, float)):
        raise exception.ValeurIncorrecte(
            "La valeur '{}' doit être un nombre.".format(nom)
        )
    return float(valeur)


def masse_molaire(
        espece:Union[
            objets.Molecule,
            objets.IonPolyAtomique,
            objets.Atome,
            objets.IonMonoAtomique
        ]
    ) -> float:
    """Calcule la masse molaire d'une espèce chimique.

    Args:
        espece: Atome, ion ou molécule.

    Returns:
        Masse molaire en g/mol.

    Raises:
        exception.ValeurIncorrecte: Si l'espèce n'est pas compatible.
    """
    if isinstance(espece, (objets.Molecule, objets.IonPolyAtomique)):
        return float(espece.masse_moleculaire_relative)

    if isinstance(espece, (objets.Atome, objets.IonMonoAtomique)):
        return float(espece.masse_atomique_relative)

    raise exception.ValeurIncorrecte(
        "La masse molaire n'est définie que pour un atome,"
        + " un ion ou une molécule."
    )


def quantite_matiere(
        masse:Union[int, float],
        masse_molaire:Union[int, float]
    ) -> float:
    """Calcule une quantité de matière à partir d'une masse.

    Args:
        masse: Masse de l'échantillon en g.
        masse_molaire: Masse molaire de l'espèce en g/mol.

    Returns:
        Quantité de matière en mol (n = m / M).
    """
    masse:float = _verifier_positif(masse, 'masse')
    masse_molaire:float = _verifier_positif(masse_molaire, 'masse molaire')
    return masse / masse_molaire


def concentration_massique(
        masse:Union[int, float],
        volume:Union[int, float]
    ) -> float:
    """Calcule une concentration massique.

    Args:
        masse: Masse de soluté en g.
        volume: Volume de solution en L.

    Returns:
        Concentration massique en g/L.
    """
    masse:float = _verifier_positif(masse, 'masse')
    volume:float = _verifier_positif(volume, 'volume')
    return masse / volume


def concentration_molaire(
        quantite:Union[int, float],
        volume:Union[int, float]
    ) -> float:
    """Calcule une concentration molaire.

    Args:
        quantite: Quantité de soluté en mol.
        volume: Volume de solution en L.

    Returns:
        Concentration molaire en mol/L.
    """
    quantite:float = _verifier_positif(quantite, 'quantité de matière')
    volume:float = _verifier_positif(volume, 'volume')
    return quantite / volume


def pH(
        concentration:Union[int, float],
        pKa:Optional[Union[int, float]] = None,
        base: bool = False
    ) -> float:
    """Calcule le pH d'une solution aqueuse à 25 °C.

    Args:
        concentration: Concentration en mol/L.
        pKa: pKa du couple si l'acide ou la base est faible.
        base: `True` pour une base, `False` pour un acide.

    Returns:
        pH de la solution.

    Notes:
        - pKa=None : acide fort ou base forte ;
        - pKa fourni : acide faible ou base faible (équilibre résolu
          par la relation du second degré).
    """
    concentration:float = _verifier_positif(concentration, 'concentration')
    pKe:float = -_log10(utile.Ke)

    if pKa is None:
        if base:
            return pKe + _log10(concentration)
        return -_log10(concentration)

    pKa:float = _verifier_nombre(pKa, 'pKa')

    if base:
        Kb = utile.Ke * (10 ** pKa)
        hydroxyde = (
            -Kb + (Kb * Kb + 4 * Kb * concentration) ** 0.5
        ) / 2
        return pKe + _log10(hydroxyde)

    Ka = 10 ** (-pKa)
    hydrogene = (
        -Ka + (Ka * Ka + 4 * Ka * concentration) ** 0.5
    ) / 2
    return -_log10(hydrogene)


def pH_tampon(
        pKa:Union[int, float],
        concentration_acide:Union[int, float],
        concentration_base:Union[int, float]
    ) -> float:
    """Calcule le pH d'une solution tampon.

    Args:
        pKa: pKa du couple acide/base.
        concentration_acide: Concentration de l'acide en mol/L.
        concentration_base: Concentration de la base conjuguée en mol/L.

    Returns:
        pH de la solution tampon (Henderson-Hasselbalch).
    """
    pKa:float = _verifier_nombre(pKa, 'pKa')
    concentration_acide:float = _verifier_positif(
        concentration_acide, 'concentration de l\'acide'
    )
    concentration_base:float = _verifier_positif(
        concentration_base, 'concentration de la base'
    )
    return pKa + _log10(concentration_base / concentration_acide)


def energie_nucleaire(delta_m:Union[int, float]) -> float:
    """Calcule l'énergie nucléaire associée à une variation de masse.

    Args:
        delta_m: Variation de masse en kg.

    Returns:
        Énergie en J (Δm · c²).
    """
    delta_m:float = _verifier_nombre(delta_m, 'variation de masse')
    return delta_m * (utile.c ** 2)
