# Configurazione

Stato: ✅ chiusa

## Come funziona

- Tutta la configurazione sta in un solo file, `config.toml`, sul Raspberry Pi e **mai nel repository**: contiene i token.
- Nel repository c'è `config.esempio.toml`, con gli stessi campi e nessun dato sensibile. Per iniziare lo si copia in `config.toml` e si compilano i valori `DA_COMPILARE`.
- Il file sta nella cartella `/config`, montata nei container in sola lettura.
- Si legge all'avvio: dopo una modifica vanno riavviati i servizi. Unica impostazione modificabile senza riavviare è il livello del registro, con il comando `/registro` (vedi `06-diagnosi.md`).
- Lettura e controllo stanno nella libreria `comune`, uguali per tutti i servizi.
- **Se un valore è sbagliato, il servizio non parte** e indica quale campo correggere. Un campo sconosciuto è un errore, così un nome scritto male non viene ignorato in silenzio.
- I campi con un valore predefinito si possono omettere.

## File di esempio

```toml
# ---------- Impostazioni di base ----------

[generale]
fuso_orario = "Europe/Rome"        # ora mostrata nei messaggi e nei registri

[registro]
cartella = "/registri"             # dove si scrivono i file .log e .trc
livello = "INFO"                   # ERRORE, AVVISO, INFO, DEBUG o TRACCIA
durata_cambio_ore = 1              # quanto dura un cambio fatto con /registro
dimensione_file_mb = 10            # oltre questa misura si apre un nuovo file
file_da_conservare = 3             # quanti .log e quanti .trc tenere per servizio

# Facoltativo: livello diverso per un singolo servizio
# [registro.livelli]
# analizzatore = "DEBUG"

[database]
percorso = "/dati/idromele.db"               # file del database, sulla penna USB
file_segnaposto = "/dati/.penna-idromele"    # se manca, la penna non è collegata

[mqtt]
indirizzo = "broker"               # nome del container del broker
porta = 1883                       # porta standard di MQTT

[ricevitore]
porta = 8080                       # la stessa da impostare nell'iSpindel

[dashboard]
porta = 8081                       # la pagina si apre su http://<raspberry>:8081
aggiornamento_iniziale = "5m"      # "5s", "30s", "5m", "15m", "30m", "1h" o "manuale"

[telegram]
token_bot = "DA_COMPILARE"         # segreto: lo fornisce BotFather
chat_autorizzata = 0               # da compilare: l'unica chat che il bot ascolta
modalita_prova = true              # true: scrive i messaggi nel registro, non li invia

# ---------- Analisi della fermentazione ----------

[analisi]
intervallo_controllo_minuti = 15   # ogni quanto si controllano le cotte attive
finestra_giorni = 7                # giorni di letture usati per capire se è finita
variazione_massima = 0.001         # variazione di gravità ammessa nella finestra
confidenza = 0.95                  # sicurezza richiesta alla stima (95%)
controlli_consecutivi = 2          # conferme necessarie prima di un avviso
formula_abv = "alta_densita"       # gradazione: "alta_densita" o "standard"

[cotte]
pausa_nuova_serie_ore = 6          # una pausa più lunga separa due serie di letture
cartella_ricette = "/ricette"      # dove si trovano i file delle ricette

[soglie]
calo_partenza = 0.003              # calo di gravità che indica la partenza
non_partita_dopo_ore = 72          # oltre questo tempo avvisa che non è partita
promemoria_frutta_giorno = 18      # giorno in cui ricordare di togliere la frutta
temperatura_massima = 25.0         # °C, oltre questa temperatura avvisa
# calo_vigoroso: da aggiungere dopo la taratura con il simulatore

# Facoltativo: soglie diverse per una singola cotta
# [soglie_cotta."fragola-2027"]
# promemoria_frutta_giorno = 14

[avvisi]
ripetizione_ore = 6                # ogni quanto ripetere un avviso ancora valido

[avvisi.cotta_non_registrata]
ripetizione_ore = 6                # ogni quanto ricordare di registrare la cotta
dalle = "08:00"                    # inizio della fascia in cui mandare i promemoria
alle = "22:00"                     # fine della fascia

# ---------- Strumenti: una sezione per tipo ----------

[strumenti.ispindel]
token = "DA_COMPILARE"             # segreto: lo stesso scritto nell'iSpindel
muto_dopo_ore = 6                  # senza letture per questo tempo, avvisa
batteria_minima = 3.5              # volt, sotto questo valore avvisa

[strumenti.ispindel.intervalli]    # [minimo, massimo]: fuori, la lettura non è valida
gravita = [0.980, 1.200]           # gravità specifica (SG)
angolo = [0, 90]                   # gradi
temperatura = [-5, 50]             # °C
batteria = [2.5, 4.5]              # volt

# ---------- Controllo del sistema ----------

[diagnosi]
servizio_fermo_dopo_minuti = 5     # attesa prima di segnalare un servizio fermo
buco_letture_minimo_ore = 2        # interruzione minima da segnalare
spazio_libero_minimo_percento = 10 # sotto questa quota avvisa
tutto_ok_attivo = true             # false: niente messaggio giornaliero
tutto_ok_orario = "09:00"          # ora del messaggio giornaliero

[copie]
cartella = "/copie"                # dove si salvano, sulla scheda SD
orario = "03:00"                   # ora della copia giornaliera
da_conservare = 30                 # le più vecchie si eliminano
```

