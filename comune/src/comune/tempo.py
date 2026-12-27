"""Orari: sempre in UTC nei dati, in ora italiana solo quando si mostrano all'utente."""

from datetime import UTC, datetime, timedelta
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, AwareDatetime


def in_utc(istante: datetime) -> datetime:
    """Converte in UTC e toglie le frazioni di secondo.

    Senza frazioni gli orari salvati come testo hanno tutti la stessa forma, quindi
    si possono ordinare e confrontare anche nel database.
    """
    if istante.tzinfo is None:
        raise ValueError("l'orario deve indicare il fuso")
    return istante.astimezone(UTC).replace(microsecond=0)


# Tipo da usare nei messaggi: rifiuta gli orari senza fuso e li porta in UTC.
Istante = Annotated[AwareDatetime, AfterValidator(in_utc)]


def ora_locale(istante: datetime, fuso: str) -> datetime:
    """Converte un orario nel fuso indicato (es. `Europe/Rome`), per mostrarlo all'utente."""
    return in_utc(istante).astimezone(ZoneInfo(fuso))


class Orologio:
    """L'ora attuale. I servizi la chiedono sempre a un orologio, mai al sistema."""

    def adesso(self) -> datetime:
        return in_utc(datetime.now(UTC))


class OrologioFinto(Orologio):
    """Orologio che va avanti solo a comando: settimane di fermentazione in pochi secondi."""

    def __init__(self, inizio: datetime) -> None:
        self._adesso = in_utc(inizio)

    def adesso(self) -> datetime:
        return self._adesso

    def avanza(self, durata: timedelta) -> None:
        if durata < timedelta(0):
            raise ValueError("l'orologio non può tornare indietro")
        self._adesso += durata
