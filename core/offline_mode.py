import os, json, hashlib, shutil
from datetime import datetime

class OfflineMode:
    _enabled = False
    _cache_dir = None

    @classmethod
    def _get_cache(cls) -> str:
        if cls._cache_dir is None:
            cls._cache_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "offline_cache")
            os.makedirs(cls._cache_dir, exist_ok=True)
        return cls._cache_dir

    @classmethod
    def is_enabled(cls) -> bool:
        return cls._enabled

    @classmethod
    def set_enabled(cls, enabled: bool):
        cls._enabled = enabled

    @classmethod
    def toggle(cls) -> bool:
        cls._enabled = not cls._enabled
        return cls._enabled

    @classmethod
    def cache_data(cls, key: str, data: dict):
        fpath = os.path.join(cls._get_cache(), f"{hashlib.md5(key.encode()).hexdigest()}.json")
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump({"key": key, "data": data, "cached_at": datetime.now().isoformat()}, f)

    @classmethod
    def get_cached(cls, key: str) -> dict:
        fpath = os.path.join(cls._get_cache(), f"{hashlib.md5(key.encode()).hexdigest()}.json")
        if not os.path.exists(fpath):
            return None
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                entry = json.load(f)
            return entry["data"]
        except Exception:
            return None

    @classmethod
    def cache_firmware_list(cls, marca: str, fw_list: list):
        cls.cache_data(f"firmware_list_{marca}", {"entries": fw_list})

    @classmethod
    def get_cached_firmware_list(cls, marca: str) -> list:
        data = cls.get_cached(f"firmware_list_{marca}")
        if data:
            return data.get("entries", [])
        return []

    @classmethod
    def cache_dtc_db(cls, marca: str, dtc_db: dict):
        cls.cache_data(f"dtc_db_{marca}", dtc_db)

    @classmethod
    def get_cached_dtc_db(cls, marca: str) -> dict:
        return cls.get_cached(f"dtc_db_{marca}") or {}

    @classmethod
    def get_cache_stats(cls) -> dict:
        d = cls._get_cache()
        files = [f for f in os.listdir(d) if f.endswith(".json")] if os.path.isdir(d) else []
        total_size = sum(os.path.getsize(os.path.join(d, f)) for f in files) if files else 0
        return {"files": len(files), "size_bytes": total_size, "size_kb": round(total_size / 1024, 1)}

    @classmethod
    def clear_cache(cls):
        d = cls._get_cache()
        if os.path.isdir(d):
            shutil.rmtree(d)
            os.makedirs(d, exist_ok=True)
