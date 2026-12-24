"""Universal TV auto-detection by IP and multi-brand drivers (pure Python stdlib)."""

from __future__ import annotations

import base64
import json
import re
import socket
import ssl
import threading
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any, Callable

from dlna_client import DLNAClient, discover_lg_devices
from webos_client import SimpleWebSocket, WebOSTVClient


# Unified button names used by the web UI
BUTTONS_SAMSUNG = {
    "UP": "KEY_UP",
    "DOWN": "KEY_DOWN",
    "LEFT": "KEY_LEFT",
    "RIGHT": "KEY_RIGHT",
    "ENTER": "KEY_ENTER",
    "BACK": "KEY_RETURN",
    "HOME": "KEY_HOME",
    "MENU": "KEY_MENU",
    "INFO": "KEY_INFO",
    "EXIT": "KEY_EXIT",
    "LIST": "KEY_CH_LIST",
    "VOLUMEUP": "KEY_VOLUP",
    "VOLUMEDOWN": "KEY_VOLDOWN",
    "MUTE": "KEY_MUTE",
    "CHANNELUP": "KEY_CHUP",
    "CHANNELDOWN": "KEY_CHDOWN",
    "RED": "KEY_RED",
    "GREEN": "KEY_GREEN",
    "YELLOW": "KEY_YELLOW",
    "BLUE": "KEY_BLUE",
    "PLAY": "KEY_PLAY",
    "PAUSE": "KEY_PAUSE",
    "STOP": "KEY_STOP",
    "REWIND": "KEY_REWIND",
    "FASTFORWARD": "KEY_FF",
    "POWEROFF": "KEY_POWER",
    "CC": "KEY_CAPTION",
    "DASH": "KEY_MINUS",
    **{str(i): f"KEY_{i}" for i in range(10)},
}

BUTTONS_ROKU = {
    "UP": "Up",
    "DOWN": "Down",
    "LEFT": "Left",
    "RIGHT": "Right",
    "ENTER": "Select",
    "BACK": "Back",
    "HOME": "Home",
    "MENU": "Info",
    "INFO": "Info",
    "EXIT": "Home",
    "LIST": "ChannelUp",
    "VOLUMEUP": "VolumeUp",
    "VOLUMEDOWN": "VolumeDown",
    "MUTE": "VolumeMute",
    "CHANNELUP": "ChannelUp",
    "CHANNELDOWN": "ChannelDown",
    "PLAY": "Play",
    "PAUSE": "Play",
    "STOP": "Home",
    "REWIND": "Rev",
    "FASTFORWARD": "Fwd",
    "POWEROFF": "PowerOff",
}

BUTTONS_SHARP = {
    "UP": "RCKY0041",
    "DOWN": "RCKY0042",
    "LEFT": "RCKY0043",
    "RIGHT": "RCKY0044",
    "ENTER": "RCKY0040",
    "BACK": "RCKY0045",
    "HOME": "RCKY0039",
    "MENU": "RCKY0038",
    "INFO": "RCKY0049",
    "EXIT": "RCKY0046",
    "LIST": "RCKY0035",
    "VOLUMEUP": "RCKY0033",
    "VOLUMEDOWN": "RCKY0032",
    "MUTE": "RCKY0031",
    "CHANNELUP": "RCKY0027",
    "CHANNELDOWN": "RCKY0028",
    "RED": "RCKY0050",
    "GREEN": "RCKY0051",
    "YELLOW": "RCKY0052",
    "BLUE": "RCKY0053",
    "PLAY": "RCKY0016",
    "PAUSE": "RCKY0017",
    "STOP": "RCKY0018",
    "REWIND": "RCKY0019",
    "FASTFORWARD": "RCKY0020",
    "POWEROFF": "POWR0   ",
    "CC": "RCKY0048",
    "DASH": "RCKY0010",
    **{str(i): f"RCKY000{i}" for i in range(10)},
}

BUTTONS_LG_NETCAST = {
    "POWEROFF": "1",
    "0": "2",
    "1": "3",
    "2": "4",
    "3": "5",
    "4": "6",
    "5": "7",
    "6": "8",
    "7": "9",
    "8": "10",
    "9": "11",
    "UP": "12",
    "DOWN": "13",
    "LEFT": "14",
    "RIGHT": "15",
    "ENTER": "20",
    "HOME": "21",
    "MENU": "22",
    "BACK": "23",
    "VOLUMEUP": "24",
    "VOLUMEDOWN": "25",
    "MUTE": "26",
    "CHANNELUP": "27",
    "CHANNELDOWN": "28",
    "BLUE": "29",
    "GREEN": "30",
    "RED": "31",
    "YELLOW": "32",
    "PLAY": "33",
    "PAUSE": "34",
    "STOP": "35",
    "FASTFORWARD": "36",
    "REWIND": "37",
    "INFO": "45",
    "LIST": "50",
    "EXIT": "412",
}

BUTTONS_PHILIPS = {
    "UP": "CursorUp",
    "DOWN": "CursorDown",
    "LEFT": "CursorLeft",
    "RIGHT": "CursorRight",
    "ENTER": "Confirm",
    "BACK": "Back",
    "HOME": "Home",
    "MENU": "Options",
    "INFO": "Info",
    "EXIT": "Exit",
    "LIST": "WatchTV",
    "VOLUMEUP": "VolumeUp",
    "VOLUMEDOWN": "VolumeDown",
    "MUTE": "Mute",
    "CHANNELUP": "ChannelStepUp",
    "CHANNELDOWN": "ChannelStepDown",
    "RED": "RedColour",
    "GREEN": "GreenColour",
    "YELLOW": "YellowColour",
    "BLUE": "BlueColour",
    "PLAY": "Play",
    "PAUSE": "Pause",
    "STOP": "Stop",
    "REWIND": "Rewind",
    "FASTFORWARD": "FastForward",
    "POWEROFF": "Standby",
    "CC": "Subtitle",
    **{str(i): f"Digit{i}" for i in range(10)},
}

