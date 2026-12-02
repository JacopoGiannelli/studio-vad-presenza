# Studio VAD – versione in presenza

Versione della web app "Studio VAD" riservata a chi partecipa **in presenza**. Le storie (6, una per gruppo IDEST) e le scale SAM (valenza e arousal) sono quelle della versione online; i questionari sono tre: **PANAS, STAI-Y1 e BSI-18**.

## Percorso del partecipante

1. **Codice personale** (iniziali della madre + giorno di nascita + anno di nascita del padre, es. `MB011950`).
2. **Età e genere** (maschio / femmina / altro, con specifica facoltativa).
3. **Rilassamento**: schermata "Rilassati" che dura 3 minuti e poi cambia da sola.
4. **"Siamo pronti"** con il pulsante *Inizia l'esperimento*.
5. **PANAS, STAI-Y1 e BSI-18** (uno per pagina).
6. Spiegazione, frase di prova, storie con le scale SAM, stato d'animo, schermata finale (come nella versione online).

## Fogli del Google Sheet

Il foglio **anagrafica** contiene una riga per partecipante: `ricevuto`, `sessione`, `codice_id`, `eta`, `genere`, `genere_specifica`, `user_agent`, `versione`. La colonna `sessione` collega la riga a tutti gli altri fogli (`risposte`, `umore`, `voti_PANAS`, `voti_STAI-Y1`, `voti_BSI-18`, `questionari`, `tempi_storie`, `tempi_pagine`, `feedback`, `lotti`).
Il foglio **comparse** registra l'istante di **comparsa** di ogni schermata (codice, età e genere, rilassamento, "Inizia l'esperimento", ogni questionario, spiegazione, frase di prova, ogni stato d'animo, ogni frase con `id_storia` e `n_frase`, avvisi, pause, schermata finale), in millisecondi Unix (come i campioni di Shimmer Live); `n_schermata` è l'ordine di comparsa.
Il foglio **rilassamento** ha le colonne `inizio_rilassamento` e `fine_rilassamento` (e `durata_ms`). Gli altri tempi di pagina (inizio e fine) sono in `tempi_pagine`.

## Messa online (da fare una volta)

1. Nel Google Sheet **"Risposte studio VAD in presenza"**: *Estensioni → Apps Script*, incolla `Code.gs`, salva.
2. *Distribuisci → Nuova distribuzione → App web* (Esegui come: Me; Chi può accedere: Chiunque). Copia l'URL che finisce con `/exec`.
3. L'URL è già inserito in `index.html` (`APPS_SCRIPT_URL`); se rifai la distribuzione con un nuovo URL, sostituiscilo lì, poi commit e push.
4. Dopo ogni modifica a `Code.gs`: *Distribuisci → Gestisci distribuzioni → matita → Nuova versione → Distribuisci*.
