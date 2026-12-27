from datetime import UTC, datetime, timedelta, timezone

import pytest

from comune.tempo import Orologio, OrologioFinto, in_utc, ora_locale


def test_in_utc_converte_e_toglie_le_frazioni():
    istante = datetime(2027, 7, 20, 9, 15, 2, 999, tzinfo=timezone(timedelta(hours=2)))
    assert in_utc(istante) == datetime(2027, 7, 20, 7, 15, 2, tzinfo=UTC)
    assert in_utc(istante).tzinfo is UTC


def test_un_orario_senza_fuso_viene_rifiutato():
    with pytest.raises(ValueError, match="fuso"):
        in_utc(datetime(2027, 7, 20, 9, 15))


@pytest.mark.parametrize(
    ("utc", "ora_italiana"),
    [
        (datetime(2027, 1, 20, 8, 0, tzinfo=UTC), 9),
        (datetime(2027, 7, 20, 7, 0, tzinfo=UTC), 9),
        # 31 ottobre 2027, ritorno all'ora solare: le 2 di notte arrivano due volte.
        (datetime(2027, 10, 31, 0, 30, tzinfo=UTC), 2),
        (datetime(2027, 10, 31, 1, 30, tzinfo=UTC), 2),
    ],
)
def test_ora_locale(utc, ora_italiana):
    assert ora_locale(utc, "Europe/Rome").hour == ora_italiana


def test_orologio_vero():
    adesso = Orologio().adesso()
    assert adesso.tzinfo is UTC
    assert abs(datetime.now(UTC) - adesso) < timedelta(seconds=5)


def test_orologio_finto_va_avanti_solo_a_comando():
    orologio = OrologioFinto(datetime(2027, 6, 26, 8, 0, tzinfo=UTC))
    assert orologio.adesso() == orologio.adesso()
    orologio.avanza(timedelta(days=7))
    assert orologio.adesso() == datetime(2027, 7, 3, 8, 0, tzinfo=UTC)
    with pytest.raises(ValueError, match="indietro"):
        orologio.avanza(timedelta(seconds=-1))