BUTTONS_SONY_IRCC = {
    "UP": "AAAAAQAAAAEAAAB0Aw==",
    "DOWN": "AAAAAQAAAAEAAAB1Aw==",
    "LEFT": "AAAAAQAAAAEAAAA0Aw==",
    "RIGHT": "AAAAAQAAAAEAAAAzAw==",
    "ENTER": "AAAAAQAAAAEAAABlAw==",
    "BACK": "AAAAAgAAAJcAAAAjAw==",
    "HOME": "AAAAAQAAAAEAAABgAw==",
    "MENU": "AAAAAgAAAJcAAAA2Aw==",
    "INFO": "AAAAAQAAAAEAAAA6Aw==",
    "EXIT": "AAAAAQAAAAEAAABjAw==",
    "VOLUMEUP": "AAAAAQAAAAEAAAASAw==",
    "VOLUMEDOWN": "AAAAAQAAAAEAAAATAw==",
    "MUTE": "AAAAAQAAAAEAAAAUAw==",
    "CHANNELUP": "AAAAAQAAAAEAAAAQAw==",
    "CHANNELDOWN": "AAAAAQAAAAEAAAARAw==",
    "RED": "AAAAAgAAAJcAAAAlAw==",
    "GREEN": "AAAAAgAAAJcAAAAmAw==",
    "YELLOW": "AAAAAgAAAJcAAAAnAw==",
    "BLUE": "AAAAAgAAAJcAAAAkAw==",
    "PLAY": "AAAAAgAAAJcAAAAaAw==",
    "PAUSE": "AAAAAgAAAJcAAAAZAw==",
    "STOP": "AAAAAgAAAJcAAAAYAw==",
    "REWIND": "AAAAAgAAAJcAAAAbAw==",
    "FASTFORWARD": "AAAAAgAAAJcAAAAcAw==",
    "POWEROFF": "AAAAAQAAAAEAAAAvAw==",
    "0": "AAAAAQAAAAEAAAAJAw==",
    "1": "AAAAAQAAAAEAAAAAAw==",
    "2": "AAAAAQAAAAEAAAABAw==",
    "3": "AAAAAQAAAAEAAAACAw==",
    "4": "AAAAAQAAAAEAAAADAw==",
    "5": "AAAAAQAAAAEAAAAEAw==",
    "6": "AAAAAQAAAAEAAAAFAw==",
    "7": "AAAAAQAAAAEAAAAGAw==",
    "8": "AAAAAQAAAAEAAAAHAw==",
    "9": "AAAAAQAAAAEAAAAIAw==",
}


def send_wol(mac_address: str, broadcast: str = "255.255.255.255", port: int = 9) -> None:
    """Send a Wake-on-LAN magic packet to turn on a TV in standby."""
    clean_mac = re.sub(r"[^0-9a-fA-F]", "", mac_address)
    if len(clean_mac) != 12:
        raise ValueError("Endereço MAC inválido.")
    packet = b"\xff" * 6 + bytes.fromhex(clean_mac) * 16
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(packet, (broadcast, port))


def _tcp_open(ip: str, port: int, timeout: float = 0.7) -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((ip, port))
        return True
    except OSError:
        return False
    finally:
        sock.close()


def _http_get(url: str, timeout: float = 1.6, insecure_ssl: bool = False) -> tuple[int, str]:
    req = urllib.request.Request(url, method="GET")
    ctx = None
    if insecure_ssl and url.startswith("https://"):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return exc.code, body


def _http_post(
    url: str,
    data: bytes,
    headers: dict[str, str],
    timeout: float = 2.5,
) -> tuple[int, str]:
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def probe_dlna_for_ip(ip: str, local_ip: str = "") -> str:
    """Try SSDP first, then common LG/Sharp/Samsung DLNA description URLs on the given IP."""
    try:
        devices = discover_lg_devices(local_ip=local_ip, timeout=1.6)
        for d in devices:
            if d.get("ip") == ip and d.get("dlna_url"):
                return d["dlna_url"]
    except Exception:
        pass

    candidates = [
        f"http://{ip}:1328/",
        f"http://{ip}:1400/xml/device_description.xml",
        f"http://{ip}:7676/smp_7_",
        f"http://{ip}:7676/smp_8_",
        f"http://{ip}:52235/dmr/SamsungMRDesc.xml",
        f"http://{ip}:8008/ssdp/device-desc.xml",
        f"http://{ip}:8060/",
        f"http://{ip}:49152/description.xml",
        f"http://{ip}:49153/description.xml",
    ]
    for url in candidates:
        try:
            code, body = _http_get(url, timeout=0.9)
            if code == 200 and "AVTransport" in body:
                return url
        except Exception:
            continue
    return ""


