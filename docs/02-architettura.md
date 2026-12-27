# Architettura

Stato: ✅ chiusa (aggiornata il 26 dicembre 2026: strumenti diversi e più cotte in contemporanea)

## Decisioni principali

| Tema | Decisione |
|------|-----------|
| Linguaggio | Python |
| Struttura | Microservizi: un servizio per responsabilità, ognuno nella sua cartella con le sue dipendenze |
| Repository | Unico repository (monorepo) con una cartella per servizio |
| Comunicazione | Ibrida: HTTP con JSON tra strumenti e ricevitore, MQTT tramite broker (Mosquitto) tra i servizi |
| Strumenti | Anche di tipo diverso, purché misurino la gravità: un indirizzo e un traduttore per tipo, verso un'unica lettura comune. Per ora si realizza solo l'iSpindel |
| Cotte | Più cotte attive in contemporanea, ognuna con uno o più strumenti collegati |
| Archivio | Database SQLite condiviso, in cui ogni servizio scrive solo le sue tabelle: letture (ricevitore), cotte e collegamenti (gestore cotte), avvisi inviati (analizzatore) |
| Contratto comune | Libreria condivisa `comune` con i formati di letture, avvisi e comandi |
| Esecuzione su Raspberry Pi | Docker Compose: un container per servizio, broker incluso. Serve un sistema operativo a 64 bit |
| Dischi e copie di sicurezza | Sistema sulla scheda SD, database su una penna USB, copia giornaliera del database sulla scheda SD |
| Configurazione | File TOML locale escluso da git; nel repository solo un file di esempio |
| Versione di Python | 3.13, uguale sul PC di sviluppo e nei container |
| Dipendenze | uv, sia sul PC sia nei `Dockerfile` dei servizi; un unico workspace uv con la libreria `comune` condivisa |

## Flusso dei dati

```
simulatore / iSpindel ──HTTP (JSON)──► ricevitore ──► database ◄── gestore cotte
                                           │                │             ▲   │
                                           │       (legge ogni 15 min)    │   │ idromele/avvisi
                                     MQTT  │                ▼             │   │ (conferme)
                          idromele/letture ▼           analizzatore       │   │
                                        broker ◄──MQTT──────┘             │   │
                                         │  ▲  idromele/avvisi            │   │
                                    MQTT ▼  └───────── idromele/comandi ──┘   │
                Telegram ◄────────► notificatore ◄────────────────────────────┘
```

Telegram è l'unico punto di contatto con l'utente, in entrambe le direzioni: riceve gli avvisi e accetta i comandi per gestire le cotte.

L'iSpindel invia ogni lettura al ricevitore con una richiesta HTTP, in un unico messaggio JSON con tutti i valori. Il simulatore fa esattamente lo stesso, quindi i due sono intercambiabili.

Dentro il ricevitore, ogni tipo di strumento ha il suo traduttore. Da lì in poi tutti i servizi vedono lo stesso formato:

```
iSpindel ──────────────POST /ispindel──► traduttore iSpindel ─┐
altro densimetro ──────POST /<tipo>────► traduttore dedicato ─┼─► lettura comune ──► database
densimetro Bluetooth ──► ponte ──POST──► traduttore dedicato ─┘
```

Tra i servizi, invece, nessuno parla direttamente con un altro: tutti pubblicano sul broker o leggono dal broker.

**Piano B**: se l'HTTP dovesse dare problemi con l'iSpindel reale, si passa a MQTT anche per il sensore, con i valori pubblicati su argomenti separati (`ispindel/<nome>/<campo>`) e ricomposti dal ricevitore in un'unica lettura. In quel caso va verificato se l'`ID`, usato per identificare lo strumento, arriva comunque.

## Strumenti e cotte

La lettura dice **chi** ha misurato, **cosa** e **quando**, ma non a quale cotta appartiene. Il legame sta in una tabella a parte, `collegamenti`, scritta dal gestore cotte:

