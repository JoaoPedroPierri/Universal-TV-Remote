const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

const I18N = {
  pt: {
    btn_install: "📲 Instalar",
    btn_connect: "Ligar",
    btn_reconnect: "Reconectar",
    btn_pair: "Emparelhar",
    ph_quick_ip: "Adicionar TV por IP (ex.: 192.168.1.120)",
    btn_detect_connect: "Detetar & Ligar",
    pairing_banner: "<strong>Confirme na TV:</strong> apareceu um pedido no ecrã. Clique em <em>Sim / Permitir</em> e aguarde alguns segundos.",
    btn_verify: "Verificar",
    tab_remote: "Controlo",
    tab_media: "Mídia",
    tab_apps: "Apps",
    tab_config: "Config",
    title_nav: "Navegação",
    touchpad_hint: "Deslize para mover o cursor<br/>Toque para clicar",
    btn_back: "↩ Voltar",
    btn_exit: "Sair",
    btn_channels: "Canais",
    shortcut_hint: "Teclado: <kbd>↑↓←→</kbd> · <kbd>Enter</kbd> OK · <kbd>Esc</kbd> Voltar · <kbd>M</kbd> Mudo · <kbd>+/−</kbd> Vol · <kbd>Espaço</kbd> Play/Pause",
    title_vol_ch: "Volume & Canal",
    btn_mute: "🔇 Mudo",
    btn_unmute: "🔊 Som",
    title_playback: "Reprodução",
    title_numpad: "Teclado Numérico",
    title_dlna_player: "Reprodutor DLNA da TV",
    dlna_no_media: "Nenhuma mídia enviada",
    btn_seek: "Ir para",
    title_upload: "Enviar ficheiro do PC ou telemóvel para a TV",
    drop_title: "Arraste um vídeo, música ou foto para aqui",
    drop_sub: "ou toque para escolher (MP4, MKV, WEBM, MP3, FLAC, JPG, PNG...)",
    btn_pick_file: "Escolher ficheiro",
    title_cast_url: "Transmitir URL direto (vídeo, áudio ou imagem)",
    ph_title_opt: "Título (opcional)",
    btn_cast: "Transmitir",
    title_yt_dl: "Baixar para a Biblioteca (yt-dlp → media/)",
    btn_dl_video: "⬇ Vídeo (.mp4)",
    btn_dl_audio: "♪ Áudio (.mp3)",
    title_library: "Biblioteca Local",
    flt_all: "Todos",
    flt_video: "Vídeos",
    flt_audio: "Áudio",
    flt_image: "Fotos",
    media_empty: "Ainda não existem ficheiros na pasta local.",
    title_browser: "Abrir página no navegador da TV",
    btn_open_tv: "Abrir na TV",
    title_inputs: "Entradas (HDMI / TV)",
    btn_load: "Carregar",
    inputs_hint: "Toque em Carregar para listar as entradas da TV ativa.",
    title_apps: "Aplicações instaladas",
    apps_hint: "Toque em Carregar para listar as apps (LG, Samsung, Roku).",
    title_text: "Enviar texto para a TV (pesquisas / teclado)",
    ph_send_text: "Escreva o texto para enviar...",
    btn_send: "Enviar",
    title_toast: "Mostrar notificação no ecrã (LG webOS)",
    ph_toast: "Ex.: Jantar pronto!",
    btn_show_tv: "Mostrar na TV",
    title_cleanup: "Limpeza automática da pasta media/",
    lbl_cleanup_days: "dias ou mais antigos",
    btn_cleanup: "Limpar agora",
    title_cfg: "Configuração da TV ativa",
    btn_discover: "Procurar na rede",
    lbl_ip: "IP da TV",
    lbl_proto: "Protocolo",
    lbl_name: "Nome",
    lbl_user: "Utilizador (Sharp, opcional)",
    lbl_pass: "Password / Sony PSK (opcional)",
    btn_save: "Guardar",
    title_theme: "Cor do Tema",
    lbl_custom_color: "Cor personalizada",
    title_health: "App no telemóvel & Estado do Servidor",
    btn_copy_link: "Copiar link",
    pwa_hint: "• <strong>Android (Chrome):</strong> toque em <em>Instalar</em> no topo (ou menu ⋮ → <em>Adicionar ao ecrã inicial</em>).<br/>• <strong>iPhone (Safari):</strong> toque em Partilhar → <em>Adicionar ao ecrã principal</em>.",
    dl_started: "A descarregar para a biblioteca media/...",
    dl_done: "Download concluído!",
    dl_error: "Erro ao descarregar.",
    dl_empty: "Indique um URL válido primeiro.",
    cleaned: (n) => `${n} ficheiro(s) antigo(s) removido(s).`,
  },
  en: {
    btn_install: "📲 Install",
    btn_connect: "Connect",
    btn_reconnect: "Reconnect",
    btn_pair: "Pair",
    ph_quick_ip: "Add TV by IP (e.g. 192.168.1.120)",
    btn_detect_connect: "Detect & Connect",
    pairing_banner: "<strong>Confirm on TV:</strong> a prompt appeared on screen. Click <em>Yes / Allow</em> and wait a few seconds.",
    btn_verify: "Verify",
    tab_remote: "Remote",
    tab_media: "Media",
    tab_apps: "Apps",
    tab_config: "Config",
    title_nav: "Navigation",
    touchpad_hint: "Swipe to move cursor<br/>Tap to click",
    btn_back: "↩ Back",
    btn_exit: "Exit",
    btn_channels: "Channels",
    shortcut_hint: "Keys: <kbd>↑↓←→</kbd> · <kbd>Enter</kbd> OK · <kbd>Esc</kbd> Back · <kbd>M</kbd> Mute · <kbd>+/−</kbd> Vol · <kbd>Space</kbd> Play/Pause",
    title_vol_ch: "Volume & Channel",
    btn_mute: "🔇 Mute",
    btn_unmute: "🔊 Sound",
    title_playback: "Playback",
    title_numpad: "Number Pad",
    title_dlna_player: "TV DLNA Player",
    dlna_no_media: "No media sent",
    btn_seek: "Seek",
    title_upload: "Send file from PC or phone to TV",
    drop_title: "Drag a video, song or photo here",
    drop_sub: "or tap to choose (MP4, MKV, WEBM, MP3, FLAC, JPG, PNG...)",
    btn_pick_file: "Choose file",
    title_cast_url: "Cast direct URL (video, audio or image)",
    ph_title_opt: "Title (optional)",
    btn_cast: "Cast",
    title_yt_dl: "Download to Library (yt-dlp → media/)",
    btn_dl_video: "⬇ Video (.mp4)",
    btn_dl_audio: "♪ Audio (.mp3)",
    title_library: "Local Library",
    flt_all: "All",
    flt_video: "Videos",
    flt_audio: "Audio",
    flt_image: "Photos",
    media_empty: "No files found in local folder yet.",
    title_browser: "Open page in TV browser",
    btn_open_tv: "Open on TV",
    title_inputs: "Inputs (HDMI / TV)",
    btn_load: "Load",
    inputs_hint: "Tap Load to list active TV inputs.",
    title_apps: "Installed apps",
    apps_hint: "Tap Load to list apps (LG, Samsung, Roku).",
    title_text: "Send text to TV (search / keyboard)",
    ph_send_text: "Type text to send...",
    btn_send: "Send",
    title_toast: "Show on-screen notification (LG webOS)",
    ph_toast: "e.g. Dinner is ready!",
    btn_show_tv: "Show on TV",
    title_cleanup: "Auto-clean media/ folder",
    lbl_cleanup_days: "days or older",
    btn_cleanup: "Clean now",
    title_cfg: "Active TV Settings",
    btn_discover: "Scan network",
    lbl_ip: "TV IP",
    lbl_proto: "Protocol",
    lbl_name: "Name",
    lbl_user: "Username (Sharp, optional)",
    lbl_pass: "Password / Sony PSK (optional)",
    btn_save: "Save",
    title_theme: "Theme Color",
    lbl_custom_color: "Custom color",
    title_health: "Mobile App & Server Status",
    btn_copy_link: "Copy link",
    pwa_hint: "• <strong>Android (Chrome):</strong> tap <em>Install</em> at the top (or menu ⋮ → <em>Add to home screen</em>).<br/>• <strong>iPhone (Safari):</strong> tap Share → <em>Add to Home Screen</em>.",
    dl_started: "Downloading to media/ library...",
    dl_done: "Download finished!",
    dl_error: "Download failed.",
    dl_empty: "Enter a valid URL first.",
    cleaned: (n) => `${n} old file(s) removed.`,
  },
  es: {
    btn_install: "📲 Instalar",
    btn_connect: "Conectar",
    btn_reconnect: "Reconectar",
    btn_pair: "Emparejar",
    ph_quick_ip: "Añadir TV por IP (ej.: 192.168.1.120)",
    btn_detect_connect: "Detectar y Conectar",
    pairing_banner: "<strong>Confirma en la TV:</strong> apareció una solicitud en pantalla. Pulsa <em>Sí / Permitir</em> y espera unos segundos.",
    btn_verify: "Verificar",
    tab_remote: "Mando",
    tab_media: "Media",
    tab_apps: "Apps",
    tab_config: "Config",
    title_nav: "Navegación",
    touchpad_hint: "Desliza para mover el cursor<br/>Toca para hacer clic",
    btn_back: "↩ Volver",
    btn_exit: "Salir",
    btn_channels: "Canales",
    shortcut_hint: "Teclado: <kbd>↑↓←→</kbd> · <kbd>Enter</kbd> OK · <kbd>Esc</kbd> Volver · <kbd>M</kbd> Mute · <kbd>+/−</kbd> Vol · <kbd>Espacio</kbd> Play/Pause",
    title_vol_ch: "Volumen y Canal",
    btn_mute: "🔇 Mute",
    btn_unmute: "🔊 Sonido",
    title_playback: "Reproducción",
    title_numpad: "Teclado Numérico",
    title_dlna_player: "Reproductor DLNA de la TV",
    dlna_no_media: "Ningún archivo enviado",
    btn_seek: "Ir a",
    title_upload: "Enviar archivo del PC o móvil a la TV",
    drop_title: "Arrastra un vídeo, música o foto aquí",
    drop_sub: "o toca para elegir (MP4, MKV, WEBM, MP3, FLAC, JPG, PNG...)",
    btn_pick_file: "Elegir archivo",
    title_cast_url: "Transmitir URL directa (vídeo, audio o imagen)",
    ph_title_opt: "Título (opcional)",
    btn_cast: "Transmitir",
    title_yt_dl: "Descargar a la Biblioteca (yt-dlp → media/)",
    btn_dl_video: "⬇ Vídeo (.mp4)",
    btn_dl_audio: "♪ Audio (.mp3)",
    title_library: "Biblioteca Local",
    flt_all: "Todos",
    flt_video: "Vídeos",
    flt_audio: "Audio",
    flt_image: "Fotos",
    media_empty: "Aún no hay archivos en la carpeta local.",
    title_browser: "Abrir página en el navegador de la TV",
    btn_open_tv: "Abrir en TV",
    title_inputs: "Entradas (HDMI / TV)",
    btn_load: "Cargar",
    inputs_hint: "Toca en Cargar para listar las entradas de la TV activa.",
    title_apps: "Aplicaciones instaladas",
    apps_hint: "Toca en Cargar para listar las apps (LG, Samsung, Roku).",
    title_text: "Enviar texto a la TV (búsquedas / teclado)",
    ph_send_text: "Escribe el texto a enviar...",
    btn_send: "Enviar",
    title_toast: "Mostrar notificación en pantalla (LG webOS)",
    ph_toast: "Ej.: ¡La cena está lista!",
    btn_show_tv: "Mostrar en TV",
    title_cleanup: "Limpieza automática de la carpeta media/",
    lbl_cleanup_days: "días o más antiguos",
    btn_cleanup: "Limpiar ahora",
    title_cfg: "Configuración de la TV activa",
    btn_discover: "Buscar en la red",
    lbl_ip: "IP de la TV",
    lbl_proto: "Protocolo",
    lbl_name: "Nombre",
    lbl_user: "Usuario (Sharp, opcional)",
    lbl_pass: "Contraseña / Sony PSK (opcional)",
    btn_save: "Guardar",
    title_theme: "Color del Tema",
    lbl_custom_color: "Color personalizado",
    title_health: "App en el móvil y Estado del Servidor",
    btn_copy_link: "Copiar enlace",
    pwa_hint: "• <strong>Android (Chrome):</strong> toca en <em>Instalar</em> arriba (o menú ⋮ → <em>Añadir a la pantalla de inicio</em>).<br/>• <strong>iPhone (Safari):</strong> toca Compartir → <em>Añadir a pantalla de inicio</em>.",
    dl_started: "Descargando a la biblioteca media/...",
    dl_done: "¡Descarga completada!",
    dl_error: "Error al descargar.",
    dl_empty: "Indica una URL válida primero.",
    cleaned: (n) => `${n} archivo(s) antiguo(s) eliminado(s).`,
  },
};

