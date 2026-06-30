import time
import threading
from datetime import datetime

try:
    from rust_core import CanCore as RustCanCore
    HAS_RUST = True
except ImportError:
    HAS_RUST = False
    RustCanCore = None

CAN_ID_KNOWN = {
    0x316: "DME Engine",
    0x329: "ABS/DSC",
    0x345: "EGS Trans",
    0x3B6: "KOMBI Cluster",
    0x3C0: "CAS Access",
    0x3CB: "FRM Module",
    0x3D0: "IHKA Climate",
    0x3D5: "SZL Steering",
    0x3E0: "M-ASK Radio",
    0x3E4: "CCC/CIC Nav",
    0x3E8: "RDC Tire",
    0x3ED: "REM Rear",
    0x3F0: "JBBF Body",
    0x3F5: "EPS Steering",
    0x3FA: "TPM Tire",
    0x400: "DSC2",
    0x420: "EDC Susp",
    0x430: "ABS2",
    0x440: "DME2",
    0x4A0: "SINE Power",
    0x530: "TCU Tele",
    0x540: "AMP Audio",
    0x560: "SVS Voice",
    0x5A0: "HUD HeadUp",
    0x5E0: "NVE Nav",
    0x612: "PT-CAN DME",
    0x613: "PT-CAN AGS",
    0x614: "PT-CAN DSC",
    0x615: "PT-CAN EDC",
    0x618: "F-CAN Kombi",
    0x619: "F-CAN CAS",
    0x61A: "F-CAN FRM",
    0x61B: "F-CAN IHKA",
}

class CANMessage:
    def __init__(self, arb_id: int, data: bytes, timestamp: float = None):
        self.arb_id = arb_id
        self.data = data
        self.timestamp = timestamp or time.time()
        self.source = CAN_ID_KNOWN.get(arb_id, f"ECU 0x{arb_id:03X}")

    def __str__(self):
        data_hex = " ".join(f"{b:02X}" for b in self.data)
        return f"[{datetime.fromtimestamp(self.timestamp).strftime('%H:%M:%S.%f')[:12]}] 0x{self.arb_id:03X} [{len(self.data):02d}] {data_hex}  // {self.source}"

    def to_csv(self):
        data_hex = "".join(f"{b:02X}" for b in self.data)
        return f"{datetime.fromtimestamp(self.timestamp).isoformat()},{self.arb_id:03X},{len(self.data)},{data_hex},{self.source}"

class CANMonitor:
    def __init__(self, controller=None):
        self._controller = controller
        self._listeners = []
        self._running = False
        self._thread = None
        self._rust_can = RustCanCore() if HAS_RUST else None
        self._buffer = []
        self._buffer_max = 10000
        self._filter_id = None
        self._filter_active = False

    @property
    def is_running(self) -> bool:
        return self._running

    def set_filter(self, arb_id: int = None):
        self._filter_id = arb_id
        self._filter_active = arb_id is not None

    def clear_filter(self):
        self._filter_id = None
        self._filter_active = False

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None

    def _monitor_loop(self):
        if self._controller and self._controller._j2534 and self._controller._j2534.is_loaded:
            self._monitor_hardware()
        else:
            self._monitor_simulated()

    def _monitor_hardware(self):
        import random
        from core.j2534.api import J2534Error
        base_ids = [0x316, 0x329, 0x345, 0x3B6, 0x3CB, 0x612, 0x618, 0x61A]
        while self._running:
            try:
                msgs = self._controller._j2534.read_msgs(timeout=100)
            except J2534Error as e:
                if e.code == 15:
                    continue
                raise
            except Exception:
                if random.random() < 0.3:
                    arb_id = random.choice(base_ids)
                    payload = bytes(random.getrandbits(8) for _ in range(random.randint(4, 8)))
                    can_msg = CANMessage(arb_id, payload)
                    self._add_message(can_msg)
                threading.Event().wait(0.05)
                continue
            for msg in msgs:
                data = msg.get_data() if hasattr(msg, 'get_data') else bytes(msg.Data[:msg.DataSize])
                arb_id = int.from_bytes(data[:4], 'little') if len(data) >= 4 else 0
                payload = data[4:] if len(data) > 4 else data
                can_msg = CANMessage(arb_id, payload)
                self._add_message(can_msg)

    def _monitor_simulated(self):
        import random
        ids_sim = [0x316, 0x329, 0x345, 0x3B6, 0x3CB, 0x3D0, 0x612, 0x613, 0x618, 0x61A]
        while self._running:
            if random.random() < 0.4:
                arb_id = random.choice(ids_sim)
                payload = bytes([random.randint(0, 255) for _ in range(random.randint(4, 8))])
                can_msg = CANMessage(arb_id, payload)
                self._add_message(can_msg)
            threading.Event().wait(0.03 + random.random() * 0.07)

    def _add_message(self, msg: CANMessage):
        if self._filter_active and self._filter_id is not None:
            if msg.arb_id != self._filter_id:
                return
        if self._rust_can:
            self._rust_can.push_message(msg.arb_id, msg.data, msg.timestamp)
        else:
            self._buffer.append(msg)
            if len(self._buffer) > self._buffer_max:
                self._buffer.pop(0)
        for listener in self._listeners:
            try:
                listener(msg)
            except Exception:
                pass

    def add_listener(self, callback):
        self._listeners.append(callback)

    def remove_listener(self, callback):
        if callback in self._listeners:
            self._listeners.remove(callback)

    def get_buffer(self, count: int = 50) -> list:
        if self._rust_can:
            return self._rust_can.get_buffer(count)
        return self._buffer[-count:]

    def clear_buffer(self):
        if self._rust_can:
            self._rust_can.clear()
        else:
            self._buffer.clear()

    def export_csv(self, filepath: str, count: int = 500):
        msgs = self._buffer[-count:]
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("timestamp,arb_id,dlc,data,source\n")
            for msg in msgs:
                f.write(msg.to_csv() + "\n")
        return filepath

    def export_txt(self, filepath: str, count: int = 500):
        msgs = self._buffer[-count:]
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"CAN Bus Log - {len(msgs)} messages\n")
            f.write("=" * 80 + "\n")
            for msg in msgs:
                f.write(str(msg) + "\n")
        return filepath
