# FloppyMonitor Android — accesso privato

La dashboard Pages rimane pubblica e non riceve credenziali o report privati.

## Configurazione richiesta dall'owner

Registrare una GitHub App con Device Flow abilitato, permessi repository Contents: read e Metadata: read, installazione limitata a FloppyChat. Nessun permesso di scrittura. Il client ID pubblico sarà configurato nell'app; nessun client secret nel pacchetto Android. L'autorizzazione utente deve essere esplicita e revocabile.

## Flusso previsto

1. Avviare Device Flow via HTTPS verso github.com/login/device/code.
2. Mostrare codice utente e aprire la pagina di verifica GitHub nel browser di sistema.
3. Polling token endpoint secondo interval, slow_down, expiry e cancellation. Nessun token nei log.
4. Verificare accesso a FloppyChat tramite richiesta autenticata; distinguere accesso negato da report mancante.
5. Leggere report nel componente nativo, non nella WebView pubblica. Nessun bridge JavaScript per token o report. Non esportare dati su Pages.
6. Conservare eventuale token persistente cifrato con chiave Android Keystore; logout elimina dati locali. Gestire scadenza e revoca senza elevare permessi.

## Gate di collaudo

- Accesso negato, scadenza, slow_down, revoca, annullamento e rete assente.
- Verifica che il token non raggiunga WebView, log, URL, backup o Pages.
- Verifica accesso in sola lettura al repository autorizzato.
- Nessuna pubblicazione di report privati.

Stato: specifica di integrazione; autenticazione e APK non ancora implementati. Nessuna GitHub App registrata da questo intervento.
