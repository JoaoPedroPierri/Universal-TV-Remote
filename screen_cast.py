"""Live screen capture & MPEG-TS streaming manager via FFmpeg for DLNA TVs."""

from __future__ import annotations

import shutil
import subprocess
import sys
import threading
import time
from typing import Iterator, Optional


class ScreenCastManager:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._proc: Optional[subprocess.Popen[bytes]] = None
        self._active = False
        self._fps = 24
        self._resolution = "1280x720"
        self._bitrate = "3000k"
        self._started_at: Optional[float] = None
        self._last_error: str = ""

    @staticmethod
    def has_ffmpeg() -> bool:
        return shutil.which("ffmpeg") is not None

    def status(self) -> dict:
        with self._lock:
            running = self._active and self._proc is not None and self._proc.poll() is None
            if self._active and not running:
                self._active = False
            return {
                "active": running,
                "has_ffmpeg": self.has_ffmpeg(),
                "fps": self._fps,
                "resolution": self._resolution,
                "bitrate": self._bitrate,
                "uptime_seconds": int(time.time() - self._started_at) if running and self._started_at else 0,
                "last_error": self._last_error,
            }

    def build_command(self, fps: int, resolution: str, bitrate: str) -> list[str]:
        ffmpeg = shutil.which("ffmpeg") or "ffmpeg"
        if sys.platform.startswith("win"):
            input_args = [
                "-f", "gdigrab",
                "-framerate", str(fps),
                "-draw_mouse", "1",
                "-i", "desktop",
            ]
        elif sys.platform == "darwin":
            input_args = [
                "-f", "avfoundation",
                "-framerate", str(fps),
                "-i", "1:none",
            ]
        else:
            input_args = [
                "-f", "x11grab",
                "-framerate", str(fps),
                "-i", ":0.0",
            ]

        w, h = resolution.split("x")
        vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2"

        return [
            ffmpeg,
            "-loglevel", "error",
            *input_args,
            "-vf", vf,
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-tune", "zerolatency",
            "-pix_fmt", "yuv420p",
            "-b:v", bitrate,
            "-maxrate", bitrate,
            "-bufsize", bitrate,
            "-g", str(fps * 2),
            "-keyint_min", str(fps),
            "-an",
            "-f", "mpegts",
            "-mpegts_flags", "resend_headers",
            "pipe:1",
        ]

    def stop(self) -> None:
        with self._lock:
            self._active = False
            proc = self._proc
            self._proc = None
            self._started_at = None
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=2)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

    def stream_generator(
        self,
        fps: int = 24,
        resolution: str = "1280x720",
        bitrate: str = "3000k",
    ) -> Iterator[bytes]:
        self.stop()
        cmd = self.build_command(fps=fps, resolution=resolution, bitrate=bitrate)
        with self._lock:
            self._fps = fps
            self._resolution = resolution
            self._bitrate = bitrate
            self._last_error = ""
            try:
                self._proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    bufsize=0,
                )
                self._active = True
                self._started_at = time.time()
            except Exception as exc:
                self._last_error = str(exc)
                self._active = False
                return

        proc = self._proc
        try:
            while proc and proc.stdout:
                chunk = proc.stdout.read(32768)
                if not chunk:
                    break
                yield chunk
        finally:
            self.stop()
