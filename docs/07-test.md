# Test

Stato: ✅ chiuso l'elenco; i test si scrivono insieme al codice di ogni fase

## Livelli

| Livello | Cosa verifica | Quando |
|---------|---------------|--------|
| 1. Singoli pezzi | Traduttore, validazione, configurazione, gradazione alcolica, regressione, regole dei collegamenti | In ogni fase, insieme al codice |
| 2. Singolo servizio | Dati finti in ingresso, risultato atteso in uscita | In ogni fase, prima di chiuderla |
| 3. Catena completa | Dal simulatore al messaggio finale, con Telegram in modalità di prova | Fase 7 |
| 4. Hardware | iSpindel a confronto con il densimetro tradizionale | Fase 9 |

## Principi

- **Orologio simulabile**: nessun servizio legge l'ora direttamente dal sistema, così settimane di fermentazione si provano in pochi secondi.
- **Dati casuali ripetibili**: ogni prova annota il numero da cui sono generati i dati, così un errore si può riprodurre.
- **Avvisi attesi e avvisi vietati**: ogni scenario verifica anche che non parta nulla di troppo.
- I test non usano mai il bot vero né il database vero.

## Scenari di fermentazione

| Scenario | Avvisi attesi | Non devono scattare |
|----------|---------------|---------------------|
| Normale | `fermentazione_partita`, `fermentazione_finita`, una volta sola | `fermentazione_non_partita`, `fermentazione_vigorosa` |
| Lenta (oltre 18 giorni) | `fermentazione_partita`, `promemoria_frutta`, poi `fermentazione_finita` | `fermentazione_finita` in anticipo |
| Bloccata a gravità alta | `fermentazione_finita`, con la differenza dalla FG attesa in evidenza | `fermentazione_vigorosa` |
| Mai partita | `fermentazione_non_partita` dopo 72 ore | `fermentazione_partita`, `fermentazione_finita` |
| Vigorosa | `fermentazione_partita`, `fermentazione_vigorosa` | `fermentazione_non_partita` |
| Rumorosa, con rimescolamento quotidiano | Come la normale | Avvisi causati dai picchi |
| Gravità che sale all'inizio | `fermentazione_partita` quando scende davvero | `fermentazione_partita` durante la salita |
| Coda molto lenta (0,002 in 7 giorni) | `fermentazione_partita` | `fermentazione_finita` |
| Temperatura oltre 25°C | `temperatura_alta`, ripetuto non prima di 6 ore | Ripetizioni più frequenti |

## Scenari su strumenti e cotte

| Scenario | Risultato atteso |
|----------|------------------|
| Due cotte insieme | Ogni avviso riporta la cotta giusta; la fine di una non tocca l'altra |
| Due densimetri nella stessa cotta, calibrati in modo diverso | Per la gravità conta solo il riferimento |
| Cambio dello strumento di riferimento | La finestra di 7 giorni riparte, nessuna `fermentazione_finita` causata dal salto di calibrazione |
| Strumento spostato da una cotta all'altra | Le letture vecchie restano alla prima cotta |
| Strumento non collegato | `cotta_non_registrata`: il primo subito, i successivi solo tra le 8:00 e le 22:00 |
| Cotta registrata in ritardo | Si recuperano le letture della serie in corso, non le prove precedenti né quelle di un'altra cotta |
| Strumento senza temperatura o batteria | Nessun errore, nessun avviso su quelle misure |
| Batteria sotto soglia | `batteria_scarica` |
| Comandi del bot | Per ogni comando la conferma prevista: `cotta_avviata`, `cotta_modificata`, `cotta_chiusa`, `stato_cotta`, `strumento_collegato`, `strumento_scollegato`, `riferimento_cambiato`, `elenco_strumenti`, `elenco_ricette` |
| Comando errato o cotta ambigua | `comando_non_valido`, senza modificare nulla |
| Comando da una chat non autorizzata | Ignorato e annotato nel registro |

## Scenari su ricette, grafici e dashboard

