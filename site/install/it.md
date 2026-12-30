## 1. Prepara la chiavetta USB

Serve una chiavetta da almeno 8 GB. Con [balenaEtcher](https://etcher.balena.io/) scegli l'immagine ISO, poi la chiavetta, poi **Flash**. Con [Rufus](https://rufus.ie) scegli la **modalità DD** quando viene proposta, non la modalità ISO. Tutto il contenuto della chiavetta viene cancellato.

## 2. Avvia un iMac dalla chiavetta

1. Collega la chiavetta direttamente all'iMac, non alla tastiera.
2. Accendi tenendo premuto **Alt (⌥)** finché appare la scelta del disco di avvio.
3. Scegli l'icona arancione **EFI Boot**.

Usa una tastiera con cavo: una tastiera Bluetooth non funziona in questa fase. Su una tastiera non Apple usa il tasto Alt.

## 3. Avvia un PC dalla chiavetta

1. Collega la chiavetta direttamente al computer, non a un hub.
2. Accendi e premi subito, anche più volte, il tasto del menu di avvio: **F12** (Dell, Lenovo, Acer), **F9** (HP), **F8** (Asus) o **Esc** (alcuni modelli). Se il menu non appare, apri il BIOS con **F2** o **Canc**.
3. Scegli la chiavetta USB.

## 4. Scegli che cosa avviare

Il menu Chablais aspetta la tua scelta. Le voci sono in francese:

| Sullo schermo | Effetto |
|---|---|
| **Démarrer Chablais OS** | prova il sistema senza installare nulla |
| **Installer Chablais OS** | apre l'assistente di installazione |
| **Mode sans échec** | modalità provvisoria, se lo schermo resta nero |
| **Démarrer un autre système** | torna all'avvio normale del computer |

L'interfaccia appare dopo circa 40 secondi, a volte fino a 5 minuti su un PC. Durante la prova dalla chiavetta nulla viene conservato allo spegnimento.

## 5. Installa sul disco interno

Segui l'assistente: rete, nome, disco, opzioni e installazione. Se vuoi tenere anche macOS, [rEFInd](https://www.rodsbooks.com/refind/) aggiunge un menu di avvio grafico; è facoltativo.

## 6. Se qualcosa non va

| Problema | Soluzione |
|---|---|
| **L'interfaccia è lenta** | scegli gli effetti **Économie** in **Paramètres › Affichage et lecture** |
| **Una ricerca su YouTube non trova nulla** | Riguarda i video recenti dei tuoi canali; **Chercher sur youtube.com** cerca ovunque |
| **Lo schermo resta nero** | riavvia con **Mode sans échec** |
