"""Calcoli usati da più servizi, così lo stesso dato è uguale ovunque."""

from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime
from enum import StrEnum
from statistics import median
from typing import Literal

from comune.letture import Lettura


class FormulaAbv(StrEnum):
    ALTA_DENSITA = "alta_densita"
    STANDARD = "standard"


def gradazione_alcolica(
    og: float, fg: float, formula: FormulaAbv = FormulaAbv.ALTA_DENSITA
) -> float:
    """Gradazione in % vol. Con la gravità attuale al posto della FG dà quella stimata finora.

    All'inizio la gravità può superare l'OG, perché il miele finisce di sciogliersi:
    in quel caso la gradazione è zero.
    """
    if fg >= og:
        return 0.0
    if formula == FormulaAbv.STANDARD:
        return (og - fg) * 131.25
    return 76.08 * (og - fg) / (1.775 - og) * fg / 0.794


def mediane_orarie(
    letture: Iterable[Lettura], misura: Literal["gravita", "temperatura"] = "gravita"
) -> list[tuple[datetime, float]]:
    """Mediana di ogni ora, in ordine di tempo, con l'orario di inizio dell'ora in UTC.

    Le letture non valide si ignorano. Le ore senza letture non compaiono, così i buchi
    restano visibili. L'ora in corso è compresa.

    Le letture devono venire da un solo strumento per periodo, quello di riferimento:
    sceglierlo spetta a chi chiama.
    """
    per_ora: dict[datetime, list[float]] = defaultdict(list)
    for lettura in letture:
        valore = getattr(lettura, misura)
        if lettura.valida and valore is not None:
            per_ora[lettura.istante.replace(minute=0, second=0)].append(valore)
    return [(ora, median(valori)) for ora, valori in sorted(per_ora.items())]
