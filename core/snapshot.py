import json
import os
import time
import threading

class SessionSnapshot:
    def __init__(self):
        self.data = {
            "timestamp": "",
            "marca": "",
            "model": "",
            "vin": "",
            "dtcs": [],
            "ecu_summary": [],
            "live_data_snapshot": {},
            "can_log": [],
            "coding_state": {},
        }

    def save_snapshot(self, app_state: dict) -> str:
        self.data["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
        self.data["marca"] = app_state.get("marca", "")
        self.data["model"] = app_state.get("model", "")
        self.data["vin"] = app_state.get("vin", "")
        self.data["dtcs"] = app_state.get("dtcs", [])
        self.data["ecu_summary"] = app_state.get("ecus", [])
        self.data["live_data_snapshot"] = app_state.get("live_data", {})
        self.data["can_log"] = app_state.get("can_log", [])[-500:]
        self.data["coding_state"] = app_state.get("coding", {})

        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "snapshots")
        os.makedirs(base, exist_ok=True)
        marca = self.data["marca"].lower() or "unknown"
        fname = f"snapshot_{marca}_{time.strftime('%Y%m%d_%H%M%S')}.json"
        fpath = os.path.join(base, fname)
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False, default=str)
        return fpath

    @staticmethod
    def load_snapshot(fpath: str) -> dict:
        with open(fpath, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def list_snapshots(limit: int = 20) -> list:
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "snapshots")
        if not os.path.isdir(base):
            return []
        files = sorted([f for f in os.listdir(base) if f.endswith(".json")], reverse=True)
        result = []
        for fname in files[:limit]:
            fpath = os.path.join(base, fname)
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                result.append({
                    "file": fname,
                    "path": fpath,
                    "timestamp": data.get("timestamp", "?"),
                    "marca": data.get("marca", "?"),
                    "vin": data.get("vin", "?")[:17],
                    "dtcs": len(data.get("dtcs", [])),
                })
            except Exception:
                pass
        return result


class ReplayEngine:
    def __init__(self, snapshot_data: dict):
        self._data = snapshot_data
        self._pos = 0

    def __len__(self):
        return 1

    def get_info(self) -> dict:
        return {
            "timestamp": self._data.get("timestamp", "?"),
            "marca": self._data.get("marca", "?"),
            "vin": self._data.get("vin", "?"),
            "dtc_count": len(self._data.get("dtcs", [])),
            "can_count": len(self._data.get("can_log", [])),
        }

    def get_dtcs(self) -> list:
        return self._data.get("dtcs", [])

    def get_ecus(self) -> list:
        return self._data.get("ecu_summary", [])

    def get_can_log(self) -> list:
        return self._data.get("can_log", [])

    def replay_can(self, callback, interval: float = 0.01):
        for msg in self._data.get("can_log", []):
            callback(msg)
            threading.Event().wait(interval)
