# Fase 1 — Formato dei dati

Stato: ✅ chiusa (aggiornata il 26 dicembre 2026: strumenti diversi e più cotte in contemporanea)

Questi formati sono il "contratto" comune a tutti i servizi. Vengono definiti una sola volta nella libreria `comune`.

## 1. Messaggio dell'iSpindel (HTTP)

L'iSpindel, in modalità HTTP, invia a ogni risveglio una richiesta `POST` con un unico JSON che contiene tutti i valori della stessa misura:

```json
{
  "name": "fermentatore1",
  "ID": "2E6753",
  "token": "",
  "interval": 1800,
  "temperature": 20.5,
  "temp_units": "C",
  "gravity": 1.0452,
  "angle": 52.34,
  "battery": 3.92,
  "RSSI": -67
}
```

Il simulatore invia lo stesso identico formato, allo stesso indirizzo.

**Da verificare con il sensore reale**: maiuscole/minuscole dei nomi dei campi (es. `RSSI` / `rssi`) e la presenza di campi aggiuntivi a seconda del firmware. Il ricevitore accetterà entrambe le grafie e ignorerà i campi sconosciuti. Va verificato anche il formato di `ID` (testo o numero): il ricevitore lo tratta comunque come testo.

**Proposta di indirizzo**: `POST http://<raspberry>:8080/ispindel`

### Dal messaggio dell'iSpindel alla lettura comune

| Campo iSpindel | Campo della lettura | Conversione |
|----------------|---------------------|-------------|
| `ID` | `strumento` | testo, preceduto dal tipo: `ispindel-2E6753` |
| `name` | `nome` | nessuna |
| `token` | — | si controlla e si scarta, non viene mai salvato |
| `interval` | `intervallo` | nessuna (secondi) |
| `temperature` | `temperatura` | in °C, secondo `temp_units` |
| `temp_units` | — | serve solo a convertire la temperatura |
| `gravity` | `gravita` | nessuna: il sensore va configurato in SG |
| `angle` | `angolo` | nessuna (gradi) |
| `battery` | `batteria` | nessuna (volt) |
| `RSSI` | `rssi` | nessuna (dBm) |
| — | `tipo` | `ispindel`, dall'indirizzo che ha ricevuto il messaggio |
| — | `istante` | ora di arrivo, in UTC |
| tutto il messaggio | `originale` | senza `token` |

**Altri tipi di strumento**: ognuno avrà il suo indirizzo (`/<tipo>`) e il suo formato, descritto qui quando lo strumento sarà disponibile. Per ora si realizza solo l'iSpindel.

## 2. Lettura (formato interno)

Il ricevitore trasforma il messaggio di ogni strumento in una **lettura**, uguale per tutti i tipi: è il formato usato nel database. Dopo il salvataggio, il ricevitore **ripubblica la lettura** in JSON su `idromele/letture`, così altri servizi possono riceverla in diretta senza interrogare il database.

