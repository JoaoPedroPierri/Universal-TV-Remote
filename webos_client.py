"""Minimal pure-stdlib LG webOS SSAP + Pointer Input + Wake-on-LAN client."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import socket
import ssl
import struct
import threading
import time
from typing import Any, Callable
from urllib.parse import urlparse


# Standard LG webOS pairing manifest (required so webOS displays the prompt and grants permissions)
PAIRING_MANIFEST: dict[str, Any] = {
    "manifestVersion": 1,
    "appVersion": "1.1",
    "signed": {
        "created": "20140509",
        "appId": "com.lge.test",
        "vendorId": "com.lge",
        "localizedAppNames": {
            "": "LG Remote PC",
            "pt-PT": "Controlo Remoto PC",
            "pt-BR": "Controle Remoto PC",
        },
        "localizedVendorNames": {"": "LG Remote PC"},
        "permissions": [
            "TEST_SECURE",
            "CONTROL_INPUT_TEXT",
            "CONTROL_MOUSE_AND_KEYBOARD",
            "READ_INSTALLED_APPS",
            "READ_LGE_SDX",
            "READ_NOTIFICATIONS",
            "SEARCH",
            "WRITE_SETTINGS",
            "WRITE_NOTIFICATION_ALERT",
            "CONTROL_POWER",
            "READ_CURRENT_CHANNEL",
            "READ_RUNNING_APPS",
            "READ_UPDATE_INFO",
            "UPDATE_FROM_REMOTE_SERVER",
            "READ_LGE_TV_INPUT_EVENTS",
            "READ_TV_CURRENT_TIME",
        ],
        "serial": "2f930e2d2cfe083771f68e4fe7bb07",
    },
    "permissions": [
        "LAUNCH",
        "LAUNCH_WEBAPP",
        "APP_TO_APP",
        "CLOSE",
        "TEST_OPEN",
        "TEST_PROTECTED",
        "CONTROL_AUDIO",
        "CONTROL_DISPLAY",
        "CONTROL_INPUT_JOYSTICK",
        "CONTROL_INPUT_MEDIA_RECORDING",
        "CONTROL_INPUT_MEDIA_PLAYBACK",
        "CONTROL_INPUT_TV",
        "CONTROL_POWER",
        "CONTROL_INPUT_TEXT",
        "CONTROL_MOUSE_AND_KEYBOARD",
        "READ_APP_STATUS",
        "READ_CURRENT_CHANNEL",
        "READ_INPUT_DEVICE_LIST",
        "READ_NETWORK_STATE",
        "READ_RUNNING_APPS",
        "READ_TV_CHANNEL_LIST",
        "WRITE_NOTIFICATION_TOAST",
        "READ_POWER_STATE",
        "READ_COUNTRY_INFO",
        "READ_INSTALLED_APPS",
        "READ_SETTINGS",
    ],
    "signatures": [
        {
            "signatureVersion": 1,
            "signature": (
                "eyJhbGdvcml0aG0iOiJSU0EtU0hBMjU2Iiwia2V5SWQiOiJ0ZXN0LXNpZ25pbmct"
                "Y2VydCIsInNpZ25hdHVyZVZlcnNpb24iOjF9.hrVRgjCwXVvE2OOSpDZ58hR+59a"
                "FNwYDyjQgKk3auukd7pcegmE2CzPCa0bJ0ZsRAcKkCTJrWo5iDzNhMBWRyaMOv5z"
                "WSrthlf7G128qvIlpMT0YNY+n/FaOHE73uLrS/g7swl3/qH/BGFG2Hu4RlL48eb3"
                "lLKqTt2xKHdCs6Cd4RMfJPYDgvI4BNrFUKsjkcu+WD4OO2A27Pq1n50cMchmcaXad"
                "JhGrOqH5YmHdOCj5NSHzJYrsW0HPlpuAx/ECMeIZYDh6RMqaFM2DXzdKX9Nmmyqz"
                "J3o/0lkk/N97gfVRLW5hA29yeAwaCViZNCP8iC9aO0q9fQojoa7NQnAtw=="
            ),
        }
    ],
}


class WebSocketError(Exception):
    """Raised when a WebSocket operation fails."""


class SimpleWebSocket:
    """Minimal RFC 6455 client supporting ws:// and wss:// without third-party packages."""

    def __init__(self, url: str, timeout: float = 8.0) -> None:
        self.url = url
        self.timeout = timeout
        self._sock: socket.socket | None = None
        self._buf = bytearray()
        self._send_lock = threading.Lock()
        self._closed = False

    def connect(self) -> None:
        parsed = urlparse(self.url)
        scheme = parsed.scheme.lower()
        if scheme not in ("ws", "wss"):
            raise WebSocketError(f"Unsupported WebSocket scheme: {scheme}")

        host = parsed.hostname
        if not host:
            raise WebSocketError(f"Invalid WebSocket URL: {self.url}")
        port = parsed.port or (443 if scheme == "wss" else 80)
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"

        raw_sock = socket.create_connection((host, port), timeout=self.timeout)
        raw_sock.settimeout(self.timeout)
        if scheme == "wss":
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            sock: socket.socket = ctx.wrap_socket(raw_sock, server_hostname=host)
        else:
            sock = raw_sock

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        expected_accept = base64.b64encode(
            hashlib.sha1(f"{key}258EAFA5-E914-47DA-95CA-C5AB0DC85B11".encode("ascii")).digest()
        ).decode("ascii")

        host_header = host if port in (80, 443) else f"{host}:{port}"
        request = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host_header}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n"
            f"\r\n"
        )
        sock.sendall(request.encode("ascii"))

        header_bytes = bytearray()
        while b"\r\n\r\n" not in header_bytes:
            chunk = sock.recv(4096)
            if not chunk:
                sock.close()
                raise WebSocketError("Connection closed during WebSocket handshake")
            header_bytes.extend(chunk)
            if len(header_bytes) > 65536:
                sock.close()
                raise WebSocketError("WebSocket handshake header too large")

        head, _, rest = header_bytes.partition(b"\r\n\r\n")
        self._buf.extend(rest)

        head_text = head.decode("iso-8859-1")
        lines = head_text.split("\r\n")
        if not lines or " 101" not in lines[0]:
            sock.close()
            raise WebSocketError(f"WebSocket handshake rejected: {lines[0] if lines else 'empty'}")

        headers = {}
        for line in lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()

        accept = headers.get("sec-websocket-accept", "")
        if accept and accept != expected_accept:
            sock.close()
            raise WebSocketError("Invalid Sec-WebSocket-Accept header")

        # Keep socket in blocking mode with short timeout for clean shutdown loops
        sock.settimeout(1.0)
        self._sock = sock
        self._closed = False

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            if self._sock is None or self._closed:
                raise WebSocketError("WebSocket closed")
            chunk = self._sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise WebSocketError("Peer closed WebSocket connection")
            self._buf.extend(chunk)
        data = bytes(self._buf[:n])
        del self._buf[:n]
        return data

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        if self._sock is None or self._closed:
            raise WebSocketError("WebSocket closed")

        header = bytearray()
        header.append(0x80 | (opcode & 0x0F))
        length = len(payload)
        mask_key = os.urandom(4)

        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))

        header.extend(mask_key)
        masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))

        with self._send_lock:
            self._sock.sendall(bytes(header) + masked)

    def send_text(self, text: str) -> None:
        self._send_frame(0x01, text.encode("utf-8"))

    def recv_text(self) -> str | None:
        """Read next text message. Returns None on socket timeout."""
        fragments = bytearray()
        assembling = False

        while not self._closed:
            try:
                head = self._read_exact(2)
            except socket.timeout:
                if not assembling:
                    return None
                continue

            b1, b2 = head[0], head[1]
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            masked = (b2 & 0x80) != 0
            length = b2 & 0x7F

            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]

            mask_key = self._read_exact(4) if masked else b""
            payload = self._read_exact(length) if length > 0 else b""
            if masked:
                payload = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))

            if opcode == 0x08:  # Close
                detail = ""
                if len(payload) >= 2:
                    code = struct.unpack("!H", payload[:2])[0]
                    reason = payload[2:].decode("utf-8", errors="replace")
                    detail = f" (code={code}{f', reason={reason}' if reason else ''})"
                self.close()
                raise WebSocketError(f"Remote closed WebSocket{detail}")
            if opcode == 0x09:  # Ping
                self._send_frame(0x0A, payload)
                continue
            if opcode == 0x0A:  # Pong
                continue

            if opcode == 0x01 or opcode == 0x02:
                fragments = bytearray(payload)
                assembling = not fin
                if fin:
                    return fragments.decode("utf-8", errors="replace")
            elif opcode == 0x00 and assembling:
                fragments.extend(payload)
                if fin:
                    return fragments.decode("utf-8", errors="replace")

        raise WebSocketError("WebSocket closed")

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        sock = self._sock
        self._sock = None
        if sock is not None:
            try:
                # Best effort close frame
                sock.settimeout(0.3)
                mask_key = os.urandom(4)
                sock.sendall(bytes([0x88, 0x80]) + mask_key)
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass


