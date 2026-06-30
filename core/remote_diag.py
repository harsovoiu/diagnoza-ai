import json, threading, time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

_controller_ref = None
_server = None
_thread = None

class _DiagAPIHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass
    def _json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        global _controller_ref
        ctrl = _controller_ref
        if parsed.path == "/status":
            info = ctrl.get_hardware_info() if ctrl else {"state": "no_controller"}
            self._json(info)
        elif parsed.path == "/vin":
            self._json({"vin": ctrl.vin if ctrl else ""})
        elif parsed.path == "/dtcs":
            if ctrl and ctrl.is_uds_connected:
                scan = ctrl.run_diagnostic_scan()
                self._json({"dtcs": scan.get("dtcs", [])})
            else:
                self._json({"dtcs": [], "simulated": True})
        elif parsed.path == "/topology":
            ecus = ctrl.topology_scan() if ctrl else []
            self._json({"ecus": ecus, "count": len(ecus)})
        elif parsed.path == "/can_stats":
            stats = ctrl.can_bus_stats() if ctrl else {}
            self._json(stats)
        elif parsed.path == "/predict":
            dtcs = qs.get("dtc", [])
            p = ctrl.ai_predictor.predict(dtcs) if ctrl else {}
            self._json(p)
        elif parsed.path == "/snapshots":
            from core.snapshot import SessionSnapshot
            self._json(SessionSnapshot.list_snapshots())
        else:
            self._json({"error": "unknown"}, 404)
    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode() if length else "{}"
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            data = {}
        global _controller_ref
        ctrl = _controller_ref
        if parsed.path == "/scan":
            threading.Thread(target=ctrl.run_diagnostic_scan, daemon=True).start() if ctrl else None
            self._json({"status": "started"})
        elif parsed.path == "/clear":
            r = ctrl.clear_errors() if ctrl else {"message": "no_controller"}
            self._json(r)
        else:
            self._json({"error": "unknown"}, 404)
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

def start_remote_server(controller, port=8089):
    global _controller_ref, _server, _thread
    _controller_ref = controller
    _server = HTTPServer(("0.0.0.0", port), _DiagAPIHandler)
    _thread = threading.Thread(target=_server.serve_forever, daemon=True)
    _thread.start()
    return f"http://localhost:{port}"

def stop_remote_server():
    global _server, _thread
    if _server:
        _server.shutdown()
        _server = None
        _thread = None
