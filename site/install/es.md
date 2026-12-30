## 1. Preparar la memoria USB

Usa una memoria de al menos 8 GB. Con [balenaEtcher](https://etcher.balena.io/), elige la ISO, después la memoria y por último **Flash**. Con [Rufus](https://rufus.ie), elige el **modo DD** cuando lo pregunte, no el modo ISO. Se borra todo lo que haya en la memoria.

## 2. Arrancar un iMac desde la memoria USB

1. Conecta la memoria al propio iMac, no al teclado.
2. Enciéndelo manteniendo pulsada la tecla **Alt (⌥)** hasta que aparezcan las opciones de arranque.
3. Elige el icono naranja **EFI Boot**.

Usa un teclado con cable: un teclado Bluetooth no funciona en el selector de arranque. En un teclado que no sea de Apple, usa la tecla Alt.

## 3. Arrancar un PC desde la memoria USB

1. Conecta la memoria directamente al ordenador, no a un concentrador.
2. Enciéndelo y pulsa enseguida la tecla del menú de arranque, varias veces si hace falta: **F12** (Dell, Lenovo, Acer), **F9** (HP), **F8** (Asus) o **Esc** (algunos modelos). Si no aparece ningún menú, abre la BIOS con **F2** o **Supr**.
3. Elige la memoria USB.

## 4. Elegir qué arrancar

El menú de Chablais espera tu elección. Sus opciones están en francés:

| En pantalla | Qué hace |
|---|---|
| **Démarrer Chablais OS** | prueba el sistema sin instalar nada |
| **Installer Chablais OS** | abre el asistente de instalación |
| **Mode sans échec** | modo seguro, si la pantalla se queda en negro |
| **Démarrer un autre système** | vuelve al arranque propio del ordenador |

La interfaz aparece en unos 40 segundos, a veces hasta 5 minutos en un PC. Mientras la pruebas desde la memoria USB, no se conserva nada al apagar.

## 5. Instalar en el disco interno

Sigue el asistente: red, nombre, disco, opciones y, por último, instalación. Si quieres conservar macOS al lado, [rEFInd](https://www.rodsbooks.com/refind/) añade un menú de arranque gráfico; es opcional.

## 6. Si algo falla

| Problema | Solución |
|---|---|
| **La interfaz va lenta** | elige los efectos **Économie** en **Paramètres › Affichage et lecture** |
| **Una búsqueda en YouTube no encuentra nada** | Abarca los vídeos recientes de tus canales; **Chercher sur youtube.com** busca en todas partes |
| **La pantalla se queda en negro** | vuelve a arrancar con **Mode sans échec** |