## Significato delle variabili

### Impostazioni di base

| Variabile | Predefinito | A cosa serve | Chi la usa |
|-----------|-------------|--------------|------------|
| `generale.fuso_orario` | `Europe/Rome` | Converte gli orari UTC in quelli mostrati all'utente | tutti |
| `registro.cartella` | `/registri` | Cartella dei file `.log` e `.trc` | tutti |
| `registro.livello` | `INFO` | Dettaglio normale dei registri (livelli in `06-diagnosi.md`) | tutti |
| `registro.livelli.<servizio>` | come `registro.livello` | Dettaglio di un solo servizio | il servizio indicato |
| `registro.durata_cambio_ore` | 1 | Durata di un cambio fatto con `/registro`, se non indicata nel comando | notificatore |
| `registro.dimensione_file_mb` | 10 | Dimensione massima di ogni file | tutti |
| `registro.file_da_conservare` | 3 | Numero di `.log` e di `.trc` conservati. Più file, più storia e più spazio occupato | tutti |
| `database.percorso` | `/dati/idromele.db` | Posizione del database | chi usa il database |
| `database.file_segnaposto` | `/dati/.penna-idromele` | Fa riconoscere la penna USB: se il file manca, non si crea un database vuoto altrove | chi usa il database |
| `mqtt.indirizzo` | `broker` | Dove si trova il broker | tutti, tranne il simulatore |
| `mqtt.porta` | 1883 | Porta del broker | tutti, tranne il simulatore |
| `ricevitore.porta` | 8080 | Porta su cui arrivano le letture. Se cambia, va cambiata anche negli strumenti | ricevitore |
| `dashboard.porta` | 8081 | Porta su cui si apre la pagina web | dashboard |
| `dashboard.aggiornamento_iniziale` | `5m` | Periodo di aggiornamento alla prima apertura. Poi vale la scelta fatta dal menù, ricordata dal browser | dashboard |
| `telegram.token_bot` | da compilare | Credenziale del bot. **Segreto** | notificatore |
| `telegram.chat_autorizzata` | da compilare | Unica chat da cui il bot accetta comandi e a cui scrive | notificatore |
| `telegram.modalita_prova` | `true` | Prova il sistema senza inviare messaggi veri. Va messo `false` per l'uso reale | notificatore |

### Analisi e soglie della fermentazione

| Variabile | Predefinito | A cosa serve | Se la aumenti |
|-----------|-------------|--------------|---------------|
| `analisi.intervallo_controllo_minuti` | 15 | Ogni quanto si controllano le cotte | Avvisi meno tempestivi |
| `analisi.finestra_giorni` | 7 | Periodo osservato per dichiarare la fine | Fine più sicura, ma più tardi |
| `analisi.variazione_massima` | 0,001 | Variazione ammessa nella finestra per dirla finita | Fine dichiarata prima, più rischio di errore |
| `analisi.confidenza` | 0,95 | Sicurezza richiesta alla stima della pendenza | Criterio più severo |
| `analisi.controlli_consecutivi` | 2 | Conferme necessarie per "partita" e "finita" | Meno falsi avvisi, piccolo ritardo |
| `analisi.formula_abv` | `alta_densita` | Formula della gradazione alcolica (vedi `03-fase1-formato-dati.md`) | — |
| `cotte.pausa_nuova_serie_ore` | 6 | Con `/nuovacotta`, decide da quale lettura far partire la cotta | Pause più lunghe restano nella stessa serie |
| `cotte.cartella_ricette` | `/ricette` | Cartella da cui si leggono nome e descrizione delle ricette | — |
| `soglie.calo_partenza` | 0,003 | Calo che indica la partenza (provvisorio) | Partenza segnalata più tardi |
| `soglie.non_partita_dopo_ore` | 72 | Attesa prima di avvisare che non è partita | Avviso più tardi |
| `soglie.promemoria_frutta_giorno` | 18 | Giorno del promemoria per togliere la frutta | Promemoria più tardi |
| `soglie.temperatura_massima` | 25 °C | Temperatura oltre la quale avvisare | Meno avvisi |
| `soglie_cotta."<nome>".<soglia>` | nessuno | Sostituisce una soglia di `soglie` per una sola cotta | — |

