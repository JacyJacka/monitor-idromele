"""Comandi dell'utente, così come arrivano dal bot."""

from comune.messaggi import Messaggio
from comune.tempo import Istante


class Comando(Messaggio):
    """Un comando ancora da interpretare: il testo lo capisce il servizio che lo esegue."""

    id: str
    testo: str
    istante: Istante
    origine: str
