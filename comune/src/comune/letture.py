"""Lettura comune a tutti i tipi di strumento, e la sua validazione."""

from typing import Annotated, Any, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    field_validator,
    model_validator,
)

from comune.messaggi import Messaggio
from comune.tempo import Istante


class Lettura(Messaggio):
    """Una misura di uno strumento. Non indica la cotta: il legame sta nei collegamenti."""

    strumento: str
    tipo: str
    nome: str | None = None
    istante: Istante
    gravita: float | None = None
    temperatura: float | None = None
    angolo: float | None = None
    batteria: float | None = None
    rssi: int | None = None
    intervallo: int | None = None
    motivo: str | None = None
    # Va salvato nel database ma non ripubblicato, quindi resta fuori dal JSON.
    originale: dict[str, Any] | None = Field(default=None, exclude=True, repr=False)

    @computed_field
    @property
    def valida(self) -> bool:
        """Se l'analisi può usarla. Senza gravità non lo è mai."""
        return self.motivo is None and self.gravita is not None

    @field_validator("originale")
    @classmethod
    def _senza_token(cls, originale: dict[str, Any] | None) -> dict[str, Any] | None:
        if originale is None:
            return None
        return {campo: v for campo, v in originale.items() if campo.lower() != "token"}

    @model_validator(mode="after")
    def _strumento_coerente(self) -> Self:
        prefisso = f"{self.tipo}-"
        if not self.strumento.startswith(prefisso) or self.strumento == prefisso:
            raise ValueError("lo strumento deve avere la forma <tipo>-<ID>")
        return self


def _minimo_e_massimo(intervallo: tuple[float, float]) -> tuple[float, float]:
    if intervallo[0] >= intervallo[1]:
        raise ValueError("il minimo deve essere più piccolo del massimo")
    return intervallo


Intervallo = Annotated[tuple[float, float], AfterValidator(_minimo_e_massimo)]


class Intervalli(BaseModel):
    """Valori accettati per ogni misura, estremi compresi. I predefiniti sono dell'iSpindel."""

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    gravita: Intervallo = (0.980, 1.200)
    angolo: Intervallo = (0, 90)
    temperatura: Intervallo = (-5, 50)
    batteria: Intervallo = (2.5, 4.5)


_NOMI = {
    "gravita": "gravità",
    "angolo": "angolo",
    "temperatura": "temperatura",
    "batteria": "batteria",
}


def motivo_non_valida(lettura: Lettura, intervalli: Intervalli) -> str | None:
    """Spiega perché la lettura non è valida, oppure restituisce `None` se lo è.

    Le misure facoltative si controllano solo se lo strumento le fornisce.
    """
    motivi = []
    if lettura.gravita is None:
        motivi.append("gravità assente")
    for campo, nome in _NOMI.items():
        valore = getattr(lettura, campo)
        minimo, massimo = getattr(intervalli, campo)
        if valore is not None and not minimo <= valore <= massimo:
            motivi.append(f"{nome} fuori intervallo: {valore:g}".replace(".", ","))
    return "; ".join(motivi) or None
