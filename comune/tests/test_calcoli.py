from datetime import UTC, datetime, timedelta

import pytest

from comune.calcoli import FormulaAbv, gradazione_alcolica, mediane_orarie
from comune.letture import Lettura

INIZIO = datetime(2027, 6, 26, 8, 0, tzinfo=UTC)


def lettura(minuti, gravita, **campi):
    return Lettura(
        strumento="ispindel-2E6753",
        tipo="ispindel",
        istante=INIZIO + timedelta(minutes=minuti),
        gravita=gravita,
        **campi,
    )


def ora(numero):
    return INIZIO + timedelta(hours=numero)


def test_gradazione_dell_esempio_nel_documento():
    assert round(gradazione_alcolica(1.100, 1.0021), 1) == 13.9


def test_formula_standard():
    standard = gradazione_alcolica(1.100, 1.000, FormulaAbv.STANDARD)
    assert standard == pytest.approx(13.125)
    # Il valore può arrivare anche come testo, dalla configurazione.
    assert gradazione_alcolica(1.100, 1.000, "standard") == standard


@pytest.mark.parametrize("formula", list(FormulaAbv))
def test_gradazione_mai_negativa(formula):
    assert gradazione_alcolica(1.100, 1.100, formula) == 0
    assert gradazione_alcolica(1.100, 1.103, formula) == 0
    assert gradazione_alcolica(1.100, 1.099, formula) > 0


def test_mediana_di_ogni_ora_in_ordine():
    letture = [lettura(70, 1.080), lettura(0, 1.100), lettura(20, 1.099), lettura(40, 1.150)]
    assert mediane_orarie(letture) == [(ora(0), 1.100), (ora(1), 1.080)]


def test_i_buchi_restano_visibili():
    assert [o for o, _ in mediane_orarie([lettura(0, 1.1), lettura(300, 1.09)])] == [
        ora(0),
        ora(5),
    ]


def test_letture_non_valide_ignorate():
    letture = [
        lettura(0, 1.100),
        lettura(10, 1.9, motivo="gravità fuori intervallo: 1,9"),
        lettura(20, None),
        lettura(60, None),
    ]
    assert mediane_orarie(letture) == [(ora(0), 1.100)]


def test_mediane_della_temperatura():
    letture = [lettura(0, 1.1, temperatura=20.0), lettura(30, 1.1), lettura(60, 1.1)]
    assert mediane_orarie(letture, "temperatura") == [(ora(0), 20.0)]


def test_nessuna_lettura():
    assert mediane_orarie([]) == []


def test_cambio_dell_ora_legale():
    # Nella notte del 31 ottobre 2027 le 2 italiane arrivano due volte: in UTC sono ore diverse.
    notte = datetime(2027, 10, 31, 0, 0, tzinfo=UTC)
    minuti = (notte - INIZIO).total_seconds() / 60
    mediane = mediane_orarie([lettura(minuti + 60 * n, 1.0) for n in range(3)])
    assert [o for o, _ in mediane] == [notte + timedelta(hours=n) for n in range(3)]