let currentLang = localStorage.getItem("app_lang") || "pt";

function t(key, arg) {
  const val = (I18N[currentLang] && I18N[currentLang][key]) || I18N.pt[key] || key;
  return typeof val === "function" ? val(arg) : val;
}

function setLanguage(lang) {
  currentLang = I18N[lang] ? lang : "pt";
  localStorage.setItem("app_lang", currentLang);
  const sel = $("#langSelect");
  if (sel) sel.value = currentLang;

  $$("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  $$("[data-i18n-html]").forEach((el) => { el.innerHTML = t(el.dataset.i18nHtml); });
  $$("[data-i18n-placeholder]").forEach((el) => { el.placeholder = t(el.dataset.i18nPlaceholder); });
}

const PROTO_LABELS = {
  lg_webos: "LG webOS",
  lg_netcast: "LG NetCast",
  sharp_aquos: "Sharp AQUOS",
  samsung_tizen: "Samsung Tizen",
  samsung_legacy: "Samsung Antiga",
  roku: "Roku TV",
  philips: "Philips",
  sony_bravia: "Sony Bravia",
  android_tv: "Android TV",
  dlna_only: "Apenas DLNA",
  unknown: "Desconhecido",
};

let toastTimer = null;
let muteState = false;
let lastVolume = 15;
let deferredInstallPrompt = null;
let allMediaFiles = [];
let mediaFilter = "all";
let currentCaps = {};
let lastProfilesSig = "";
let lastHealthSig = "";
let statusInFlight = false;
let dlnaInFlight = false;
let healthInFlight = false;

function haptic() {
  if (navigator.vibrate) {
    try { navigator.vibrate(12); } catch {}
  }
}

function showToast(msg, isError = false) {
  const el = $("#toast");
  el.textContent = msg;
  el.classList.toggle("error", isError);
  el.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 3400);
}

