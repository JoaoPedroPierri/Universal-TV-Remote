"""Local universal TV remote & DLNA media server v3.0 (pure Python stdlib + optional ffmpeg/yt-dlp/Pillow)."""

from __future__ import annotations

import argparse
import html
import json
import os
import platform
import re
import shutil
import socket
import struct
import subprocess
import threading
import time
import urllib.parse
import uuid
import zlib
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from dlna_client import DLNAClient, discover_lg_devices, guess_mime, media_category
from tv_drivers import BaseTVDriver, create_driver, detect_tv
from webos_client import send_wol
from screen_cast import ScreenCastManager


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
MEDIA_DIR = BASE_DIR / "media"
CONFIG_PATH = BASE_DIR / "tv_config.json"
STATE_PATH = BASE_DIR / "playback_state.json"
STARTED_AT = time.time()
QUIET_MODE = False

DEFAULT_LG_PROFILE: dict[str, Any] = {
    "id": "default-tv",
    "name": "Minha TV",
    "brand": "LG",
    "model": "",
    "protocol": "lg_webos",
    "ip": "192.168.1.100",
    "mac": "",
    "dlna_url": "",
    "client_key": "",
    "token": "",
    "username": "",
    "password": "",
}


def log(msg: str) -> None:
    if not QUIET_MODE:
        ts = datetime.now().strftime("%H:%M:%S")
        print(f"[{ts}] {msg}", flush=True)


def has_tool(name: str) -> bool:
    return shutil.which(name) is not None


def load_config() -> dict[str, Any]:
    if CONFIG_PATH.exists():
        try:
            saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                if "profiles" in saved and isinstance(saved["profiles"], list) and saved["profiles"]:
                    saved.setdefault("port", 8765)
                    saved.setdefault("active_id", saved["profiles"][0]["id"])
                    return saved
                migrated_profile = dict(DEFAULT_LG_PROFILE)
                migrated_profile["ip"] = saved.get("tv_ip", migrated_profile["ip"])
                migrated_profile["mac"] = saved.get("tv_mac", migrated_profile["mac"])
                migrated_profile["name"] = saved.get("tv_name", migrated_profile["name"])
                migrated_profile["model"] = saved.get("tv_model", migrated_profile["model"])
                migrated_profile["dlna_url"] = saved.get("dlna_url", migrated_profile["dlna_url"])
                migrated_profile["client_key"] = saved.get("client_key", "")
                cfg = {
                    "port": int(saved.get("port", 8765)),
                    "active_id": migrated_profile["id"],
                    "profiles": [migrated_profile],
                }
                save_config(cfg)
                return cfg
        except Exception as exc:
            log(f"Aviso: falha ao ler tv_config.json ({exc}); a usar valores padrão.")

    cfg = {
        "port": 8765,
        "active_id": DEFAULT_LG_PROFILE["id"],
        "profiles": [dict(DEFAULT_LG_PROFILE)],
    }
    save_config(cfg)
    return cfg


def save_config(cfg: dict[str, Any]) -> None:
    tmp = CONFIG_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(CONFIG_PATH)


def load_playback_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        try:
            data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("resume", {})
                data.setdefault("history", [])
                return data
        except Exception:
            pass
    return {"resume": {}, "history": []}


def save_playback_state(data: dict[str, Any]) -> None:
    try:
        tmp = STATE_PATH.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(STATE_PATH)
    except Exception:
        pass


def get_local_ip_for(target_ip: str) -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect((target_ip or "192.168.1.1", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def sanitize_filename(name: str) -> str:
    name = os.path.basename(urllib.parse.unquote(name))
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    return name or "media_file"


def unique_media_path(filename: str) -> Path:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    safe = sanitize_filename(filename)
    candidate = MEDIA_DIR / safe
    if not candidate.exists():
        return candidate
    stem, suffix = candidate.stem, candidate.suffix
    counter = 1
    while True:
        alt = MEDIA_DIR / f"{stem}_{counter}{suffix}"
        if not alt.exists():
            return alt
        counter += 1


def parse_hms(s: str) -> int:
    parts = [int(p) if p.isdigit() else 0 for p in str(s or "0:0:0").split(":")]
    if len(parts) != 3:
        return 0
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def format_hms(seconds: int) -> str:
    seconds = max(0, int(seconds))
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"



def find_ip_by_mac(target_mac: str) -> str | None:
    """Procura o IP atual de uma TV pelo endereço MAC na tabela ARP local (Windows/Linux)."""
    if not target_mac:
        return None
    norm = target_mac.strip().lower().replace("-", ":")
    try:
        out = subprocess.check_output("arp -a", shell=True, text=True, timeout=2)
        for line in out.splitlines():
            line_norm = line.lower().replace("-", ":")
            if norm in line_norm:
                m = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", line)
                if m:
                    return m.group(1)
    except Exception:
        pass
    return None


def check_tv_reachable(ip: str, dlna_url: str = "", timeout: float = 1.2) -> bool:
    if not ip:
        return False
    # Try DLNA port first if present
    ports: list[int] = []
    if dlna_url:
        try:
            u = urllib.parse.urlparse(dlna_url)
            if u.port:
                ports.append(u.port)
        except Exception:
            pass
    for p in (80, 3000, 3001, 8001, 8002, 8060, 1925):
        if p not in ports:
            ports.append(p)
    for port in ports[:4]:
        try:
            with socket.create_connection((ip, port), timeout=timeout):
                return True
        except OSError:
            continue
    return False


def _generate_alert_png(text: str, out_path: Path, bg_hex: str = "#0f172a", fg_hex: str = "#f8fafc") -> bool:
    """Generate a 1280x720 PNG visual alert for DLNA-only TVs. Uses Pillow if available, else minimal PNG."""
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
        img = Image.new("RGB", (1280, 720), bg_hex)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((60, 60, 1220, 660), radius=36, fill="#1e293b", outline="#e11d48", width=6)
        font_large = None
        for fp in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
        ):
            if os.path.exists(fp):
                font_large = ImageFont.truetype(fp, 56)
                break
        if font_large is None:
            font_large = ImageFont.load_default()
        # Word wrap
        words = text.split()
        lines: list[str] = []
        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            if len(test) <= 28:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        total_h = len(lines) * 76
        y = (720 - total_h) // 2
        for line in lines[:7]:
            bbox = draw.textbbox((0, 0), line, font=font_large)
            tw = bbox[2] - bbox[0]
            draw.text(((1280 - tw) // 2, y), line, fill=fg_hex, font=font_large)
            y += 76
        img.save(out_path, "PNG")
        return True
    except Exception:
        # Pure-stdlib solid 640x360 PNG fallback
        def chunk(ctype: bytes, data: bytes) -> bytes:
            return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
        w, h = 640, 360
        raw = b"".join(b"\x00" + (b"\x0f\x17\x2a" * w) for _ in range(h))
        png = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6))
            + chunk(b"IEND", b"")
        )
        out_path.write_bytes(png)
        return False


