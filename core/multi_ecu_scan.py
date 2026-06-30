import threading, time, queue
from typing import Optional

class MultiEcuScanner:
    def __init__(self, controller):
        self._ctrl = controller
        self._results = {}
        self._errors = {}
        self._running = False

    def scan_parallel(self, ecus: list, timeout_per: float = 2.0) -> dict:
        self._results = {}
        self._errors = {}
        self._running = True

        def scan_one(tx, rx, idx):
            try:
                from core.j2534.api import J2534API
                from core.uds.client import UDSClient
                from core.uds.services import DiagnosticSession
                j2534 = self._ctrl._j2534
                uds = UDSClient(j2534, tx_id=tx, rx_id=rx)
                uds._setup_filters()
                uds.open_session(DiagnosticSession.EXTENDED)
                vin = uds.read_vin()
                dtcs = uds.read_dtc()
                uds.close_session()
                self._results[idx] = {"address": f"0x{tx:03X}", "vin": vin, "dtcs": dtcs, "status": "ok"}
            except Exception as e:
                self._results[idx] = {"address": f"0x{tx:03X}", "status": "error", "error": str(e)}

        threads = []
        for i, (tx, rx) in enumerate(ecus):
            t = threading.Thread(target=scan_one, args=(tx, rx, i), daemon=True)
            threads.append(t)
            t.start()
        for t in threads:
            t.join(timeout=timeout_per)
        self._running = False
        return self._results

    def scan_all_known(self, marca: str = "BMW") -> dict:
        from core.topology import ECU_DATABASE
        ecus = [(int(k, 16), int(k, 16) + 8) for k, v in ECU_DATABASE.items() if marca.upper() in v.get("brand", [])]
        return self.scan_parallel(ecus, timeout_per=1.5)
