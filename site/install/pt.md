## 1. Preparar a pen USB

É precisa uma pen de pelo menos 8 GB. No [balenaEtcher](https://etcher.balena.io/), escolha a imagem ISO, depois a pen e depois **Flash**. No [Rufus](https://rufus.ie), escolha o **modo DD** quando for proposto, não o modo ISO. Todo o conteúdo da pen é apagado.

## 2. Arrancar um iMac a partir da pen

1. Ligue a pen diretamente ao iMac, não ao teclado.
2. Ligue o computador mantendo **Alt (⌥)** premida até aparecer a escolha de arranque.
3. Escolha o ícone laranja **EFI Boot**.

Use um teclado com fio: um teclado Bluetooth não funciona nesta fase. Num teclado que não seja da Apple, use a tecla Alt.

## 3. Arrancar um PC a partir da pen

1. Ligue a pen diretamente ao computador, não a um hub.
2. Ligue o computador e prima logo, várias vezes se for preciso, a tecla do menu de arranque: **F12** (Dell, Lenovo, Acer), **F9** (HP), **F8** (Asus) ou **Esc** (alguns modelos). Se o menu não aparecer, abra a BIOS com **F2** ou **Del**.
3. Escolha a pen USB.

## 4. Escolher o que arranca

O menu Chablais espera pela sua escolha. As opções estão em francês:

| No ecrã | Efeito |
|---|---|
| **Démarrer Chablais OS** | experimentar o sistema sem instalar nada |
| **Installer Chablais OS** | abre o assistente de instalação |
| **Mode sans échec** | modo de segurança, se o ecrã ficar preto |
| **Démarrer un autre système** | volta ao arranque normal do computador |

A interface aparece ao fim de cerca de 40 segundos, por vezes até 5 minutos num PC. Ao experimentar a partir da pen, nada é guardado quando desliga.

## 5. Instalar no disco interno

Siga o assistente: rede, nome, disco, opções e instalação. Se quiser manter o macOS, o [rEFInd](https://www.rodsbooks.com/refind/) acrescenta um menu de arranque gráfico; é facultativo.

## 6. Se algo correr mal

| Problema | Solução |
|---|---|
| **A interface está lenta** | escolha os efeitos **Économie** em **Paramètres › Affichage et lecture** |
| **Uma pesquisa no YouTube não encontra nada** | Abrange os vídeos recentes dos seus canais; **Chercher sur youtube.com** pesquisa em todo o lado |
| **O ecrã fica preto** | volte a arrancar com **Mode sans échec** |