def detect_tv(ip: str, local_ip: str = "") -> dict[str, Any]:
    """Probe only the specified IP across known TV control ports and return best match."""
    ip = ip.strip()
    if not ip:
        raise ValueError("Indique o endereço IP da TV.")

    ports_to_check = [3001, 3000, 10002, 10008, 8080, 8002, 8001, 55000, 8060, 1925, 1926, 6466, 6467, 80, 1328]
    priority_ports = {3001, 3000, 10002, 10008, 8080}
    open_ports: set[int] = set()
    lock = threading.Lock()

    def _worker(p: int) -> None:
        t_out = 1.4 if p in priority_ports else 0.7
        if _tcp_open(ip, p, timeout=t_out):
            with lock:
                open_ports.add(p)

    threads = [threading.Thread(target=_worker, args=(p,), daemon=True) for p in ports_to_check]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=1.8)

    dlna_url = probe_dlna_for_ip(ip, local_ip=local_ip)
    dlna_name = ""
    dlna_model = ""
    if dlna_url:
        try:
            info = DLNAClient(dlna_url).fetch_description()
            dlna_name = info.get("friendlyName") or ""
            dlna_model = info.get("modelName") or ""
        except Exception:
            pass

    result: dict[str, Any] = {
        "ip": ip,
        "brand": "unknown",
        "protocol": "dlna_only" if dlna_url else "unknown",
        "name": dlna_name or f"TV ({ip})",
        "model": dlna_model,
        "mac": "",
        "dlna_url": dlna_url,
        "open_ports": sorted(open_ports),
        "supported": False,
        "notes": "",
        "candidates": [],
    }

    # 1. LG webOS (3001 / 3000)
    if 3001 in open_ports or 3000 in open_ports:
        result["candidates"].append("lg_webos")
        result.update(
            {
                "brand": "LG",
                "protocol": "lg_webos",
                "name": dlna_name or f"LG webOS ({ip})",
                "supported": True,
                "notes": "LG webOS detetada! Aceite o pedido de emparelhamento no ecrã da TV na primeira ligação.",
            }
        )
        return result

    # 2. Sharp AQUOS TCP IP Control (10002 / 10008)
    if 10002 in open_ports or 10008 in open_ports:
        port_found = 10002 if 10002 in open_ports else 10008
        result["candidates"].append("sharp_aquos")
        result.update(
            {
                "brand": "Sharp",
                "protocol": "sharp_aquos",
                "port_override": port_found,
                "name": dlna_name or f"Sharp AQUOS ({ip})",
                "supported": True,
                "notes": f"Porta AQUOS IP Control ({port_found}) aberta! Se pedir login, preencha utilizador/password em Config.",
            }
        )
        return result

    # 2b. LG NetCast / pré-webOS (ROAP porta 8080)
    if 8080 in open_ports:
        try:
            code, body = _http_get(f"http://{ip}:8080/roap/api/data?target=cur_channel", timeout=1.5)
            if code in (200, 401):
                result["candidates"].append("lg_netcast")
                result.update(
                    {
                        "brand": "LG (NetCast)",
                        "protocol": "lg_netcast",
                        "name": dlna_name or f"LG NetCast ({ip})",
                        "supported": True,
                        "notes": "LG NetCast (pré-webOS) detetada! É necessário pedir/inserir o PIN de 6 dígitos mostrado no ecrã da TV.",
                    }
                )
                return result
        except Exception:
            pass

    # 3. Samsung Tizen (8002 / 8001)
    if 8002 in open_ports or 8001 in open_ports:
        result["candidates"].append("samsung_tizen")
        name = dlna_name or f"Samsung TV ({ip})"
        model = dlna_model
        mac = ""
        for scheme, p in (("https", 8002), ("http", 8001)):
            if p not in open_ports:
                continue
            try:
                code, body = _http_get(f"{scheme}://{ip}:{p}/api/v2/", timeout=1.5, insecure_ssl=True)
                if code == 200:
                    data = json.loads(body)
                    dev = data.get("device") or {}
                    name = data.get("name") or dev.get("name") or name
                    model = dev.get("modelName") or model
                    mac = dev.get("wifiMac") or mac
                    break
            except Exception:
                continue
        result.update(
            {
                "brand": "Samsung",
                "protocol": "samsung_tizen",
                "name": name,
                "model": model,
                "mac": mac,
                "supported": True,
                "notes": "Samsung Smart TV (Tizen) detetada! Aceite o pedido no ecrã da TV na primeira ligação.",
            }
        )
        return result

    # 4. Roku TV (8060 ECP)
    if 8060 in open_ports:
        try:
            code, body = _http_get(f"http://{ip}:8060/query/device-info", timeout=1.5)
            if code == 200 and "<device-info" in body:
                root = ET.fromstring(body)
                name = ""
                model = ""
                mac = ""
                for elem in root.iter():
                    tag = _strip_ns(elem.tag)
                    if tag in ("user-device-name", "friendly-device-name") and elem.text and not name:
                        name = elem.text.strip()
                    elif tag == "model-name" and elem.text and not model:
                        model = elem.text.strip()
                    elif tag in ("wifi-mac", "ethernet-mac") and elem.text and not mac:
                        mac = elem.text.strip()
                result["candidates"].append("roku")
                result.update(
                    {
                        "brand": "Roku",
                        "protocol": "roku",
                        "name": name or f"Roku TV ({ip})",
                        "model": model,
                        "mac": mac,
                        "supported": True,
                        "notes": "Roku TV detetada! Controlo direto sem emparelhamento.",
                    }
                )
                return result
        except Exception:
            pass

    # 5. Philips JointSpace (1925 / 1926)
    if 1925 in open_ports:
        try:
            code, body = _http_get(f"http://{ip}:1925/1/system", timeout=1.5)
            if code == 200 and "name" in body:
                data = json.loads(body)
                result["candidates"].append("philips")
                result.update(
                    {
                        "brand": "Philips",
                        "protocol": "philips",
                        "name": data.get("name") or dlna_name or f"Philips TV ({ip})",
                        "model": data.get("model") or dlna_model,
                        "supported": True,
                        "notes": "Philips JointSpace detetada! Controlo pronto.",
                    }
                )
                return result
        except Exception:
            pass

    # 6. Sony Bravia JSON-RPC (80)
    if 80 in open_ports:
        try:
            payload = json.dumps({"method": "getSystemInformation", "id": 1, "params": [], "version": "1.0"}).encode("utf-8")
            code, body = _http_post(
                f"http://{ip}/sony/system",
                payload,
                {"Content-Type": "application/json"},
                timeout=1.5,
            )
            if code in (200, 403) and ("result" in body or "error" in body):
                name = dlna_name or f"Sony Bravia ({ip})"
                model = dlna_model
                mac = ""
                if code == 200:
                    data = json.loads(body)
                    res = (data.get("result") or [{}])[0]
                    name = res.get("name") or name
                    model = res.get("model") or model
                    mac = res.get("macAddr") or mac
                result["candidates"].append("sony_bravia")
                result.update(
                    {
                        "brand": "Sony",
                        "protocol": "sony_bravia",
                        "name": name,
                        "model": model,
                        "mac": mac,
                        "supported": True,
                        "notes": "Sony Bravia detetada! Se pedir autenticação, defina a Pre-Shared Key (PSK) nas definições da TV e aqui.",
                    }
                )
                return result
        except Exception:
            pass

    # 7. Samsung Legacy (55000)
    if 55000 in open_ports:
        result["candidates"].append("samsung_legacy")
        result.update(
            {
                "brand": "Samsung (Antiga)",
                "protocol": "samsung_legacy",
                "name": dlna_name or f"Samsung Legacy ({ip})",
                "supported": True,
                "notes": "Samsung antiga (porta 55000) detetada!",
            }
        )
        return result

    # 8. Android TV / Google TV (6466 / 6467)
    if 6466 in open_ports or 6467 in open_ports:
        result["candidates"].append("android_tv")
        result.update(
            {
                "brand": "Android TV / Google TV",
                "protocol": "android_tv",
                "name": dlna_name or f"Android TV ({ip})",
                "supported": False,
                "notes": "Android TV / Google TV detetada (portas 6466/6467). O controlo remoto usa protocolo protobuf/TLS próprio; envio de mídia DLNA funciona se ativo.",
            }
        )
        return result

    if dlna_url:
        result["notes"] = (
            "Encontrámos suporte DLNA (pode enviar vídeos, música e fotos!), mas nenhuma porta de controlo remoto conhecida "
            "respondeu neste IP. Na TV Sharp, verifique se a opção 'AQUOS Remote Control' / 'IP Control' está ativa."
        )
    elif open_ports:
        result["notes"] = (
            f"Portas abertas ({', '.join(map(str, sorted(open_ports)))}), mas nenhum protocolo de controlo remoto conhecido respondeu. "
            "Verifique o IP e se o controlo por rede/IP está ativado na TV."
        )
    else:
        result["notes"] = (
            "Nenhuma porta de controlo de TV respondeu neste IP. Confirme se a TV está ligada no mesmo Wi-Fi, "
            "se o IP está correto e se o 'IP Control' / 'Controlo Remoto por Rede' está ativado nas definições da TV."
        )
    return result