| Scenario | Risultato atteso |
|----------|------------------|
| Cotta con ricetta | Nome e descrizione nel bot e nella dashboard |
| Cotta senza ricetta o con sola descrizione | Grafici e messaggi senza spazi vuoti né errori |
| Ricetta inesistente | `comando_non_valido` con l'elenco di quelle disponibili |
| Ricetta modificata dopo l'avvio della cotta | La cotta conserva nome e descrizione originali |
| File di ricetta senza titolo o senza descrizione | Si usa quello che c'è; senza titolo, il nome del file |
| `/grafico` con e senza nome | Una cotta, oppure tutte quelle attive |
| `/grafico` con cotta inesistente o senza cotte attive | Risposta chiara, con l'elenco delle cotte disponibili se ce ne sono |
| `/grafico` con penna USB assente | Il bot risponde che i dati non sono raggiungibili |
| Grafico con una sola lettura | Nessun errore |
| Grafico con buchi o con cambio di strumento | Buco lasciato vuoto, cambio segnalato |
| Grafico di una cotta conclusa | Disponibile nel bot e nella dashboard |
| Stessa cotta nel bot e nella dashboard | Stessi numeri |
| Menù di aggiornamento | Ogni periodo viene rispettato; con "solo manuale" non parte nessun aggiornamento |
| Pulsante "Aggiorna" | Dati ricaricati subito, zoom conservato |
| Riapertura della pagina | Ricorda l'ultimo periodo scelto |
| Dashboard senza internet | Grafici visibili |
| Dashboard con broker fermo | Grafici visibili, stato dei servizi indicato come non disponibile |
| Uso della dashboard | Nessuna scrittura nel database |

## Scenari di guasto

| Scenario | Risultato atteso |
|----------|------------------|
| Messaggio senza gravità o con valori impossibili | Salvato come non valido, ignorato dall'analisi |
| Token sbagliato | Messaggio scartato e annotato nel registro |
| Avviso o comando consegnato due volte | Eseguito una volta sola |
| Strumento che smette di trasmettere | `strumento_muto` dopo 6 ore, poi `buco_letture` al ritorno |
| Buco di un giorno dentro la finestra di analisi | Nessuna `fermentazione_finita` in anticipo |
| Internet assente | Messaggi consegnati al ritorno nell'ordine giusto, con `connessione_ripristinata` |
| MQTT fermo | Nessuna lettura persa, avvisi ritentati, `servizio_fermo` e poi `servizio_ripristinato` |
| Riavvio a metà cotta | Nessun avviso ripetuto, stato dell'analisi conservato |
| Penna USB assente | Nessun database vuoto creato, `servizio_fermo` con il motivo |
| Orologio non sincronizzato | Letture salvate come non valide |
| Cambio dell'ora legale | Nessun buco e nessun doppione |
| Copia di sicurezza fallita | `copia_non_riuscita` |
| Ripristino da una copia | Il sistema riparte con i dati della copia |
| Disco quasi pieno | `spazio_quasi_esaurito` |
| Cambio del livello con `/registro` | Effetto immediato senza riavvio, solo sul servizio indicato; alla scadenza torna il livello di `config.toml` |
| Riavvio durante un cambio di livello | Il livello resta valido fino alla scadenza |
| Livello `INFO` | Nessuna scrittura nel `.trc` |
| Livello `TRACCIA` | Nessun token o password nei file |
| Registro pieno | Si apre un nuovo file e si elimina il più vecchio |
| Cartella dei registri non scrivibile | Il servizio continua a lavorare |
| `config.toml` errato | Il servizio non parte e indica il campo sbagliato |
| Messaggio giornaliero e `/diagnosi` | Una riga per cotta con primo valore, ultimo e differenza; il messaggio non parte senza cotte attive |
| Cartella dei registri aperta dal PC (fase 8) | I file si leggono ma non si modificano; le altre cartelle non sono visibili |

## Taratura delle soglie

Si fa con il simulatore, ripetendo ogni scenario di fermentazione **100 volte** con dati casuali diversi.

| Soglia | Punto di partenza | Cosa si sceglie |
|--------|-------------------|-----------------|
| Partenza | Calo di 0,003 | Valore definitivo e calcolo del valore iniziale |
| Fermentazione vigorosa | Nessuno | Velocità di calo |
| Finestra di analisi | 7 giorni | 7 giorni o 3,5 |
| Periodo delle mediane | 1 ora | 1 ora o più: con una lettura ogni 30 minuti l'ora contiene solo due valori e non elimina i picchi |
| Dati minimi nella finestra | Nessuno | Quante ore di dati servono per dichiarare la fine, se ci sono buchi |

Il simulatore va reso realistico anche nel rumore. Finché non c'è l'iSpindel vero le soglie restano **provvisorie**: si ricontrollano nella fase 9 con i dati reali.

## Quando una fase è superata

1. Tutti i test passano, compresi quelli delle fasi precedenti.
2. Ogni avviso definito nei documenti compare in almeno un test.
3. Nelle 100 ripetizioni non c'è **nessuna** `fermentazione_finita` in anticipo, cioè mentre la curva simulata sta ancora calando più di 0,001 in 7 giorni.
4. L'utente ha rivisto il codice e unito la pull request.

I punti 2 e 3 si applicano dalla fase 4 in poi.
