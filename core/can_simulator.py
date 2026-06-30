import random, time, threading
from typing import Callable, Optional

CAN_SIM_PROFILES = {
    "BMW_E70": {
        "ids": {
            0x0A0: "DME_1", 0x0AA: "DME_2", 0x0B0: "ABS_1",
            0x130: "KOMBI_1", 0x1A0: "CAS_1", 0x1F0: "FRM_1",
            0x2F0: "EGS_1", 0x330: "EPS_1", 0x3B0: "IHKA_1",
            0x540: "RDC_1", 0x5A0: "SZL_1", 0x6B0: "EHC_1",
        },
        "rpm_id": 0x0A0,
        "speed_id": 0x130,
    },
    "MERCEDES_W205": {
        "ids": {
            0x200: "ME_1", 0x210: "ESP_1", 0x220: "NAG_1",
            0x240: "IC_1", 0x260: "EIS_1", 0x280: "SAM_1",
            0x300: "COMAND_1", 0x320: "AIRMATIC_1",
        },
        "rpm_id": 0x200,
        "speed_id": 0x240,
    },
}

class CanBusSimulator:
    def __init__(self):
        self._running = False
        self._listeners = []
        self._profile = "BMW_E70"
        self._buffer = []
        self._thread = None

    def start(self, profile: str = "BMW_E70", interval: float = 0.01):
        self._profile = profile
        self._running = True
        self._thread = threading.Thread(target=self._sim_loop, args=(interval,), daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def add_listener(self, cb: Callable):
        self._listeners.append(cb)

    def get_buffer(self) -> list:
        return self._buffer[-500:]

    def _sim_loop(self, interval: float):
        profile = CAN_SIM_PROFILES.get(self._profile, CAN_SIM_PROFILES["BMW_E70"])
        ids = profile["ids"]
        rpm = 850
        speed = 0
        temp = 90
        counter = 0
        while self._running:
            timestamp = time.time()
            if counter % 50 == 0:
                rpm = random.randint(820, 2450)
                speed = random.randint(0, 120)
                temp = random.randint(85, 98)
            for can_id, name in ids.items():
                data = bytearray(8)
                if can_id == profile.get("rpm_id"):
                    data[0:2] = rpm.to_bytes(2, "big")
                elif can_id == profile.get("speed_id"):
                    data[0] = speed & 0xFF
                elif can_id == 0x0B0:
                    data[0] = random.randint(0, 100)  # brake pressure
                else:
                    for j in range(8):
                        data[j] = random.randint(0, 255)
                msg = f"{can_id:03X}#{data.hex().upper()}"
                self._buffer.append((timestamp, msg))
                for cb in self._listeners:
                    try:
                        cb(f"[SIM] {timestamp:.3f} {msg}")
                    except Exception:
                        pass
            counter += 1
            threading.Event().wait(interval)

    def clear_buffer(self):
        self._buffer.clear()
