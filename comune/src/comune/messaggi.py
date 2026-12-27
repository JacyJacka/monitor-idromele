"""Base di tutti i messaggi scambiati tra i servizi."""

from typing import Self

from pydantic import BaseModel, ConfigDict


class Messaggio(BaseModel):
    """Un messaggio in formato JSON, non modificabile dopo la creazione.

    I campi sconosciuti si ignorano: così si può aggiornare un servizio alla volta.
    """

    model_config = ConfigDict(frozen=True, extra="ignore", allow_inf_nan=False)

    def a_json(self) -> str:
        return self.model_dump_json()

    @classmethod
    def da_json(cls, testo: str | bytes) -> Self:
        return cls.model_validate_json(testo)
