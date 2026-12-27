"""I formati degli avvisi devono coincidere con quelli descritti nei documenti."""

import json
import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from comune.avvisi import Avviso, DatiFineFermentazione, TipoAvviso

DOCUMENTI = Path(__file__).parents[2] / "docs"


def esempio_di_fine():
    testo = (DOCUMENTI / "03-fase1-formato-dati.md").read_text(encoding="utf-8")
    blocchi = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", testo, re.DOTALL)]
    esempio = next(b for b in blocchi if b.get("tipo") == "fermentazione_finita")
    esempio["dati"]["serie"].remove(["..."])  # nel documento sta per "e così via"
    return esempio


def test_esempio_del_documento():
    esempio = esempio_di_fine()
    avviso = Avviso.da_json(json.dumps(esempio))
    assert json.loads(avviso.a_json()) == esempio
    dati = DatiFineFermentazione.model_validate(avviso.dati)
    assert dati.model_dump(mode="json") == esempio["dati"]


def test_fine_con_dati_incompleti_rifiutata():
    esempio = esempio_di_fine()
    del esempio["dati"]["abv"]
    with pytest.raises(ValidationError, match="abv"):
        Avviso.da_json(json.dumps(esempio))


def test_tipi_e_livelli_uguali_ai_documenti():
    nei_documenti = {}
    for nome in ("03-fase1-formato-dati.md", "06-diagnosi.md"):
        testo = (DOCUMENTI / nome).read_text(encoding="utf-8")
        nei_documenti |= dict(
            re.findall(r"^\| `([a-z_]+)` \| (info|attenzione) \|", testo, re.MULTILINE)
        )
    assert {str(tipo): str(tipo.livello) for tipo in TipoAvviso} == nei_documenti


def test_il_livello_dipende_solo_dal_tipo():
    avviso = Avviso(id="1", tipo="strumento_muto", istante="2027-07-20T07:15:00Z", livello="info")
    assert avviso.livello == "attenzione"


def test_tipo_sconosciuto_rifiutato():
    with pytest.raises(ValidationError):
        Avviso(id="1", tipo="fermentazione_esplosa", istante="2027-07-20T07:15:00Z")
