# Diagnosi

Stato: ✅ chiusa

Come accorgersi che qualcosa non va nel sistema, e come trovare la causa. Il comportamento dei servizi durante un guasto è in `04-implementazione.md`.

## Registro degli eventi

Ogni servizio scrive su **file di testo**, nella cartella `/registri` montata dal Raspberry Pi: si leggono con qualsiasi editor, senza passare da Docker.

| File | Cosa contiene | Quando si scrive |
|------|---------------|------------------|
| `<servizio>.log` | Errori, avvisi e funzionamento normale | Sempre |
| `<servizio>.trc` | Il dettaglio dei livelli `DEBUG` e `TRACCIA` | Solo quando si alza il livello |

Così il `.log` resta corto e una traccia lunga non cancella gli eventi importanti.

- **Dimensione**: ogni file arriva a 10 MB, poi se ne apre uno nuovo. Si conservano 3 file `.log` e 3 `.trc` per servizio, quindi al massimo 60 MB ciascuno.
- **Posizione**: sulla scheda SD. Se si rompe la penna USB, i registri servono proprio a capire cosa è successo.
- **Orario**: ora italiana, più comoda da leggere. Nei giorni del cambio dell'ora ogni riga riporta anche il fuso.
- **Mai token o password**, a nessun livello.
- **Output standard**: solo gli errori di avvio e quelli che impediscono di scrivere sui file. Un servizio che non riesce a scrivere il registro continua comunque a lavorare.

Esempio di `analizzatore.log`:

```text
2027-07-20 09:15:02  INFO    Controllo di fragola-2027: gravità 1,0021
2027-07-20 09:15:02  INFO    Avviso inviato: fermentazione_finita
2027-07-20 09:30:01  AVVISO  Broker non raggiungibile, nuovo tentativo tra 30 secondi
```

Lo stesso controllo in `analizzatore.trc`:

```text
2027-07-20 09:15:01  TRACCIA Lette 336 letture di ispindel-2E6753, 2 non valide
2027-07-20 09:15:02  DEBUG   Pendenza 0,0002 in 7 giorni, intervallo da -0,0004 a 0,0008
2027-07-20 09:15:02  DEBUG   Soglia ±0,001 rispettata, controllo 2 di 2 superato
```

### Aprire i registri dal PC

La cartella `/registri` è **condivisa in rete**: da Windows si apre in Esplora file come `\\<raspberry>\registri`, e i file si leggono con un normale editor di testo.

- **Sola lettura**: dal PC non si può modificare o cancellare nulla.
- **Protetta da utente e password**, scelti durante l'installazione.
- **Solo la cartella dei registri**: configurazione, database e copie non sono condivisi, perché contengono i token e lo storico.
- **Solo dalla rete di casa**: da fuori non è raggiungibile, e la condivisione non va mai aperta verso internet. Da fuori casa resta `/registro <servizio> file`; se servisse la cartella, la strada giusta è una VPN.
- La condivisione usa Samba e si imposta nella fase 8.

### Livelli di dettaglio

Ogni livello comprende i precedenti. Si sceglie **per singolo servizio**.

| Livello | Cosa si vede in più | File |
|---------|---------------------|------|
| `ERRORE` | Ciò che non ha funzionato | `.log` |
| `AVVISO` | Anomalie gestite: lettura non valida, messaggio scartato, nuovo tentativo | `.log` |
| `INFO` (predefinito) | Funzionamento normale: avvii, controlli, avvisi inviati, comandi eseguiti | `.log` |
| `DEBUG` | Il perché delle decisioni: valori calcolati, soglie, condizioni superate o no | `.trc` |
| `TRACCIA` | Ogni messaggio ricevuto e inviato, ogni accesso al database | `.trc` |

### Cambiare il livello senza riavviare

Il livello di partenza sta in `config.toml` (sezione `registro`). Durante il funzionamento si cambia dal bot:

| Comando | Effetto |
|---------|---------|
| `/registro` | Mostra il livello di ogni servizio e l'eventuale scadenza |
| `/registro <servizio> <livello> [durata]` | Cambia il livello, es. `/registro analizzatore debug 2h` |
| `/registro tutti <livello> [durata]` | Cambia il livello di tutti i servizi |
| `/registro <servizio> file` | Invia su Telegram il `.log` più recente, e il `.trc` se esiste |

- Il cambio **scade da solo**, dopo 1 ora se la durata non è indicata, e si torna al livello di `config.toml`. Così una `TRACCIA` dimenticata non consuma la scheda SD.
- Il comando lo gestisce il **notificatore**, che pubblica il nuovo livello e la scadenza su `idromele/registro/<servizio>`. Il broker conserva l'ultimo valore, quindi il cambio resta valido anche se il servizio si riavvia prima della scadenza.
- **Se MQTT è fermo** il cambio da bot vale solo per il notificatore. Per gli altri servizi si modifica `config.toml` e si riavvia.
- Il simulatore non usa MQTT: il suo livello si cambia solo da `config.toml`.

```json
{
  "id": "telegram-184502",
  "livello": "DEBUG",
  "scadenza": "2027-07-20T09:15:00Z"
}
```

## Stato di salute

