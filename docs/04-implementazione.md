# Implementazione

Stato: ✅ chiusa per le scelte comuni; i dettagli interni di ogni servizio si decidono all'inizio della sua fase

Questo documento raccoglie le scelte che valgono per tutti i servizi. La configurazione è in `05-configurazione.md`, la diagnosi in `06-diagnosi.md`, i test in `07-test.md`, la dashboard in `08-dashboard.md`.

## Librerie

| Uso | Scelta | Dove |
|-----|--------|------|
| Servizi web | FastAPI con Uvicorn | ricevitore, dashboard |
| Validazione di messaggi e configurazione | Pydantic | `comune` |
| MQTT | paho-mqtt | tutti i servizi, tranne il simulatore |
| Telegram | python-telegram-bot | notificatore |
| Regressione robusta | SciPy (`theilslopes`, che fornisce anche l'intervallo di confidenza) | analizzatore |
| Grafico da inviare su Telegram | matplotlib | notificatore |
| Grafici interattivi | Plotly, servito dal Raspberry Pi | dashboard |
| Database | `sqlite3`, già incluso in Python | tutti i servizi che usano il database |
| Fusi orari | tzdata: l'elenco manca su Windows e nei container ridotti | `comune` |
| File TOML | `tomllib`, già incluso in Python | `comune` |
| Registro degli eventi | `logging`, già incluso in Python, con il livello aggiuntivo `TRACCIA` | `comune` |
| Test | pytest | sviluppo |
| Controllo e stile del codice | ruff | sviluppo |

Le versioni esatte sono registrate da uv in `uv.lock`.

**Calcoli condivisi**: mediane orarie dello strumento di riferimento e gradazione alcolica stanno in `comune`. Li usano analizzatore, notificatore e dashboard, così lo stesso dato non può risultare diverso da una parte all'altra.

## Libreria `comune`

| Modulo | Contenuto | Stato |
|--------|-----------|-------|
| `tempo` | Orari in UTC, conversione nell'ora italiana, orologio simulabile | ✅ |
| `messaggi` | Base di tutti i messaggi JSON | ✅ |
| `letture` | Lettura comune, intervalli accettati e validazione | ✅ |
| `avvisi` | Avvisi, conferme e avvisi tecnici | ✅ |
| `comandi` | Comandi ricevuti dal bot | ✅ |
| `stato` | Stato di salute dei servizi e cambio di livello dei registri | ✅ |
| `argomenti` | Nomi degli argomenti MQTT | ✅ |
| `calcoli` | Mediane orarie e gradazione alcolica | ✅ |
| `configurazione` | Lettura e controllo di `config.toml` | ⬜ |
| `registro` | File `.log` e `.trc` | ⬜ |

- **Campi sconosciuti**: in un messaggio si ignorano, così si può aggiornare un servizio alla volta; nella configurazione sono un errore.
- **Dati degli avvisi**: per ora è definito solo il contenuto di `fermentazione_finita`. Gli altri si definiscono con il servizio che li produce.

## Workspace

Il repository è un unico **workspace uv**: un solo ambiente e un solo `uv.lock` per la libreria `comune` e per tutti i servizi.

- Il `pyproject.toml` principale elenca i pacchetti e contiene le impostazioni di pytest e ruff. Non è un programma.
- Ogni pacchetto ha il suo `pyproject.toml`, il codice in `src/` e i test in `tests/`. Con `src/` i test provano il pacchetto installato, come accadrà nei container.
- I file di test hanno un **nome unico** in tutto il progetto (es. `test_ricevitore_validazione.py`), altrimenti pytest li confonde.
- I servizi si aggiungono all'elenco, ognuno nella sua fase.
- pytest e ruff servono solo in sviluppo: non vanno installati sul Raspberry Pi.

| Comando | Cosa fa |
|---------|---------|
| `uv sync` | Installa Python e librerie nell'ambiente del progetto |
| `uv run pytest` | Lancia i test |
| `uv run ruff check` | Cerca errori comuni nel codice |
| `uv run ruff format` | Uniforma lo stile del codice |

## Tabelle del database

Ogni tabella è scritta da un solo servizio; gli altri possono solo leggerla.

| Tabella | Chi la scrive | Contenuto |
|---------|---------------|-----------|
| `letture` | ricevitore | I campi della lettura comune, compresi `valida`, `motivo` e `originale` |
| `cotte` | gestore cotte | Nome (unico), OG, FG attesa, inizio, fine, nome e descrizione della ricetta (facoltativi) |
| `collegamenti` | gestore cotte | Strumento, cotta, inizio, fine, riferimento (vedi `02-architettura.md`) |
| `comandi_eseguiti` | gestore cotte | `id` dei comandi già eseguiti, per ignorare i doppioni |
| `stato_analisi` | analizzatore | Per ogni cotta: valore iniziale, momento della partenza e della fine (vuoti finché non avvengono), controlli consecutivi superati |
| `avvisi_inviati` | analizzatore | `id`, tipo, cotta, strumento, istante |
| `messaggi` | notificatore | `id`, testo, istante, consegnato o no: è la coda verso Telegram e serve anche a ignorare i doppioni |

- `stato_analisi` fa sopravvivere ai riavvii i "due controlli consecutivi".
- La dashboard non scrive nessuna tabella: apre il database in sola lettura.
- Le letture si cercano quasi sempre per strumento e periodo: serve un indice su `strumento` e `istante`.
- I messaggi consegnati si eliminano dopo 30 giorni. Le letture non si eliminano mai.

## Orari

- Nel database e nei messaggi gli orari sono sempre in **UTC** (es. `2027-07-20T07:15:00Z`), così il cambio dell'ora legale non crea buchi o doppioni.
- L'**ora italiana** si usa solo per mostrare un orario all'utente e per le regole legate all'ora del giorno (fascia 8:00-22:00, messaggio giornaliero, copia di sicurezza), e nei file del registro.

## Messaggi doppi

MQTT con QoS 1 garantisce che un messaggio arrivi, ma può consegnarlo due volte. Per questo avvisi e comandi hanno un `id`: chi riceve un `id` già visto lo ignora. Se un avviso viene ritentato, mantiene lo stesso `id`.

## Sicurezza

- Il ricevitore accetta solo i messaggi con il `token` configurato per quel tipo di strumento; gli altri si scartano e si annotano nel registro. Da verificare con l'iSpindel reale.
- Il bot accetta comandi solo dalla chat autorizzata.
- Nessuna porta è aperta verso internet: è il notificatore a contattare Telegram. Ricevitore e dashboard sono raggiungibili solo dalla rete di casa, il broker solo dagli altri container.
- La dashboard non ha password perché è in sola lettura; la seconda versione, che potrà modificare i dati, dovrà averla.
- La cartella dei registri è condivisa solo nella rete di casa, in sola lettura e con password (vedi `06-diagnosi.md`).
- Token e password vivono solo in `config.toml` e non compaiono mai nel registro né nel campo `originale`.

## Comportamento in caso di guasto

Principio: **le letture vengono prima di tutto**. Un guasto a valle non deve mai far perdere una lettura arrivata.

| Cosa succede | Comportamento | Come lo sai |
|--------------|---------------|-------------|
| Un servizio si blocca | Docker lo riavvia da solo | `servizio_fermo`, se dura più di 5 minuti |
| MQTT fermo | Le letture si salvano comunque. Un avviso si segna come inviato solo quando il broker lo conferma; altrimenti si ritenta al controllo successivo | `servizio_fermo` sul broker |
| Manca solo internet | Letture e analisi continuano. I messaggi restano in coda e partono al ritorno, con il loro orario originale | `connessione_ripristinata`, con la durata |
| Router spento | L'iSpindel non può trasmettere e non conserva le misure: quelle letture mancano | `connessione_ripristinata` e `buco_letture`, al ritorno |
| Raspberry spento | Tutto fermo. Al riavvio i servizi ripartono da soli | Manca il messaggio "tutto ok"; `buco_letture` al ritorno |
| Penna USB assente | I servizi che usano il database si fermano, senza crearne uno vuoto altrove: riconoscono la penna da un file segnaposto | `servizio_fermo`, con il motivo |
| Orologio non sincronizzato dopo un riavvio | Le letture si salvano, ma marcate non valide: il loro orario non è affidabile | Registro degli eventi e `/diagnosi` |
| File del registro non scrivibile | Il servizio continua a lavorare e segnala l'errore sull'output standard | Output del container |
| Grafico non riuscito | Il messaggio parte come solo testo | Registro degli eventi |
| Dashboard ferma | Letture, analisi e avvisi continuano | `servizio_fermo` |

**Eccezione per il notificatore**: funziona anche senza penna USB, tenendo la coda in memoria. Se si fermasse anche lui, nessuno potrebbe avvisare del problema.

## Da definire nelle fasi successive

- Struttura interna di ogni servizio: all'inizio della sua fase, in modalità plan.
- Come verificare dai container che l'orologio sia sincronizzato (fase 8).