class BaseTVDriver:
    protocol = "unknown"
    supports_apps = False
    supports_inputs = False
    supports_text = False
    supports_toast = False
    supports_volume_read = False
    supports_pointer = False

    def __init__(self, profile: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None) -> None:
        self.profile = profile
        self._on_update = on_update
        self.status = "disconnected"
        self.last_error = ""

    @property
    def ip(self) -> str:
        return self.profile.get("ip", "")

    def get_state(self) -> dict[str, Any]:
        return {
            "ip": self.ip,
            "protocol": self.protocol,
            "status": self.status,
            "connected": self.status == "connected",
            "paired": bool(self.profile.get("token") or self.profile.get("client_key")),
            "connected_url": "",
            "last_error": self.last_error,
            "capabilities": {
                "apps": self.supports_apps,
                "inputs": self.supports_inputs,
                "text": self.supports_text,
                "toast": self.supports_toast,
                "volume_read": self.supports_volume_read,
                "pointer": self.supports_pointer,
            },
        }

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        self.status = "connected"
        self.last_error = ""
        return self.get_state()

    def disconnect(self) -> None:
        self.status = "disconnected"

    def send_button(self, name: str) -> None:
        raise NotImplementedError("Controlo por botões não suportado nesta TV.")

    def get_volume(self) -> dict[str, Any]:
        return {"volumeStatus": {"volume": None, "muteStatus": False}}

    def set_volume(self, volume: int) -> None:
        raise NotImplementedError("Volume direto não suportado neste modelo; use + / −.")

    def set_mute(self, mute: bool) -> None:
        self.send_button("MUTE")

    def volume_up(self) -> None:
        self.send_button("VOLUMEUP")

    def volume_down(self) -> None:
        self.send_button("VOLUMEDOWN")

    def media_control(self, action: str) -> None:
        mapping = {
            "play": "PLAY",
            "pause": "PAUSE",
            "stop": "STOP",
            "rewind": "REWIND",
            "fastForward": "FASTFORWARD",
        }
        self.send_button(mapping.get(action, action.upper()))

    def turn_off(self) -> None:
        self.send_button("POWEROFF")

    def list_apps(self) -> list[dict[str, Any]]:
        raise NotImplementedError("Lista de apps não suportada nesta TV.")

    def launch_app(self, app_id: str, params: dict[str, Any] | None = None) -> None:
        raise NotImplementedError("Abrir apps não suportado nesta TV.")

    def list_inputs(self) -> list[dict[str, Any]]:
        raise NotImplementedError("Lista de entradas não suportada nesta TV.")

    def switch_input(self, input_id: str) -> None:
        raise NotImplementedError("Trocar entrada não suportado nesta TV.")

    def open_url(self, url: str) -> None:
        raise NotImplementedError("Abrir navegador não suportado nesta TV.")

    def toast(self, message: str) -> None:
        raise NotImplementedError("Notificações não suportadas nesta TV.")

    def insert_text(self, text: str, replace: bool = False) -> None:
        raise NotImplementedError("Envio de texto não suportado nesta TV.")

    def send_enter(self) -> None:
        self.send_button("ENTER")

    def delete_chars(self, count: int = 1) -> None:
        raise NotImplementedError("Apagar texto não suportado nesta TV.")

    def mouse_move(self, dx: float, dy: float) -> None:
        raise NotImplementedError("Cursor/Touchpad não suportado nesta TV.")

    def mouse_click(self) -> None:
        raise NotImplementedError("Cursor/Touchpad não suportado nesta TV.")


