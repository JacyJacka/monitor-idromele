# Dashboard

Stato: ✅ chiusa per la prima versione; l'aspetto delle pagine si rifinisce nella fase 4b

Pagina web per seguire l'andamento delle cotte dal PC e dal telefono, **durante** la fermentazione e non solo alla fine.

## Prima versione

**Sola lettura**: mostra i dati e non modifica nulla. Si apre dal browser su `http://<raspberry>:8081`.

| Pagina | Cosa mostra |
|--------|-------------|
| **Cotte** | Un riquadro per ogni cotta attiva: nome, ricetta e descrizione, gravità attuale, giorni trascorsi, gradazione stimata, piccolo grafico. Sotto, l'elenco delle cotte concluse |
| **Dettaglio cotta** | Il grafico completo, con accanto la ricetta e i valori principali |
| **Sistema** | Stato di ogni servizio; per ogni strumento l'ultima lettura, la batteria e la cotta collegata |

Le pagine si adattano allo schermo del telefono.

### Dettaglio di una cotta

```text
fragola-2027                      giorno 12
🍓 Idromele alla Fragola
Ricetta per ~8,5 litri • Medio-dolce • ~11-13% alc/vol
┌──────────────────────────────┐  Gravità     1,0380
│ ╲                            │  FG attesa   1,0040
│   ╲___                       │  Gradazione  9,1%
│        ╲______   - - - FG    │  Temperatura 20,5 °C
└──────────────────────────────┘
```

Il grafico mostra:
- la curva della **gravità** e quella della **temperatura**, se lo strumento la fornisce;
- la **FG attesa**, come linea tratteggiata, se indicata;
- i momenti di **partenza** e di **fine** della fermentazione;
- i **cambi di strumento di riferimento**, dove la curva può fare un salto dovuto alla calibrazione;
- i **buchi** nelle letture, lasciati vuoti e non uniti da una linea.

Si può ingrandire una zona e leggere i valori passando sopra la curva.

### Ricetta

Nome e descrizione compaiono sotto il nome della cotta, quando sono disponibili. Se mancano, lo spazio non viene mostrato. Come si collegano alla cotta è spiegato in `03-fase1-formato-dati.md`.

### Aggiornamento

- **Automatico**: un menù a tendina permette di scegliere tra 5 secondi, 30 secondi, 5 minuti, 15 minuti, 30 minuti, 1 ora e "solo manuale". Si parte da 5 minuti (configurabile); il browser ricorda l'ultima scelta.
- **A comando**: il pulsante **"Aggiorna"** ricarica subito i dati, qualunque sia il periodo scelto.
- Si aggiornano solo i dati, senza ricaricare la pagina: lo zoom sul grafico resta dov'è.
- Accanto al pulsante si leggono l'ora dell'ultimo aggiornamento e quella dell'ultima lettura ricevuta. Se un aggiornamento non riesce, restano i dati precedenti con un avviso.

L'iSpindel trasmette ogni 30 minuti: i periodi più brevi servono soprattutto con il simulatore accelerato.

## Come funziona

- **Strumenti**: FastAPI per il servizio, Plotly per i grafici. Plotly è servito dal Raspberry Pi e non scaricato da internet, così la pagina funziona anche senza connessione.
- **Dati**: legge il database aprendolo in sola lettura. Mostra le mediane orarie dello strumento di riferimento, calcolate dalla libreria `comune`: sono le stesse usate dall'analizzatore e dal bot, quindi i numeri coincidono ovunque.
- **Gradazione stimata**: calcolata con la gravità attuale al posto di quella finale, quindi cresce durante la fermentazione.
- **Stato dei servizi**: letto da `idromele/stato/<servizio>`. Se il broker è fermo, la pagina lo dice e continua a mostrare i grafici.
- **Testi delle ricette**: mostrati come semplice testo, senza interpretarne il contenuto.

La pagina chiede i dati al servizio a questi indirizzi:

| Indirizzo | Contenuto |
|-----------|-----------|
| `/api/cotte` | Elenco delle cotte attive e concluse, con i valori principali |
| `/api/cotte/<nome>` | Dati della cotta, ricetta, serie di gravità e temperatura, eventi da segnare sul grafico |
| `/api/sistema` | Stato di servizi e strumenti |

## Accesso

- Solo dalla **rete di casa**, senza password: non modifica nulla e non mostra dati sensibili.
- **Mai aperta verso internet**. Da fuori casa c'è il comando `/grafico` del bot.

## Seconda versione (più avanti)

- Gestire le cotte dalla pagina, pubblicando gli stessi comandi del bot su `idromele/comandi`.
- Inserire a mano le misure della secondaria.
- Un'idea da valutare: confrontare cotte fatte in momenti diversi, con le curve allineate sul giorno di inizio.

Poiché potrà modificare i dati, questa versione richiederà una **password**.

## Sviluppo

- È la **fase 4b**, subito dopo l'analizzatore: vedere le curve del simulatore aiuta a tarare le soglie.
- Il gestore cotte arriva nella fase 6. Fino ad allora la dashboard usa cotte di prova, inserite nel database da uno script di sviluppo.
- Il vecchio MeadMonitor offre come spunto solo la struttura (API FastAPI e pagina con Plotly): i suoi grafici non erano ancora stati realizzati.