| Campo | Esempio | Note |
|-------|---------|------|
| `strumento` | `ispindel-2E6753` | identificativo dello strumento |
| `cotta` | `fragola-2027` | cotta a cui è collegato |
| `inizio` | `2027-06-26T08:00:00Z` | in UTC: da quando le letture appartengono alla cotta |
| `fine` | vuoto | vuoto finché il collegamento è attivo |
| `riferimento` | sì | se la gravità di questo strumento è quella usata per l'analisi |

### Regole

- Uno strumento è collegato a **una sola cotta alla volta**; una cotta può avere **più strumenti**.
- **Spostare** uno strumento chiude il vecchio collegamento e ne apre uno nuovo: le letture passate restano alla cotta giusta.
- Chiudere una cotta chiude tutti i suoi collegamenti.

### Riferimento per la gravità

- In ogni cotta **un solo strumento** fa da riferimento per la gravità: due densimetri calibrati in modo diverso falserebbero la pendenza. Predefinito: il primo collegato, modificabile con un comando.
- Cambiare il riferimento chiude i collegamenti interessati e ne apre di nuovi, così resta scritto quale strumento era il riferimento in ogni periodo.
- Se il riferimento viene scollegato, passa allo strumento collegato da più tempo tra quelli rimasti. Se non ne resta nessuno, l'analisi della gravità si ferma finché non se ne collega un altro.
- A ogni cambio la finestra di 7 giorni della fine fermentazione **riparte da capo**. Una fermentazione già partita resta tale.

### Letture arrivate prima della registrazione

Di solito lo strumento comincia a trasmettere prima che la cotta sia registrata. Con `/nuovacotta`, il collegamento parte quindi dalla **prima lettura della serie in corso**:

- una pausa superiore a 6 ore apre una nuova serie, così le prove fatte settimane prima restano fuori;
- l'inizio non può precedere la fine dell'ultimo collegamento dello strumento, così due cotte non si contendono le stesse letture;
- se non c'è una serie in corso, il collegamento parte dal momento della registrazione.

Con `/collega`, invece, il collegamento parte sempre dal momento del comando.

### Aggiungere un nuovo tipo di strumento

1. Un indirizzo e un traduttore nel ricevitore, che converte anche le unità di misura (es. °F → °C).
2. I suoi parametri nella configurazione: intervalli di validazione, soglia della batteria, tempo di "strumento muto".
3. Solo se non usa il Wi-Fi (es. Bluetooth), un piccolo servizio "ponte" che inoltra i dati al ricevitore.

Gli altri servizi non cambiano.

## Servizi

### simulatore
- Imita l'iSpindel e invia letture al ricevitore via HTTP, nello stesso formato JSON del sensore vero.
- Genera fermentazioni realistiche in vari scenari (normale, lenta, bloccata, rumorosa, strumento che smette di trasmettere), anche in versione accelerata.
- Può simulare più iSpindel insieme, ognuno con il suo `ID`.
- Verrà spento quando arriva l'hardware.

### ricevitore
- È un piccolo server web che accoglie le richieste HTTP degli strumenti, con un indirizzo e un traduttore per ogni tipo.
- Trasforma ogni messaggio nella lettura comune, la valida e la salva nel database con strumento, tipo, istante e messaggio originale.
- È l'unico servizio che scrive le letture nel database.
- Non conosce le cotte: l'associazione tra letture e cotta si fa in base allo strumento e al periodo in cui era collegato.
- Dopo il salvataggio, ripubblica la lettura su `idromele/letture`, così altri servizi possono riceverla in diretta.

### analizzatore
- Ogni **15 minuti** esamina **tutte le cotte attive**, ognuna separatamente, leggendo dal database le letture dei suoi strumenti.
- Applica le regole della fase 0 e decide quali avvisi scattano. Quelle sulla gravità usano solo lo strumento di riferimento; quelle su temperatura e batteria si saltano se lo strumento non fornisce la misura.
- Pubblica gli avvisi sul broker.
- Il controllo è periodico, e non solo all'arrivo di una lettura, perché diversi avvisi scattano proprio in assenza di novità (strumento muto, fermentazione non partita, promemoria frutta).
- Se arrivano letture da uno strumento **non collegato a una cotta attiva**, pubblica l'avviso `cotta_non_registrata`, ripetuto finché lo strumento non viene collegato.
- A fine fermentazione calcola la gradazione alcolica e include nei dati dell'avviso la serie delle mediane orarie e la retta di regressione, per il grafico.

