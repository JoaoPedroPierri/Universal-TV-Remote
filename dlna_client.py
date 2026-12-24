"""Pure-stdlib UPnP/DLNA MediaRenderer client (AVTransport + RenderingControl) & SSDP discovery."""

from __future__ import annotations

import html
import mimetypes
import re
import socket
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any
from urllib.parse import urljoin


MIME_FALLBACKS = {
    ".mp4": "video/mp4",
    ".m4v": "video/mp4",
    ".mkv": "video/x-matroska",
    ".webm": "video/webm",
    ".mov": "video/quicktime",
    ".avi": "video/x-msvideo",
    ".wmv": "video/x-ms-wmv",
    ".ts": "video/mp2t",
    ".mp3": "audio/mpeg",
    ".flac": "audio/flac",
    ".wav": "audio/wav",
    ".m4a": "audio/mp4",
    ".aac": "audio/aac",
    ".ogg": "audio/ogg",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
}


def guess_mime(filename: str) -> str:
    lower = filename.lower()
    for ext, mime in MIME_FALLBACKS.items():
        if lower.endswith(ext):
            return mime
    guessed, _ = mimetypes.guess_type(filename)
    return guessed or "application/octet-stream"


def media_category(mime: str) -> str:
    if mime.startswith("video/"):
        return "video"
    if mime.startswith("audio/"):
        return "audio"
    if mime.startswith("image/"):
        return "image"
    return "other"


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def discover_lg_devices(local_ip: str = "", timeout: float = 2.5) -> list[dict[str, Any]]:
    """Send SSDP M-SEARCH to discover LG webOS TVs and DLNA MediaRenderers on the LAN."""
    found: dict[str, dict[str, Any]] = {}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.settimeout(timeout)
    try:
        if local_ip:
            try:
                sock.bind((local_ip, 0))
            except OSError:
                pass
        targets = [
            "urn:schemas-upnp-org:device:MediaRenderer:1",
            "urn:lge-com:service:webos-second-screen:1",
        ]
        for st in targets:
            msg = (
                "M-SEARCH * HTTP/1.1\r\n"
                "HOST: 239.255.255.250:1900\r\n"
                'MAN: "ssdp:discover"\r\n'
                "MX: 2\r\n"
                f"ST: {st}\r\n"
                "\r\n"
            )
            try:
                sock.sendto(msg.encode("ascii"), ("239.255.255.250", 1900))
            except OSError:
                pass

        while True:
            try:
                data, addr = sock.recvfrom(65535)
            except socket.timeout:
                break
            except OSError:
                break

            text = data.decode("iso-8859-1", errors="ignore")
            ip = addr[0]
            loc_match = re.search(r"(?im)^LOCATION:\s*(.+)$", text)
            srv_match = re.search(r"(?im)^SERVER:\s*(.+)$", text)
            location = loc_match.group(1).strip() if loc_match else ""
            server = srv_match.group(1).strip() if srv_match else ""

            entry = found.setdefault(
                ip,
                {
                    "ip": ip,
                    "server": server,
                    "friendlyName": ip,
                    "modelName": "",
                    "dlna_url": "",
                    "is_webos": False,
                },
            )
            if "webos" in server.lower() or "lge" in server.lower():
                entry["is_webos"] = True
            if location and ("dmr" in text.lower() or "mediarenderer" in text.lower() or "dlna" in server.lower()):
                entry["dlna_url"] = location
            elif location and not entry["dlna_url"]:
                entry["dlna_url"] = location
    finally:
        sock.close()

    # Enrich with friendlyName/modelName from XML
    for entry in found.values():
        if entry["dlna_url"]:
            try:
                info = DLNAClient(entry["dlna_url"]).fetch_description()
                entry["friendlyName"] = info.get("friendlyName") or entry["ip"]
                entry["modelName"] = info.get("modelName") or ""
                entry["has_dlna"] = bool(info.get("has_av_transport"))
                entry["has_rendering_control"] = bool(info.get("has_rendering_control"))
            except Exception:
                entry["has_dlna"] = False
                entry["has_rendering_control"] = False
    return list(found.values())