async function api(url, options = {}) {
  const timeoutMs = options.timeoutMs || 8000;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  const opts = {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    signal: controller.signal,
    ...options,
  };
  delete opts.timeoutMs;
  try {
    const res = await fetch(url, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.ok === false) {
      throw new Error(data.error || `Erro HTTP ${res.status}`);
    }
    return data;
  } catch (err) {
    if (err && err.name === "AbortError") {
      throw new Error("Tempo limite excedido ao comunicar com o servidor.");
    }
    throw err;
  } finally {
    clearTimeout(timer);
  }
}

function formatBytes(bytes) {
  if (!bytes) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  const i = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  return `${(bytes / 1024 ** i).toFixed(i === 0 ? 0 : 1)} ${units[i]}`;
}

function formatUptime(sec) {
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  return h > 0 ? `${h}h ${m}m` : m > 0 ? `${m}m ${s}s` : `${s}s`;
}

function parseHms(str) {
  const parts = String(str || "0:0:0").split(":").map((n) => parseInt(n, 10) || 0);
  if (parts.length !== 3) return 0;
  return parts[0] * 3600 + parts[1] * 60 + parts[2];
}

function categoryIcon(cat) {
  if (cat === "video") return "🎬";
  if (cat === "audio") return "🎵";
  if (cat === "image") return "🖼️";
  return "📄";
}

function renderProfiles(profiles, activeId) {
  const sig = JSON.stringify({ a: activeId, p: (profiles || []).map((x) => [x.id, x.name, x.ip]) });
  if (sig === lastProfilesSig) return;
  lastProfilesSig = sig;
  const bar = $("#profilesBar");
  bar.innerHTML = "";
  if (!profiles || !profiles.length) return;
  for (const p of profiles) {
    const chip = document.createElement("div");
    chip.className = "profile-chip" + (p.id === activeId ? " active" : "");
    const label = document.createElement("span");
    label.textContent = p.name || p.ip;
    chip.appendChild(label);
    chip.addEventListener("click", async () => {
      if (p.id === activeId) return;
      haptic();
      try {
        showToast(`A mudar para ${p.name || p.ip}...`);
        const res = await api("/api/profiles/select", { method: "POST", body: JSON.stringify({ id: p.id }) });
        updateStatusUI(res.tv, res.config, null);
        $("#detectResult").classList.add("hidden");
        showToast(`TV ativa: ${res.config.tv_name}`);
      } catch (err) {
        showToast(err.message, true);
      }
    });
    if (profiles.length > 1) {
      const del = document.createElement("button");
      del.className = "profile-del";
      del.textContent = "×";
      del.title = "Remover perfil";
      del.addEventListener("click", async (e) => {
        e.stopPropagation();
        if (!confirm(`Remover "${p.name || p.ip}" dos perfis?`)) return;
        try {
          const res = await api(`/api/profiles/${encodeURIComponent(p.id)}`, { method: "DELETE" });
          updateStatusUI(res.tv, res.config, null);
          showToast("Perfil removido.");
        } catch (err) {
          showToast(err.message, true);
        }
      });
      chip.appendChild(del);
    }
    bar.appendChild(chip);
  }
}

function updateStatusUI(tv, cfg, lastCast) {
  currentCaps = tv.capabilities || {};
  if (cfg) {
    $("#tvTitle").textContent = cfg.tv_name || "TV";
    $("#tvIpLabel").textContent = cfg.tv_ip;
    $("#tvProtoLabel").textContent = PROTO_LABELS[cfg.protocol] || cfg.protocol;
    const setIfIdle = (id, val) => {
      const el = $(id);
      if (el && document.activeElement !== el) el.value = val ?? "";
    };
    setIfIdle("#cfgIp", cfg.tv_ip);
    setIfIdle("#cfgMac", cfg.tv_mac);
    setIfIdle("#cfgDlna", cfg.dlna_url);
    setIfIdle("#cfgName", cfg.tv_name);
    setIfIdle("#cfgProtocol", cfg.protocol);
    setIfIdle("#cfgUser", cfg.username);
    const mobileUrl = `http://${cfg.lan_ip}:${cfg.port}`;
    $("#lanInfo").textContent = `Rede: ${mobileUrl}`;
    $("#mobileUrlHint").value = mobileUrl;
    renderProfiles(cfg.profiles, cfg.id);
  }

  $("#toastCard").classList.toggle("card-disabled", currentCaps.toast === false);
  $("#modePad").disabled = currentCaps.pointer === false;
  if (currentCaps.pointer === false && !$("#touchpadBox").classList.contains("hidden")) {
    setRemoteMode("dpad");
  }

  const badge = $("#statusBadge");
  const dot = $("#statusDot");
  const banner = $("#pairingBanner");
  badge.className = "badge";
  dot.className = "logo-dot";
  banner.classList.add("hidden");

  if (tv.connected) {
    badge.classList.add("badge-on");
    dot.classList.add("online");
    badge.textContent = "Ligado";
    $("#btnConnect").textContent = t("btn_reconnect");
  } else if (tv.status === "awaiting_pairing") {
    badge.classList.add("badge-wait");
    dot.classList.add("waiting");
    badge.textContent = "Aceite na TV";
    banner.classList.remove("hidden");
  } else if (tv.status === "connecting") {
    badge.classList.add("badge-wait");
    dot.classList.add("waiting");
    badge.textContent = "A ligar...";
  } else {
    badge.classList.add("badge-off");
    badge.textContent = tv.paired ? "Desconectado" : "Por emparelhar";
    $("#btnConnect").textContent = tv.paired ? t("btn_connect") : t("btn_pair");
  }

  if (lastCast && lastCast.title) {
    $("#dlnaNowTitle").textContent = lastCast.title;
  }
}

