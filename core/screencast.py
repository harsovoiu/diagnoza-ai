import os, time, json, threading, socket, base64, struct
from typing import Optional
try:
    from http.server import HTTPServer, BaseHTTPRequestHandler
except ImportError:
    HTTPServer = None

_SCREENSHOTS_DIR = None
def _get_dir():
    global _SCREENSHOTS_DIR
    if _SCREENSHOTS_DIR is None:
        _SCREENSHOTS_DIR = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "backups", "screencast"
        )
        os.makedirs(_SCREENSHOTS_DIR, exist_ok=True)
    return _SCREENSHOTS_DIR

class ScreencastHandler(BaseHTTPRequestHandler):
    _last_frame = b""
    _frame_lock = threading.Lock()

    @classmethod
    def set_frame(cls, data: bytes):
        with cls._frame_lock:
            cls._last_frame = data

    def do_GET(self):
        if self.path == "/live":
            with self._frame_lock:
                frame = self._last_frame
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(frame)))
            self.end_headers()
            self.wfile.write(frame)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"""
            <html><body style="background:#000;margin:0">
            <img src="/live" style="width:100vw;height:100vh;object-fit:contain"
                 onerror="setTimeout(()=>this.src='/live?'+Date.now(),1000)"
                 onload="setTimeout(()=>this.src='/live?'+Date.now(),500)">
            </body></html>
            """)

    def log_message(self, fmt, *args):
        pass

class ScreencastServer:
    def __init__(self, port: int = 8090):
        self.port = port
        self._server = None
        self._thread = None
        self._running = False

    def start(self) -> bool:
        if HTTPServer is None:
            return False
        if self._running:
            return True
        try:
            self._server = HTTPServer(("0.0.0.0", self.port), ScreencastHandler)
            self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
            self._thread.start()
            self._running = True
            return True
        except Exception:
            return False

    def stop(self):
        self._running = False
        if self._server:
            self._server.shutdown()
            self._server = None

    def is_running(self) -> bool:
        return self._running

    def broadcast_frame(self, jpeg_data: bytes):
        ScreencastHandler.set_frame(jpeg_data)

    def get_url(self) -> str:
        host = socket.gethostbyname(socket.gethostname())
        return f"http://{host}:{self.port}/live"
