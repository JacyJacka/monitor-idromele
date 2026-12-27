import json
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from comune.letture import Intervalli, Lettura, motivo_non_valida


def lettura(**campi):
    base = {
        "strumento": "ispindel-2E6753",
        "tipo": "ispindel",
        "istante": "2026-11-04T23:10:00Z",
        "gravita": 1.0452,
    }
    return Lettura(**(base | campi))


def test_da_json_e_ritorno():
    completa = lettura(
        nome="fermentatore1",
        temperatura=20.5,
        angolo=52.34,
        batteria=3.92,
        rssi=-67,
        intervallo=1800,
    )
    assert json.loads(completa.a_json()) == {
        "strumento": "ispindel-2E6753",
        "tipo": "ispindel",
        "nome": "fermentatore1",
        "istante": "2026-11-04T23:10:00Z",
        "gravita": 1.0452,
        "temperatura": 20.5,
        "angolo": 52.34,
        "batteria": 3.92,
        "rssi": -67,
        "intervallo": 1800,
        "motivo": None,
        "valida": True,
    }
    assert Lettura.da_json(completa.a_json()) == completa


def test_l_originale_resta_fuori_dal_json_e_senza_token():
    con_originale = lettura(originale={"ID": "2E6753", "token": "segreto", "Token": "segreto"})
    assert con_originale.originale == {"ID": "2E6753"}
    assert "originale" not in con_originale.a_json()
    assert "segreto" not in repr(con_originale)


def test_istante_portato_in_utc():
    assert lettura(istante="2026-11-05T00:10:00+01:00").istante == datetime(
        2026, 11, 4, 23, 10, tzinfo=UTC
    )
    with pytest.raises(ValidationError):
        lettura(istante="2026-11-04T23:10:00")


@pytest.mark.parametrize("strumento", ["2E6753", "ispindel-", "tilt-2E6753", "ispindel"])
def test_identificativo_non_coerente_con_il_tipo(strumento):
    with pytest.raises(ValidationError, match="<tipo>-<ID>"):
        lettura(strumento=strumento)


def test_campo_sconosciuto_ignorato():
    assert lettura(ph=3.4) == lettura()


def test_valori_non_numerici_rifiutati():
    with pytest.raises(ValidationError):
        lettura(gravita=float("nan"))


@pytest.mark.parametrize(
    ("campo", "dentro", "fuori"),
    [
        ("gravita", [0.980, 1.05, 1.200], [0.979, 1.201]),
        ("angolo", [0, 45, 90], [-0.1, 90.1]),
        ("temperatura", [-5, 20, 50], [-5.1, 50.1]),
        ("batteria", [2.5, 3.9, 4.5], [2.4, 4.6]),
    ],
)
def test_intervalli_predefiniti(campo, dentro, fuori):
    for valore in dentro:
        assert motivo_non_valida(lettura(**{campo: valore}), Intervalli()) is None
    for valore in fuori:
        assert "fuori intervallo" in motivo_non_valida(lettura(**{campo: valore}), Intervalli())


def test_senza_gravita_non_e_mai_valida():
    senza = lettura(gravita=None)
    assert motivo_non_valida(senza, Intervalli()) == "gravità assente"
    assert not senza.valida


def test_piu_motivi_insieme():
    assert (
        motivo_non_valida(lettura(gravita=1.25, temperatura=80), Intervalli())
        == "gravità fuori intervallo: 1,25; temperatura fuori intervallo: 80"
    )


def test_una_lettura_con_motivo_non_e_valida():
    scartata = lettura(motivo="orologio non sincronizzato")
    assert not scartata.valida
    assert not Lettura.da_json(scartata.a_json()).valida


def test_intervalli_configurabili():
    stretti = Intervalli(temperatura=(10, 30))
    assert motivo_non_valida(lettura(temperatura=35), stretti) is not None
    assert stretti.gravita == (0.980, 1.200)
    with pytest.raises(ValidationError, match="minimo"):
        Intervalli(gravita=(1.2, 0.98))
    with pytest.raises(ValidationError):
        Intervalli(gravitá=(0.98, 1.2))
