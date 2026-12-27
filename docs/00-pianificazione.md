# Monitor fermentazione idromele — Pianificazione

## Obiettivo

Automatizzare la misura della gravità specifica durante la fermentazione dell'idromele, capire quando la fermentazione è terminata e ricevere una notifica su Telegram. Il sistema segue più cotte in contemporanea ed è predisposto per strumenti di tipo diverso, purché misurino la gravità.

Il progetto è anche un esercizio pratico per imparare a usare agenti e skill nello sviluppo software.

## Contesto

- **Prodotto**: idromele, di solito semi-dolce o dolce (ricetta di riferimento: `ricette/idromele_fragola.md`).
- **Strumenti**: densimetro digitale iSpindel (non ancora disponibile); in futuro anche altri densimetri digitali.
- **Notifiche**: Telegram.
- **Dove gira**: Raspberry Pi a 64 bit (modello da indicare), con una penna USB per i dati.
- **Strategia**: sviluppare subito il software usando un simulatore al posto del sensore; quando arriva l'hardware si sostituisce solo la sorgente dei dati.

## Metodo di lavoro

- Il codice lo scrive Claude, l'utente lo rivede e si discutono le correzioni.
- **Decisioni prese insieme**: regole di fermentazione, preferenze d'uso, architettura, linguaggio, struttura dei moduli.
- **Decisioni lasciate a Claude**: dettagli minuti (nomi, organizzazione interna delle funzioni), visibili comunque in revisione.
- Ogni fase di sviluppo parte in **modalità plan**: Claude presenta file, funzioni e collegamenti, l'utente approva o corregge, poi si scrive il codice.
- Le decisioni di ogni fase si annotano in `docs/`.

## Fasi

| # | Fase | Contenuto | Stato |
|---|------|-----------|-------|
| 0 | Regole di fermentazione | Cosa significa "finita", quali avvisi servono | ✅ Chiusa (`01-fase0-regole.md`) |
| A | Architettura | Linguaggio, microservizi, MQTT, archivio, configurazione | ✅ Chiusa (`02-architettura.md`) |
| 1 | Formato dati | JSON dell'iSpindel, letture, avvisi e comandi come "contratto" comune a tutti i servizi (libreria `comune`) | ✅ Chiusa (`03-fase1-formato-dati.md`) |
| B | Scelte comuni | Implementazione, configurazione, diagnosi e test | ✅ Chiusa (`04-implementazione.md`, `05-configurazione.md`, `06-diagnosi.md`, `07-test.md`) |
| 2 | Simulatore | Fermentazioni realistiche in vari scenari, anche in versione accelerata e con più iSpindel insieme | ⬜ |
| 3 | Ricevitore e archivio | Server HTTP che riceve i messaggi, li traduce nella lettura comune (solo iSpindel, per ora), li salva (SQLite) e li ripubblica su MQTT | ⬜ |
| 4 | Analizzatore | Analisi di tutte le cotte attive: mediane orarie, regressione robusta, test di equivalenza, gradazione alcolica, avvisi senza ripetizioni | ⬜ |
| 4b | Dashboard | Pagina web in sola lettura con i grafici delle cotte, la ricetta e lo stato del sistema (`08-dashboard.md`) | ⬜ |
| 5 | Notificatore Telegram | Bot bidirezionale: messaggi, grafico di fine fermentazione e su richiesta (`/grafico`), ricezione dei comandi, controllo dei servizi, `/diagnosi` e `/registro`; modalità di prova senza invio | ⬜ |
| 6 | Gestore cotte | Avvio, modifica e chiusura delle cotte e collegamento di strumenti e ricette tramite i comandi del bot | ⬜ |
| 7 | Test della catena completa | I test dei singoli servizi si scrivono in ogni fase; qui si provano tutti insieme. Ogni scenario produce l'avviso giusto, nessun falso allarme. Compresi: due cotte insieme, due densimetri nella stessa cotta, strumento spostato, strumento senza temperatura o batteria, messaggio anomalo senza gravità | ⬜ |
| 8 | Installazione su Raspberry Pi | Docker Compose con broker e servizi, avvio automatico, database su penna USB, servizio `manutenzione` per la copia di sicurezza giornaliera, cartella dei registri condivisa in rete | ⬜ |
| 9 | Arrivo dell'hardware | Costruzione e calibrazione dell'iSpindel, collegamento al posto del simulatore | ⬜ |
| — | Extra | Seconda versione della dashboard: gestione delle cotte e inserimento manuale delle misure in secondaria | ⬜ |

## Prossimi passi

1. Impostare il **workspace uv** (Python 3.13), con lo scheletro vuoto della libreria `comune`. Viene prima della libreria perché `comune` vive dentro il workspace e i suoi test girano con uv.
2. **Libreria `comune`**: formati di letture (comuni a tutti i tipi di strumento), avvisi e comandi, validazione con intervalli configurabili per tipo di strumento, lettura della configurazione, registro su file `.log` e `.trc`, calcolo delle mediane orarie e della gradazione alcolica. Si parte in modalità plan.
3. **Fase 2, simulatore**.

Si consiglia di proseguire con **Claude Code** (ad esempio in VS Code) aperto nella cartella del progetto: lì può eseguire `git` e `uv`, e l'hook di conferma prima del push è attivo.

Per riprendere il lavoro in una nuova sessione si usa la skill **`riprendi-progetto`** (`.claude/skills/riprendi-progetto/`), ad esempio con `/riprendi-progetto`: ricostruisce lo stato del repository e dei documenti e propone da dove ripartire.

## Riferimenti

- **MeadMonitor** (`Progetti\MeadMonitor`): tentativo precedente dell'utente, scritto a mano, con codice utile (collector, lettore dati con simulatore, schema di una dashboard). Resta separato; da consultare in una fase più avanzata.

## Dove entrano agenti e skill

- **Agente principale**: scrive il codice fase per fase.
- **Modalità plan**: usata all'inizio di ogni fase di sviluppo, prima di toccare i file.
- **Skill di progetto**: raccoglie le regole di fermentazione, gli scenari e il formato dati, così l'agente le consulta ogni volta che lavora sul progetto.
- **Sub-agente per i test**: scrive ed esegue i test in modo indipendente da chi ha scritto il codice.