def send_wol(mac: str, broadcast_ip: str = "255.255.255.255") -> None:
    """Send a Wake-on-LAN magic packet for the given MAC address."""
    cleaned = re.sub(r"[^0-9A-Fa-f]", "", mac)
    if len(cleaned) != 12:
        raise ValueError(f"Endereço MAC inválido: {mac}")
    mac_bytes = bytes.fromhex(cleaned)
    packet = b"\xff" * 6 + mac_bytes * 16

    targets = {broadcast_ip, "255.255.255.255"}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for target in targets:
            for port in (9, 7):
                try:
                    sock.sendto(packet, (target, port))
                except OSError:
                    pass


class WebOSTVClient:
    """Thread-safe LG webOS SSAP controller with persistent pairing key."""

    def __init__(
        self,
        ip: str,
        client_key: str = "",
        on_client_key: Callable[[str], None] | None = None,
    ) -> None:
        self.ip = ip
        self.client_key = client_key
        self._on_client_key = on_client_key

        self._ws: SimpleWebSocket | None = None
        self._pointer_ws: SimpleWebSocket | None = None
        self._recv_thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self._pointer_lock = threading.Lock()
        self._pending: dict[str, dict[str, Any]] = {}
        self._seq = 0

        self.status = "disconnected"  # disconnected | connecting | awaiting_pairing | connected | error
        self.last_error = ""
        self.connected_url = ""
        self._register_event = threading.Event()
        self._apps_cache: list[dict[str, Any]] = []

    def set_ip(self, ip: str) -> None:
        if ip != self.ip:
            self.disconnect()
            self.ip = ip

    def _next_id(self, prefix: str = "req") -> str:
        with self._lock:
            self._seq += 1
            return f"{prefix}_{self._seq}"

    def is_connected(self) -> bool:
        return self.status == "connected" and self._ws is not None

    def get_state(self) -> dict[str, Any]:
        return {
            "ip": self.ip,
            "status": self.status,
            "connected": self.is_connected(),
            "paired": bool(self.client_key),
            "connected_url": self.connected_url,
            "last_error": self.last_error,
        }

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        """Connect to the TV. If pairing prompt appears, returns awaiting_pairing."""
        if self.is_connected():
            return self.get_state()

        self.disconnect()
        self.status = "connecting"
        self.last_error = ""
        self._register_event.clear()

        candidates = [f"wss://{self.ip}:3001", f"ws://{self.ip}:3000"]
        last_exc: Exception | None = None
        ws: SimpleWebSocket | None = None

        for url in candidates:
            try:
                candidate = SimpleWebSocket(url, timeout=5.0)
                candidate.connect()
                ws = candidate
                self.connected_url = url
                break
            except Exception as exc:
                last_exc = exc

        if ws is None:
            self.status = "error"
            self.last_error = f"Não foi possível ligar à TV ({self.ip}): {last_exc}"
            return self.get_state()

        self._ws = ws
        self._recv_thread = threading.Thread(target=self._recv_loop, args=(ws,), daemon=True)
        self._recv_thread.start()

        reg_payload: dict[str, Any] = {
            "forcePairing": False,
            "pairingType": "PROMPT",
            "manifest": PAIRING_MANIFEST,
        }
        if self.client_key:
            reg_payload["client-key"] = self.client_key

        reg_msg = {"id": "register_0", "type": "register", "payload": reg_payload}
        try:
            ws.send_text(json.dumps(reg_msg))
        except Exception as exc:
            self.disconnect()
            self.status = "error"
            self.last_error = f"Falha ao enviar pedido de emparelhamento: {exc}"
            return self.get_state()

        self._register_event.wait(timeout=wait_seconds)
        return self.get_state()

    def disconnect(self) -> None:
        ws = self._ws
        self._ws = None
        if ws is not None:
            ws.close()
        self._close_pointer()
        with self._lock:
            for entry in self._pending.values():
                entry["error"] = "Ligação encerrada"
                entry["event"].set()
            self._pending.clear()
        self.status = "disconnected"
        self.connected_url = ""

    def _close_pointer(self) -> None:
        with self._pointer_lock:
            pws = self._pointer_ws
            self._pointer_ws = None
        if pws is not None:
            pws.close()

    def _recv_loop(self, ws: SimpleWebSocket) -> None:
        try:
            while self._ws is ws:
                raw = ws.recv_text()
                if raw is None:
                    continue
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                self._handle_message(msg)
        except Exception as exc:
            if self._ws is ws:
                self.last_error = str(exc)
                self.status = "disconnected"
                self._ws = None
                self._close_pointer()
                with self._lock:
                    for entry in self._pending.values():
                        entry["error"] = str(exc)
                        entry["event"].set()
                    self._pending.clear()
                self._register_event.set()

    def _handle_message(self, msg: dict[str, Any]) -> None:
        msg_type = msg.get("type")
        msg_id = msg.get("id", "")
        payload = msg.get("payload") or {}

        if msg_type == "registered":
            new_key = payload.get("client-key")
            if new_key and new_key != self.client_key:
                self.client_key = new_key
                if self._on_client_key:
                    self._on_client_key(new_key)
            self.status = "connected"
            self.last_error = ""
            self._register_event.set()
            return

        if msg_id == "register_0" and msg_type == "response":
            if payload.get("pairingType") == "PROMPT":
                self.status = "awaiting_pairing"
                self.last_error = ""
                self._register_event.set()
            return

        if msg_id == "register_0" and msg_type == "error":
            self.status = "error"
            self.last_error = msg.get("error", "Emparelhamento recusado pela TV")
            self._register_event.set()
            return

        with self._lock:
            entry = self._pending.pop(msg_id, None)
        if entry is not None:
            if msg_type == "error":
                entry["error"] = msg.get("error") or str(payload)
            else:
                entry["response"] = msg
            entry["event"].set()

    def request(
        self,
        uri: str,
        payload: dict[str, Any] | None = None,
        timeout: float = 8.0,
    ) -> dict[str, Any]:
        if not self.is_connected():
            if self.status == "awaiting_pairing":
                raise RuntimeError("Aguardando confirmação no ecrã da TV. Clique em 'Sim' / 'Permitir' na TV.")
            state = self.connect(wait_seconds=4.0)
            if not state["connected"]:
                if state["status"] == "awaiting_pairing":
                    raise RuntimeError("Pedido enviado! Aceite a ligação no ecrã da TV e tente novamente.")
                raise RuntimeError(state["last_error"] or "TV não está ligada.")

        req_id = self._next_id("ssap")
        event = threading.Event()
        entry: dict[str, Any] = {"event": event, "response": None, "error": None}
        with self._lock:
            self._pending[req_id] = entry

        message: dict[str, Any] = {"id": req_id, "type": "request", "uri": uri}
        if payload is not None:
            message["payload"] = payload

        ws = self._ws
        if ws is None:
            with self._lock:
                self._pending.pop(req_id, None)
            raise RuntimeError("Ligação à TV fechada.")

        ws.send_text(json.dumps(message))
        if not event.wait(timeout=timeout):
            with self._lock:
                self._pending.pop(req_id, None)
            raise TimeoutError(f"Tempo esgotado a aguardar resposta da TV ({uri})")

        if entry["error"]:
            raise RuntimeError(entry["error"])
        return (entry["response"] or {}).get("payload") or {}

    def _ensure_pointer(self) -> SimpleWebSocket:
        with self._pointer_lock:
            if self._pointer_ws is not None:
                return self._pointer_ws

        res = self.request("ssap://com.webos.service.networkinput/getPointerInputSocket")
        socket_path = res.get("socketPath")
        if not socket_path:
            raise RuntimeError("A TV não devolveu o endereço do controlo de botões.")

        pws = SimpleWebSocket(socket_path, timeout=5.0)
        pws.connect()
        with self._pointer_lock:
            self._pointer_ws = pws
        return pws

    def send_button(self, name: str) -> None:
        key = name.strip().upper()
        if not re.match(r"^[A-Z0-9_]+$", key):
            raise ValueError(f"Botão inválido: {name}")
        msg = f"type:button\nname:{key}\n\n"
        try:
            pws = self._ensure_pointer()
            pws.send_text(msg)
        except Exception:
            self._close_pointer()
            pws = self._ensure_pointer()
            pws.send_text(msg)

    def send_mouse_move(self, dx: float, dy: float, down: int = 0) -> None:
        msg = f"type:move\ndx:{int(dx)}\ndy:{int(dy)}\ndown:{int(bool(down))}\n\n"
        pws = self._ensure_pointer()
        pws.send_text(msg)

    def send_mouse_click(self) -> None:
        pws = self._ensure_pointer()
        pws.send_text("type:click\n\n")

    # Convenience high-level helpers
    def get_volume(self) -> dict[str, Any]:
        return self.request("ssap://audio/getVolume")

    def set_volume(self, volume: int) -> dict[str, Any]:
        vol = max(0, min(100, int(volume)))
        return self.request("ssap://audio/setVolume", {"volume": vol})

    def set_mute(self, mute: bool) -> dict[str, Any]:
        return self.request("ssap://audio/setMute", {"mute": bool(mute)})

    def toast(self, message: str) -> dict[str, Any]:
        return self.request("ssap://system.notifications/createToast", {"message": message})

    def insert_text(self, text: str, replace: bool = False) -> dict[str, Any]:
        return self.request("ssap://com.webos.service.ime/insertText", {"text": text, "replace": int(replace)})

    def send_enter(self) -> dict[str, Any]:
        return self.request("ssap://com.webos.service.ime/sendEnterKey")

    def delete_chars(self, count: int = 1) -> dict[str, Any]:
        return self.request("ssap://com.webos.service.ime/deleteCharacters", {"count": max(1, int(count))})

    def list_apps(self) -> list[dict[str, Any]]:
        res = self.request("ssap://com.webos.applicationManager/listLaunchPoints")
        points = res.get("launchPoints") or []
        apps = [
            {
                "id": p.get("id", ""),
                "title": p.get("title", p.get("id", "")),
                "icon": p.get("icon", ""),
            }
            for p in points
            if p.get("id")
        ]
        apps.sort(key=lambda a: a["title"].lower())
        self._apps_cache = apps
        return apps

    def list_inputs(self) -> list[dict[str, Any]]:
        res = self.request("ssap://tv/getExternalInputList")
        devices = res.get("devices") or []
        return [
            {
                "id": d.get("id", ""),
                "label": d.get("label", d.get("id", "")),
                "connected": bool(d.get("connected", False)),
                "appId": d.get("appId", ""),
            }
            for d in devices
        ]

    def switch_input(self, input_id: str) -> dict[str, Any]:
        return self.request("ssap://tv/switchInput", {"inputId": input_id})

    def launch_app(self, app_id: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {"id": app_id}
        if params:
            payload["params"] = params
        return self.request("ssap://system.launcher/launch", payload)

    def open_url(self, url: str) -> dict[str, Any]:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("Use um URL que comece por http:// ou https://")
        return self.launch_app("com.webos.app.browser", {"target": url})

    def get_foreground_app(self) -> dict[str, Any]:
        return self.request("ssap://com.webos.applicationManager/getForegroundAppInfo")

    def get_system_info(self) -> dict[str, Any]:
        return self.request("ssap://system/getSystemInfo")

    def turn_off(self) -> dict[str, Any]:
        return self.request("ssap://system/turnOff")