| Campo | Obbligatorio | Esempio | Note |
|-------|--------------|---------|------|
| `strumento` | sì | `ispindel-2E6753` | identificativo stabile, `<tipo>-<ID>`: dice chi ha inviato la lettura anche se due strumenti hanno lo stesso nome |
| `tipo` | sì | `ispindel` | tipo di strumento, noto dall'indirizzo che ha ricevuto il messaggio |
| `nome` | no | `fermentatore1` | etichetta leggibile (`name` dell'iSpindel) |
| `istante` | sì | `2026-11-04T23:10:00Z` | in UTC, assegnato dal ricevitore all'arrivo: l'iSpindel non ha un orologio |
| `gravita` | sì | `1.0452` | gravità specifica (SG), non gradi Plato |
| `temperatura` | no | `20.5` | in °C |
| `angolo` | no | `52.34` | inclinazione grezza in gradi, salvata sempre se disponibile, per poter ricalcolare la gravità dopo una nuova calibrazione |
| `batteria` | no | `3.92` | in volt |
| `rssi` | no | `-67` | qualità del segnale in dBm |
| `intervallo` | no | `1800` | intervallo di invio in secondi, utile per tarare l'avviso di strumento muto |
| `valida` | sì | `true` | `false` se l'analisi deve ignorarla (vedi "Validazione") |
| `motivo` | no | `temperatura fuori intervallo: 80` | perché non è valida; vuoto se lo è |
| `originale` | sì | il JSON ricevuto | messaggio così come arrivato, senza il campo `token`; resta solo nel database e non si ripubblica su MQTT |

- **La gravità c'è sempre**: è la misura centrale del progetto. Gli strumenti che non la misurano (es. un semplice termometro) sono fuori dal progetto.
- I campi facoltativi restano vuoti se lo strumento non li fornisce.
- Se un densimetro misura anche altro (es. il pH), si aggiunge un campo facoltativo solo quando serve.
- La lettura **non indica la cotta**: il legame sta nei collegamenti scritti dal gestore cotte (vedi "Strumenti e cotte" in `02-architettura.md`).
- Il messaggio originale permette di rifare la conversione se si scopre un errore nel traduttore.

### Validazione

Una lettura con valori fuori dagli intervalli accettati viene salvata ma marcata come **non valida**, e l'analisi la ignora. Le letture non valide restano nel database, così si possono studiare in seguito. Un messaggio **senza gravità** è un'anomalia e segue la stessa regola: si salva con `gravita` vuota, marcato come non valido.

`valida` e `motivo` si ripubblicano su MQTT insieme alla lettura, così anche chi la riceve in diretta sa che va ignorata. Gli estremi degli intervalli sono compresi.

Tutti gli intervalli sono **configurabili per tipo di strumento** nel file di configurazione; questi sono i valori predefiniti:

| Campo | Intervallo predefinito |
|-------|------------------------|
| `gravita` | 0,980 – 1,200 |
| `angolo` | 0 – 90° |
| `temperatura` | -5 – 50 °C |
| `batteria` | 2,5 – 4,5 V |

## 3. Avviso

L'analizzatore pubblica su `idromele/avvisi` un JSON con i soli **dati**; il testo in italiano lo compone il notificatore. Così l'analizzatore si occupa solo di *cosa* succede e il notificatore solo di *come* comunicarlo: cambiare lo stile dei messaggi o aggiungere un canale non tocca la logica di analisi.

```json
{
  "id": "9f1c2e7a-fine-fragola-2027",
  "tipo": "fermentazione_finita",
  "cotta": "fragola-2027",
  "strumento": "ispindel-2E6753",
  "istante": "2027-07-20T07:15:00Z",
  "livello": "info",
  "dati": {
    "gravita": 1.0021,
    "fg_attesa": 1.004,
    "giorni_dall_inizio": 24,
    "og": 1.100,
    "fonte_og": "manuale",
    "abv": 13.9,
    "serie": [["2027-06-26T08:00:00Z", 1.0998], ["..."]],
    "regressione": {
      "inizio": "2027-07-13T07:00:00Z",
      "pendenza_7g": 0.0002,
      "intervallo_confidenza_7g": [-0.0004, 0.0008],
      "intercetta": 1.0023
    }
  }
}
```

- `id` identifica l'avviso: resta uguale se viene ritentato, così il notificatore ignora i doppioni.
- Gli orari sono in UTC; il notificatore li mostra nell'ora italiana (vedi `04-implementazione.md`).
- `strumento` è facoltativo: indica lo strumento a cui si riferisce l'avviso, ed è vuoto (`null`) quando l'avviso riguarda solo la cotta (es. `promemoria_frutta`).
- `cotta` è vuota (`null`) quando lo strumento non è collegato a nessuna cotta (`cotta_non_registrata`).

### Dati aggiuntivi a fine fermentazione

- **Gradazione alcolica** (`abv`): calcolata dall'analizzatore con la formula per mosti ad alta densità, configurabile:

  ABV = 76,08 × (OG − FG) / (1,775 − OG) × FG / 0,794

  La formula standard da birra, ABV ≈ (OG − FG) × 131,25, resta disponibile come alternativa, ma con le OG tipiche dell'idromele tende a sottostimare.
- **Gradazione durante la fermentazione**: si usa la gravità attuale al posto della FG. Se la gravità è uguale o superiore all'OG, come può capitare all'inizio mentre il miele si scioglie, la gradazione è 0.
- **Fonte dell'OG** (`fonte_og`): `manuale` se inserita dall'utente all'avvio della cotta (fonte principale), `strumento` se ricavata dalle prime letture dello strumento di riferimento prima del calo (riserva). Il messaggio indica quale è stata usata.
- **Nota**: con la frutta in primaria, le fragole continuano a cedere zucchero per giorni, quindi l'OG misurata all'inizio è un po' più bassa di quella reale e la gradazione risulta leggermente sottostimata. Nessuna correzione automatica.
- **Mediane orarie**: ogni valore porta l'orario di inizio dell'ora, in UTC. Le ore senza letture valide non compaiono, così i buchi restano visibili. L'ora in corso è compresa.
- **Grafico**: l'avviso include la serie delle mediane orarie di tutta la cotta (`serie`), prese in ogni periodo dallo strumento che era il riferimento, e i parametri della retta dell'ultima settimana (`regressione`). Il notificatore disegna il grafico (curva della gravità, retta di regressione evidenziata, linea tratteggiata della FG attesa se presente) e lo invia su Telegram con il messaggio, che riporta anche nome e descrizione della ricetta, se disponibili. Se il disegno fallisce, invia comunque il messaggio di testo.

### Tipi di avviso

| `tipo` | `livello` |
|--------|-----------|
| `cotta_non_registrata` | attenzione |
| `fermentazione_partita` | info |
| `fermentazione_non_partita` | attenzione |
| `fermentazione_vigorosa` | attenzione |
| `promemoria_frutta` | info |
| `fermentazione_finita` | info |
| `temperatura_alta` | attenzione |
| `strumento_muto` | attenzione |
| `batteria_scarica` | attenzione |

Gli **avvisi tecnici** (es. `servizio_fermo`, `buco_letture`), che riguardano il sistema e non la fermentazione, sono elencati in `06-diagnosi.md` e usano lo stesso formato.

`cotta_non_registrata` scatta, separatamente per ogni strumento, quando arrivano letture da uno strumento **non collegato a una cotta attiva**, tipicamente subito dopo averlo messo nel mosto. Si ripete ogni **6 ore**, **solo di giorno** (predefinito: dalle 8:00 alle 22:00), finché lo strumento non viene collegato: un promemoria che cadrebbe di notte viene rimandato alle 8:00. Intervallo e fascia oraria sono configurabili. Il **primo** avviso invece parte subito, a qualsiasi ora: arriva quando l'utente ha appena messo lo strumento nel mosto, quindi è sveglio e accanto al fermentatore. Le letture nel frattempo vengono salvate e, alla registrazione, si recuperano secondo le regole di "Strumenti e cotte" in `02-architettura.md`.

### Conferme del gestore cotte

Il gestore cotte usa lo stesso argomento e lo stesso formato per rispondere ai comandi:

| `tipo` | `livello` |
|--------|-----------|
| `cotta_avviata` | info |
| `cotta_modificata` | info |
| `cotta_chiusa` | info |
| `stato_cotta` | info |
| `strumento_collegato` | info |
| `strumento_scollegato` | info |
| `riferimento_cambiato` | info |
| `elenco_strumenti` | info |
| `elenco_ricette` | info |
| `comando_non_valido` | attenzione |

Gli avvisi si pubblicano con **QoS 1** ("almeno una volta"), così non vanno persi.

## 4. Comando

Il notificatore riceve i messaggi dell'utente dal bot e li ripubblica su `idromele/comandi`, senza interpretarli. Il gestore cotte li interpreta. Le uniche eccezioni sono `/diagnosi` e `/registro` (vedi `06-diagnosi.md`) e `/grafico`, gestiti direttamente dal notificatore.

```json
{
  "id": "telegram-184467",
  "testo": "/nuovacotta fragola-2027 og=1.100 fg=1.004 strumento=fermentatore1 ricetta=idromele_fragola",
  "istante": "2027-06-26T08:05:00Z",
  "origine": "telegram"
}
```

Comandi previsti (proposta, da dettagliare nella fase del gestore cotte):

| Comando | Effetto |
|---------|---------|
| `/nuovacotta <nome> og=<valore> fg=<valore> strumento=<strumento> ricetta=<ricetta>` | Avvia una cotta e le collega uno strumento; `og`, `fg` e `ricetta` facoltativi, `strumento` facoltativo se ce n'è uno solo non collegato |
| `/modifica [cotta] og=<valore>` | Corregge i dati di una cotta attiva: `og`, `fg`, `ricetta`, `descrizione` |
| `/fine [cotta]` | Chiude una cotta attiva, ad esempio dopo il travaso, e scollega i suoi strumenti |
| `/stato [cotta]` | Gravità attuale, giorni trascorsi, ultima lettura; senza nome riassume tutte le cotte attive |
| `/strumenti` | Elenca gli strumenti, con ultima lettura e cotta collegata |
| `/collega <strumento> <cotta>` | Collega uno strumento a una cotta attiva; se era collegato a un'altra, lo sposta |
| `/scollega <strumento>` | Scollega uno strumento dalla sua cotta |
| `/riferimento <strumento>` | Lo rende il riferimento per la gravità della cotta a cui è collegato |
| `/ricette` | Elenca le ricette disponibili |
| `/grafico [cotta]` | Invia il grafico aggiornato di una cotta, anche conclusa; senza nome, uno per ogni cotta attiva |
| `/diagnosi` | Stato dei servizi, letture recenti, copie di sicurezza e spazio libero |
| `/registro` | Mostra o cambia il livello di dettaglio dei registri, oppure li invia come file (varianti in `06-diagnosi.md`) |

- **Nome della cotta** in `/modifica` e `/fine`: facoltativo se c'è una sola cotta attiva. Altrimenti il gestore cotte risponde con `comando_non_valido` e l'elenco delle cotte tra cui scegliere, senza modificare nulla.
- **Strumento**: si può indicare con l'identificativo (`ispindel-2E6753`) oppure con il `nome` (`fermentatore1`), se è unico.

### Ricetta di una cotta

- Le ricette sono i file della cartella `ricette/`. Si indicano con il nome del file senza estensione: `ricetta=idromele_fragola`.
- Dal file si ricavano il **nome** (il titolo, cioè la prima riga che inizia con `#`) e la **descrizione** (la prima riga di testo sotto il titolo, al massimo 200 caratteri). Per `idromele_fragola`:

```text
🍓 Idromele alla Fragola
Ricetta per ~8,5 litri • Medio-dolce • ~11-13% alc/vol
```

- Per una cotta senza file di ricetta, o per cambiare il testo, si usa `descrizione="testo libero"`, in `/nuovacotta` o in `/modifica`.
- Tutto è **facoltativo**: se manca, grafici e messaggi escono senza.
- Nome e descrizione si **copiano nella cotta** quando la si collega: se la ricetta cambia in seguito, le cotte già fatte conservano quella usata davvero.
- Se la ricetta indicata non esiste, il gestore cotte risponde con `comando_non_valido` e l'elenco di quelle disponibili, senza modificare nulla.

### Grafico su richiesta

`/grafico` invia l'immagine con, sotto, il nome della cotta, la ricetta e la descrizione se disponibili, la gravità attuale, i giorni trascorsi e la gradazione stimata. I calcoli sono gli stessi della dashboard (vedi `08-dashboard.md`), quindi i numeri coincidono.

Se la cotta indicata non esiste, il bot risponde con l'elenco di quelle disponibili. Se il database non è raggiungibile (es. penna USB assente), lo dice invece di restare in silenzio.

Il notificatore accetta comandi **solo dalla chat Telegram autorizzata**, indicata in `config.toml`: chiunque trovasse il bot non potrebbe gestire le cotte.

## Parametri per tipo di strumento

Intervalli di validazione, soglia della batteria e tempo di "strumento muto" si configurano per ogni tipo. Valori per l'**iSpindel**:

- **Strumento muto**: nessuna lettura per **6 ore**.
- **Intervallo di invio**: **30 minuti** (`interval: 1800`). Batteria stimata quasi tre mesi; due letture all'ora bastano per le mediane orarie dell'analizzatore.
- **Soglia batteria**: **3,5 V** (batteria al litio 18650), provvisoria, da confermare quando si costruisce il sensore.
- **Unità della gravità**: il sensore va configurato in **gravità specifica (SG)**, non in gradi Plato.