Le usa l'analizzatore, tranne quelle della sezione `cotte`, che servono al gestore cotte. `analisi.formula_abv` vale anche per notificatore e dashboard.

### Avvisi e strumenti

| Variabile | Predefinito | A cosa serve | Chi la usa |
|-----------|-------------|--------------|------------|
| `avvisi.ripetizione_ore` | 6 | Tempo minimo tra due avvisi uguali, se il problema continua | analizzatore |
| `avvisi.cotta_non_registrata.ripetizione_ore` | 6 | Lo stesso, per il promemoria di registrare la cotta | analizzatore |
| `avvisi.cotta_non_registrata.dalle` | 08:00 | Inizio della fascia in cui mandare i promemoria | analizzatore |
| `avvisi.cotta_non_registrata.alle` | 22:00 | Fine della fascia | analizzatore |
| `strumenti.<tipo>.token` | da compilare | Fa accettare solo i tuoi strumenti. **Segreto** | ricevitore |
| `strumenti.<tipo>.muto_dopo_ore` | 6 | Tempo senza letture prima di `strumento_muto` | analizzatore |
| `strumenti.<tipo>.batteria_minima` | 3,5 V | Tensione sotto cui parte `batteria_scarica` | analizzatore |
| `strumenti.<tipo>.intervalli.gravita` | 0,980 – 1,200 | Valori accettati; fuori, la lettura è marcata non valida | ricevitore |
| `strumenti.<tipo>.intervalli.angolo` | 0 – 90° | Come sopra | ricevitore |
| `strumenti.<tipo>.intervalli.temperatura` | -5 – 50 °C | Come sopra | ricevitore |
| `strumenti.<tipo>.intervalli.batteria` | 2,5 – 4,5 V | Come sopra | ricevitore |

I valori predefiniti di questa tabella sono quelli dell'iSpindel.

### Controllo del sistema

| Variabile | Predefinito | A cosa serve | Chi la usa |
|-----------|-------------|--------------|------------|
| `diagnosi.servizio_fermo_dopo_minuti` | 5 | Attesa prima di segnalare un servizio o la connessione, per ignorare i riavvii brevi | notificatore |
| `diagnosi.buco_letture_minimo_ore` | 2 | Interruzione minima da segnalare con `buco_letture` | analizzatore |
| `diagnosi.spazio_libero_minimo_percento` | 10 | Spazio libero sotto cui parte `spazio_quasi_esaurito` | manutenzione |
| `diagnosi.tutto_ok_attivo` | `true` | Attiva il messaggio giornaliero | notificatore |
| `diagnosi.tutto_ok_orario` | 09:00 | Ora del messaggio giornaliero | notificatore |
| `copie.cartella` | `/copie` | Dove si salvano le copie di sicurezza | manutenzione |
| `copie.orario` | 03:00 | Ora della copia giornaliera | manutenzione |
| `copie.da_conservare` | 30 | Numero di copie conservate | manutenzione |

## Regole

- **Precedenza delle soglie**: valgono quelle in `soglie_cotta` per la cotta indicata; per tutto il resto quelle in `soglie`.
- **Nuovo tipo di strumento**: si aggiunge una sezione `strumenti.<tipo>`. Le misure che non fornisce si omettono.
- **Valori `DA_COMPILARE`**: il ricevitore non parte senza il token dello strumento. Il notificatore non parte senza bot e chat, a meno che sia in modalità di prova.
- **Finestra di analisi**: `variazione_massima` è riferita a `finestra_giorni`. Cambiando la seconda va adeguata anche la prima (3,5 giorni ↔ 0,0005).

Il livello scelto con `/registro` non modifica `config.toml`: alla scadenza torna valido quello scritto nel file.
