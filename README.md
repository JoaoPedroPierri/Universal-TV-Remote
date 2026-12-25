# Universal TV Remote & DLNA Media Server (v3.0)

Servidor local leve desenvolvido em Python (maioritariamente stdlib) com interface Web responsiva (PWA) para controlar Smart TVs na rede local via IP e transmitir conteúdo multimédia por DLNA.

## ✨ Funcionalidades Principais

* **Controlo Multi-Marca via IP:** Suporte a **LG webOS**, **LG NetCast**, **Samsung Tizen / Legacy**, **Roku (ECP)**, **Philips JointSpace**, **Sony Bravia (IRCC)** e **Sharp AQUOS**.

* **Modo "Só DLNA" Automático:** Quando uma TV é detetada apenas como *Media Renderer* (ex.: alguns modelos Sharp UHD), a interface oculta automaticamente o D-Pad e destaca os controlos suportados (**Volume**, **Reprodução** e **Mídia**).

* **Auto-Reconexão por MAC (ARP):** Se o router mudar o IP da TV via DHCP, o servidor procura automaticamente o novo IP pelo endereço MAC na tabela ARP local.

* **Gestão Dinâmica de Perfis:** Começa sem TV padrão — podes adicionar, detetar, alternar e remover TVs diretamente nas **Configurações** ou pela barra **Detetar & Ligar**.

* **Temas e Cores (PC & Mobile):** Seletor de **6 cores de destaque** (ou cor personalizada) e **3 fundos** (**Noite**, **AMOLED** e **Claro**), guardados automaticamente no navegador (`localStorage`).

* **Biblioteca Local & Upload:** Envio de vídeos, músicas e imagens do PC ou telemóvel diretamente para a TV via DLNA.

* **Extras com Ferramentas Opcionais:**

  * Transcoding ao vivo e legendas (`.srt`/`.vtt`/`.ass`) com **FFmpeg**.

  * Download e transmissão direta do YouTube com **yt-dlp**.

  * Avisos visuais em imagem PNG para TVs só DLNA com **Pillow**.

  * **Playlist**, **Histórico**, **Retomar Reprodução**, **Sleep Timer** e **Cenas** (Noite, Cinema, Fundo).

  * **Espelhamento do ecrã do PC** (Windows + FFmpeg).

* **PWA Instalável:** Pode ser adicionado ao ecrã inicial do telemóvel como aplicação.

## 🛠️ Requisitos

* **Python 3.9+** (funciona apenas com a biblioteca padrão)

* **Opcionais:**

  * `ffmpeg` (transcoding, legendas e espelhamento de ecrã do PC)

  * `yt-dlp` (extração/download de vídeos do YouTube)

  * `Pillow` (`pip install pillow` — renderização de texto nos avisos visuais DLNA)

## 🚀 Como Executar no Windows (PC)

1. Abre o terminal na pasta do projeto.

2. Inicia o servidor:

   ```
   python server.py
   
   ```

3. Acede no navegador:

   * **PC:** `http://localhost:8765`

   * **Telemóvel (mesmo Wi-Fi):** `http://<IP-DO-PC>:8765`

> **Dica:** Podes passar uma porta personalizada com `python server.py --port 8080` ou correr em modo silencioso com `--quiet`.

## 📱 Como Executar no Android (Termux)

Podes correr o servidor diretamente no telemóvel sem depender do PC:

1. Instala o **Termux** (recomendado via F-Droid).

2. Instala as dependências:

   ```
   pkg update && pkg upgrade -y
   pkg install python ffmpeg -y
   pip install yt-dlp
   
   ```

3. Copia a pasta do projeto para o Termux e inicia o servidor:

   ```
   termux-setup-storage
   cp -r ~/storage/downloads/NOME_DA_PASTA ~/tv-remote
   cd ~/tv-remote
   python server.py
   
   ```

4. Abre `http://localhost:8765` no navegador do telemóvel.

## ⚙️ Configuração Inicial (Sem TV Padrão)

Ao iniciar pela primeira vez, não existe nenhuma TV configurada:

1. Abre a interface web.

2. Usa o campo **Detetar & Ligar** no topo com o IP da TV **ou** vai à aba **Config**, preenche **IP**, **Nome** e **Protocolo** e clica em **Guardar**.

3. As configurações ficam guardadas localmente em `tv_config.json`.

## 📌 Notas de Compatibilidade

* **Sharp UHD (`MStarDMR`):** Neste modelo, o controlo de volume/mudo via DLNA (`RenderingControl`) só tem efeito prático durante a reprodução de vídeos/mídia transmitidos pelo servidor (não altera o volume geral da TV em antena ou HDMI).

## 📂 Estrutura Principal

* `server.py` — Servidor HTTP multi-thread (`ThreadingHTTPServer`), API REST, DLNA, ARP e gestão de perfis.

* `static/index.html` — Interface Web/PWA com seletor de temas (**Noite**, **AMOLED**, **Claro**) e modo **Só DLNA**.

* `dlna_client.py` — Descoberta SSDP e controlo DLNA (AVTransport).

* `tv_drivers.py` — Drivers multi-marca para controlo remoto via IP.

* `screen_cast.py` — Captura e streaming do ecrã do PC via FFmpeg.

* `media/` — Pasta da biblioteca local e uploads.

* `tv_config.json` — Perfis das TVs guardados localmente.