def _public_profile(p: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": p.get("id", ""),
        "name": p.get("name", p.get("ip", "TV")),
        "brand": p.get("brand", ""),
        "model": p.get("model", ""),
        "protocol": p.get("protocol", "unknown"),
        "ip": p.get("ip", ""),
        "mac": p.get("mac", ""),
        "dlna_url": p.get("dlna_url", ""),
        "paired": bool(p.get("client_key") or p.get("token")),
        "username": p.get("username", ""),
        "has_password": bool(p.get("password")),
    }


class AppState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.config = load_config()
        self.playback_state = load_playback_state()
        MEDIA_DIR.mkdir(parents=True, exist_ok=True)
        self.active_profile = self._find_profile(self.config["active_id"]) or self.config["profiles"][0]
        self.config["active_id"] = self.active_profile["id"]
        self.tv: BaseTVDriver = create_driver(self.active_profile, self._on_profile_secret_update)
        self.dlna = DLNAClient(self.active_profile.get("dlna_url", ""))
        self.last_cast: dict[str, Any] | None = None

        # Playlist & Sleep timer
        self.playlist: list[dict[str, Any]] = []
        self.playlist_index: int = -1
        self.playlist_auto: bool = True
        self.playlist_was_playing: bool = False
        self.sleep_deadline: float | None = None

        # Background monitor thread (sleep timer + playlist auto-advance + resume tracker)
        self._stop_bg = False
        self._bg_thread = threading.Thread(target=self._background_loop, daemon=True)
        self._bg_thread.start()

    def _background_loop(self) -> None:
        while not self._stop_bg:
            time.sleep(2.5)
            # 1. Sleep timer
            with self.lock:
                deadline = self.sleep_deadline
            if deadline is not None and time.time() >= deadline:
                with self.lock:
                    self.sleep_deadline = None
                log("Sleep timer terminado — a parar reprodução DLNA.")
                try:
                    self.dlna.stop()
                except Exception:
                    pass
                SCREENCAST.stop()

            # 2. Resume tracking + Playlist auto-advance
            if self.active_profile.get("dlna_url"):
                try:
                    st = self.dlna.get_status()
                    state_str = str(st.get("state") or "")
                    rel_sec = parse_hms(st.get("rel_time", "0:0:0"))
                    dur_sec = parse_hms(st.get("duration", "0:0:0"))

                    with self.lock:
                        lc = self.last_cast
                        if lc and lc.get("source") == "local" and lc.get("title") and rel_sec > 5:
                            key = lc["title"]
                            self.playback_state["resume"][key] = {
                                "time": st.get("rel_time", "0:0:0"),
                                "seconds": rel_sec,
                                "duration": st.get("duration", "0:0:0"),
                                "updated_at": time.time(),
                            }
                            if rel_sec % 10 < 3:
                                save_playback_state(self.playback_state)

                        if state_str == "PLAYING":
                            self.playlist_was_playing = True
                        elif (
                            state_str == "STOPPED"
                            and self.playlist_was_playing
                            and self.playlist_auto
                            and self.playlist
                            and self.playlist_index + 1 < len(self.playlist)
                        ):
                            self.playlist_was_playing = False
                            self._play_playlist_index_locked(self.playlist_index + 1)
                except Exception:
                    pass

    def _play_playlist_index_locked(self, idx: int) -> dict[str, Any]:
        if idx < 0 or idx >= len(self.playlist):
            raise ValueError("Índice da playlist inválido.")
        item = self.playlist[idx]
        self.playlist_index = idx
        self.playlist_was_playing = False
        lan_ip = get_local_ip_for(self.active_profile.get("ip", "192.168.1.1"))
        port = self.config.get("port", 8765)
        if item.get("source") == "local":
            filename = item["filename"]
            target = (MEDIA_DIR / filename).resolve()
            url = f"http://{lan_ip}:{port}/media/{urllib.parse.quote(target.name)}"
            mime = guess_mime(target.name)
            title = item.get("title") or target.name
            res = self.dlna.cast_url(url, title=title, mime=mime)
            self.last_cast = {"title": target.name, "url": url, "mime": mime, "source": "local"}
            return res
        else:
            url = item["url"]
            title = item.get("title") or "Stream"
            mime = item.get("mime") or guess_mime(url)
            res = self.dlna.cast_url(url, title=title, mime=mime)
            self.last_cast = {"title": title, "url": url, "mime": mime, "source": "url"}
            return res

    def add_history(self, title: str, url: str, source: str) -> None:
        with self.lock:
            hist = self.playback_state.setdefault("history", [])
            hist = [h for h in hist if h.get("url") != url]
            hist.insert(0, {"title": title, "url": url, "source": source, "ts": time.time()})
            self.playback_state["history"] = hist[:20]
            save_playback_state(self.playback_state)

    def _find_profile(self, pid: str) -> dict[str, Any] | None:
        for p in self.config["profiles"]:
            if p.get("id") == pid:
                return p
        return None

    def _on_profile_secret_update(self, updates: dict[str, Any]) -> None:
        with self.lock:
            self.active_profile.update(updates)
            save_config(self.config)
            log(f"Credencial atualizada para '{self.active_profile.get('name')}'.")

    def _activate_profile(self, profile: dict[str, Any]) -> None:
        old_tv = self.tv
        self.active_profile = profile
        self.config["active_id"] = profile["id"]
        save_config(self.config)
        try:
            old_tv.disconnect()
        except Exception:
            pass
        self.tv = create_driver(profile, self._on_profile_secret_update)
        self.dlna = DLNAClient(profile.get("dlna_url", ""))

    def select_profile(self, pid: str) -> dict[str, Any]:
        with self.lock:
            profile = self._find_profile(pid)
            if not profile:
                raise ValueError("Perfil de TV não encontrado.")
            self._activate_profile(profile)
            log(f"Perfil ativo alterado para: {profile.get('name')} ({profile.get('ip')})")
            return _public_profile(profile)

    def delete_profile(self, pid: str) -> None:
        with self.lock:
            if len(self.config["profiles"]) <= 1:
                raise ValueError("Mantenha pelo menos uma TV guardada.")
            before = len(self.config["profiles"])
            self.config["profiles"] = [p for p in self.config["profiles"] if p.get("id") != pid]
            if len(self.config["profiles"]) == before:
                raise ValueError("Perfil não encontrado.")
            if self.active_profile.get("id") == pid:
                self._activate_profile(self.config["profiles"][0])
            else:
                save_config(self.config)
            log(f"Perfil removido: {pid}")

    def upsert_detected_profile(self, detected: dict[str, Any]) -> dict[str, Any]:
        ip = detected["ip"]
        with self.lock:
            existing = next((p for p in self.config["profiles"] if p.get("ip") == ip), None)
            if existing:
                existing["protocol"] = detected.get("protocol", existing.get("protocol", "unknown"))
                if detected.get("brand") and detected["brand"] != "unknown":
                    existing["brand"] = detected["brand"]
                if detected.get("model"):
                    existing["model"] = detected["model"]
                if detected.get("mac"):
                    existing["mac"] = detected["mac"]
                if detected.get("dlna_url"):
                    existing["dlna_url"] = detected["dlna_url"]
                if not existing.get("name") or existing["name"].startswith("TV ("):
                    existing["name"] = detected.get("name", existing["name"])
                profile = existing
            else:
                profile = {
                    "id": f"tv-{uuid.uuid4().hex[:8]}",
                    "name": detected.get("name") or f"TV ({ip})",
                    "brand": detected.get("brand", ""),
                    "model": detected.get("model", ""),
                    "protocol": detected.get("protocol", "unknown"),
                    "ip": ip,
                    "mac": detected.get("mac", ""),
                    "dlna_url": detected.get("dlna_url", ""),
                    "client_key": "",
                    "token": "",
                    "username": "",
                    "password": "",
                }
                self.config["profiles"].append(profile)
            self._activate_profile(profile)
            log(f"Detetada {profile['name']} ({profile['protocol']}) em {ip}")
            return _public_profile(profile)

    def update_active_config(self, updates: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            p = self.active_profile
            mapping = {
                "tv_ip": "ip",
                "ip": "ip",
                "tv_mac": "mac",
                "mac": "mac",
                "tv_name": "name",
                "name": "name",
                "tv_model": "model",
                "model": "model",
                "dlna_url": "dlna_url",
                "protocol": "protocol",
                "brand": "brand",
                "username": "username",
                "password": "password",
            }
            need_rebuild = False
            for src, dst in mapping.items():
                if src in updates and isinstance(updates[src], str):
                    val = updates[src].strip()
                    if dst == "password" and val == "":
                        continue
                    if dst in ("ip", "protocol") and p.get(dst) != val:
                        need_rebuild = True
                    p[dst] = val
            save_config(self.config)
            self.dlna.set_description_url(p.get("dlna_url", ""))
            if need_rebuild:
                self._activate_profile(p)
            return _public_profile(p)

    def public_config(self) -> dict[str, Any]:
        with self.lock:
            p = self.active_profile
            return {
                "id": p.get("id", ""),
                "tv_ip": p.get("ip", ""),
                "tv_mac": p.get("mac", ""),
                "tv_name": p.get("name", "TV"),
                "tv_model": p.get("model", ""),
                "brand": p.get("brand", ""),
                "protocol": p.get("protocol", "unknown"),
                "dlna_url": p.get("dlna_url", ""),
                "dlna_only": bool(p.get("dlna_url")) and p.get("protocol", "unknown") in ("unknown", "dlna_only"),
                "username": p.get("username", ""),
                "has_password": bool(p.get("password")),
                "paired": bool(p.get("client_key") or p.get("token")),
                "port": self.config.get("port", 8765),
                "lan_ip": get_local_ip_for(p.get("ip", "192.168.1.1")),
                "profiles": [_public_profile(x) for x in self.config["profiles"]],
            }

    def list_media(self) -> list[dict[str, Any]]:
        MEDIA_DIR.mkdir(parents=True, exist_ok=True)
        items: list[dict[str, Any]] = []
        resume_map = self.playback_state.get("resume", {})
        for path in MEDIA_DIR.iterdir():
            if not path.is_file() or path.name.startswith("."):
                continue
            stat = path.stat()
            mime = guess_mime(path.name)
            ext = path.suffix.lower()
            is_sub = ext in (".srt", ".vtt", ".ass")
            items.append(
                {
                    "name": path.name,
                    "size": stat.st_size,
                    "mtime": stat.st_mtime,
                    "mime": "text/plain; charset=utf-8" if is_sub else mime,
                    "category": "subtitle" if is_sub else media_category(mime),
                    "url_path": f"/media/{urllib.parse.quote(path.name)}",
                    "resume": resume_map.get(path.name),
                }
            )
        items.sort(key=lambda x: x["mtime"], reverse=True)
        return items


STATE = AppState()
SCREENCAST = ScreenCastManager()


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


class TVRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "UniversalTVServer/3.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        msg = format % args
        if any(p in msg for p in ("/api/dlna/status", "/api/status", "/api/tv/volume", "/api/tv/pointer", "/api/health", "/api/tv/ping", "/api/sleep/status", "/api/playlist")):
            return
        log(f"{self.address_string()} {msg}")

    def _add_security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")

    def _send_json(self, data: Any, status: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self._add_security_headers()
        self.end_headers()
        self.wfile.write(raw)

    def _send_error_json(self, message: str, status: int = 400) -> None:
        self._send_json({"ok": False, "error": message}, status=status)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        if length > 2 * 1024 * 1024:
            raise ValueError("Payload JSON demasiado grande.")
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        return data if isinstance(data, dict) else {}

    def _serve_file(self, path: Path, mime: str, dlna_headers: bool = False, head_only: bool = False, no_cache: bool = False) -> None:
        if not path.is_file():
            self._send_error_json("Ficheiro não encontrado", status=404)
            return

        file_size = path.stat().st_size
        start = 0
        end = file_size - 1
        status = HTTPStatus.OK

        range_header = self.headers.get("Range")
        if range_header and file_size > 0:
            match = re.match(r"bytes=(\d*)-(\d*)", range_header.strip())
            if match:
                s_str, e_str = match.groups()
                if s_str and e_str:
                    start, end = int(s_str), min(int(e_str), file_size - 1)
                elif s_str:
                    start, end = int(s_str), file_size - 1
                elif e_str:
                    start, end = max(0, file_size - int(e_str)), file_size - 1

                if start >= file_size or start > end:
                    self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                status = HTTPStatus.PARTIAL_CONTENT

        content_length = (end - start + 1) if file_size > 0 else 0
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(content_length))
        self._add_security_headers()
        if no_cache:
            self.send_header("Cache-Control", "no-cache")
        if status == HTTPStatus.PARTIAL_CONTENT:
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        if dlna_headers:
            cat = media_category(mime)
            mode = "Interactive" if cat == "image" else "Streaming"
            features = (
                "DLNA.ORG_OP=00;DLNA.ORG_FLAGS=00D00000000000000000000000000000"
                if cat == "image"
                else "DLNA.ORG_OP=01;DLNA.ORG_FLAGS=01700000000000000000000000000000"
            )
            self.send_header("transferMode.dlna.org", mode)
            self.send_header("contentFeatures.dlna.org", features)
            self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        if head_only or content_length == 0:
            return

        remaining = content_length
        chunk_size = 64 * 1024
        try:
            with path.open("rb") as fh:
                fh.seek(start)
                while remaining > 0:
                    chunk = fh.read(min(chunk_size, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def _safe_media_path(self, raw_name: str) -> Path | None:
        name = urllib.parse.unquote(raw_name)
        candidate = (MEDIA_DIR / name).resolve()
        try:
            candidate.relative_to(MEDIA_DIR.resolve())
        except ValueError:
            return None
        return candidate

    def do_HEAD(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/media/"):
            target = self._safe_media_path(parsed.path[len("/media/") :])
            if target is None:
                self.send_error(403)
                return
            self._serve_file(target, guess_mime(target.name), dlna_headers=True, head_only=True)
            return
        self.send_error(404)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path

        if route.startswith("/media/"):
            target = self._safe_media_path(route[len("/media/") :])
            if target is None:
                self._send_error_json("Caminho inválido", 403)
                return
            self._serve_file(target, guess_mime(target.name), dlna_headers=True)
            return

        if route == "/api/health":
            self._send_json(
                {
                    "ok": True,
                    "version": "3.0",
                    "uptime_seconds": int(time.time() - STARTED_AT),
                    "python": platform.python_version(),
                    "profiles_count": len(STATE.config["profiles"]),
                    "media_count": len(STATE.list_media()),
                    "tv_connected": STATE.tv.get_state().get("connected", False),
                    "tv_protocol": STATE.active_profile.get("protocol", "unknown"),
                    "has_dlna": bool(STATE.active_profile.get("dlna_url")),
                    "has_ffmpeg": has_tool("ffmpeg"),
                    "has_ytdlp": has_tool("yt-dlp"),
                }
            )
            return

        if route == "/api/tv/ping":
            ip = STATE.active_profile.get("ip", "")
            mac = STATE.active_profile.get("mac", "")
            dlna_url = STATE.active_profile.get("dlna_url", "")
            reachable = check_tv_reachable(ip, dlna_url)
            if not reachable and mac:
                new_ip = find_ip_by_mac(mac)
                if new_ip and new_ip != ip:
                    STATE.update_active_config({"ip": new_ip})
                    ip = new_ip
                    reachable = check_tv_reachable(ip, dlna_url)
            self._send_json({"ok": True, "ip": ip, "reachable": reachable})
            return

        if route == "/api/status":
            self._send_json(
                {
                    "ok": True,
                    "config": STATE.public_config(),
                    "tv": STATE.tv.get_state(),
                    "last_cast": STATE.last_cast,
                }
            )
            return

        if route == "/api/profiles":
            self._send_json(
                {
                    "ok": True,
                    "active_id": STATE.active_profile.get("id"),
                    "profiles": [_public_profile(p) for p in STATE.config["profiles"]],
                }
            )
            return

        if route == "/api/tv/volume":
            try:
                self._send_json({"ok": True, "data": STATE.tv.get_volume()})
            except Exception as exc:
                self._send_error_json(str(exc), 502)
            return

        if route == "/api/tv/apps":
            try:
                self._send_json({"ok": True, "apps": STATE.tv.list_apps()})
            except Exception as exc:
                self._send_error_json(str(exc), 502)
            return

        if route == "/api/tv/inputs":
            try:
                self._send_json({"ok": True, "inputs": STATE.tv.list_inputs()})
            except Exception as exc:
                self._send_error_json(str(exc), 502)
            return

        if route == "/api/tv/discover":
            try:
                lan_ip = get_local_ip_for(STATE.active_profile.get("ip", "192.168.1.1"))
                devices = discover_lg_devices(local_ip=lan_ip, timeout=2.5)
                self._send_json({"ok": True, "devices": devices})
            except Exception as exc:
                self._send_error_json(str(exc), 500)
            return

        if route == "/api/media":
            self._send_json(
                {
                    "ok": True,
                    "files": STATE.list_media(),
                    "media_dir": str(MEDIA_DIR),
                    "history": STATE.playback_state.get("history", [])[:10],
                }
            )
            return

        if route == "/api/playlist":
            with STATE.lock:
                self._send_json(
                    {
                        "ok": True,
                        "items": STATE.playlist,
                        "index": STATE.playlist_index,
                        "auto": STATE.playlist_auto,
                    }
                )
            return

        if route == "/api/sleep/status":
            with STATE.lock:
                dl = STATE.sleep_deadline
            rem = max(0, int(dl - time.time())) if dl else 0
            self._send_json({"ok": True, "active": bool(dl and rem > 0), "remaining_seconds": rem})
            return

        if route == "/api/transcode/stream.ts":
            if not has_tool("ffmpeg"):
                self._send_error_json("FFmpeg não encontrado no PATH.", 500)
                return
            qs = urllib.parse.parse_qs(parsed.query)
            filename = qs.get("file", [""])[0]
            sub_file = qs.get("sub", [""])[0]
            start_sec = qs.get("start", ["0"])[0]
            target = self._safe_media_path(filename)
            if target is None or not target.is_file():
                self._send_error_json("Ficheiro não encontrado.", 404)
                return
            cmd = ["ffmpeg", "-loglevel", "error"]
            try:
                if float(start_sec) > 0:
                    cmd += ["-ss", str(start_sec)]
            except ValueError:
                pass
            cmd += ["-i", str(target)]
            if sub_file:
                sub_path = self._safe_media_path(sub_file)
                if sub_path and sub_path.is_file():
                    escaped = str(sub_path).replace("\\", "/").replace(":", "\\:")
                    cmd += ["-vf", f"subtitles='{escaped}'"]
            cmd += [
                "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ac", "2",
                "-f", "mpegts", "-mpegts_flags", "resend_headers", "pipe:1",
            ]
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "video/mp2t")
            self.send_header("Cache-Control", "no-cache, no-store")
            self.send_header("Connection", "close")
            self.send_header("transferMode.dlna.org", "STREAMING")
            self.end_headers()
            proc = None
            try:
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
                while proc.stdout:
                    chunk = proc.stdout.read(32768)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                if proc:
                    try:
                        proc.terminate()
                        proc.wait(timeout=2)
                    except Exception:
                        try:
                            proc.kill()
                        except Exception:
                            pass
            return

        if route == "/api/screen/status":
            self._send_json({"ok": True, **SCREENCAST.status()})
            return

        if route == "/api/screen/stream.ts":
            if not SCREENCAST.has_ffmpeg():
                self._send_error_json("FFmpeg não encontrado no PATH do sistema.", status=500)
                return
            qs = urllib.parse.parse_qs(parsed.query)
            try:
                fps = max(5, min(60, int(qs.get("fps", ["24"])[0])))
            except ValueError:
                fps = 24
            resolution = str(qs.get("res", ["1280x720"])[0])
            if "x" not in resolution:
                resolution = "1280x720"
            bitrate = str(qs.get("br", ["3000k"])[0])
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "video/mp2t")
            self.send_header("Cache-Control", "no-cache, no-store")
            self.send_header("Connection", "close")
            self.send_header("transferMode.dlna.org", "STREAMING")
            self.end_headers()
            try:
                for chunk in SCREENCAST.stream_generator(fps=fps, resolution=resolution, bitrate=bitrate):
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return

        if route == "/api/dlna/status":
            if not STATE.active_profile.get("dlna_url"):
                self._send_json({"ok": True, "data": {"state": "UNAVAILABLE", "rel_time": "0:00:00", "duration": "0:00:00"}})
                return
            try:
                self._send_json({"ok": True, "data": STATE.dlna.get_status()})
            except Exception as exc:
                self._send_error_json(str(exc), 502)
            return

        rel = "index.html" if route == "/" else route.lstrip("/")
        static_file = (STATIC_DIR / rel).resolve()
        try:
            static_file.relative_to(STATIC_DIR.resolve())
        except ValueError:
            self._send_error_json("Não encontrado", 404)
            return

        if not static_file.is_file():
            self._send_error_json("Não encontrado", 404)
            return

        ext = static_file.suffix.lower()
        mime_map = {
            ".js": "application/javascript; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".html": "text/html; charset=utf-8",
            ".json": "application/manifest+json; charset=utf-8",
            ".svg": "image/svg+xml",
            ".png": "image/png",
        }
        mime = mime_map.get(ext, guess_mime(static_file.name))
        self._serve_file(static_file, mime, no_cache=ext in (".html", ".js", ".css", ".json"))

    def do_DELETE(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/api/media/"):
            target = self._safe_media_path(parsed.path[len("/api/media/") :])
            if target is None or not target.is_file():
                self._send_error_json("Ficheiro não encontrado", 404)
                return
            try:
                target.unlink()
                log(f"Mídia removida: {target.name}")
                self._send_json({"ok": True})
            except OSError as exc:
                self._send_error_json(str(exc), 500)
            return

        if parsed.path.startswith("/api/profiles/"):
            pid = urllib.parse.unquote(parsed.path[len("/api/profiles/") :])
            try:
                STATE.delete_profile(pid)
                self._send_json({"ok": True, "config": STATE.public_config(), "tv": STATE.tv.get_state()})
            except ValueError as exc:
                self._send_error_json(str(exc), 400)
            return

        self._send_error_json("Endpoint não encontrado", 404)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path

        if route == "/api/media/upload":
            raw_filename = self.headers.get("X-Filename") or "upload.bin"
            content_length = int(self.headers.get("Content-Length") or "0")
            if content_length <= 0:
                self._send_error_json("Ficheiro vazio", 400)
                return
            dest = unique_media_path(raw_filename)
            remaining = content_length
            try:
                with dest.open("wb") as fh:
                    while remaining > 0:
                        chunk = self.rfile.read(min(128 * 1024, remaining))
                        if not chunk:
                            break
                        fh.write(chunk)
                        remaining -= len(chunk)
                if remaining > 0:
                    dest.unlink(missing_ok=True)
                    self._send_error_json("Upload interrompido", 400)
                    return
                mime = guess_mime(dest.name)
                log(f"Upload concluído: {dest.name} ({dest.stat().st_size} bytes)")
                self._send_json(
                    {
                        "ok": True,
                        "file": {
                            "name": dest.name,
                            "size": dest.stat().st_size,
                            "mime": mime,
                            "category": media_category(mime),
                            "url_path": f"/media/{urllib.parse.quote(dest.name)}",
                        },
                    }
                )
            except Exception as exc:
                dest.unlink(missing_ok=True)
                self._send_error_json(str(exc), 500)
            return

        try:
            body = self._read_json()
        except ValueError as exc:
            self._send_error_json(str(exc), 413)
            return
        except Exception:
            self._send_error_json("JSON inválido", 400)
            return

        try:
            if route == "/api/tv/detect":
                ip = str(body.get("ip") or "").strip()
                lan_ip = get_local_ip_for(ip or "192.168.1.1")
                detected = detect_tv(ip, local_ip=lan_ip)
                profile = None
                tv_state = STATE.tv.get_state()
                if body.get("save", True):
                    profile = STATE.upsert_detected_profile(detected)
                    tv_state = STATE.tv.connect(wait_seconds=4.0) if detected.get("supported") else STATE.tv.get_state()
                self._send_json(
                    {
                        "ok": True,
                        "detected": detected,
                        "profile": profile,
                        "config": STATE.public_config(),
                        "tv": tv_state,
                    }
                )
                return

            if route == "/api/profiles/select":
                STATE.select_profile(str(body.get("id") or "").strip())
                tv_state = STATE.tv.connect(wait_seconds=3.0)
                self._send_json({"ok": True, "config": STATE.public_config(), "tv": tv_state})
                return

            if route == "/api/config":
                STATE.update_active_config(body)
                self._send_json({"ok": True, "config": STATE.public_config(), "tv": STATE.tv.get_state()})
                return

            if route == "/api/tv/connect":
                self._send_json({"ok": True, "tv": STATE.tv.connect(wait_seconds=4.5)})
                return

            if route == "/api/tv/disconnect":
                STATE.tv.disconnect()
                self._send_json({"ok": True, "tv": STATE.tv.get_state()})
                return

            if route == "/api/tv/wake":
                mac = body.get("mac") or STATE.active_profile.get("mac", "")
                if not mac:
                    self._send_error_json("Esta TV ainda não tem endereço MAC configurado para Wake-on-LAN.")
                    return
                ip = STATE.active_profile.get("ip", "")
                parts = ip.split(".")
                bcast = f"{parts[0]}.{parts[1]}.{parts[2]}.255" if len(parts) == 4 else "255.255.255.255"
                send_wol(mac, broadcast_ip=bcast)
                log(f"Wake-on-LAN enviado para {mac}")
                self._send_json({"ok": True, "message": f"Pacote Wake-on-LAN enviado para {mac}"})
                return

            if route == "/api/tv/power-off":
                STATE.tv.turn_off()
                self._send_json({"ok": True})
                return

            if route == "/api/tv/button":
                button = str(body.get("button") or "").strip()
                if not button:
                    self._send_error_json("Botão em falta")
                    return
                STATE.tv.send_button(button)
                self._send_json({"ok": True})
                return

            if route == "/api/tv/pointer":
                action = str(body.get("action") or "move")
                if action == "click":
                    STATE.tv.mouse_click()
                else:
                    dx = float(body.get("dx") or 0)
                    dy = float(body.get("dy") or 0)
                    STATE.tv.mouse_move(dx, dy)
                self._send_json({"ok": True})
                return

            if route == "/api/tv/volume":
                if "volume" in body:
                    STATE.tv.set_volume(int(body["volume"]))
                elif body.get("action") == "up":
                    STATE.tv.volume_up()
                elif body.get("action") == "down":
                    STATE.tv.volume_down()
                self._send_json({"ok": True})
                return

            if route == "/api/tv/mute":
                STATE.tv.set_mute(bool(body.get("mute", True)))
                self._send_json({"ok": True})
                return

            if route == "/api/tv/media-control":
                STATE.tv.media_control(str(body.get("action") or ""))
                self._send_json({"ok": True})
                return

            if route == "/api/tv/launch":
                app_id = str(body.get("appId") or "").strip()
                if not app_id:
                    self._send_error_json("appId em falta")
                    return
                params = body.get("params") if isinstance(body.get("params"), dict) else None
                STATE.tv.launch_app(app_id, params=params)
                self._send_json({"ok": True})
                return

            if route == "/api/tv/open-url":
                STATE.tv.open_url(str(body.get("url") or "").strip())
                self._send_json({"ok": True})
                return

            if route == "/api/tv/input":
                input_id = str(body.get("inputId") or "").strip()
                if not input_id:
                    self._send_error_json("inputId em falta")
                    return
                STATE.tv.switch_input(input_id)
                self._send_json({"ok": True})
                return

            if route == "/api/tv/toast":
                message = str(body.get("message") or "").strip()
                if not message:
                    self._send_error_json("Mensagem vazia")
                    return
                STATE.tv.toast(message)
                self._send_json({"ok": True})
                return

            if route == "/api/tv/visual-alert":
                message = str(body.get("message") or "").strip()
                if not message:
                    self._send_error_json("Escreva uma mensagem para o aviso.")
                    return
                if not STATE.active_profile.get("dlna_url"):
                    self._send_error_json("Esta TV não tem URL DLNA detetado.")
                    return
                out_path = MEDIA_DIR / "_tv_alert.png"
                used_pil = _generate_alert_png(message, out_path)
                lan_ip = get_local_ip_for(STATE.active_profile.get("ip", "192.168.1.1"))
                port = self.server.server_address[1]
                url = f"http://{lan_ip}:{port}/media/_tv_alert.png?t={int(time.time())}"
                result = STATE.dlna.cast_url(url, title=message[:40], mime="image/png")
                STATE.last_cast = {"title": f"Aviso: {message[:40]}", "url": url, "mime": "image/png", "source": "alert"}
                self._send_json({"ok": True, "cast": result, "rendered_text": used_pil})
                return

            if route == "/api/tv/text":
                action = str(body.get("action") or "insert")
                if action == "enter":
                    STATE.tv.send_enter()
                elif action == "delete":
                    STATE.tv.delete_chars(int(body.get("count", 1)))
                else:
                    STATE.tv.insert_text(str(body.get("text") or ""), replace=bool(body.get("replace", False)))
                    if body.get("enter"):
                        STATE.tv.send_enter()
                self._send_json({"ok": True})
                return

            if route == "/api/dlna/cast-local":
                if not STATE.active_profile.get("dlna_url"):
                    self._send_error_json("Esta TV não tem URL DLNA detetado.")
                    return
                filename = str(body.get("filename") or "").strip()
                transcode = bool(body.get("transcode", False))
                sub_file = str(body.get("subtitle") or "").strip()
                resume_sec = int(body.get("start_seconds") or 0)
                target = self._safe_media_path(filename)
                if target is None or not target.is_file():
                    self._send_error_json("Ficheiro de mídia não encontrado", 404)
                    return
                lan_ip = get_local_ip_for(STATE.active_profile.get("ip", "192.168.1.1"))
                port = self.server.server_address[1]
                if transcode or sub_file:
                    if not has_tool("ffmpeg"):
                        self._send_error_json("FFmpeg não encontrado no PATH para transcoding/legendas.")
                        return
                    qs = urllib.parse.urlencode({"file": target.name, "sub": sub_file, "start": str(resume_sec)})
                    url = f"http://{lan_ip}:{port}/api/transcode/stream.ts?{qs}"
                    mime = "video/mp2t"
                else:
                    url = f"http://{lan_ip}:{port}/media/{urllib.parse.quote(target.name)}"
                    mime = guess_mime(target.name)
                result = STATE.dlna.cast_url(url, title=target.stem, mime=mime)
                if not transcode and not sub_file and resume_sec > 0:
                    try:
                        time.sleep(0.8)
                        STATE.dlna.seek(format_hms(resume_sec))
                    except Exception:
                        pass
                STATE.last_cast = {"title": target.name, "url": url, "mime": mime, "source": "local"}
                STATE.add_history(target.name, url, "local")
                log(f"DLNA cast local: {target.name} (transcode={transcode}, sub={bool(sub_file)})")
                self._send_json({"ok": True, "cast": result})
                return

            if route == "/api/dlna/cast-url":
                if not STATE.active_profile.get("dlna_url"):
                    self._send_error_json("Esta TV não tem URL DLNA detetado.")
                    return
                url = str(body.get("url") or "").strip()
                parsed_url = urllib.parse.urlparse(url)
                if parsed_url.scheme not in ("http", "https"):
                    self._send_error_json("O URL deve começar por http:// ou https://")
                    return
                title = str(body.get("title") or "").strip() or os.path.basename(parsed_url.path) or "Media Stream"
                mime = str(body.get("mime") or "").strip() or guess_mime(parsed_url.path)
                result = STATE.dlna.cast_url(url, title=title, mime=mime)
                STATE.last_cast = {"title": title, "url": url, "mime": mime, "source": "url"}
                STATE.add_history(title, url, "url")
                log(f"DLNA cast URL: {title}")
                self._send_json({"ok": True, "cast": result})
                return

            if route == "/api/ytdlp/cast":
                if not STATE.active_profile.get("dlna_url"):
                    self._send_error_json("Esta TV não tem URL DLNA detetado.")
                    return
                if not has_tool("yt-dlp"):
                    self._send_error_json("yt-dlp não encontrado no PATH. Instale com: winget install yt-dlp.yt-dlp")
                    return
                query = str(body.get("url") or "").strip()
                if not query:
                    self._send_error_json("Indique um link do YouTube ou termo de pesquisa.")
                    return
                if not query.startswith(("http://", "https://")):
                    query = f"ytsearch1:{query}"
                proc = subprocess.run(
                    ["yt-dlp", "-f", "best[ext=mp4]/best", "-g", "--get-title", "--no-playlist", query],
                    capture_output=True, text=True, timeout=25
                )
                if proc.returncode != 0:
                    self._send_error_json(proc.stderr.strip() or "Falha ao extrair vídeo com yt-dlp.")
                    return
                lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
                if len(lines) < 2:
                    self._send_error_json("Não foi possível obter o URL direto do vídeo.")
                    return
                title, direct_url = lines[0], lines[-1]
                result = STATE.dlna.cast_url(direct_url, title=title, mime="video/mp4")
                STATE.last_cast = {"title": title, "url": direct_url, "mime": "video/mp4", "source": "youtube"}
                STATE.add_history(title, direct_url, "youtube")
                self._send_json({"ok": True, "title": title, "url": direct_url, "cast": result})
                return

            if route == "/api/playlist/add":
                filename = str(body.get("filename") or "").strip()
                url = str(body.get("url") or "").strip()
                title = str(body.get("title") or "").strip()
                with STATE.lock:
                    if filename:
                        STATE.playlist.append({"source": "local", "filename": filename, "title": title or filename})
                    elif url:
                        STATE.playlist.append({"source": "url", "url": url, "title": title or url})
                    else:
                        self._send_error_json("Indique filename ou url.")
                        return
                    self._send_json({"ok": True, "items": STATE.playlist, "index": STATE.playlist_index})
                return

            if route == "/api/playlist/clear":
                with STATE.lock:
                    STATE.playlist = []
                    STATE.playlist_index = -1
                    STATE.playlist_was_playing = False
                self._send_json({"ok": True, "items": [], "index": -1})
                return

            if route == "/api/playlist/play":
                idx = int(body.get("index", 0))
                with STATE.lock:
                    res = STATE._play_playlist_index_locked(idx)
                self._send_json({"ok": True, "cast": res, "index": idx})
                return

            if route == "/api/playlist/next":
                with STATE.lock:
                    nxt = STATE.playlist_index + 1
                    if nxt >= len(STATE.playlist):
                        self._send_error_json("Fim da playlist.")
                        return
                    res = STATE._play_playlist_index_locked(nxt)
                self._send_json({"ok": True, "cast": res, "index": nxt})
                return

            if route == "/api/playlist/prev":
                with STATE.lock:
                    prv = STATE.playlist_index - 1
                    if prv < 0:
                        self._send_error_json("Já está no início da playlist.")
                        return
                    res = STATE._play_playlist_index_locked(prv)
                self._send_json({"ok": True, "cast": res, "index": prv})
                return

            if route == "/api/sleep/set":
                minutes = float(body.get("minutes", 0))
                with STATE.lock:
                    STATE.sleep_deadline = (time.time() + minutes * 60) if minutes > 0 else None
                rem = int(minutes * 60) if minutes > 0 else 0
                self._send_json({"ok": True, "active": rem > 0, "remaining_seconds": rem})
                return

            if route == "/api/scene":
                scene = str(body.get("scene") or "").strip().lower()
                if scene == "night":
                    try:
                        STATE.tv.set_volume(5)
                    except Exception:
                        pass
                    with STATE.lock:
                        STATE.sleep_deadline = time.time() + 45 * 60
                    self._send_json({"ok": True, "message": "Modo Noite: Volume 5% + Sleep Timer 45 min."})
                    return
                if scene == "cinema":
                    try:
                        STATE.tv.set_volume(30)
                    except Exception:
                        pass
                    with STATE.lock:
                        STATE.sleep_deadline = None
                    self._send_json({"ok": True, "message": "Modo Cinema: Volume 30% + Timer desligado."})
                    return
                if scene == "ambient":
                    try:
                        STATE.tv.set_volume(12)
                    except Exception:
                        pass
                    self._send_json({"ok": True, "message": "Modo Fundo: Volume 12%."})
                    return
                if scene == "stop_all":
                    SCREENCAST.stop()
                    with STATE.lock:
                        STATE.sleep_deadline = None
                        STATE.playlist_was_playing = False
                    try:
                        STATE.dlna.stop()
                    except Exception:
                        pass
                    self._send_json({"ok": True, "message": "Tudo parado e timer cancelado."})
                    return
                self._send_error_json("Cena desconhecida.")
                return

            if route == "/api/screen/start":
                if not STATE.active_profile.get("dlna_url"):
                    self._send_error_json("Esta TV não tem URL DLNA detetado.")
                    return
                if not SCREENCAST.has_ffmpeg():
                    self._send_error_json("FFmpeg não encontrado no PATH. Instale com: winget install Gyan.FFmpeg")
                    return
                try:
                    fps = max(5, min(60, int(body.get("fps", 24))))
                except (TypeError, ValueError):
                    fps = 24
                resolution = str(body.get("resolution") or "1280x720").strip()
                if "x" not in resolution:
                    resolution = "1280x720"
                bitrate = str(body.get("bitrate") or "3000k").strip()
                lan_ip = get_local_ip_for(STATE.active_profile.get("ip", "192.168.1.1"))
                port = self.server.server_address[1]
                stream_url = (
                    f"http://{lan_ip}:{port}/api/screen/stream.ts"
                    f"?fps={fps}&res={urllib.parse.quote(resolution)}&br={urllib.parse.quote(bitrate)}"
                )
                result = STATE.dlna.cast_url(stream_url, title="Ecrã do PC (Ao Vivo)", mime="video/mp2t")
                STATE.last_cast = {"title": "Ecrã do PC (Ao Vivo)", "url": stream_url, "mime": "video/mp2t", "source": "screen"}
                self._send_json({"ok": True, "url": stream_url, "cast": result, "screen": SCREENCAST.status()})
                return

            if route == "/api/screen/stop":
                SCREENCAST.stop()
                if STATE.active_profile.get("dlna_url"):
                    try:
                        STATE.dlna.stop()
                    except Exception:
                        pass
                self._send_json({"ok": True, "screen": SCREENCAST.status()})
                return

            if route == "/api/dlna/control":
                action = str(body.get("action") or "")
                if action == "play":
                    STATE.dlna.play()
                elif action == "pause":
                    STATE.dlna.pause()
                elif action == "stop":
                    STATE.dlna.stop()
                elif action == "seek":
                    STATE.dlna.seek(str(body.get("target") or "00:00:00"))
                else:
                    self._send_error_json("Ação DLNA inválida")
                    return
                self._send_json({"ok": True})
                return

        except (ValueError, NotImplementedError) as exc:
            self._send_error_json(str(exc), 400)
            return
        except Exception as exc:
            self._send_error_json(str(exc), 502)
            return

        self._send_error_json("Endpoint não encontrado", 404)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Controlo Remoto Universal de TV (IP) + DLNA + PWA")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--quiet", action="store_true")
    return parser.parse_args()


def main() -> None:
    global QUIET_MODE
    args = parse_args()
    QUIET_MODE = bool(args.quiet)

    port = int(args.port or os.environ.get("PORT") or STATE.config.get("port", 8765))
    STATE.config["port"] = port
    save_config(STATE.config)

    lan_ip = get_local_ip_for(STATE.active_profile.get("ip", "192.168.1.1"))
    server = ReusableThreadingHTTPServer((args.host, port), TVRequestHandler)
    print("=" * 62)
    print("  Controlo Remoto Universal de TV v3.0 (IP + DLNA + PWA)")
    print("=" * 62)
    print(f"  TV ativa : {STATE.active_profile.get('name')} ({STATE.active_profile.get('ip')})")
    print(f"  PC       : http://localhost:{port}")
    print(f"  Telemóvel: http://{lan_ip}:{port}")
    print(f"  Mídia    : {MEDIA_DIR}")
    print(f"  FFmpeg   : {'OK' if has_tool('ffmpeg') else 'não encontrado'}")
    print(f"  yt-dlp   : {'OK' if has_tool('yt-dlp') else 'não encontrado'}")
    print("=" * 62)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nA encerrar servidor...")
    finally:
        STATE._stop_bg = True
        SCREENCAST.stop()
        STATE.tv.disconnect()
        server.server_close()


if __name__ == "__main__":
    main()
