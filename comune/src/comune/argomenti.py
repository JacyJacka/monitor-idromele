"""Nomi degli argomenti MQTT, scritti una volta sola."""

from comune.stato import Servizio

LETTURE = "idromele/letture"
AVVISI = "idromele/avvisi"
COMANDI = "idromele/comandi"

# Per iscriversi allo stato di tutti i servizi insieme.
STATO_DI_TUTTI = "idromele/stato/+"


def stato(servizio: Servizio) -> str:
    return f"idromele/stato/{servizio}"


def registro(servizio: Servizio) -> str:
    return f"idromele/registro/{servizio}"
