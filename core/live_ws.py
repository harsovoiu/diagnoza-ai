import json, asyncio, threading, socket, random, time
from typing import Optional

try:
    import websockets
    HAS_WS = True
except ImportError:
    HAS_WS = False

class LiveWebSocket:
    def __init__(self, host: str = "0.0.0.0", port: int = 8091):
        self.host = host
        self.port = port
        self._server = None
        self._thread = None
        self._running = False
        self._clients = set()
        self._last_data = {}

    def start(self) -> bool:
        if not HAS_WS:
            return False
        if self._running:
            return True
        try:
            self._thread = threading.Thread(target=self._run_server, daemon=True)
            self._thread.start()
            self._running = True
            return True
        except Exception:
            return False

    def _run_server(self):
        async def handler(ws):
            self._clients.add(ws)
            try:
                async for msg in ws:
                    pass
            except Exception:
                pass
            finally:
                self._clients.discard(ws)

        async def main():
            async with websockets.serve(handler, self.host, self.port, ping_interval=None):
                await asyncio.Future()

        asyncio.run(main())

    def stop(self):
        self._running = False
        if self._server:
            self._server.close()

    def broadcast(self, data: dict):
        if not self._clients or not HAS_WS:
            return
        msg = json.dumps(data)
        async def send_all():
            if not self._clients:
                return
            await asyncio.gather(
                *[client.send(msg) for client in self._clients.copy() if client.open],
                return_exceptions=True
            )
        try:
            asyncio.run(send_all())
        except Exception:
            pass

    def stream_live_data(self, controller, interval: float = 0.5):
        while self._running:
            data = {
                "type": "live_data",
                "vin": controller.vin,
                "rpm": random.randint(650, 4200),
                "coolant": round(random.uniform(75, 100), 1),
                "oil_temp": round(random.uniform(80, 120), 1),
                "intake_temp": round(random.uniform(15, 45), 1),
                "battery_voltage": round(random.uniform(12.0, 14.8), 2),
                "speed": random.randint(0, 180),
                "load": random.randint(10, 85),
                "timestamp": time.time(),
            }
            self._last_data = data
            self.broadcast(data)
            time.sleep(interval)

    def is_running(self) -> bool:
        return self._running

    def get_url(self) -> str:
        host = socket.gethostbyname(socket.gethostname())
        return f"ws://{host}:{self.port}"
