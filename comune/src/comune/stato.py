"""Stato di salute dei servizi e livello di dettaglio dei loro registri."""

from enum import StrEnum

from comune.messaggi import Messaggio
from comune.tempo import Istante


class Servizio(StrEnum):
    SIMULATORE = "simulatore"
    RICEVITORE = "ricevitore"
    ANALIZZATORE = "analizzatore"
    DASHBOARD = "dashboard"
    NOTIFICATORE = "notificatore"
    GESTORE_COTTE = "gestore_cotte"
    MANUTENZIONE = "manutenzione"


class Stato(StrEnum):
    ATTIVO = "attivo"
    FERMO = "fermo"


class StatoServizio(Messaggio):
    """Pubblicato ogni minuto. `motivo` spiega l'arresto, quando il servizio lo conosce."""

    servizio: Servizio
    istante: Istante
    stato: Stato
    motivo: str | None = None


class LivelloRegistro(StrEnum):
    ERRORE = "ERRORE"
    AVVISO = "AVVISO"
    INFO = "INFO"
    DEBUG = "DEBUG"
    TRACCIA = "TRACCIA"


class CambioLivello(Messaggio):
    """Cambio temporaneo del livello di un registro, chiesto con `/registro`."""

    id: str
    livello: LivelloRegistro
    scadenza: Istante