async function refreshStatus() {
  if (statusInFlight) return;
  statusInFlight = true;
  try {
    const data = await api("/api/status");
    updateStatusUI(data.tv, data.config, data.last_cast);
    if (data.tv.connected && data.tv.capabilities?.volume_read) {
      refreshVolumeSilent();
    }
  } catch {} finally {
    statusInFlight = false;
  }
}

async function refreshHealth() {
  if (healthInFlight) return;
  healthInFlight = true;
  try {
    const h = await api("/api/health");
    const sig = `${h.version}|${h.uptime_seconds}|${h.profiles_count}|${h.media_count}|${h.has_dlna}`;
    if (sig === lastHealthSig) return;
    lastHealthSig = sig;
    $("#healthBadge").textContent = `v${h.version}`;
    $("#healthStats").innerHTML = `
      <span class="health-pill">⏱ ${formatUptime(h.uptime_seconds)}</span>
      <span class="health-pill">🐍 Python ${h.python}</span>
      <span class="health-pill">📺 ${h.profiles_count} TV(s)</span>
      <span class="health-pill">🎬 ${h.media_count} mídia(s)</span>
      <span class="health-pill">${h.has_dlna ? "✅ DLNA" : "⚪ Sem DLNA"}</span>
    `;
  } catch {
    $("#healthStats").textContent = "Servidor indisponível.";
  } finally {
    healthInFlight = false;
  }
}

async function refreshVolumeSilent() {
  try {
    const res = await api("/api/tv/volume");
    const info = res.data || {};
    const vs = info.volumeStatus || {};
    const vol = typeof info.volume === "number" ? info.volume : typeof vs.volume === "number" ? vs.volume : null;
    const mute = typeof info.mute === "boolean" ? info.mute : typeof vs.muteStatus === "boolean" ? vs.muteStatus : false;
    if (vol !== null) {
      lastVolume = vol;
      $("#volumeSlider").value = vol;
      $("#volumeValue").textContent = mute ? `${vol}% (Mudo)` : `${vol}%`;
      muteState = mute;
      $("#btnMute").textContent = muteState ? t("btn_unmute") : t("btn_mute");
    }
  } catch {}
}


async function refreshDlnaStatus() {
  if (dlnaInFlight) return;
  dlnaInFlight = true;
  try {
    const res = await api("/api/dlna/status");
    const d = res.data || {};
    const state = d.state || "UNKNOWN";
    const badge = $("#dlnaStateBadge");
    badge.textContent = state === "UNAVAILABLE" ? "SEM DLNA" : state;
    badge.className = "badge " + (state === "PLAYING" ? "badge-on" : state === "PAUSED_PLAYBACK" ? "badge-wait" : "badge-off");
    $("#dlnaTime").textContent = `${d.rel_time || "0:00:00"} / ${d.duration || "0:00:00"}`;
    const cur = parseHms(d.rel_time);
    const dur = parseHms(d.duration);
    $("#dlnaBarFill").style.width = dur > 0 ? `${Math.min(100, (cur / dur) * 100)}%` : "0%";
  } catch {} finally {
    dlnaInFlight = false;
  }
}

function renderMediaList() {
  const list = $("#mediaList");
  const filtered = mediaFilter === "all" ? allMediaFiles : allMediaFiles.filter((f) => f.category === mediaFilter);
  if (!filtered.length) {
    list.innerHTML = `<p class="muted">${allMediaFiles.length ? "Nenhum ficheiro nesta categoria." : t("media_empty")}</p>`;
    return;
  }
  list.innerHTML = "";
  for (const f of filtered) {
    const thumbHtml = f.thumbnail
      ? `<img src="${f.thumbnail}" alt="" loading="lazy" decoding="async" />${f.duration ? `<span class="media-dur">${f.duration}</span>` : ""}`
      : `${categoryIcon(f.category)}${f.duration ? `<span class="media-dur">${f.duration}</span>` : ""}`;
    const row = document.createElement("div");
    row.className = "media-item";
    row.innerHTML = `
      <div class="media-meta">
        <div class="media-icon">${thumbHtml}</div>
        <div>
          <div class="media-name"></div>
          <div class="media-sub">${formatBytes(f.size)} · ${f.mime}</div>
        </div>
      </div>
      <div class="media-actions">
        <button class="btn btn-primary btn-sm" data-cast>${t("btn_cast")}</button>
        <a class="btn btn-ghost btn-sm" href="${f.url_path}" target="_blank" rel="noopener">Abrir</a>
        <button class="btn btn-danger btn-sm" data-del title="Remover">✕</button>
      </div>
    `;
    row.querySelector(".media-name").textContent = f.name;
    row.querySelector("[data-cast]").addEventListener("click", async () => {
      haptic();
      try {
        showToast(`A enviar "${f.name}" para a TV...`);
        await api("/api/dlna/cast-local", { method: "POST", body: JSON.stringify({ filename: f.name }) });
        $("#dlnaNowTitle").textContent = f.name;
        showToast(`A reproduzir na TV: ${f.name}`);
        setTimeout(refreshDlnaStatus, 800);
      } catch (err) {
        showToast(err.message, true);
      }
    });
    row.querySelector("[data-del]").addEventListener("click", async () => {
      if (!confirm(`Remover "${f.name}"?`)) return;
      try {
        await api(`/api/media/${encodeURIComponent(f.name)}`, { method: "DELETE" });
        showToast("Ficheiro removido.");
        loadMedia();
      } catch (err) {
        showToast(err.message, true);
      }
    });
    list.appendChild(row);
  }
}

async function loadMedia() {
  try {
    const data = await api("/api/media");
    $("#mediaDirLabel").textContent = data.media_dir || "media/";
    allMediaFiles = data.files || [];
    renderMediaList();
  } catch (err) {
    showToast(err.message, true);
  }
}

function uploadFile(file) {
  if (!file) return;
  const wrap = $("#uploadProgressWrap");
  const fill = $("#uploadProgressFill");
  const text = $("#uploadProgressText");
  wrap.classList.remove("hidden");
  fill.style.width = "0%";
  text.textContent = "0%";

  const xhr = new XMLHttpRequest();
  xhr.open("POST", "/api/media/upload", true);
  xhr.setRequestHeader("X-Filename", encodeURIComponent(file.name));
  xhr.upload.onprogress = (ev) => {
    if (ev.lengthComputable) {
      const pct = Math.round((ev.loaded / ev.total) * 100);
      fill.style.width = `${pct}%`;
      text.textContent = `${pct}%`;
    }
  };
  xhr.onload = () => {
    wrap.classList.add("hidden");
    try {
      const res = JSON.parse(xhr.responseText);
      if (xhr.status >= 200 && xhr.status < 300 && res.ok) {
        showToast(`Guardado: ${res.file.name}`);
        loadMedia();
      } else {
        showToast(res.error || "Falha no upload", true);
      }
    } catch {
      showToast("Erro ao ler resposta", true);
    }
  };
  xhr.onerror = () => {
    wrap.classList.add("hidden");
    showToast("Erro de rede no upload", true);
  };
  xhr.send(file);
}