class DLNAClient:
    """Controls a DLNA MediaRenderer (AVTransport + RenderingControl)."""

    AV_SERVICE = "urn:schemas-upnp-org:service:AVTransport:1"
    RC_SERVICE = "urn:schemas-upnp-org:service:RenderingControl:1"

    def __init__(self, description_url: str) -> None:
        self.description_url = description_url
        self.av_control_url = ""
        self.rc_control_url = ""
        self.friendly_name = ""
        self.model_name = ""

    def set_description_url(self, url: str) -> None:
        if url != self.description_url:
            self.description_url = url
            self.av_control_url = ""
            self.rc_control_url = ""

    def fetch_description(self) -> dict[str, Any]:
        req = urllib.request.Request(self.description_url, method="GET")
        with urllib.request.urlopen(req, timeout=4) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)

        friendly = ""
        model = ""
        av_url = ""
        rc_url = ""

        for elem in root.iter():
            tag = _strip_ns(elem.tag)
            if tag == "friendlyName" and not friendly and elem.text:
                friendly = elem.text.strip()
            elif tag == "modelName" and not model and elem.text:
                model = elem.text.strip()
            elif tag == "service":
                svc_type = ""
                ctrl_url = ""
                for child in elem:
                    ctag = _strip_ns(child.tag)
                    if ctag == "serviceType" and child.text:
                        svc_type = child.text.strip()
                    elif ctag == "controlURL" and child.text:
                        ctrl_url = child.text.strip()
                if svc_type == self.AV_SERVICE and ctrl_url:
                    av_url = urljoin(self.description_url, ctrl_url)
                elif svc_type == self.RC_SERVICE and ctrl_url:
                    rc_url = urljoin(self.description_url, ctrl_url)

        self.friendly_name = friendly
        self.model_name = model
        self.av_control_url = av_url
        self.rc_control_url = rc_url

        return {
            "friendlyName": friendly,
            "modelName": model,
            "has_av_transport": bool(av_url),
            "has_rendering_control": bool(rc_url),
            "av_control_url": av_url,
            "rc_control_url": rc_url,
        }

    def _ensure_urls(self) -> None:
        if not self.av_control_url and not self.rc_control_url:
            self.fetch_description()
        if not self.av_control_url:
            raise RuntimeError("Não foi encontrado o serviço AVTransport (DLNA) na TV.")

    def _ensure_rc_url(self) -> None:
        if not self.rc_control_url:
            self.fetch_description()
        if not self.rc_control_url:
            raise RuntimeError("Não foi encontrado o serviço RenderingControl (volume DLNA) na TV.")

    def _soap_call(
        self,
        control_url: str,
        service_type: str,
        action: str,
        args: dict[str, Any],
        timeout: float = 6.0,
    ) -> dict[str, str]:
        inner = "".join(
            f"<{k}>{html.escape(str(v))}</{k}>" for k, v in args.items()
        )
        envelope = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
            's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
            "<s:Body>"
            f'<u:{action} xmlns:u="{service_type}">'
            f"{inner}"
            f"</u:{action}>"
            "</s:Body>"
            "</s:Envelope>"
        ).encode("utf-8")

        headers = {
            "Content-Type": 'text/xml; charset="utf-8"',
            "SOAPACTION": f'"{service_type}#{action}"',
        }
        req = urllib.request.Request(control_url, data=envelope, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                resp_bytes = resp.read()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            err_match = re.search(r"<errorDescription>(.*?)</errorDescription>", body)
            detail = err_match.group(1) if err_match else f"HTTP {exc.code}"
            raise RuntimeError(f"Erro DLNA ({action}): {detail}") from exc

        result: dict[str, str] = {}
        try:
            root = ET.fromstring(resp_bytes)
            for elem in root.iter():
                tag = _strip_ns(elem.tag)
                if tag not in ("Envelope", "Body", f"{action}Response") and elem.text is not None:
                    result[tag] = elem.text.strip()
        except ET.ParseError:
            pass
        return result

    @staticmethod
    def _build_didl(url: str, title: str, mime: str) -> str:
        cat = media_category(mime)
        if cat == "video":
            upnp_class = "object.item.videoItem"
            dlna_flags = "DLNA.ORG_OP=01;DLNA.ORG_FLAGS=01700000000000000000000000000000"
        elif cat == "audio":
            upnp_class = "object.item.audioItem.musicTrack"
            dlna_flags = "DLNA.ORG_OP=01;DLNA.ORG_FLAGS=01700000000000000000000000000000"
        elif cat == "image":
            upnp_class = "object.item.imageItem.photo"
            dlna_flags = "DLNA.ORG_OP=00;DLNA.ORG_FLAGS=00D00000000000000000000000000000"
        else:
            upnp_class = "object.item"
            dlna_flags = "*"

        safe_title = html.escape(title)
        safe_url = html.escape(url)
        proto = f"http-get:*:{mime}:{dlna_flags}"
        return (
            '<DIDL-Lite xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" '
            'xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/" '
            'xmlns:dlna="urn:schemas-dlna-org:metadata-1-0/">'
            '<item id="0" parentID="-1" restricted="1">'
            f"<dc:title>{safe_title}</dc:title>"
            f"<upnp:class>{upnp_class}</upnp:class>"
            f'<res protocolInfo="{proto}">{safe_url}</res>'
            "</item>"
            "</DIDL-Lite>"
        )

    def cast_url(self, media_url: str, title: str = "Media", mime: str = "") -> dict[str, Any]:
        self._ensure_urls()
        if not mime:
            mime = guess_mime(media_url.split("?")[0])
        didl = self._build_didl(media_url, title, mime)

        # Stop any active item cleanly first (ignore errors if nothing playing)
        try:
            self.stop()
        except Exception:
            pass

        self._soap_call(
            self.av_control_url,
            self.AV_SERVICE,
            "SetAVTransportURI",
            {
                "InstanceID": 0,
                "CurrentURI": media_url,
                "CurrentURIMetaData": didl,
            },
        )
        self._soap_call(
            self.av_control_url,
            self.AV_SERVICE,
            "Play",
            {"InstanceID": 0, "Speed": 1},
        )
        return {"ok": True, "url": media_url, "title": title, "mime": mime}

    def play(self) -> None:
        self._ensure_urls()
        self._soap_call(self.av_control_url, self.AV_SERVICE, "Play", {"InstanceID": 0, "Speed": 1})

    def pause(self) -> None:
        self._ensure_urls()
        self._soap_call(self.av_control_url, self.AV_SERVICE, "Pause", {"InstanceID": 0})

    def stop(self) -> None:
        self._ensure_urls()
        self._soap_call(self.av_control_url, self.AV_SERVICE, "Stop", {"InstanceID": 0})

    def seek(self, hh_mm_ss: str) -> None:
        self._ensure_urls()
        if not re.match(r"^\d{1,2}:\d{2}:\d{2}$", hh_mm_ss):
            raise ValueError("Use o formato HH:MM:SS (ex.: 00:02:30)")
        self._soap_call(
            self.av_control_url,
            self.AV_SERVICE,
            "Seek",
            {"InstanceID": 0, "Unit": "REL_TIME", "Target": hh_mm_ss},
        )

    def get_volume(self) -> int | None:
        self._ensure_rc_url()
        res = self._soap_call(
            self.rc_control_url,
            self.RC_SERVICE,
            "GetVolume",
            {"InstanceID": 0, "Channel": "Master"},
        )
        raw = res.get("CurrentVolume", "")
        return int(raw) if raw.isdigit() else None

    def set_volume(self, volume: int) -> None:
        self._ensure_rc_url()
        v = max(0, min(100, int(volume)))
        self._soap_call(
            self.rc_control_url,
            self.RC_SERVICE,
            "SetVolume",
            {"InstanceID": 0, "Channel": "Master", "DesiredVolume": v},
        )

    def get_mute(self) -> bool:
        self._ensure_rc_url()
        res = self._soap_call(
            self.rc_control_url,
            self.RC_SERVICE,
            "GetMute",
            {"InstanceID": 0, "Channel": "Master"},
        )
        return res.get("CurrentMute", "0") in ("1", "true", "True")

    def set_mute(self, mute: bool) -> None:
        self._ensure_rc_url()
        self._soap_call(
            self.rc_control_url,
            self.RC_SERVICE,
            "SetMute",
            {"InstanceID": 0, "Channel": "Master", "DesiredMute": 1 if mute else 0},
        )

    def get_status(self) -> dict[str, Any]:
        self._ensure_urls()
        transport = self._soap_call(
            self.av_control_url,
            self.AV_SERVICE,
            "GetTransportInfo",
            {"InstanceID": 0},
        )
        position = self._soap_call(
            self.av_control_url,
            self.AV_SERVICE,
            "GetPositionInfo",
            {"InstanceID": 0},
        )
        return {
            "state": transport.get("CurrentTransportState", "UNKNOWN"),
            "status": transport.get("CurrentTransportStatus", ""),
            "rel_time": position.get("RelTime", "0:00:00"),
            "duration": position.get("TrackDuration", "0:00:00"),
            "uri": position.get("TrackURI", ""),
        }
