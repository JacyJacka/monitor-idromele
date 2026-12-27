"""Avvisi, conferme dei comandi e avvisi tecnici.

Contengono solo dati: il testo in italiano lo compone il notificatore.
"""

from enum import StrEnum
from typing import Any, Self

from pydantic import Field, computed_field, model_validator

from comune.messaggi import Messaggio
from comune.tempo import Istante


class LivelloAvviso(StrEnum):
    INFO = "info"
    ATTENZIONE = "attenzione"


class TipoAvviso(StrEnum):
    # Fermentazione e strumenti
    COTTA_NON_REGISTRATA = "cotta_non_registrata"
    FERMENTAZIONE_PARTITA = "fermentazione_partita"
    FERMENTAZIONE_NON_PARTITA = "fermentazione_non_partita"
    FERMENTAZIONE_VIGOROSA = "fermentazione_vigorosa"
    PROMEMORIA_FRUTTA = "promemoria_frutta"
    FERMENTAZIONE_FINITA = "fermentazione_finita"
    TEMPERATURA_ALTA = "temperatura_alta"
    STRUMENTO_MUTO = "strumento_muto"
    BATTERIA_SCARICA = "batteria_scarica"

    # Conferme del gestore cotte
    COTTA_AVVIATA = "cotta_avviata"
    COTTA_MODIFICATA = "cotta_modificata"
    COTTA_CHIUSA = "cotta_chiusa"
    STATO_COTTA = "stato_cotta"
    STRUMENTO_COLLEGATO = "strumento_collegato"
    STRUMENTO_SCOLLEGATO = "strumento_scollegato"
    RIFERIMENTO_CAMBIATO = "riferimento_cambiato"
    ELENCO_STRUMENTI = "elenco_strumenti"
    ELENCO_RICETTE = "elenco_ricette"
    COMANDO_NON_VALIDO = "comando_non_valido"

    # Avvisi tecnici
    SERVIZIO_FERMO = "servizio_fermo"
    SERVIZIO_RIPRISTINATO = "servizio_ripristinato"
    CONNESSIONE_RIPRISTINATA = "connessione_ripristinata"
    BUCO_LETTURE = "buco_letture"
    COPIA_NON_RIUSCITA = "copia_non_riuscita"
    SPAZIO_QUASI_ESAURITO = "spazio_quasi_esaurito"

    @property
    def livello(self) -> LivelloAvviso:
        return LivelloAvviso.ATTENZIONE if self in _DI_ATTENZIONE else LivelloAvviso.INFO


_DI_ATTENZIONE = frozenset(
    {
        TipoAvviso.COTTA_NON_REGISTRATA,
        TipoAvviso.FERMENTAZIONE_NON_PARTITA,
        TipoAvviso.FERMENTAZIONE_VIGOROSA,
        TipoAvviso.TEMPERATURA_ALTA,
        TipoAvviso.STRUMENTO_MUTO,
        TipoAvviso.BATTERIA_SCARICA,
        TipoAvviso.COMANDO_NON_VALIDO,
        TipoAvviso.SERVIZIO_FERMO,
        TipoAvviso.BUCO_LETTURE,
        TipoAvviso.COPIA_NON_RIUSCITA,
        TipoAvviso.SPAZIO_QUASI_ESAURITO,
    }
)


class FonteOg(StrEnum):
    MANUALE = "manuale"
    STRUMENTO = "strumento"


class Regressione(Messaggio):
    """La retta dell'ultima settimana, da evidenziare nel grafico."""

    inizio: Istante
    pendenza_7g: float
    intervallo_confidenza_7g: tuple[float, float]
    intercetta: float


class DatiFineFermentazione(Messaggio):
    """Contenuto di `dati` nell'avviso `fermentazione_finita`."""

    gravita: float
    fg_attesa: float | None = None
    giorni_dall_inizio: int
    og: float
    fonte_og: FonteOg
    abv: float
    serie: list[tuple[Istante, float]]
    regressione: Regressione


class Avviso(Messaggio):
    """Un avviso o una conferma. Il livello dipende dal tipo, quindi non si può sbagliare."""

    id: str
    tipo: TipoAvviso
    cotta: str | None = None
    strumento: str | None = None
    istante: Istante
    dati: dict[str, Any] = Field(default_factory=dict)

    @computed_field
    @property
    def livello(self) -> LivelloAvviso:
        return self.tipo.livello

    @model_validator(mode="after")
    def _dati_completi(self) -> Self:
        if self.tipo is TipoAvviso.FERMENTAZIONE_FINITA:
            DatiFineFermentazione.model_validate(self.dati)
        return self