async function loadApps() {
  const grid = $("#appsGrid");
  grid.innerHTML = `<p class="muted">A carregar apps da TV...</p>`;
  try {
    const res = await api("/api/tv/apps");
    if (!res.apps.length) {
      grid.innerHTML = `<p class="muted">Nenhuma app encontrada.</p>`;
      return;
    }
    grid.innerHTML = "";
    for (const app of res.apps) {
      const tile = document.createElement("button");
      tile.className = "app-tile";

      const iconBox = document.createElement("div");
      iconBox.className = "media-icon";
      iconBox.textContent = "📺";

      if (app.icon) {
        const img = document.createElement("img");
        img.src = app.icon;
        img.alt = app.title;
        img.loading = "lazy";
        img.decoding = "async";
        img.onerror = () => {
          tile.replaceChild(iconBox, img);
        };
        tile.appendChild(img);
      } else {
        tile.appendChild(iconBox);
      }

      const label = document.createElement("span");
      label.textContent = app.title;
      tile.appendChild(label);
      tile.addEventListener("click", async () => {
        haptic();
        try {
          await api("/api/tv/launch", { method: "POST", body: JSON.stringify({ appId: app.id }) });
          showToast(`A abrir ${app.title}...`);
        } catch (err) {
          showToast(err.message, true);
        }
      });
      grid.appendChild(tile);
    }
  } catch (err) {
    grid.innerHTML = `<p class="muted">${err.message}</p>`;
    showToast(err.message, true);
  }
}

async function loadInputs() {
  const box = $("#inputsList");
  box.innerHTML = `<p class="muted">A carregar entradas...</p>`;
  try {
    const res = await api("/api/tv/inputs");
    if (!res.inputs.length) {
      box.innerHTML = `<p class="muted">Nenhuma entrada encontrada.</p>`;
      return;
    }
    box.innerHTML = "";
    for (const inp of res.inputs) {
      const btn = document.createElement("button");
      btn.className = "btn " + (inp.connected ? "btn-primary" : "btn-ghost");
      btn.textContent = inp.connected ? `${inp.label} ●` : inp.label;
      btn.addEventListener("click", async () => {
        haptic();
        try {
          await api("/api/tv/input", { method: "POST", body: JSON.stringify({ inputId: inp.id }) });
          showToast(`Entrada alterada para ${inp.label}`);
        } catch (err) {
          showToast(err.message, true);
        }
      });
      box.appendChild(btn);
    }
  } catch (err) {
    box.innerHTML = `<p class="muted">${err.message}</p>`;
    showToast(err.message, true);
  }
}

// D-Pad vs Magic Remote Touchpad
function setRemoteMode(mode) {
  const isPad = mode === "pad";
  $("#modeDpad").classList.toggle("active", !isPad);
  $("#modePad").classList.toggle("active", isPad);
  $("#dpadBox").classList.toggle("hidden", isPad);
  $("#touchpadBox").classList.toggle("hidden", !isPad);
}
$("#modeDpad").addEventListener("click", () => setRemoteMode("dpad"));
$("#modePad").addEventListener("click", () => setRemoteMode("pad"));

let padDragging = false;
let padMoved = false;
let lastX = 0, lastY = 0;
let accDx = 0, accDy = 0;
let padTimer = null;

function flushPad() {
  padTimer = null;
  const dx = Math.round(accDx * 1.6);
  const dy = Math.round(accDy * 1.6);
  accDx = 0;
  accDy = 0;
  if (dx === 0 && dy === 0) return;
  api("/api/tv/pointer", { method: "POST", body: JSON.stringify({ action: "move", dx, dy }) }).catch(() => {});
}

const touchpad = $("#touchpadBox");
touchpad.addEventListener("pointerdown", (e) => {
  padDragging = true;
  padMoved = false;
  lastX = e.clientX;
  lastY = e.clientY;
  touchpad.setPointerCapture(e.pointerId);
});
touchpad.addEventListener("pointermove", (e) => {
  if (!padDragging) return;
  const dx = e.clientX - lastX;
  const dy = e.clientY - lastY;
  lastX = e.clientX;
  lastY = e.clientY;
  if (Math.abs(dx) + Math.abs(dy) > 1.5) padMoved = true;
  accDx += dx;
  accDy += dy;
  if (!padTimer) padTimer = setTimeout(flushPad, 35);
});
touchpad.addEventListener("pointercancel", () => { padDragging = false; });
touchpad.addEventListener("pointerup", () => {
  if (!padDragging) return;
  padDragging = false;
  if (!padMoved) {
    haptic();
    api("/api/tv/pointer", { method: "POST", body: JSON.stringify({ action: "click" }) }).catch((err) => showToast(err.message, true));
  }
});

// Media filter chips
$$("[data-filter]").forEach((chip) => {
  chip.addEventListener("click", () => {
    $$("[data-filter]").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    mediaFilter = chip.dataset.filter;
    renderMediaList();
  });
});

// Quick detect by IP
$("#btnQuickDetect").addEventListener("click", async () => {
  const ip = $("#quickIpInput").value.trim();
  if (!ip) return showToast("Digite o endereço IP da TV.", true);
  haptic();
  const note = $("#detectResult");
  note.className = "detect-note";
  note.textContent = `A analisar ${ip} (LG, Sharp, Samsung, Roku, Sony, Philips, DLNA)...`;
  note.classList.remove("hidden");
  try {
    const res = await api("/api/tv/detect", { method: "POST", body: JSON.stringify({ ip, save: true }) });
    const d = res.detected;
    note.className = "detect-note " + (d.supported ? "ok" : "warn");
    note.textContent = `${d.name} · ${PROTO_LABELS[d.protocol] || d.protocol}${d.dlna_url ? " + DLNA" : ""} — ${d.notes}`;
    updateStatusUI(res.tv, res.config, null);
    showToast(d.supported ? `Detetado: ${d.name}` : "Deteção concluída (verifique o aviso).");
  } catch (err) {
    note.className = "detect-note warn";
    note.textContent = err.message;
    showToast(err.message, true);
  }
});
$("#quickIpInput").addEventListener("keydown", (e) => {
  if (e.key === "Enter") $("#btnQuickDetect").click();
});

// Language selector
$("#langSelect").addEventListener("change", (e) => setLanguage(e.target.value));

// Tabs
$$(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    haptic();
    $$(".tab").forEach((t) => t.classList.remove("active"));
    $$(".panel").forEach((p) => p.classList.remove("active"));
    tab.classList.add("active");
    $(`#tab-${tab.dataset.tab}`).classList.add("active");
    if (tab.dataset.tab === "media") {
      loadMedia();
      refreshDlnaStatus();
    } else if (tab.dataset.tab === "settings") {
      refreshHealth();
    }
  });
});

