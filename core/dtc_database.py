import json, os

_DB = None
_PATH = os.path.join(os.path.dirname(__file__), "dtc_data.json")

def _load():
    global _DB
    if _DB is not None:
        return
    if os.path.isfile(_PATH):
        try:
            with open(_PATH, "r", encoding="utf-8") as f:
                _DB = json.load(f)
            return
        except Exception:
            pass
    _DB = {}

def lookup(code: str, marca: str = "") -> dict:
    _load()
    code = code.upper().strip()
    if code in _DB:
        return dict(_DB[code])
    if marca:
        prefix = {"BMW": "BMW_", "MERCEDES": "MB_", "MB": "MB_"}.get(marca.upper(), "")
        if prefix:
            pcode = prefix + code
            if pcode in _DB:
                return dict(_DB[pcode])
    return {"system": "UNKNOWN", "description": "Unknown DTC", "causes": [], "severity": 0}

def lookup_batch(codes: list, marca: str = "") -> list:
    return [lookup(c, marca) for c in codes]

def search(query: str, marca: str = "") -> list:
    _load()
    q = query.upper()
    results = []
    for c, info in _DB.items():
        if marca:
            prefix = {"BMW": "BMW_", "MERCEDES": "MB_", "MB": "MB_"}.get(marca.upper(), "")
            if prefix and not c.startswith(prefix):
                continue
        if q in c or q in info.get("description", "").upper():
            results.append({"code": c, **info})
    return results[:50]

def count() -> int:
    _load()
    return len(_DB)

def all_codes() -> list:
    _load()
    return list(_DB.keys())
