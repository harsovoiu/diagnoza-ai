import json, os, time, threading
from typing import Optional

class DtcCloudSync:
    def __init__(self, storage_dir: str = None):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._dir = storage_dir or os.path.join(base, "backups", "cloud_sync")
        os.makedirs(self._dir, exist_ok=True)

    def upload_case(self, marca: str, model: str, vin: str, dtcs: list, symptoms: str = "", fix: str = "") -> str:
        case = {
            "id": f"CASE_{int(time.time())}_{hash(vin) % 10000:04d}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "marca": marca,
            "model": model,
            "vin": vin[-6:],
            "dtcs": [f"{d >> 16:04X}" if isinstance(d, int) else str(d) for d in dtcs],
            "dtc_count": len(dtcs),
            "symptoms": symptoms,
            "fix": fix,
            "upvotes": 0,
        }
        fpath = os.path.join(self._dir, f"{case['id']}.json")
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(case, f, indent=2, ensure_ascii=False)
        return case["id"]

    def search_similar(self, dtc_codes: list, marca: str = "", limit: int = 5) -> list:
        dtc_strs = [f"{d >> 16:04X}" if isinstance(d, int) else str(d).upper() for d in dtc_codes]
        results = []
        for fname in os.listdir(self._dir):
            if not fname.endswith(".json"):
                continue
            try:
                with open(os.path.join(self._dir, fname), "r", encoding="utf-8") as f:
                    case = json.load(f)
                match = sum(1 for d in dtc_strs if d in case.get("dtcs", []))
                if match > 0:
                    results.append({
                        "id": case.get("id", fname),
                        "marca": case.get("marca", "?"),
                        "dtcs": case.get("dtcs", []),
                        "match": match,
                        "fix": case.get("fix", ""),
                        "symptoms": case.get("symptoms", ""),
                        "timestamp": case.get("timestamp", ""),
                        "upvotes": case.get("upvotes", 0),
                    })
            except Exception:
                pass
        results.sort(key=lambda x: (x["match"], x["upvotes"]), reverse=True)
        return results[:limit]

    def all_cases(self, marca: str = "", limit: int = 20) -> list:
        results = []
        for fname in sorted(os.listdir(self._dir), reverse=True):
            if not fname.endswith(".json"):
                continue
            if len(results) >= limit:
                break
            try:
                with open(os.path.join(self._dir, fname), "r", encoding="utf-8") as f:
                    case = json.load(f)
                if marca and case.get("marca", "").upper() != marca.upper():
                    continue
                results.append(case)
            except Exception:
                pass
        return results

    def upvote(self, case_id: str) -> bool:
        fpath = os.path.join(self._dir, f"{case_id}.json")
        if not os.path.exists(fpath):
            fpath = os.path.join(self._dir, case_id)
        if not os.path.exists(fpath):
            return False
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                case = json.load(f)
            case["upvotes"] = case.get("upvotes", 0) + 1
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump(case, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False

class DtcCloudAutoSync:
    def __init__(self, controller, sync: DtcCloudSync):
        self._ctrl = controller
        self._sync = sync

    def auto_upload(self, dtc_codes: list, fix: str = ""):
        marca = self._ctrl.marca_conectata or "UNKNOWN"
        model = getattr(self._ctrl, '_vehicle', None)
        model_str = type(model).__name__ if model else "?"
        vin = self._ctrl.vin or ""
        symptoms = ""
        if dtc_codes:
            from core.dtc_database import lookup_batch
            infos = lookup_batch([f"{d >> 16:04X}" if isinstance(d, int) else str(d) for d in dtc_codes], marca)
            symptoms = "; ".join([i.get("description", "") for i in infos if i])[:200]
        self._sync.upload_case(marca, model_str, vin, dtc_codes, symptoms, fix)
