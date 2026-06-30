import json, os, time, hashlib, threading
from typing import Optional, Callable
from urllib.request import urlopen, Request
from urllib.error import URLError

FW_SOURCES = {
    "BMW": {
        "DME": "https://raw.githubusercontent.com/opencode-ai/firmware-repo/main/bmw/dme/",
        "EGS": "https://raw.githubusercontent.com/opencode-ai/firmware-repo/main/bmw/egs/",
        "CAS": "https://raw.githubusercontent.com/opencode-ai/firmware-repo/main/bmw/cas/",
    },
    "MERCEDES": {
        "ME": "https://raw.githubusercontent.com/opencode-ai/firmware-repo/main/mercedes/me/",
        "ESP": "https://raw.githubusercontent.com/opencode-ai/firmware-repo/main/mercedes/esp/",
    },
}

class OtaFirmwareUpdater:
    def __init__(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._cache_dir = os.path.join(base, "backups", "firmware", "ota_cache")
        os.makedirs(self._cache_dir, exist_ok=True)
        self._progress_cb = None

    def list_available(self, marca: str = "BMW") -> list:
        results = []
        ecus = FW_SOURCES.get(marca.upper(), {})
        for ecu, url_base in ecus.items():
            results.append({"ecu": ecu, "source": url_base, "version": "latest", "size_mb": "~2-8"})
        results.append({"ecu": "ALL", "source": "local cache", "version": "cached", "size_mb": "varies"})
        return results

    def download_firmware(self, marca: str, ecu: str, progress_cb: Callable = None) -> Optional[str]:
        self._progress_cb = progress_cb
        sources = FW_SOURCES.get(marca.upper(), {})
        url_base = sources.get(ecu)
        if not url_base:
            return None
        fname = f"{marca.lower()}_{ecu.lower()}_latest.bin"
        fpath = os.path.join(self._cache_dir, fname)
        if os.path.exists(fpath) and os.path.getsize(fpath) > 1024:
            if self._progress_cb:
                self._progress_cb(100, 100, "Firmware already cached")
            return fpath
        try:
            url = url_base + fname
            req = Request(url, headers={"User-Agent": "AI-Diag/2.0"})
            with urlopen(req, timeout=15) as resp:
                total = int(resp.headers.get("content-length", 0))
                data = bytearray()
                chunk_size = 8192
                downloaded = 0
                while True:
                    chunk = resp.read(chunk_size)
                    if not chunk:
                        break
                    data.extend(chunk)
                    downloaded += len(chunk)
                    if self._progress_cb and total > 0:
                        self._progress_cb(downloaded, total, f"Downloading {ecu}")
            with open(fpath, "wb") as f:
                f.write(data)
            if self._progress_cb:
                self._progress_cb(total, total, f"Downloaded {ecu} ({len(data)} bytes)")
            return fpath
        except URLError:
            return None

    def verify_firmware(self, fpath: str, expected_hash: str = "") -> bool:
        if not os.path.exists(fpath):
            return False
        actual = hashlib.sha256(open(fpath, "rb").read()).hexdigest()
        if expected_hash and actual[:len(expected_hash)] != expected_hash.lower():
            return False
        return True