// Topbar actions
$("#btnConnect").addEventListener("click", async () => {
  haptic();
  try {
    showToast("A ligar à TV...");
    const res = await api("/api/tv/connect", { method: "POST" });
    updateStatusUI(res.tv, null, null);
    if (res.tv.connected) {
      showToast("Ligado à TV!");
      if (res.tv.capabilities?.volume_read) refreshVolumeSilent();
    } else if (res.tv.status === "awaiting_pairing") {
      showToast("Aceite o pedido no ecrã da TV!");
    } else {
      showToast(res.tv.last_error || "Não foi possível ligar.", true);
    }
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnRetryStatus").addEventListener("click", refreshStatus);
$("#btnWake").addEventListener("click", async () => {
  haptic();
  try {
    const res = await api("/api/tv/wake", { method: "POST" });
    showToast(res.message || "Wake-on-LAN enviado!");
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnPowerOff").addEventListener("click", async () => {
  if (!confirm("Desligar a TV ativa agora?")) return;
  haptic();
  try {
    await api("/api/tv/power-off", { method: "POST" });
    showToast("Comando de desligar enviado.");
    setTimeout(refreshStatus, 1000);
  } catch (err) {
    showToast(err.message, true);
  }
});

// Remote buttons
async function sendBtn(name) {
  haptic();
  try {
    await api("/api/tv/button", { method: "POST", body: JSON.stringify({ button: name }) });
  } catch (err) {
    showToast(err.message, true);
  }
}
$$("[data-btn]").forEach((btn) => btn.addEventListener("click", () => sendBtn(btn.dataset.btn)));
$$("[data-media]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    haptic();
    try {
      await api("/api/tv/media-control", { method: "POST", body: JSON.stringify({ action: btn.dataset.media }) });
    } catch (err) {
      showToast(err.message, true);
    }
  });
});

// Volume
$("#volumeSlider").addEventListener("input", (e) => {
  $("#volumeValue").textContent = `${e.target.value}%`;
});
$("#volumeSlider").addEventListener("change", async (e) => {
  try {
    await api("/api/tv/volume", { method: "POST", body: JSON.stringify({ volume: Number(e.target.value) }) });
    lastVolume = Number(e.target.value);
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnVolUp").addEventListener("click", async () => {
  haptic();
  try {
    await api("/api/tv/volume", { method: "POST", body: JSON.stringify({ action: "up" }) });
    setTimeout(refreshVolumeSilent, 250);
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnVolDown").addEventListener("click", async () => {
  haptic();
  try {
    await api("/api/tv/volume", { method: "POST", body: JSON.stringify({ action: "down" }) });
    setTimeout(refreshVolumeSilent, 250);
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnMute").addEventListener("click", async () => {
  haptic();
  try {
    muteState = !muteState;
    await api("/api/tv/mute", { method: "POST", body: JSON.stringify({ mute: muteState }) });
    $("#btnMute").textContent = muteState ? t("btn_unmute") : t("btn_mute");
    $("#volumeValue").textContent = muteState ? `${lastVolume}% (Mudo)` : `${lastVolume}%`;
  } catch (err) {
    muteState = !muteState;
    showToast(err.message, true);
  }
});


// Desktop keyboard shortcuts (active only on Remote tab and outside inputs)
let spaceTogglePlay = false;
document.addEventListener("keydown", (e) => {
  const tag = (document.activeElement?.tagName || "").toUpperCase();
  if (["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;
  if (!$("#tab-remote").classList.contains("active")) return;

  const map = {
    ArrowUp: "UP",
    ArrowDown: "DOWN",
    ArrowLeft: "LEFT",
    ArrowRight: "RIGHT",
    Enter: "ENTER",
    Escape: "BACK",
    Backspace: "BACK",
    Home: "HOME",
  };
  if (map[e.key]) {
    e.preventDefault();
    sendBtn(map[e.key]);
  } else if (e.key.toLowerCase() === "m") {
    $("#btnMute").click();
  } else if (e.key === "+" || e.key === "=") {
    $("#btnVolUp").click();
  } else if (e.key === "-") {
    $("#btnVolDown").click();
  } else if (e.key === " ") {
    e.preventDefault();
    spaceTogglePlay = !spaceTogglePlay;
    api("/api/tv/media-control", { method: "POST", body: JSON.stringify({ action: spaceTogglePlay ? "pause" : "play" }) }).catch(() => {});
  }
});

// DLNA controls
$$("[data-dlna]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    haptic();
    try {
      await api("/api/dlna/control", { method: "POST", body: JSON.stringify({ action: btn.dataset.dlna }) });
      setTimeout(refreshDlnaStatus, 400);
    } catch (err) {
      showToast(err.message, true);
    }
  });
});
$("#btnSeek").addEventListener("click", async () => {
  const target = $("#seekInput").value.trim();
  try {
    await api("/api/dlna/control", { method: "POST", body: JSON.stringify({ action: "seek", target }) });
    showToast(`Saltou para ${target}`);
    setTimeout(refreshDlnaStatus, 400);
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnCastUrl").addEventListener("click", async () => {
  const url = $("#castUrlInput").value.trim();
  const title = $("#castTitleInput").value.trim();
  if (!url) return showToast("Indique um URL de mídia.", true);
  try {
    showToast("A transmitir URL para a TV...");
    await api("/api/dlna/cast-url", { method: "POST", body: JSON.stringify({ url, title }) });
    $("#dlnaNowTitle").textContent = title || url;
    showToast("A reproduzir URL na TV!");
    setTimeout(refreshDlnaStatus, 800);
  } catch (err) {
    showToast(err.message, true);
  }
});

// Download to Library (yt-dlp -> media/)
async function downloadToLibrary(mode) {
  const url = $("#ytUrlInput").value.trim();
  if (!url) return showToast(t("dl_empty"), true);
  haptic();
  try {
    showToast(t("dl_started"));
    await api("/api/media/download", { method: "POST", body: JSON.stringify({ url, mode }) });
    showToast(t("dl_done"));
    loadMedia();
  } catch (err) {
    showToast(err.message || t("dl_error"), true);
  }
}
$("#btnDlVideo").addEventListener("click", () => downloadToLibrary("video"));
$("#btnDlAudio").addEventListener("click", () => downloadToLibrary("audio"));

// Auto-cleanup media/ folder
$("#btnRunCleanup").addEventListener("click", async () => {
  const days = parseInt($("#cleanupDaysInput").value || "7", 10);
  haptic();
  try {
    const res = await api("/api/media/cleanup", { method: "POST", body: JSON.stringify({ days }) });
    showToast(t("cleaned", res.removed || 0));
    loadMedia();
  } catch (err) {
    showToast(err.message, true);
  }
});

// Upload
const dropzone = $("#dropzone");
const fileInput = $("#fileInput");
$("#btnPickFile").addEventListener("click", (e) => { e.stopPropagation(); fileInput.click(); });
dropzone.addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", () => { if (fileInput.files.length) uploadFile(fileInput.files[0]); fileInput.value = ""; });
["dragenter", "dragover"].forEach((ev) => dropzone.addEventListener(ev, (e) => { e.preventDefault(); dropzone.classList.add("dragover"); }));
["dragleave", "drop"].forEach((ev) => dropzone.addEventListener(ev, (e) => { e.preventDefault(); dropzone.classList.remove("dragover"); }));
dropzone.addEventListener("drop", (e) => { if (e.dataTransfer.files.length) uploadFile(e.dataTransfer.files[0]); });
$("#btnRefreshMedia").addEventListener("click", loadMedia);

// Apps & Browser
$("#btnLoadApps").addEventListener("click", loadApps);
$("#btnLoadInputs").addEventListener("click", loadInputs);
$("#btnOpenBrowser").addEventListener("click", async () => {
  const url = $("#browserUrlInput").value.trim();
  if (!url) return showToast("Indique um URL.", true);
  try {
    await api("/api/tv/open-url", { method: "POST", body: JSON.stringify({ url }) });
    showToast("Página aberta na TV.");
  } catch (err) {
    showToast(err.message, true);
  }
});

// Text, Toast, Copy URL
$("#btnSendText").addEventListener("click", async () => {
  const text = $("#tvTextInput").value;
  if (!text) return;
  try {
    await api("/api/tv/text", { method: "POST", body: JSON.stringify({ action: "insert", text }) });
    showToast("Texto enviado.");
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnSendEnter").addEventListener("click", () => api("/api/tv/text", { method: "POST", body: JSON.stringify({ action: "enter" }) }).catch((e) => showToast(e.message, true)));
$("#btnSendDelete").addEventListener("click", () => api("/api/tv/text", { method: "POST", body: JSON.stringify({ action: "delete", count: 1 }) }).catch((e) => showToast(e.message, true)));
$("#btnSendToast").addEventListener("click", async () => {
  const message = $("#toastMsgInput").value.trim();
  if (!message) return showToast("Escreva uma mensagem.", true);
  try {
    await api("/api/tv/toast", { method: "POST", body: JSON.stringify({ message }) });
    showToast("Notificação enviada!");
  } catch (err) {
    showToast(err.message, true);
  }
});
$("#btnCopyMobileUrl").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("#mobileUrlHint").value);
    showToast("Link copiado!");
  } catch {
    $("#mobileUrlHint").select();
    showToast("Selecione e copie o link.");
  }
});

// Config & Discovery
$("#btnSaveConfig").addEventListener("click", async () => {
  try {
    const res = await api("/api/config", {
      method: "POST",
      body: JSON.stringify({
        tv_ip: $("#cfgIp").value.trim(),
        protocol: $("#cfgProtocol").value,
        tv_mac: $("#cfgMac").value.trim(),
        dlna_url: $("#cfgDlna").value.trim(),
        tv_name: $("#cfgName").value.trim(),
        username: $("#cfgUser").value.trim(),
        password: $("#cfgPass").value,
      }),
    });
    $("#cfgPass").value = "";
    updateStatusUI(res.tv, res.config, null);
    showToast("Configuração guardada.");
  } catch (err) {
    showToast(err.message, true);
  }
});

$("#btnDiscover").addEventListener("click", async () => {
  const box = $("#discoverResults");
  box.classList.remove("hidden");
  box.innerHTML = `<p class="muted">A procurar TVs LG / DLNA na rede Wi-Fi...</p>`;
  try {
    const res = await api("/api/tv/discover");
    if (!res.devices.length) {
      box.innerHTML = `<p class="muted">Nenhum dispositivo DLNA/LG encontrado.</p>`;
      return;
    }
    box.innerHTML = "";
    for (const d of res.devices) {
      const item = document.createElement("div");
      item.className = "media-item";
      item.innerHTML = `
        <div>
          <div class="media-name"></div>
          <div class="media-sub">${d.ip} · ${d.modelName || d.server || ""}</div>
        </div>
        <button class="btn btn-primary btn-sm">Detetar</button>
      `;
      item.querySelector(".media-name").textContent = d.friendlyName || d.ip;
      item.querySelector("button").addEventListener("click", () => {
        $("#quickIpInput").value = d.ip;
        $("#btnQuickDetect").click();
      });
      box.appendChild(item);
    }
  } catch (err) {
    box.innerHTML = `<p class="muted">${err.message}</p>`;
  }
});

// PWA Service Worker & Install button
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => {});
}
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  deferredInstallPrompt = e;
  $("#btnInstallApp").classList.remove("hidden");
});
$("#btnInstallApp").addEventListener("click", async () => {
  if (!deferredInstallPrompt) return;
  deferredInstallPrompt.prompt();
  await deferredInstallPrompt.userChoice;
  deferredInstallPrompt = null;
  $("#btnInstallApp").classList.add("hidden");
});

