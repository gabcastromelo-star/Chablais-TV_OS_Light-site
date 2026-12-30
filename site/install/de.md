## 1. USB-Stick vorbereiten

Der Stick braucht mindestens 8 GB. In [balenaEtcher](https://etcher.balena.io/) zuerst das ISO-Image, dann den Stick und dann **Flash** wählen. In [Rufus](https://rufus.ie) den **DD-Modus** wählen, wenn das Programm fragt, nicht den ISO-Modus. Alle Daten auf dem Stick werden gelöscht.

## 2. Einen iMac vom Stick starten

1. Stecken Sie den Stick direkt am iMac ein, nicht an der Tastatur.
2. Schalten Sie ein und halten Sie **Alt (⌥)** gedrückt, bis die Startauswahl erscheint.
3. Wählen Sie das orange Symbol **EFI Boot**.

Verwenden Sie eine Tastatur mit Kabel: Eine Bluetooth-Tastatur funktioniert hier noch nicht. Bei anderen Tastaturen gilt die Alt-Taste.

## 3. Einen PC vom Stick starten

1. Stecken Sie den Stick direkt am Computer ein, nicht an einem Hub.
2. Schalten Sie ein und drücken Sie sofort, bei Bedarf mehrmals, die Taste für das Boot-Menü: **F12** (Dell, Lenovo, Acer), **F9** (HP), **F8** (Asus) oder **Esc** (einige Modelle). Erscheint kein Menü, öffnen Sie das BIOS mit **F2** oder **Entf**.
3. Wählen Sie den USB-Stick.

## 4. Auswählen, was startet

Das Chablais-Menü wartet auf Ihre Auswahl. Die Einträge sind auf Französisch:

| Auf dem Bildschirm | Wirkung |
|---|---|
| **Démarrer Chablais OS** | System ausprobieren, ohne etwas zu installieren |
| **Installer Chablais OS** | öffnet den Installationsassistenten |
| **Mode sans échec** | abgesicherter Modus, falls der Bildschirm schwarz bleibt |
| **Démarrer un autre système** | zurück zum normalen Start des Computers |

Die Oberfläche erscheint nach rund 40 Sekunden, auf einem PC manchmal erst nach bis zu 5 Minuten. Beim Ausprobieren vom Stick wird nach dem Ausschalten nichts behalten.

## 5. Auf der internen Festplatte installieren

Folgen Sie dem Assistenten: Netzwerk, Name, Festplatte, Optionen, Installation. Wer macOS daneben behalten will, kann mit [rEFInd](https://www.rodsbooks.com/refind/) ein grafisches Startmenü hinzufügen; das ist freiwillig.

## 6. Wenn etwas nicht klappt

| Problem | Lösung |
|---|---|
| **Die Oberfläche ist langsam** | unter **Paramètres › Affichage et lecture** die Effekte **Économie** wählen |
| **Eine YouTube-Suche findet nichts** | Sie umfasst die neuesten Videos Ihrer Kanäle; **Chercher sur youtube.com** sucht überall |
| **Der Bildschirm bleibt schwarz** | mit **Mode sans échec** neu starten |
