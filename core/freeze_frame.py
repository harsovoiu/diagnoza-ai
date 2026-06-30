import json, os, random
from datetime import datetime

FREEZE_FRAME_DB = {}

def _load_db():
    global FREEZE_FRAME_DB
    if FREEZE_FRAME_DB:
        return
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fpath = os.path.join(base, "core", "freeze_frame_data.json")
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            FREEZE_FRAME_DB = json.load(f)
    else:
        FREEZE_FRAME_DB = {
            "P0300": {"rpm": 1800, "coolant": 85, "fuel_trim_b1": 5.2, "load": 45, "vehicle_speed": 60, "timing_advance": 12},
            "P0171": {"rpm": 750, "coolant": 90, "fuel_trim_b1": 18.5, "maf": 2.8, "o2_b1s1": 0.05, "long_term_fuel_trim": 22},
            "P0420": {"rpm": 2000, "coolant": 92, "o2_b1s2": 0.7, "o2_b1s1": 0.3, "vehicle_speed": 80, "catalyst_temp": 650},
            "P0101": {"rpm": 2800, "maf": 12, "maf_expected": 28, "baro_pressure": 1013, "intake_temp": 35, "throttle_pos": 45},
            "P0128": {"rpm": 1500, "coolant": 55, "coolant_expected": 85, "intake_temp": 20, "elapsed_time_after_start": 480},
            "BMW_2A8B": {"rpm": 1200, "cam_intake_actual": -5, "cam_intake_target": 0, "oil_pressure": 2.5, "vanos_solenoid_duty": 40},
            "BMW_29DC": {"rpm": 3500, "hpfp_pressure": 45, "hpfp_target": 180, "rail_pressure": 40, "injection_quantity": 35},
            "U0100": {"rpm": 0, "can_bus_off": True, "ecu_communication": "lost", "battery_voltage": 12.2},
        }

class FreezeFrame:
    def __init__(self):
        _load_db()

    def lookup(self, dtc: str) -> dict:
        return FREEZE_FRAME_DB.get(dtc.upper(), None)

    def decode(self, dtc: str) -> str:
        ff = self.lookup(dtc)
        if not ff:
            return f"No freeze frame data for {dtc}"
        lines = [f"=== Freeze Frame: {dtc} ===",
                 f"Timestamp: Vehicle conditions at fault"]
        for k, v in ff.items():
            label = k.replace("_", " ").title()
            if isinstance(v, bool):
                v = "YES" if v else "NO"
            lines.append(f"  {label:30s}: {v}")
        return "\n".join(lines)

    def simulate_freeze(self, dtc: str) -> dict:
        ff = FREEZE_FRAME_DB.get(dtc.upper(), {})
        if not ff:
            return {"rpm": random.randint(600, 4000), "coolant": random.randint(60, 110),
                    "fuel_trim_b1": round(random.uniform(-10, 20), 1)}
        result = dict(ff)
        result["_simulated"] = False
        return result

    def list_available(self) -> list:
        return list(FREEZE_FRAME_DB.keys())
