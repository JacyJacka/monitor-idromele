"""Comandi, stato dei servizi, cambio di livello e argomenti MQTT."""

import json
import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from comune import argomenti
from comune.comandi import Comando
from comune.stato import CambioLivello, Servizio, StatoServizio

DOCUMENTI = Path(__file__).parents[2] / "docs"


def esempio(documento, campo):
    testo = (DOCUMENTI / documento).read_text(encoding="utf-8")
    blocchi = (json.loads(b) for b in re.findall(r"```json\n(.*?)```", testo, re.DOTALL))
    return next(b for b in blocchi if campo in b)


@pytest.mark.parametrize(
    ("formato", "documento", "campo"),
    [
        (Comando, "03-fase1-formato-dati.md", "testo"),
        (StatoServizio, "06-diagnosi.md", "servizio"),
        (CambioLivello, "06-diagnosi.md", "scadenza"),
    ],
)
def test_esempi_dei_documenti(formato, documento, campo):
    atteso = esempio(documento, campo)
    assert json.loads(formato.da_json(json.dumps(atteso)).a_json()) == atteso


def test_un_messaggio_non_si_modifica():
    comando = Comando(id="1", testo="/stato", istante="2027-06-26T08:05:00Z", origine="telegram")
    with pytest.raises(ValidationError):
        comando.testo = "/fine"


def test_servizio_o_livello_sconosciuto_rifiutato():
    with pytest.raises(ValidationError):
        StatoServizio(servizio="forno", istante="2027-06-26T08:05:00Z", stato="attivo")
    with pytest.raises(ValidationError):
        CambioLivello(id="1", livello="VERBOSO", scadenza="2027-06-26T08:05:00Z")


def test_argomenti():
    assert argomenti.stato(Servizio.RICEVITORE) == "idromele/stato/ricevitore"
    assert argomenti.registro(Servizio.GESTORE_COTTE) == "idromele/registro/gestore_cotte"
    architettura = (DOCUMENTI / "02-architettura.md").read_text(encoding="utf-8")
    for argomento in (argomenti.LETTURE, argomenti.AVVISI, argomenti.COMANDI):
        assert f"| `{argomento}` |" in architettura


def test_i_servizi_sono_quelli_del_documento():
    architettura = (DOCUMENTI / "02-architettura.md").read_text(encoding="utf-8")
    sezione = architettura.split("\n## Servizi\n")[1].split("\n## ")[0]
    titoli = re.findall(r"^### (.+)$", sezione, re.MULTILINE)
    assert {t.strip().replace(" ", "_") for t in titoli} == set(Servizio)