class LGWebOSDriver(BaseTVDriver):
    protocol = "lg_webos"
    supports_apps = True
    supports_inputs = True
    supports_text = True
    supports_toast = True
    supports_volume_read = True
    supports_pointer = True

    def __init__(self, profile: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None) -> None:
        super().__init__(profile, on_update)
        self.client = WebOSTVClient(
            ip=profile.get("ip", ""),
            client_key=profile.get("client_key", ""),
            on_client_key=self._on_key,
        )

    def _on_key(self, key: str) -> None:
        self.profile["client_key"] = key
        if self._on_update:
            self._on_update({"client_key": key})

    def get_state(self) -> dict[str, Any]:
        s = self.client.get_state()
        s["protocol"] = self.protocol
        s["capabilities"] = {
            "apps": True,
            "inputs": True,
            "text": True,
            "toast": True,
            "volume_read": True,
            "pointer": True,
        }
        return s

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        self.client.connect(wait_seconds=wait_seconds)
        return self.get_state()

    def disconnect(self) -> None:
        self.client.disconnect()

    def send_button(self, name: str) -> None:
        self.client.send_button(name)

    def get_volume(self) -> dict[str, Any]:
        return self.client.get_volume()

    def set_volume(self, volume: int) -> None:
        self.client.set_volume(volume)

    def set_mute(self, mute: bool) -> None:
        self.client.set_mute(mute)

    def volume_up(self) -> None:
        self.client.request("ssap://audio/volumeUp")

    def volume_down(self) -> None:
        self.client.request("ssap://audio/volumeDown")

    def media_control(self, action: str) -> None:
        uris = {
            "play": "ssap://media.controls/play",
            "pause": "ssap://media.controls/pause",
            "stop": "ssap://media.controls/stop",
            "rewind": "ssap://media.controls/rewind",
            "fastForward": "ssap://media.controls/fastForward",
        }
        if action not in uris:
            raise ValueError("Ação de mídia inválida")
        self.client.request(uris[action])

    def turn_off(self) -> None:
        self.client.turn_off()

    def list_apps(self) -> list[dict[str, Any]]:
        return self.client.list_apps()

    def launch_app(self, app_id: str, params: dict[str, Any] | None = None) -> None:
        self.client.launch_app(app_id, params=params)

    def list_inputs(self) -> list[dict[str, Any]]:
        return self.client.list_inputs()

    def switch_input(self, input_id: str) -> None:
        self.client.switch_input(input_id)

    def open_url(self, url: str) -> None:
        self.client.open_url(url)

    def toast(self, message: str) -> None:
        self.client.toast(message)

    def insert_text(self, text: str, replace: bool = False) -> None:
        self.client.insert_text(text, replace=replace)

    def send_enter(self) -> None:
        self.client.send_enter()

    def delete_chars(self, count: int = 1) -> None:
        self.client.delete_chars(count)

    def mouse_move(self, dx: float, dy: float) -> None:
        self.client.send_mouse_move(dx, dy)

    def mouse_click(self) -> None:
        self.client.send_mouse_click()


class LGNetCastDriver(BaseTVDriver):
    """LG NetCast (pré-webOS, ~2011-2013) ROAP HTTP/XML controller (port 8080)."""

    protocol = "lg_netcast"

    def __init__(self, profile: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None) -> None:
        super().__init__(profile, on_update)
        self._session = ""

    def _pair_request(self) -> None:
        xml = '<?xml version="1.0" encoding="utf-8"?><auth><type>AuthKeyReq</type></auth>'.encode("utf-8")
        _http_post(f"http://{self.ip}:8080/roap/api/auth", xml, {"Content-Type": "application/atom+xml"}, timeout=2.5)

    def _auth(self) -> bool:
        key = self.profile.get("token") or self.profile.get("password") or ""
        if not key:
            self._pair_request()
            self.status = "awaiting_pairing"
            self.last_error = "PIN exibido na TV LG NetCast. Guarde o PIN no campo token/password."
            return False
        xml = f'<?xml version="1.0" encoding="utf-8"?><auth><type>AuthReq</type><value>{key}</value></auth>'.encode("utf-8")
        code, body = _http_post(f"http://{self.ip}:8080/roap/api/auth", xml, {"Content-Type": "application/atom+xml"}, timeout=2.5)
        if code == 200 and "<session>" in body:
            m = re.search(r"<session>(.*?)</session>", body)
            if m:
                self._session = m.group(1)
            self.status = "connected"
            self.last_error = ""
            return True
        self.status = "error"
        self.last_error = f"Falha na autenticação LG NetCast (HTTP {code}). Confirme o PIN de 6 dígitos."
        return False

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        try:
            self._auth()
        except Exception as exc:
            self.status = "error"
            self.last_error = str(exc)
        return self.get_state()

    def send_button(self, name: str) -> None:
        cmd = BUTTONS_LG_NETCAST.get(name.strip().upper())
        if not cmd:
            raise ValueError(f"Botão não mapeado para LG NetCast: {name}")
        if not self._session and not self._auth():
            raise RuntimeError(self.last_error or "Não autenticado na LG NetCast.")
        xml = (
            '<?xml version="1.0" encoding="utf-8"?>'
            f'<command><name>HandleKeyInput</name><value>{cmd}</value></command>'
        ).encode("utf-8")
        code, _ = _http_post(
            f"http://{self.ip}:8080/roap/api/command",
            xml,
            {"Content-Type": "application/atom+xml"},
            timeout=2.5,
        )
        if code == 401:
            self._session = ""
            if self._auth():
                _http_post(f"http://{self.ip}:8080/roap/api/command", xml, {"Content-Type": "application/atom+xml"}, timeout=2.5)
        self.status = "connected"


