## 1. 准备 U 盘

U 盘容量至少 8 GB。使用 [balenaEtcher](https://etcher.balena.io/) 时，先选择 ISO 镜像，再选择 U 盘，然后点击 **Flash**。使用 [Rufus](https://rufus.ie) 时，出现提示后请选择 **DD 模式**，不要选 ISO 模式。U 盘上的所有内容都会被清除。

## 2. 从 U 盘启动 iMac

1. 将 U 盘直接插在 iMac 上，不要插在键盘上。
2. 开机时按住 **Alt (⌥)**，直到出现启动选择界面。
3. 选择橙色的 **EFI Boot** 图标。

请使用有线键盘：此阶段蓝牙键盘无法使用。非 Apple 键盘请按 Alt 键。

## 3. 从 U 盘启动 PC

1. 将 U 盘直接插在电脑上，不要使用集线器。
2. 开机后立即按启动菜单键，必要时多按几次：**F12**（Dell、Lenovo、Acer）、**F9**(HP)、**F8**(Asus)或 **Esc**（部分机型）。如果没有出现菜单，请按 **F2** 或 **Del** 进入 BIOS。
3. 选择 U 盘。

## 4. 选择启动项

Chablais 菜单会等待您选择。菜单为法语：

| 屏幕上的名称 | 作用 |
|---|---|
| **Démarrer Chablais OS** | 试用系统，不安装任何内容 |
| **Installer Chablais OS** | 打开安装助手 |
| **Mode sans échec** | 安全模式，屏幕黑屏时使用 |
| **Démarrer un autre système** | 返回电脑的正常启动 |

界面大约 40 秒后出现，在 PC 上有时最长需要 5 分钟。从 U 盘试用时，关机后不会保留任何内容。

## 5. 安装到内置硬盘

按照安装助手操作：网络、名称、硬盘、选项，然后安装。如果想同时保留 macOS，可以用 [rEFInd](https://www.rodsbooks.com/refind/) 添加图形启动菜单，此步骤可选。

## 6. 遇到问题时

| 问题 | 解决方法 |
|---|---|
| **界面缓慢** | 在 **Paramètres › Affichage et lecture** 中选择 **Économie** 效果 |
| **YouTube 搜索没有结果** | 搜索范围是您的频道的近期视频；**Chercher sur youtube.com** 可搜索全部内容 |
| **屏幕一直黑屏** | 用 **Mode sans échec** 重新启动 |
