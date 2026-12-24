# Controlo TV Universal (IP + DLNA + PWA)

Servidor local em **Python puro** (sem dependências externas / sem `pip install`) para controlar várias TVs na rede local apenas indicando o **IP**, enviar mídia do PC/telemóvel para a TV via **DLNA**, e instalar a interface como **app no telemóvel (PWA)**.

## Funcionalidades
- **Deteção automática por IP:** digite o IP da TV e clique em **Detetar & Ligar**. Suporta:
  - **LG webOS** (`wss://:3001` / `ws://:3000` — SSAP + pointer socket + toast + apps + entradas)
  - **Sharp AQUOS** (`TCP :10002` — *AQUOS IP Control*, com suporte opcional a login)
  - **Samsung Smart TV (Tizen)** (`wss://:8002` / `ws://:8001`) e **Samsung antiga** (`:55000`)
  - **Roku TV** (`HTTP :8060` — ECP, sem emparelhamento)
  - **Philips JointSpace** (`HTTP :1925`)
  - **Sony Bravia** (JSON-RPC + IRCC, com suporte a `X-Auth-PSK`)
  - **Android TV / Google TV** (deteção nas portas `6466`/`6467`)
- **Perfis de várias TVs:** guarde e alterne entre as TVs da casa num clique.
- **Envio de mídia (PC/telemóvel → TV via DLNA):**
  - Upload por drag-and-drop para `media/`.
  - Streaming HTTP com suporte a `Range` (`206 Partial Content`) para avançar/retroceder vídeos.
  - Envio de URLs diretos e controlos Play / Pause / Stop / Seek (`HH:MM:SS`).
- **Controlo refinado (v2.0):**
  - **Touchpad Magic Remote** (LG webOS): deslize para mover o cursor na TV e toque para clicar.
  - **Atalhos de teclado no PC:** setas (`↑↓←→`), `Enter` (OK), `Esc`/`Backspace` (Voltar), `M` (Mudo), `+/−` (Volume), `Espaço` (Play/Pause).
  - **Filtros de mídia** (`Todos`, `Vídeos`, `Áudio`, `Fotos`) e **barra de progresso DLNA** ao vivo.
  - **Endpoint de diagnóstico** `GET /api/health` e argumentos CLI (`--host`, `--port`, `--quiet`).
- **App para telemóvel (PWA):** ícones próprios, modo ecrã inteiro (`standalone`), barra inferior mobile e vibração háptica nos botões.
- **Wake-on-LAN:** ligar TVs compatíveis pela rede.

## Requisitos
- **Python 3.10+** (apenas biblioteca padrão — zero `pip install`).

## Como executar
1. *(Opcional)* Copie `tv_config.example.json` para `tv_config.json` (ou deixe o servidor criá-lo automaticamente ao iniciar).
2. No Windows, dê duplo clique em `start.bat` — ou execute:
   ```bash
   python server.py
   ```
3. Abra no navegador do PC: `http://localhost:8765`
4. Digite o IP da sua TV na barra do topo e clique em **Detetar & Ligar**.
5. *(Telemóvel)* Abra o endereço de rede mostrado na aba **Config** (`http://<IP-DO-PC>:8765`):
   - **Android (Chrome):** toque em **Instalar** (ou `⋮` → *Adicionar ao ecrã inicial*).
   - **iPhone (Safari):** toque em **Partilhar** → *Adicionar ao ecrã principal*.

## Estrutura do projeto
```text
├── server.py               # Servidor HTTP, API REST, perfis e streaming Range/DLNA
├── tv_drivers.py           # Deteção automática por IP e drivers multi-marca
├── webos_client.py         # Cliente WebSocket (ws/wss) + LG webOS SSAP + Wake-on-LAN
├── dlna_client.py          # Descoberta SSDP e cliente SOAP AVTransport/DLNA
├── tv_config.example.json  # Modelo de configuração (sem segredos)
├── start.bat               # Atalho de arranque para Windows
├── media/                  # Pasta local para ficheiros enviados (ignorada no Git)
└── static/                 # Interface web + PWA (HTML, CSS, JS, manifest, sw, ícones)
```

## Segurança e privacidade
- O ficheiro `tv_config.json` é gerado localmente e guarda chaves de emparelhamento (`client_key`, `token`), passwords/PSK e os IPs/MACs da sua rede.
- Ele já está incluído no `.gitignore` — **nunca faça commit de `tv_config.json`** nem de ficheiros pessoais da pasta `media/`.

## 📸 Capturas de Ecrã

<p align="center">
  <img src="screenshots/5.png" width="700" alt="Interface Desktop" />
</p>
<p align="center">
  <img src="screenshots/4.png" width="700" alt="Interface Desktop" />
</p>
<p align="center">
  <img src="screenshots/3.png" width="700" alt="Interface Desktop" />
</p>
<p align="center">
  <img src="screenshots/2.png" width="700" alt="Interface Desktop" />
</p>
<p align="center">
  <img src="screenshots/1.png" width="700" alt="Interface Desktop" />
</p>

## Licença
MIT
