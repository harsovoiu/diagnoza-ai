import json, os, time, copy, difflib

class CodingVersion:
    def __init__(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._dir = os.path.join(base, "backups", "coding_versions")
        os.makedirs(self._dir, exist_ok=True)
        self._history = []

    def save_version(self, ecu: str, hex_data: str, params: dict, marca: str = "", comment: str = "") -> str:
        version = {
            "id": f"VER_{int(time.time())}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "ecu": ecu,
            "marca": marca,
            "hex": hex_data,
            "params": params,
            "comment": comment,
        }
        fname = f"coding_{marca.lower()}_{ecu}_{version['id']}.json"
        fpath = os.path.join(self._dir, fname)
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(version, f, indent=2, ensure_ascii=False)
        self._history.append(version)
        return version["id"]

    def get_history(self, ecu: str = "", limit: int = 20) -> list:
        files = sorted([f for f in os.listdir(self._dir) if f.endswith(".json")], reverse=True)
        result = []
        for fname in files[:limit]:
            try:
                with open(os.path.join(self._dir, fname), "r", encoding="utf-8") as f:
                    v = json.load(f)
                if ecu and v.get("ecu", "") != ecu.upper():
                    continue
                result.append({"id": v["id"], "timestamp": v["timestamp"], "ecu": v["ecu"], "comment": v.get("comment", "")})
            except Exception:
                pass
        return result

    def load_version(self, version_id: str) -> dict:
        for fname in os.listdir(self._dir):
            if version_id in fname:
                with open(os.path.join(self._dir, fname), "r", encoding="utf-8") as f:
                    return json.load(f)
        return {}

    def diff(self, version_a: str, version_b: str) -> str:
        va = self.load_version(version_a)
        vb = self.load_version(version_b)
        if not va or not vb:
            return "Version not found"
        hex_a = va.get("hex", "")
        hex_b = vb.get("hex", "")
        params_a = va.get("params", {})
        params_b = vb.get("params", {})
        lines = []
        lines.append(f"DIFF: {va.get('ecu')} @ {va.get('timestamp')} vs {vb.get('timestamp')}")
        lines.append("=" * 55)
        if hex_a != hex_b:
            lines.append("HEX changed:")
            matcher = difflib.SequenceMatcher(None, hex_a, hex_b)
            for tag, i1, i2, j1, j2 in matcher.get_opcodes():
                if tag == "replace":
                    lines.append(f"  -{hex_a[i1:i2]}")
                    lines.append(f"  +{hex_b[j1:j2]}")
        for key in set(list(params_a.keys()) + list(params_b.keys())):
            va_val = params_a.get(key, "?")
            vb_val = params_b.get(key, "?")
            if va_val != vb_val:
                lines.append(f"  PARAM {key}: {va_val} → {vb_val}")
        return "\n".join(lines)

    def undo_last(self, ecu: str) -> dict:
        history = self.get_history(ecu, limit=2)
        if len(history) < 2:
            return {}
        prev = self.load_version(history[1]["id"])
        return prev
