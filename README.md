# Monitor idromele

Monitoraggio automatico della fermentazione dell'idromele con un densimetro digitale iSpindel: misura della gravità specifica, rilevamento della fine fermentazione e notifiche su Telegram. Pensato per girare su Raspberry Pi.

Il progetto è in fase di sviluppo. Il software si sviluppa prima con un simulatore, in attesa dell'hardware.

## Struttura

- `comune/` — libreria condivisa da tutti i servizi
- `docs/00-pianificazione.md` — piano generale, metodo di lavoro e stato delle fasi
- `docs/01-fase0-regole.md` — regole di fermentazione e avvisi
- `docs/02-architettura.md` — servizi, strumenti e cotte, Raspberry Pi
- `docs/03-fase1-formato-dati.md` — letture, avvisi e comandi
- `docs/04-implementazione.md` — librerie, tabelle, sicurezza e guasti
- `docs/05-configurazione.md` — contenuto di `config.toml`
- `docs/06-diagnosi.md` — come capire se qualcosa non va
- `docs/07-test.md` — test, scenari e taratura delle soglie
- `docs/08-dashboard.md` — pagina web con i grafici delle cotte
- `ricette/` — ricette di riferimento

## Sviluppo

Serve [uv](https://docs.astral.sh/uv/), che installa da solo Python e le librerie.

```
uv sync
uv run pytest
uv run ruff check
```