// Initial load & polling
setLanguage(currentLang);
refreshStatus();
loadMedia();
refreshHealth();
// Smart polling: pause when tab/screen is hidden to save battery and network
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) {
    refreshStatus();
    if ($("#tab-media").classList.contains("active")) refreshDlnaStatus();
    if ($("#tab-settings").classList.contains("active")) refreshHealth();
  }
});

setInterval(() => {
  if (!document.hidden) refreshStatus();
}, 4000);

setInterval(() => {
  if (document.hidden) return;
  if ($("#tab-media").classList.contains("active")) refreshDlnaStatus();
  if ($("#tab-settings").classList.contains("active")) refreshHealth();
}, 2500);


// --- Auto-descoberta por Wi-Fi ao abrir (se não estiver ligado) ---
let autoDiscoverAttempted = false;

async function autoDiscoverWifiIfNeeded(tv) {
  if (autoDiscoverAttempted || (tv && tv.connected)) return;
  autoDiscoverAttempted = true;
  const note = $("#detectResult");
  try {
    const res = await api("/api/tv/discover");
    if (res.devices && res.devices.length > 0) {
      const box = $("#discoverResults");
      if (box) {
        box.classList.remove("hidden");
        box.innerHTML = "";
        for (const d of res.devices) {
          const item = document.createElement("div");
          item.className = "media-item";
          item.innerHTML = `
            <div>
              <div class="media-name"></div>
              <div class="media-sub">${d.ip} · ${d.modelName || d.server || ""}</div>
            </div>
            <button class="btn btn-primary btn-sm">Ligar</button>
          `;
          item.querySelector(".media-name").textContent = d.friendlyName || d.ip;
          item.querySelector("button").addEventListener("click", () => {
            $("#quickIpInput").value = d.ip;
            $("#btnQuickDetect").click();
          });
          box.appendChild(item);
        }
      }
      if (note) {
        note.className = "detect-note ok";
        note.textContent = `Wi-Fi: ${res.devices.length} TV(s) encontrada(s) na rede. Escolha uma na lista ou clique em Detetar & Ligar.`;
        note.classList.remove("hidden");
      }
      showToast(`${res.devices.length} TV(s) detetada(s) no Wi-Fi!`);
    }
  } catch {}
}