### notificatore
- È l'**unico servizio che parla con Telegram**: un bot può ricevere i messaggi in un solo programma alla volta.
- È iscritto a `idromele/avvisi`: formatta i messaggi e li invia; a fine fermentazione disegna il grafico (matplotlib) e lo invia con il messaggio, ripiegando sul solo testo se il disegno fallisce.
- Su richiesta (`/grafico`) disegna l'andamento di una cotta, con la sua ricetta, leggendo i dati dal database.
- Riceve i comandi dell'utente dal bot e li ripubblica su `idromele/comandi`, senza interpretarli. Le uniche eccezioni sono `/diagnosi`, `/registro` e `/grafico`, che gestisce da solo.
- Controlla lo stato degli altri servizi e segnala quelli fermi (vedi `06-diagnosi.md`).
- Accetta comandi **solo dalla chat autorizzata**, configurata in `config.toml`.
- Ha una modalità di prova che stampa i messaggi invece di inviarli.

### gestore cotte
- È iscritto a `idromele/comandi` e gestisce l'avvio, la modifica e la chiusura delle cotte (nome, OG, FG attesa, ricetta) e i collegamenti con gli strumenti.
- Legge le ricette dalla cartella `/ricette` e ne copia nome e descrizione nella cotta.
- È l'unico servizio che scrive nel database le cotte e i collegamenti, nelle sue tabelle.
- Risponde ai comandi pubblicando conferme ed errori su `idromele/avvisi`, così arrivano all'utente tramite il notificatore.

### manutenzione
- Ogni giorno fa la copia di sicurezza del database ed elimina quelle troppo vecchie.
- Controlla lo spazio libero sulla penna USB e sulla scheda SD.
- Se qualcosa non va, pubblica un avviso tecnico su `idromele/avvisi`.

### dashboard
- Pagina web con i grafici delle cotte attive e concluse, la loro ricetta e lo stato del sistema (vedi `08-dashboard.md`).
- È in **sola lettura**: legge il database e lo stato dei servizi, senza modificare nulla.
- È raggiungibile solo dalla rete di casa.
- Una seconda versione, più avanti, potrà gestire le cotte pubblicando gli stessi comandi del bot.

## Gestione degli avvisi

- L'analizzatore **ricorda gli avvisi già inviati** per ogni cotta e per ogni strumento, in una tabella sua, così il ricordo sopravvive ai riavvii.
- Gli avvisi "una tantum" (partita, finita, promemoria frutta) si inviano **una sola volta** per cotta.
- Gli avvisi che possono ripetersi (temperatura alta, strumento muto, batteria) rispettano un **intervallo minimo** tra un messaggio e l'altro (proposta: 6 ore) finché il problema persiste, contato separatamente per ogni strumento.

## Argomenti MQTT (proposta)

| Argomento | Chi pubblica | Chi legge | Contenuto |
|-----------|--------------|-----------|-----------|
| `idromele/letture` | ricevitore | per ora nessuno; a disposizione di servizi futuri | Una lettura salvata, in formato JSON |
| `idromele/avvisi` | analizzatore, gestore cotte, manutenzione | notificatore | Un avviso o una conferma in formato JSON |
| `idromele/comandi` | notificatore (più avanti anche la seconda versione della dashboard) | gestore cotte | Un comando dell'utente in formato JSON |
| `idromele/stato/<servizio>` | ogni servizio, tranne il simulatore | notificatore, dashboard | Lo stato di salute del servizio, ogni minuto |
| `idromele/registro/<servizio>` | notificatore | il servizio indicato, tranne il simulatore | Il livello di dettaglio del registro, con la scadenza |