- Ogni servizio pubblica ogni minuto il proprio stato su `idromele/stato/<servizio>`. Se si blocca o si scollega, è il broker a segnalarlo.
- Il controllo spetta al **notificatore**, l'unico che parla con Telegram. Si accorge da solo anche se è il broker a fermarsi.
- L'avviso parte solo se il problema dura più di **5 minuti**: i riavvii brevi non disturbano.

```json
{
  "servizio": "ricevitore",
  "istante": "2027-07-20T07:15:00Z",
  "stato": "attivo",
  "motivo": null
}
```

`stato` è `attivo` oppure `fermo`; `motivo` spiega l'arresto quando il servizio lo conosce (es. `penna_assente`).

## Avvisi tecnici

Riguardano il sistema e non la fermentazione: il messaggio su Telegram lo rende evidente.

| `tipo` | `livello` | Quando scatta | Chi lo genera |
|--------|-----------|---------------|---------------|
| `servizio_fermo` | attenzione | Un servizio o il broker è fermo da più di 5 minuti | notificatore |
| `servizio_ripristinato` | info | Un servizio segnalato come fermo è tornato attivo | notificatore |
| `connessione_ripristinata` | info | Internet è tornato dopo più di 5 minuti; indica la durata | notificatore |
| `buco_letture` | attenzione | Uno strumento collegato riprende a trasmettere dopo più di 2 ore; indica inizio e fine del buco | analizzatore |
| `copia_non_riuscita` | attenzione | La copia di sicurezza giornaliera è fallita | manutenzione |
| `spazio_quasi_esaurito` | attenzione | Meno del 10% libero sulla penna USB o sulla scheda SD | manutenzione |

Quelli del notificatore non passano da MQTT, che potrebbe essere proprio la parte ferma.

## Messaggio giornaliero "tutto ok"

- Parte ogni giorno alle **9:00**, solo se c'è almeno una cotta attiva. Orario modificabile, si può disattivare.
- È **stringato**: una riga per cotta, con la gravità di 24 ore fa, quella attuale e la differenza, più una riga sul sistema. Le singole letture non compaiono mai.
- I due valori sono mediane orarie dello strumento di riferimento, così un rimescolamento non li falsa. Se la cotta ha meno di 24 ore, si parte dalla prima lettura.
- Batteria e letture mancanti compaiono solo se c'è un problema.
- Se c'è un problema aperto, il messaggio lo elenca al posto di "tutto ok".
- **Se non arriva, qualcosa è fermo.** Con il Raspberry spento nessuno può mandare un avviso: è il silenzio a segnalarlo.

Esempio con tre cotte:

```text
✅ Tutto ok, 20 luglio, ultime 24 ore

fragola-2027     1,0450 → 1,0380   (-0,0070)
acacia-2027      1,0120 → 1,0105   (-0,0015)
castagno-2027    1,0021 → 1,0021   ( 0,0000)

Sistema: servizi attivi, copia delle 3:00 riuscita
```

## Comando `/diagnosi`

Mostra lo stesso riepilogo su richiesta, ma più completo: stato di ogni servizio, batteria e letture ricevute per ogni strumento, spazio libero, ultima copia e ultime letture non valide.

Risponde direttamente il **notificatore**, così funziona anche se gli altri servizi sono fermi. Gestisce da solo anche `/registro` e `/grafico`; tutti gli altri comandi li passa al gestore cotte.

## Problemi comuni

| Sintomo | Causa probabile | Cosa fare |
|---------|-----------------|-----------|
| Non arriva il messaggio delle 9:00 | Raspberry spento, internet assente o notificatore fermo; oppure nessuna cotta attiva | Provare `/diagnosi`. Se non risponde, controllare alimentazione e rete |
| `strumento_muto` | Batteria scarica, Wi-Fi debole, iSpindel incastrato o fermentatore in acciaio | Controllare batteria e segnale con `/strumenti`, poi avvicinare il router |
| `strumento_muto` da tutti gli strumenti insieme | Router o ricevitore fermo | `/diagnosi`, poi riavviare il router |
| `cotta_non_registrata` a cotta finita | L'iSpindel è ancora acceso dopo `/fine` | Spegnerlo |
| Letture non valide ripetute | Calibrazione errata, strumento fuori dal mosto o orologio non sincronizzato | Guardare il motivo in `/diagnosi` |
| Nessuna lettura da uno strumento nuovo | Token o indirizzo sbagliato nello strumento | Cercare i messaggi scartati in `ricevitore.log` |
| Tutti i servizi fermi, il bot risponde | Penna USB scollegata o rovinata | Ricollegarla. Se è rovinata, ripristinare l'ultima copia dalla scheda SD |
| Un servizio non parte dopo una modifica | Errore in `config.toml` | Leggere in `<servizio>.log` quale campo correggere |
| Un avviso atteso non è arrivato | Condizione non soddisfatta o avviso già inviato | `/registro analizzatore debug`, attendere il controllo successivo e leggere `analizzatore.trc` |
| La dashboard non si apre | PC o telefono fuori dalla rete di casa, indirizzo sbagliato o servizio fermo | Controllare di essere sul Wi-Fi di casa, poi `/diagnosi`. Intanto c'è `/grafico` |
| La dashboard si apre ma i dati sono vecchi | Aggiornamento su "solo manuale" o strumento che non trasmette | Premere "Aggiorna" e guardare l'ora dell'ultima lettura |

La procedura di ripristino si scrive nella fase 8.
