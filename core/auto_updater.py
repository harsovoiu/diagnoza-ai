import os, json, sys, threading, subprocess, tempfile, shutil, zipfile, time, hashlib
from pathlib import Path
from typing import Optional, Callable

try:
    from urllib.request import urlopen, Request
    from urllib.error import URLError
    HAS_NET = True
except ImportError:
    HAS_NET = False

GITHUB_API = "https://api.github.com/repos/harsovoiu/diagnoza-ai/releases/latest"
GITHUB_DL = "https://github.com/harsovoiu/diagnoza-ai/releases/latest/download"
CURRENT_VERSION = "2.2.0"
APP_EXE = "EuroDiagAIPro.exe"


class AutoUpdater:
    def __init__(self, app_dir: str = "", on_update_available: Callable = None,
                 on_progress: Callable = None, on_complete: Callable = None):
        self._app_dir = app_dir or self._detect_app_dir()
        self._on_update = on_update_available
        self._on_progress = on_progress
        self._on_complete = on_complete
        self._latest_ver = None
        self._dl_path = None
        self._checked = False

    def _detect_app_dir(self) -> str:
        if getattr(sys, 'frozen', False):
            return os.path.dirname(sys.executable)
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def get_current_version(self) -> str:
        _ver_file = os.path.join(self._app_dir, "version.txt")
        if os.path.exists(_ver_file):
            return open(_ver_file).read().strip()
        return CURRENT_VERSION

    def check_now(self) -> Optional[str]:
        if not HAS_NET:
            return None
        try:
            req = Request(GITHUB_API, headers={
                "User-Agent": "EuroDiagAI/2.0", "Accept": "application/json"
            })
            resp = urlopen(req, timeout=5)
            data = json.loads(resp.read().decode())
            tag = data.get("tag_name", "").lstrip("v")
            self._latest_ver = tag
            self._checked = True
            if self._is_newer(tag, self.get_current_version()):
                return tag
        except Exception:
            pass
        return None

    def check_background(self):
        threading.Thread(target=self._bg_check, daemon=True).start()

    def _bg_check(self):
        result = self.check_now()
        if result and self._on_update:
            self._on_update(result)

    def download_update(self, version: str, progress_cb: Callable = None) -> Optional[str]:
        if not HAS_NET:
            return None
        dl_url = f"{GITHUB_DL}/EuroDiagAIPro_v{version}.zip"
        tmp = tempfile.gettempdir()
        zip_path = os.path.join(tmp, f"EuroDiagAIPro_v{version}.zip")
        try:
            req = Request(dl_url, headers={"User-Agent": "EuroDiagAI/2.0"})
            with urlopen(req, timeout=30) as resp:
                total = int(resp.headers.get("content-length", 0))
                data = bytearray()
                chunk_size = 65536
                downloaded = 0
                while True:
                    chunk = resp.read(chunk_size)
                    if not chunk:
                        break
                    data.extend(chunk)
                    downloaded += len(chunk)
                    if progress_cb and total > 0:
                        progress_cb(downloaded, total)
            with open(zip_path, "wb") as f:
                f.write(data)
            self._dl_path = zip_path
            return zip_path
        except URLError:
            return None

    def apply_update(self, zip_path: str = None, restart: bool = True) -> bool:
        path = zip_path or self._dl_path
        if not path or not os.path.exists(path):
            return False
        extract_to = tempfile.mkdtemp(prefix="eurodiag_upd_")
        try:
            with zipfile.ZipFile(path, "r") as z:
                z.extractall(extract_to)
        except Exception:
            shutil.rmtree(extract_to, ignore_errors=True)
            return False
        updater_script = self._write_updater_ps1(extract_to)
        if self._on_progress:
            self._on_progress(100, 100)
        subprocess.Popen(
            ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", updater_script],
            shell=False, creationflags=subprocess.CREATE_NO_WINDOW
        )
        if restart:
            sys.exit(0)
        return True

    def _write_updater_ps1(self, source_dir: str) -> str:
        target = self._app_dir
        exe_name = APP_EXE
        script = f"""$src = '{source_dir}'
$dst = '{target}'
$exe = '{exe_name}'
$log = Join-Path $dst 'update_log.txt'
Start-Sleep -Seconds 2
try {{
    if (Test-Path (Join-Path $dst $exe)) {{
        $retry = 5
        do {{
            Start-Sleep -Milliseconds 500
            $retry--
        }} while ((Get-Process -Name ([System.IO.Path]::GetFileNameWithoutExtension($exe)) -ErrorAction SilentlyContinue) -and $retry -gt 0)
    }}
    Copy-Item -Path (Join-Path $src '*') -Destination $dst -Recurse -Force
    Remove-Item -Path $src -Recurse -Force
    "OK $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File $log -Encoding utf8
    Start-Process -FilePath (Join-Path $dst $exe)
}} catch {{
    "FAIL: $_" | Out-File $log -Encoding utf8
}}
"""
        ps_path = os.path.join(tempfile.gettempdir(), "eurodiag_update.ps1")
        with open(ps_path, "w", encoding="utf-8") as f:
            f.write(script)
        return ps_path

    def _is_newer(self, v1: str, v2: str) -> bool:
        try:
            p1 = tuple(int(x) for x in v1.split("."))
            p2 = tuple(int(x) for x in v2.split("."))
            return p1 > p2
        except Exception:
            return False

    def get_latest_version(self) -> Optional[str]:
        return self._latest_ver
