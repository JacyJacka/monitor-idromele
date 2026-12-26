# Diagnosi

Stato: ✅ chiusa

Come accorgersi che qualcosa non va nel sistema, e come trovare la causa. Il comportamento dei servizi durante un guasto è in `04-implementazione.md`.

## Registro degli eventi

- Ogni servizio annota avvio e arresto, errori, messaggi scartati e decisioni prese (es. "avviso non inviato: già mandato 2 ore fa").
- Ogni riga contiene orario, servizio, livello e messaggio.
- Docker conserva circa **30 MB per servizio** (3 file da 10 MB), poi sovrascrive i più vecchi.
- **Mai token o password** nel registro.

| Livello | Quando si usa |
|---------|---------------|
| `ERROR` | Qualcosa non ha funzionato e serve attenzione |
| `WARNING` | Anomalia gestita: lettura non valida, messaggio scartato, nuovo tentativo |
| `INFO` | Funzionamento normale: avvii, avvisi inviati, comandi eseguiti |
| `DEBUG` | Dettagli per lo sviluppo, normalmente spento |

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
- Contiene, per ogni strumento collegato, le letture delle ultime 24 ore (ricevute e attese) e la batteria; poi l'ultima copia di sicurezza e lo spazio libero.
- Se c'è un problema aperto, il messaggio lo elenca al posto di "tutto ok".
- **Se non arriva, qualcosa è fermo.** Con il Raspberry spento nessuno può mandare un avviso: è il silenzio a segnalarlo.

## Comando `/diagnosi`

Mostra lo stesso riepilogo su richiesta, con lo stato di ogni servizio e le ultime letture non valide.

Risponde direttamente il **notificatore**, così funziona anche se gli altri servizi sono fermi. È l'unico comando che interpreta: tutti gli altri li passa al gestore cotte.

## Problemi comuni

| Sintomo | Causa probabile | Cosa fare |
|---------|-----------------|-----------|
| Non arriva il messaggio delle 9:00 | Raspberry spento, internet assente o notificatore fermo; oppure nessuna cotta attiva | Provare `/diagnosi`. Se non risponde, controllare alimentazione e rete |
| `strumento_muto` | Batteria scarica, Wi-Fi debole, iSpindel incastrato o fermentatore in acciaio | Controllare batteria e segnale con `/strumenti`, poi avvicinare il router |
| `strumento_muto` da tutti gli strumenti insieme | Router o ricevitore fermo | `/diagnosi`, poi riavviare il router |
| `cotta_non_registrata` a cotta finita | L'iSpindel è ancora acceso dopo `/fine` | Spegnerlo |
| Letture non valide ripetute | Calibrazione errata, strumento fuori dal mosto o orologio non sincronizzato | Guardare il motivo in `/diagnosi` |
| Nessuna lettura da uno strumento nuovo | Token o indirizzo sbagliato nello strumento | Cercare i messaggi scartati nel registro del ricevitore |
| Tutti i servizi fermi, il bot risponde | Penna USB scollegata o rovinata | Ricollegarla. Se è rovinata, ripristinare l'ultima copia dalla scheda SD |
| Un servizio non parte dopo una modifica | Errore in `config.toml` | Leggere nel registro quale campo correggere |

I comandi per consultare il registro e la procedura di ripristino si scrivono nella fase 8.
