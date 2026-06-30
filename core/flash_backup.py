import json, os, time, hashlib

FLASH_BACKUP_DIR = None

class FlashBackup:
    def __init__(self):
        global FLASH_BACKUP_DIR
        if FLASH_BACKUP_DIR is None:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            FLASH_BACKUP_DIR = os.path.join(base, "backups", "firmware")
        os.makedirs(FLASH_BACKUP_DIR, exist_ok=True)

    def backup_before_flash(self, ecu_addr: int, data: bytes, marca: str = "BMW") -> str:
        h = hashlib.sha256(data).hexdigest()[:16]
        ts = time.strftime("%Y%m%d_%H%M%S")
        desc = {"ecu": f"0x{ecu_addr:03X}", "marca": marca, "timestamp": ts, "size": len(data), "sha256_prefix": h, "backup_of": "original"}
        fname_bin = f"firmware_{marca}_{ecu_addr:03X}_BACKUP_{ts}.bin"
        fname_json = f"firmware_{marca}_{ecu_addr:03X}_BACKUP_{ts}.json"
        with open(os.path.join(FLASH_BACKUP_DIR, fname_bin), "wb") as f:
            f.write(data)
        with open(os.path.join(FLASH_BACKUP_DIR, fname_json), "w", encoding="utf-8") as f:
            json.dump(desc, f, indent=2, ensure_ascii=False)
        return os.path.join(FLASH_BACKUP_DIR, fname_bin)

    def list_backups(self, marca: str = "", limit: int = 20) -> list:
        files = sorted([f for f in os.listdir(FLASH_BACKUP_DIR) if f.endswith(".json")], reverse=True)
        result = []
        for fname in files[:limit]:
            try:
                with open(os.path.join(FLASH_BACKUP_DIR, fname), "r", encoding="utf-8") as f:
                    meta = json.load(f)
                if marca and meta.get("marca", "") != marca:
                    continue
                result.append(meta)
            except Exception:
                pass
        return result

    def restore_backup(self, backup_id: str) -> bytes:
        for fname in os.listdir(FLASH_BACKUP_DIR):
            if backup_id in fname and fname.endswith(".bin"):
                with open(os.path.join(FLASH_BACKUP_DIR, fname), "rb") as f:
                    return f.read()
        return b""
