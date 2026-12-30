## 1. Maak de usb-stick klaar

Gebruik een stick van minstens 8 GB. Kies in [balenaEtcher](https://etcher.balena.io/) de ISO-image, dan de stick en dan **Flash**. Kies in [Rufus](https://rufus.ie) de **DD-modus** als het programma erom vraagt, niet de ISO-modus. Alles op de stick wordt gewist.

## 2. Een iMac starten vanaf de stick

1. Steek de stick in de iMac zelf, niet in het toetsenbord.
2. Zet hem aan en houd **Alt (⌥)** ingedrukt tot de opstartkeuze verschijnt.
3. Kies het oranje pictogram **EFI Boot**.

Gebruik een toetsenbord met kabel: een Bluetooth-toetsenbord werkt hier nog niet. Op een toetsenbord van een ander merk gebruik je de Alt-toets.

## 3. Een pc starten vanaf de stick

1. Steek de stick rechtstreeks in de computer, niet in een hub.
2. Zet hem aan en druk meteen, zo nodig meerdere keren, op de toets voor het opstartmenu: **F12** (Dell, Lenovo, Acer), **F9** (HP), **F8** (Asus) of **Esc** (sommige modellen). Verschijnt er geen menu, open dan het BIOS met **F2** of **Del**.
3. Kies de usb-stick.

## 4. Kies wat er start

Het Chablais-menu wacht op je keuze. De tekst is in het Frans:

| Op het scherm | Wat het doet |
|---|---|
| **Démarrer Chablais OS** | het systeem proberen zonder iets te installeren |
| **Installer Chablais OS** | opent de installatieassistent |
| **Mode sans échec** | veilige modus, als het scherm zwart blijft |
| **Démarrer un autre système** | terug naar de normale start van de computer |

De interface verschijnt na ongeveer 40 seconden, op een pc soms pas na 5 minuten. Als je vanaf de stick probeert, blijft er na het uitschakelen niets bewaard.

## 5. Installeren op de interne schijf

Volg de assistent: netwerk, naam, schijf, opties en installatie. Wil je macOS ernaast houden, dan voegt [rEFInd](https://www.rodsbooks.com/refind/) een grafisch opstartmenu toe; dat is optioneel.

## 6. Als er iets misgaat

| Probleem | Oplossing |
|---|---|
| **De interface is traag** | kies de effecten **Économie** in **Paramètres › Affichage et lecture** |
| **Een zoekopdracht op YouTube vindt niets** | Ze gaat over de recente video's van je kanalen; **Chercher sur youtube.com** zoekt overal |
| **Het scherm blijft zwart** | start opnieuw met **Mode sans échec** |
