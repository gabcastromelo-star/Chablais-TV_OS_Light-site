## 1. Prepare the USB stick

Use a stick of at least 8 GB. With [balenaEtcher](https://etcher.balena.io/), choose the ISO, then the stick, then **Flash**. With [Rufus](https://rufus.ie), choose **DD mode** when it asks, not ISO mode. Everything on the stick is erased.

## 2. Start an iMac from the stick

1. Plug the stick into the iMac itself rather than the keyboard.
2. Switch on while holding **Alt (⌥)** until the startup choices appear.
3. Choose the orange **EFI Boot** icon.

Use a wired keyboard: a Bluetooth keyboard does not work at this stage. On a non-Apple keyboard, use the Alt key.

## 3. Start a PC from the stick

1. Plug the stick directly into the computer, not into a hub.
2. Switch on and press the boot menu key straight away, several times if needed: **F12** (Dell, Lenovo, Acer), **F9** (HP), **F8** (Asus) or **Esc** (some models). If no menu appears, open the BIOS with **F2** or **Del**.
3. Choose the USB stick.

## 4. Choose what to start

The Chablais menu waits for your choice. Its entries are in French:

| On screen | What it does |
|---|---|
| **Démarrer Chablais OS** | tries the system without installing anything |
| **Installer Chablais OS** | opens the installation assistant |
| **Mode sans échec** | safe mode, if the screen stays black |
| **Démarrer un autre système** | returns to the computer's own startup |

The interface appears after about 40 seconds, sometimes up to 5 minutes on a PC. While you are trying it from the stick, nothing is kept when you switch off.

## 5. Install on the internal disk

Follow the assistant: network, name, disk, options, then installation. If you want to keep macOS alongside, [rEFInd](https://www.rodsbooks.com/refind/) adds a graphical startup menu; it is optional.

## 6. If something goes wrong

| Problem | Solution |
|---|---|
| **The interface is slow** | choose the **Économie** effects in **Paramètres › Affichage et lecture** |
| **A YouTube search finds nothing** | It covers the recent videos of your channels; **Chercher sur youtube.com** searches everywhere |
| **The screen stays black** | start again with **Mode sans échec** |