class SharpAquosDriver(BaseTVDriver):
    """Sharp AQUOS TCP ASCII Remote Control (default port 10002)."""

    protocol = "sharp_aquos"
    supports_inputs = True
    supports_volume_read = True

    def __init__(self, profile: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None) -> None:
        super().__init__(profile, on_update)
        self._lock = threading.Lock()
        self.port = int(profile.get("port_override") or 10002)

    def _send_cmd(self, cmd: str) -> str:
        formatted = f"{cmd:<8}\r".encode("ascii")
        user = self.profile.get("username", "")
        pwd = self.profile.get("password", "")
        with self._lock:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3.0)
            try:
                sock.connect((self.ip, self.port))
                # Handle optional login prompt ("Login:")
                if user or pwd:
                    try:
                        sock.settimeout(0.4)
                        banner = sock.recv(1024).decode("ascii", errors="ignore")
                        if "login" in banner.lower():
                            sock.sendall(f"{user}\r".encode("ascii"))
                            time.sleep(0.1)
                            sock.sendall(f"{pwd}\r".encode("ascii"))
                            time.sleep(0.1)
                            sock.recv(1024)
                    except socket.timeout:
                        pass
                    sock.settimeout(3.0)
                sock.sendall(formatted)
                resp = sock.recv(1024).decode("ascii", errors="ignore").strip()
                if resp.upper().startswith("ERR") or "login" in resp.lower():
                    raise RuntimeError(
                        "Sharp AQUOS recusou o comando. Confirme se o IP Control está ativo e se o utilizador/password estão corretos."
                    )
                self.status = "connected"
                self.last_error = ""
                return resp
            except Exception as exc:
                self.status = "error"
                self.last_error = f"Sharp AQUOS ({self.ip}:{self.port}): {exc}"
                raise RuntimeError(self.last_error) from exc
            finally:
                sock.close()

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        try:
            self._send_cmd("POWR?   ")
        except Exception:
            pass
        return self.get_state()

    def get_state(self) -> dict[str, Any]:
        s = super().get_state()
        s["paired"] = True
        s["connected_url"] = f"tcp://{self.ip}:{self.port}"
        return s

    def send_button(self, name: str) -> None:
        key = name.strip().upper()
        cmd = BUTTONS_SHARP.get(key)
        if not cmd:
            raise ValueError(f"Botão não mapeado para Sharp AQUOS: {name}")
        self._send_cmd(cmd)

    def get_volume(self) -> dict[str, Any]:
        vol_raw = self._send_cmd("VOLM??  ")
        mute_raw = self._send_cmd("MUTE?   ")
        vol = int(vol_raw) if vol_raw.isdigit() else None
        mute = mute_raw == "1"
        return {"volumeStatus": {"volume": vol, "muteStatus": mute}}

    def set_volume(self, volume: int) -> None:
        v = max(0, min(60, int(volume)))
        self._send_cmd(f"VOLM{v:02d}  ")

    def set_mute(self, mute: bool) -> None:
        self._send_cmd("MUTE1   " if mute else "MUTE2   ")

    def turn_off(self) -> None:
        self._send_cmd("POWR0   ")

    def list_inputs(self) -> list[dict[str, Any]]:
        return [
            {"id": "ITVD0   ", "label": "TV", "connected": True},
            {"id": "IAVD1   ", "label": "Input 1 (HDMI 1)", "connected": True},
            {"id": "IAVD2   ", "label": "Input 2 (HDMI 2)", "connected": True},
            {"id": "IAVD3   ", "label": "Input 3 (HDMI 3)", "connected": True},
            {"id": "IAVD4   ", "label": "Input 4 (HDMI 4)", "connected": True},
        ]

    def switch_input(self, input_id: str) -> None:
        self._send_cmd(input_id)


class SamsungTizenDriver(BaseTVDriver):
    """Samsung Tizen Smart TV WebSocket controller (wss://:8002 / ws://:8001)."""

    protocol = "samsung_tizen"
    supports_apps = True
    supports_text = True

    def __init__(self, profile: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None) -> None:
        super().__init__(profile, on_update)
        self._ws: SimpleWebSocket | None = None
        self._lock = threading.Lock()
        self._connected_url = ""

    def _build_url(self, secure: bool) -> str:
        app_b64 = base64.b64encode(b"Universal TV Remote").decode("ascii")
        scheme = "wss" if secure else "ws"
        port = 8002 if secure else 8001
        token = self.profile.get("token", "")
        url = f"{scheme}://{self.ip}:{port}/api/v2/channels/samsung.remote.control?name={app_b64}"
        if token:
            url += f"&token={token}"
        return url

    def get_state(self) -> dict[str, Any]:
        s = super().get_state()
        s["connected_url"] = self._connected_url
        return s

    def connect(self, wait_seconds: float = 5.0) -> dict[str, Any]:
        self.disconnect()
        self.status = "connecting"
        self.last_error = ""
        last_exc: Exception | None = None

        for secure in (True, False):
            url = self._build_url(secure)
            ws = SimpleWebSocket(url, timeout=5.0)
            try:
                ws.connect()
                self._ws = ws
                self._connected_url = url.split("?")[0]
                # Wait briefly for ms.channel.connect token
                deadline = time.time() + wait_seconds
                while time.time() < deadline:
                    raw = ws.recv_text()
                    if not raw:
                        continue
                    msg = json.loads(raw)
                    ev = msg.get("event")
                    if ev == "ms.channel.connect":
                        token = (msg.get("data") or {}).get("token")
                        if token:
                            self.profile["token"] = token
                            if self._on_update:
                                self._on_update({"token": token})
                        self.status = "connected"
                        return self.get_state()
                    if ev == "ms.channel.unauthorized":
                        self.status = "awaiting_pairing"
                        self.last_error = "Aceite o pedido no ecrã da Samsung TV."
                        return self.get_state()
                self.status = "awaiting_pairing"
                return self.get_state()
            except Exception as exc:
                last_exc = exc
                ws.close()
                self._ws = None

        self.status = "error"
        self.last_error = f"Samsung TV ({self.ip}): {last_exc}"
        return self.get_state()

    def disconnect(self) -> None:
        ws = self._ws
        self._ws = None
        if ws:
            ws.close()
        self.status = "disconnected"
        self._connected_url = ""

    def _ensure_ws(self) -> SimpleWebSocket:
        if self._ws is None or self.status != "connected":
            st = self.connect(wait_seconds=4.0)
            if st["status"] == "awaiting_pairing":
                raise RuntimeError("Aceite a ligação no ecrã da TV Samsung e tente novamente.")
            if not self._ws:
                raise RuntimeError(self.last_error or "Não ligado à TV Samsung.")
        return self._ws

    def send_button(self, name: str) -> None:
        key = BUTTONS_SAMSUNG.get(name.strip().upper())
        if not key:
            raise ValueError(f"Botão não mapeado para Samsung: {name}")
        ws = self._ensure_ws()
        payload = {
            "method": "ms.remote.control",
            "params": {
                "Cmd": "Click",
                "DataOfCmd": key,
                "Option": "false",
                "TypeOfRemote": "SendRemoteKey",
            },
        }
        with self._lock:
            ws.send_text(json.dumps(payload))

    def insert_text(self, text: str, replace: bool = False) -> None:
        ws = self._ensure_ws()
        b64 = base64.b64encode(text.encode("utf-8")).decode("ascii")
        payload = {
            "method": "ms.remote.control",
            "params": {"Cmd": b64, "DataOfCmd": "base64", "TypeOfRemote": "SendInputString"},
        }
        with self._lock:
            ws.send_text(json.dumps(payload))

    def list_apps(self) -> list[dict[str, Any]]:
        ws = self._ensure_ws()
        ws.send_text(
            json.dumps(
                {
                    "method": "ms.channel.emit",
                    "params": {"event": "ed.installedApp.get", "to": "host"},
                }
            )
        )
        deadline = time.time() + 3.0
        while time.time() < deadline:
            raw = ws.recv_text()
            if not raw:
                continue
            msg = json.loads(raw)
            if msg.get("event") == "ed.installedApp.get":
                apps = (msg.get("data") or {}).get("data") or []
                return [{"id": a.get("appId", ""), "title": a.get("name", ""), "icon": ""} for a in apps if a.get("appId")]
        return []

    def launch_app(self, app_id: str, params: dict[str, Any] | None = None) -> None:
        _http_post(f"http://{self.ip}:8001/api/v2/applications/{app_id}", b"", {})