I formati dei messaggi sono definiti in `03-fase1-formato-dati.md`, quelli dello stato e del registro in `06-diagnosi.md`.

## Struttura del repository (proposta)

```
monitor-idromele/
├── comune/              ← libreria condivisa: formati di letture e avvisi
├── servizi/
│   ├── simulatore/
│   ├── ricevitore/
│   ├── analizzatore/
│   ├── dashboard/
│   ├── notificatore/
│   ├── gestore_cotte/
│   └── manutenzione/
├── docker-compose.yml   ← avvia broker e servizi
├── config.esempio.toml  ← configurazione di esempio, senza dati sensibili
├── docs/
└── ricette/
```

## Raspberry Pi, dischi e copie di sicurezza

**Modello**: da indicare. Requisito: processore e sistema operativo a **64 bit** (Raspberry Pi 3 o successivi).

| Disco | Contenuto |
|-------|-----------|
| Scheda SD | Sistema operativo, Docker, configurazione, ricette, registri e copie di sicurezza del database |
| Penna USB | Database in uso |

I container vedono queste cartelle, montate dal Raspberry Pi:

| Cartella | Contenuto | Disco |
|----------|-----------|-------|
| `/config` | `config.toml`, in sola lettura | Scheda SD |
| `/ricette` | I file della cartella `ricette/` del repository, in sola lettura | Scheda SD |
| `/dati` | Database | Penna USB |
| `/registri` | File `.log` e `.trc` di ogni servizio | Scheda SD |
| `/copie` | Copie di sicurezza | Scheda SD |

Ogni container monta solo quelle che gli servono. `/registri` è anche condivisa nella rete di casa, in sola lettura, per aprire i file dal PC.

- **Perché due dischi**: schede SD e penne USB si possono rovinare entrambe. Con il database su una e la copia sull'altra, un guasto non fa perdere lo storico delle cotte.
- **Copia di sicurezza**: automatica, fatta dal servizio `manutenzione`, una volta al giorno, conservando le ultime 30 (valori configurabili). Si fa con la funzione di backup di SQLite e non copiando il file, che potrebbe essere in fase di scrittura.
- **Formato della penna**: ext4, il formato nativo di Linux.
- **Se la penna non è collegata** all'avvio, i servizi non devono creare un database vuoto altrove: si fermano e segnalano l'errore.

**Spazio necessario**: con una lettura ogni 30 minuti, **meno di 10 MB all'anno** per ogni strumento sempre acceso (circa 6,5 MB in una prova con dati simulati, messaggio originale compreso). Una penna da **32 GB** è quindi molto più che sufficiente.

I dettagli si definiscono nella fase 8.

## Documenti collegati

- `04-implementazione.md`: librerie, tabelle, sicurezza e comportamento in caso di guasto.
- `05-configurazione.md`: contenuto di `config.toml`.
- `06-diagnosi.md`: registro, stato di salute, avvisi tecnici.
- `07-test.md`: livelli di test, scenari e taratura delle soglie.
- `08-dashboard.md`: pagine, grafici e aggiornamento della dashboard.

## Note tecniche

- Il database SQLite è condiviso tra i container tramite la cartella montata `/dati`; si usa la modalità WAL, così i servizi possono leggere mentre un altro scrive. Ogni servizio scrive solo nelle proprie tabelle.
- Il token del bot Telegram vive solo nel file di configurazione locale (`config.toml`), escluso da git.

## Ruoli di Docker Compose e uv

I due strumenti lavorano a livelli diversi e servono entrambi:

- **Docker Compose** decide *come girano i servizi*: un container per servizio più il broker, avviati insieme e riavviati automaticamente.
- **uv** decide *come si installano le librerie Python*: dentro ogni container (nel `Dockerfile`) e sul PC per sviluppare e lanciare i test senza costruire i container.

uv registra le versioni esatte delle librerie (file `uv.lock`), così l'ambiente è identico sul PC e sul Raspberry Pi.
