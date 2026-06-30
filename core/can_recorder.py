import os, json, time, threading
from datetime import datetime
from typing import Optional

class CanRecorder:
    def __init__(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._recordings_dir = os.path.join(base, "backups", "can_recordings")
        os.makedirs(self._recordings_dir, exist_ok=True)
        self._recording = False
        self._messages = []
        self._filepath = None

    def start_recording(self, name: str = None) -> str:
        if self._recording:
            return self._filepath or ""
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        tag = name or f"recording_{ts}"
        self._filepath = os.path.join(self._recordings_dir, f"{tag}.json")
        self._messages = []
        self._recording = True
        return self._filepath

    def stop_recording(self) -> Optional[str]:
        if not self._recording:
            return None
        self._recording = False
        data = {
            "metadata": {
                "started": datetime.now().isoformat(),
                "count": len(self._messages),
                "device": "AI Diag CAN Recorder",
            },
            "messages": self._messages,
        }
        with open(self._filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return self._filepath

    def record_message(self, msg: str):
        if not self._recording:
            return
        self._messages.append({
            "ts": datetime.now().timestamp(),
            "msg": msg,
        })

    def is_recording(self) -> bool:
        return self._recording

    def list_recordings(self) -> list:
        if not os.path.isdir(self._recordings_dir):
            return []
        recordings = []
        for fname in sorted(os.listdir(self._recordings_dir), reverse=True):
            if fname.endswith(".json"):
                fpath = os.path.join(self._recordings_dir, fname)
                size = os.path.getsize(fpath)
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    count = data.get("metadata", {}).get("count", 0)
                except Exception:
                    count = 0
                recordings.append({"name": fname, "path": fpath, "size": size, "messages": count})
        return recordings

    def load_recording(self, name: str) -> list:
        fpath = os.path.join(self._recordings_dir, name) if not os.path.isabs(name) else name
        if not os.path.exists(fpath):
            return []
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("messages", [])

    def get_stats(self, messages: list) -> dict:
        if not messages:
            return {"count": 0, "unique_ids": 0, "errors": 0, "duration_s": 0, "bus_load_est": 0}
        ids = set()
        errors = 0
        for m in messages:
            msg = m.get("msg", "")
            if "error" in msg.lower():
                errors += 1
            try:
                ids.add(msg.split()[0] if msg else "?")
            except Exception:
                pass
        ts_first = messages[0].get("ts", 0)
        ts_last = messages[-1].get("ts", 0)
        duration = ts_last - ts_first
        return {
            "count": len(messages),
            "unique_ids": len(ids),
            "errors": errors,
            "duration_s": round(duration, 1),
            "bus_load_est": min(100, len(messages) // 10) if duration > 0 else 0,
        }

    def replay(self, messages: list, callback, interval: float = 0.01):
        for m in messages:
            if not callback:
                break
            callback(m.get("msg", ""))
            time.sleep(interval)
