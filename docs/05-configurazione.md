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
[generale]
fuso_orario = "Europe/Rome"

[registro]
cartella = "/registri"
livello = "INFO"              # ERRORE, AVVISO, INFO, DEBUG, TRACCIA
durata_cambio_ore = 1         # durata predefinita di un cambio fatto dal bot
dimensione_file_mb = 10
file_da_conservare = 3

# Facoltativo: livello diverso per un singolo servizio
# [registro.livelli]
# analizzatore = "DEBUG"

[database]
percorso = "/dati/idromele.db"
file_segnaposto = "/dati/.penna-idromele"

[mqtt]
indirizzo = "broker"
porta = 1883

[ricevitore]
porta = 8080

[telegram]
token_bot = "DA_COMPILARE"
chat_autorizzata = 0          # da compilare
modalita_prova = true         # true: stampa i messaggi invece di inviarli

[analisi]
intervallo_controllo_minuti = 15
finestra_giorni = 7
variazione_massima = 0.001
confidenza = 0.95
controlli_consecutivi = 2
formula_abv = "alta_densita"  # oppure "standard"

[cotte]
pausa_nuova_serie_ore = 6

[soglie]
calo_partenza = 0.003
non_partita_dopo_ore = 72
promemoria_frutta_giorno = 18
temperatura_massima = 25.0
# calo_vigoroso: da aggiungere dopo la taratura con il simulatore

# Facoltativo: soglie diverse per una singola cotta
# [soglie_cotta."fragola-2027"]
# promemoria_frutta_giorno = 14

[avvisi]
ripetizione_ore = 6

[avvisi.cotta_non_registrata]
ripetizione_ore = 6
dalle = "08:00"
alle = "22:00"

[strumenti.ispindel]
token = "DA_COMPILARE"
muto_dopo_ore = 6
batteria_minima = 3.5

[strumenti.ispindel.intervalli]
gravita = [0.980, 1.200]
angolo = [0, 90]
temperatura = [-5, 50]
batteria = [2.5, 4.5]

[diagnosi]
servizio_fermo_dopo_minuti = 5
buco_letture_minimo_ore = 2
spazio_libero_minimo_percento = 10
tutto_ok_attivo = true
tutto_ok_orario = "09:00"

[copie]
cartella = "/copie"
orario = "03:00"
da_conservare = 30
```

## Sezioni

| Sezione | A cosa serve | Chi la usa |
|---------|--------------|------------|
| `generale` | Fuso orario per l'utente | tutti |
| `registro` | Cartella, dimensione e livello di dettaglio dei file `.log` e `.trc` | tutti |
| `database` | Posizione del database e del file che identifica la penna USB | tutti i servizi che usano il database |
| `mqtt` | Dove si trova il broker | tutti, tranne il simulatore |
| `ricevitore` | Porta su cui arrivano le letture | ricevitore |
| `telegram` | Bot, chat autorizzata, modalità di prova | notificatore |
| `analisi` | Frequenza dei controlli e criterio di fine fermentazione | analizzatore |
| `cotte` | Pausa oltre la quale inizia una nuova serie di letture | gestore cotte |
| `soglie`, `soglie_cotta` | Quando scattano gli avvisi sulla fermentazione | analizzatore |
| `avvisi` | Ogni quanto si ripetono gli avvisi | analizzatore |
| `strumenti.<tipo>` | Token, soglie e intervalli validi per ogni tipo di strumento | ricevitore, analizzatore |
| `diagnosi` | Soglie degli avvisi tecnici e messaggio giornaliero | notificatore, analizzatore, manutenzione |
| `copie` | Copie di sicurezza | manutenzione |

## Regole

- **Precedenza delle soglie**: valgono quelle in `soglie_cotta` per la cotta indicata; per tutto il resto quelle in `soglie`.
- **Nuovo tipo di strumento**: si aggiunge una sezione `strumenti.<tipo>`. Le misure che non fornisce si omettono.
- **Valori `DA_COMPILARE`**: il ricevitore non parte senza il token dello strumento. Il notificatore non parte senza bot e chat, a meno che sia in modalità di prova.
- **Finestra di analisi**: `variazione_massima` è riferita a `finestra_giorni`. Cambiando la seconda va adeguata anche la prima (3,5 giorni ↔ 0,0005).

Il livello scelto con `/registro` non modifica `config.toml`: alla scadenza torna valido quello scritto nel file.