class SamsungLegacyDriver(BaseTVDriver):
    """Samsung E/F/H legacy TCP remote (port 55000)."""

    protocol = "samsung_legacy"

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        self.status = "connected" if _tcp_open(self.ip, 55000, timeout=1.0) else "error"
        return self.get_state()

    def send_button(self, name: str) -> None:
        key = BUTTONS_SAMSUNG.get(name.strip().upper())
        if not key:
            raise ValueError(f"Botão não mapeado para Samsung antiga: {name}")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3.0)
        try:
            sock.connect((self.ip, 55000))
            ip_b64 = base64.b64encode(b"127.0.0.1").decode("ascii")
            mac_b64 = base64.b64encode(b"00-00-00-00-00-00").decode("ascii")
            rem_b64 = base64.b64encode(b"UniversalRemote").decode("ascii")
            app = b"iphone..iapp.samsung"
            msg = (
                b"\x64\x00"
                + bytes([len(ip_b64), 0]) + ip_b64.encode()
                + bytes([len(mac_b64), 0]) + mac_b64.encode()
                + bytes([len(rem_b64), 0]) + rem_b64.encode()
            )
            sock.sendall(b"\x00" + bytes([len(app), 0]) + app + bytes([len(msg), 0]) + msg)
            time.sleep(0.05)
            key_b64 = base64.b64encode(key.encode("ascii"))
            cmd = b"\x00\x00\x00" + bytes([len(key_b64), 0]) + key_b64
            sock.sendall(b"\x00" + bytes([len(app), 0]) + app + bytes([len(cmd), 0]) + cmd)
            self.status = "connected"
        finally:
            sock.close()


class RokuDriver(BaseTVDriver):
    """Roku TV ECP HTTP controller (port 8060)."""

    protocol = "roku"
    supports_apps = True
    supports_text = True

    def get_state(self) -> dict[str, Any]:
        s = super().get_state()
        s["paired"] = True
        s["connected_url"] = f"http://{self.ip}:8060"
        return s

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        try:
            code, _ = _http_get(f"http://{self.ip}:8060/query/device-info", timeout=2.0)
            self.status = "connected" if code == 200 else "error"
            self.last_error = "" if code == 200 else f"HTTP {code}"
        except Exception as exc:
            self.status = "error"
            self.last_error = str(exc)
        return self.get_state()

    def send_button(self, name: str) -> None:
        key = BUTTONS_ROKU.get(name.strip().upper())
        if not key:
            raise ValueError(f"Botão não mapeado para Roku: {name}")
        code, _ = _http_post(f"http://{self.ip}:8060/keypress/{key}", b"", {})
        if code >= 400:
            raise RuntimeError(f"Erro Roku HTTP {code}")
        self.status = "connected"

    def insert_text(self, text: str, replace: bool = False) -> None:
        from urllib.parse import quote
        for ch in text:
            _http_post(f"http://{self.ip}:8060/keypress/Lit_{quote(ch)}", b"", {})

    def list_apps(self) -> list[dict[str, Any]]:
        code, body = _http_get(f"http://{self.ip}:8060/query/apps", timeout=3.0)
        if code != 200:
            return []
        root = ET.fromstring(body)
        return [
            {
                "id": el.attrib.get("id", ""),
                "title": (el.text or "").strip(),
                "icon": f"http://{self.ip}:8060/query/icon/{el.attrib.get('id', '')}",
            }
            for el in root.findall("app")
            if el.attrib.get("id")
        ]

    def launch_app(self, app_id: str, params: dict[str, Any] | None = None) -> None:
        _http_post(f"http://{self.ip}:8060/launch/{app_id}", b"", {})


class PhilipsDriver(BaseTVDriver):
    """Philips JointSpace v1 HTTP controller (port 1925)."""

    protocol = "philips"
    supports_volume_read = True

    def get_state(self) -> dict[str, Any]:
        s = super().get_state()
        s["paired"] = True
        s["connected_url"] = f"http://{self.ip}:1925"
        return s

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        try:
            code, _ = _http_get(f"http://{self.ip}:1925/1/system", timeout=2.0)
            self.status = "connected" if code == 200 else "error"
        except Exception as exc:
            self.status = "error"
            self.last_error = str(exc)
        return self.get_state()

    def send_button(self, name: str) -> None:
        key = BUTTONS_PHILIPS.get(name.strip().upper())
        if not key:
            raise ValueError(f"Botão não mapeado para Philips: {name}")
        _http_post(
            f"http://{self.ip}:1925/1/input/key",
            json.dumps({"key": key}).encode("utf-8"),
            {"Content-Type": "application/json"},
        )
        self.status = "connected"

    def get_volume(self) -> dict[str, Any]:
        code, body = _http_get(f"http://{self.ip}:1925/1/audio/volume", timeout=2.0)
        if code == 200:
            data = json.loads(body)
            return {"volumeStatus": {"volume": data.get("current"), "muteStatus": bool(data.get("muted"))}}
        return super().get_volume()

    def set_volume(self, volume: int) -> None:
        _http_post(
            f"http://{self.ip}:1925/1/audio/volume",
            json.dumps({"current": max(0, min(60, int(volume))), "muted": False}).encode("utf-8"),
            {"Content-Type": "application/json"},
        )