// --- Pasta Local no Dispositivo (File System Access API + IndexedDB) ---
const DB_NAME = "tv_remote_fs";
const STORE_NAME = "handles";
let localDirHandle = null;

function openFsDb() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE_NAME);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function saveDirHandle(handle) {
  const db = await openFsDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, "readwrite");
    tx.objectStore(STORE_NAME).put(handle, "mediaDir");
    tx.oncomplete = resolve;
    tx.onerror = () => reject(tx.error);
  });
}

async function loadDirHandle() {
  try {
    const db = await openFsDb();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, "readonly");
      const req = tx.objectStore(STORE_NAME).get("mediaDir");
      req.onsuccess = () => resolve(req.result || null);
      req.onerror = () => reject(req.error);
    });
  } catch {
    return null;
  }
}

async function clearDirHandle() {
  localDirHandle = null;
  try {
    const db = await openFsDb();
    await new Promise((resolve) => {
      const tx = db.transaction(STORE_NAME, "readwrite");
      tx.objectStore(STORE_NAME).delete("mediaDir");
      tx.oncomplete = resolve;
    });
  } catch {}
  updateLocalDirUI();
}

function updateLocalDirUI() {
  const badge = $("#localFolderBadge");
  const clearBtn = $("#btnClearLocalDir");
  const list = $("#localDirFiles");
  if (!badge || !clearBtn || !list) return;
  if (!("showDirectoryPicker" in window)) {
    badge.className = "badge badge-off";
    badge.textContent = "Não suportado neste navegador";
    clearBtn.classList.add("hidden");
    return;
  }
  if (localDirHandle) {
    badge.className = "badge badge-on";
    badge.textContent = localDirHandle.name;
    clearBtn.classList.remove("hidden");
  } else {
    badge.className = "badge badge-off";
    badge.textContent = "Não selecionada";
    clearBtn.classList.add("hidden");
    list.innerHTML = "";
  }
}

async function renderLocalDirFiles() {
  const list = $("#localDirFiles");
  if (!list || !localDirHandle) return;
  try {
    const perm = await localDirHandle.queryPermission({ mode: "read" });
    if (perm !== "granted") {
      list.innerHTML = `<p class="muted">Toque em "Escolher pasta local" para autorizar a leitura de <strong>${localDirHandle.name}</strong>.</p>`;
      return;
    }
    const items = [];
    for await (const entry of localDirHandle.values()) {
      if (entry.kind === "file" && /\.(mp4|mkv|webm|avi|ts|mp3|wav|flac|m4a|jpg|jpeg|png|gif|webp)$/i.test(entry.name)) {
        items.push(entry);
      }
    }
    if (!items.length) {
      list.innerHTML = `<p class="muted">Nenhum ficheiro de mídia encontrado na pasta local.</p>`;
      return;
    }
    list.innerHTML = "";
    for (const entry of items.slice(0, 50)) {
      const file = await entry.getFile();
      const row = document.createElement("div");
      row.className = "media-item";
      row.innerHTML = `
        <div class="media-meta">
          <div class="media-icon">📁</div>
          <div>
            <div class="media-name"></div>
            <div class="media-sub">${formatBytes(file.size)} · Local</div>
          </div>
        </div>
        <div class="media-actions">
          <button class="btn btn-primary btn-sm" data-send>Enviar &amp; Transmitir</button>
        </div>
      `;
      row.querySelector(".media-name").textContent = file.name;
      row.querySelector("[data-send]").addEventListener("click", () => {
        haptic();
        uploadFile(file);
        showToast(`A enviar "${file.name}" do dispositivo...`);
      });
      list.appendChild(row);
    }
  } catch (err) {
    list.innerHTML = `<p class="muted">Não foi possível ler a pasta: ${err.message}</p>`;
  }
}

const btnPickLocalDir = $("#btnPickLocalDir");
if (btnPickLocalDir) {
  btnPickLocalDir.addEventListener("click", async () => {
    if (!("showDirectoryPicker" in window)) {
      return showToast("Use o Chrome/Edge ou o botão 'Escolher ficheiro' neste dispositivo.", true);
    }
    try {
      const handle = await window.showDirectoryPicker({ mode: "readwrite" });
      localDirHandle = handle;
      await saveDirHandle(handle);
      updateLocalDirUI();
      await renderLocalDirFiles();
      showToast(`Pasta local ativa: ${handle.name}`);
    } catch (err) {
      if (err && err.name !== "AbortError") showToast(err.message, true);
    }
  });
}

const btnClearLocalDir = $("#btnClearLocalDir");
if (btnClearLocalDir) {
  btnClearLocalDir.addEventListener("click", clearDirHandle);
}

// Restaura pasta local guardada ao abrir e dispara auto-descoberta Wi-Fi se não estiver ligado
(async () => {
  localDirHandle = await loadDirHandle();
  updateLocalDirUI();
  if (localDirHandle) renderLocalDirFiles();
})();

// Hook na primeira atualização de estado para disparar auto-descoberta Wi-Fi
const _origRefreshStatus = refreshStatus;
refreshStatus = async function() {
  await _origRefreshStatus();
  const badge = $("#statusBadge");
  if (!autoDiscoverAttempted && badge && !badge.classList.contains("badge-on")) {
    autoDiscoverWifiIfNeeded({ connected: false });
  }
};


// --- Seletor de Cor do Tema (salvo no localStorage) ---
function applyThemeColor(hex) {
  if (!hex || !/^#[0-9a-fA-F]{6}$/.test(hex)) return;
  const color = hex.toLowerCase();
  const root = document.documentElement;
  root.style.setProperty("--accent", color);
  root.style.setProperty("--accent-hover", color);
  root.style.setProperty("--primary", color);
  localStorage.setItem("app_accent_color", color);
  const metaTheme = document.querySelector('meta[name="theme-color"]');
  if (metaTheme) metaTheme.setAttribute("content", color);
  const label = $("#themeColorLabel");
  if (label) label.textContent = color;
  const picker = $("#customColorPicker");
  if (picker && picker.value.toLowerCase() !== color) picker.value = color;
  $$(".theme-swatch").forEach((btn) => {
    btn.classList.toggle("active", (btn.dataset.color || "").toLowerCase() === color);
  });
}

document.addEventListener("click", (e) => {
  const btn = e.target.closest(".theme-swatch");
  if (!btn) return;
  haptic();
  applyThemeColor(btn.dataset.color);
});

document.addEventListener("input", (e) => {
  if (e.target && e.target.id === "customColorPicker") {
    applyThemeColor(e.target.value);
  }
});

applyThemeColor(localStorage.getItem("app_accent_color") || "#e11d48");