class SonyBraviaDriver(BaseTVDriver):
    """Sony Bravia HTTP JSON-RPC + IRCC controller."""

    protocol = "sony_bravia"
    supports_volume_read = True

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        psk = self.profile.get("password") or self.profile.get("token") or ""
        if psk:
            h["X-Auth-PSK"] = psk
        if extra:
            h.update(extra)
        return h

    def get_state(self) -> dict[str, Any]:
        s = super().get_state()
        s["paired"] = True
        s["connected_url"] = f"http://{self.ip}/sony"
        return s

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        try:
            body = json.dumps({"method": "getPowerStatus", "id": 1, "params": [], "version": "1.0"}).encode("utf-8")
            code, _ = _http_post(f"http://{self.ip}/sony/system", body, self._headers(), timeout=2.0)
            self.status = "connected" if code == 200 else "error"
            self.last_error = (
                "Sony Bravia pediu autenticação (403). Ative 'Pre-Shared Key' nas definições de rede da TV e preencha o campo password/token."
                if code == 403
                else ""
            )
        except Exception as exc:
            self.status = "error"
            self.last_error = str(exc)
        return self.get_state()

    def send_button(self, name: str) -> None:
        code = BUTTONS_SONY_IRCC.get(name.strip().upper())
        if not code:
            raise ValueError(f"Botão não mapeado para Sony Bravia: {name}")
        xml = (
            '<?xml version="1.0"?>'
            '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
            's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
            "<s:Body>"
            '<u:X_SendIRCC xmlns:u="urn:schemas-sony-com:service:IRCC:1">'
            f"<IRCCCode>{code}</IRCCCode>"
            "</u:X_SendIRCC>"
            "</s:Body>"
            "</s:Envelope>"
        ).encode("utf-8")
        headers = self._headers(
            {
                "Content-Type": 'text/xml; charset="utf-8"',
                "SOAPACTION": '"urn:schemas-sony-com:service:IRCC:1#X_SendIRCC"',
            }
        )
        _http_post(f"http://{self.ip}/sony/IRCC", xml, headers, timeout=2.5)
        self.status = "connected"

    def set_volume(self, volume: int) -> None:
        body = json.dumps(
            {"method": "setAudioVolume", "id": 1, "params": [{"volume": str(max(0, min(100, int(volume)))), "target": "speaker"}], "version": "1.0"}
        ).encode("utf-8")
        _http_post(f"http://{self.ip}/sony/audio", body, self._headers(), timeout=2.0)




class DLNAOnlyDriver(BaseTVDriver):
    """Fallback driver for TVs that only expose DLNA (AVTransport + RenderingControl)."""

    protocol = "dlna_only"
    supports_volume_read = True

    def __init__(self, profile: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None) -> None:
        super().__init__(profile, on_update)
        self.dlna = DLNAClient(profile.get("dlna_url", ""))

    def get_state(self) -> dict[str, Any]:
        s = super().get_state()
        s["paired"] = True
        s["connected_url"] = self.profile.get("dlna_url", "")
        s["capabilities"]["dlna_media"] = True
        s["capabilities"]["buttons"] = False
        return s

    def connect(self, wait_seconds: float = 4.0) -> dict[str, Any]:
        if not self.profile.get("dlna_url"):
            self.status = "error"
            self.last_error = "URL DLNA não configurado para esta TV."
            return self.get_state()
        try:
            self.dlna.set_description_url(self.profile["dlna_url"])
            info = self.dlna.fetch_description()
            self.supports_volume_read = bool(info.get("has_rendering_control"))
            self.status = "connected"
            self.last_error = ""
        except Exception as exc:
            self.status = "error"
            self.last_error = f"DLNA: {exc}"
        return self.get_state()

    def send_button(self, name: str) -> None:
        key = name.strip().upper()
        if key == "PLAY":
            self.dlna.play()
        elif key == "PAUSE":
            self.dlna.pause()
        elif key == "STOP":
            self.dlna.stop()
        elif key == "MUTE":
            self.set_mute(not self.dlna.get_mute())
        elif key == "VOLUMEUP":
            self.volume_up()
        elif key == "VOLUMEDOWN":
            self.volume_down()
        else:
            raise NotImplementedError("Controlo por botões não suportado nesta TV (modo apenas DLNA).")

    def get_volume(self) -> dict[str, Any]:
        vol = self.dlna.get_volume()
        mute = False
        try:
            mute = self.dlna.get_mute()
        except Exception:
            pass
        return {"volumeStatus": {"volume": vol, "muteStatus": mute}}

    def set_volume(self, volume: int) -> None:
        self.dlna.set_volume(volume)

    def set_mute(self, mute: bool) -> None:
        self.dlna.set_mute(mute)

    def volume_up(self) -> None:
        cur = self.dlna.get_volume()
        self.dlna.set_volume((cur if cur is not None else 10) + 2)

    def volume_down(self) -> None:
        cur = self.dlna.get_volume()
        self.dlna.set_volume((cur if cur is not None else 10) - 2)

    def media_control(self, action: str) -> None:
        if action == "play":
            self.dlna.play()
        elif action == "pause":
            self.dlna.pause()
        elif action == "stop":
            self.dlna.stop()
        else:
            raise NotImplementedError(f"Ação '{action}' não suportada no modo DLNA.")


def create_driver(profile: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None) -> BaseTVDriver:
    proto = profile.get("protocol", "lg_webos")
    if proto == "lg_webos":
        return LGWebOSDriver(profile, on_update)
    if proto == "lg_netcast":
        return LGNetCastDriver(profile, on_update)
    if proto == "sharp_aquos":
        return SharpAquosDriver(profile, on_update)
    if proto == "samsung_tizen":
        return SamsungTizenDriver(profile, on_update)
    if proto == "samsung_legacy":
        return SamsungLegacyDriver(profile, on_update)
    if proto == "roku":
        return RokuDriver(profile, on_update)
    if proto == "philips":
        return PhilipsDriver(profile, on_update)
    if proto == "sony_bravia":
        return SonyBraviaDriver(profile, on_update)
    if proto == "dlna_only" or (proto == "android_tv" and profile.get("dlna_url")):
        return DLNAOnlyDriver(profile, on_update)
    return BaseTVDriver(profile, on_update)
