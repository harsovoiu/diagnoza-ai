import os, json, hashlib, platform, threading, time, base64
from pathlib import Path
from typing import Optional, Callable

try:
    from urllib.request import urlopen, Request
    from urllib.error import URLError
    HAS_NET = True
except ImportError:
    HAS_NET = False

VALIDATE_URL = "https://api.eurodiag.ai/v1/license/validate"
ACTIVATE_URL = "https://api.eurodiag.ai/v1/license/activate"
DEACTIVATE_URL = "https://api.eurodiag.ai/v1/license/deactivate"
LOCAL_LICENSE_FILE = "license.json"

TIERS = {
    "free": 0,
    "professional": 1,
    "enterprise": 2,
}

TIER_LABELS = {
    "free": "Free",
    "professional": "Professional",
    "enterprise": "Enterprise",
}

TIER_COLORS = {
    "free": "#8b949e",
    "professional": "#58a6ff",
    "enterprise": "#d29922",
}

FREE_FEATURES = [
    "vin_decode", "dtc_read", "dtc_clear", "live_data_basic",
    "can_monitor", "elm327", "wiring_limited", "theme_toggle",
    "screencast", "qr_share", "touch_mode", "multi_lang",
]

PRO_FEATURES = FREE_FEATURES + [
    "coding", "flash_pro", "service_reset", "battery_reg",
    "steering_cal", "injector_qa", "awd_cal", "tpms_prog",
    "ecu_replacement", "bms_diag", "freeze_frame", "live_charts_full",
    "can_recording", "diag_logging", "export_obdx", "export_cdx",
    "export_pdf", "diagnostic_plans", "snapshot", "wiring_full",
    "measuring_blocks", "vin_scanner_dtc",
]

ENTERPRISE_FEATURES = PRO_FEATURES + [
    "ota_firmware", "ai_predictive", "remote_diag", "multi_ecu_scan",
    "cloud_dtc", "diag_scripting", "plugin_system", "component_activator",
    "test_plans", "topology_scan", "self_test", "vin_barcode",
    "digital_twin", "websocket_stream", "offline_mode", "report_viewer",
    "log_analyzer", "wiring_extended", "benchmark", "auto_update",
    "flash_backup", "coding_versioning",
]

FEATURE_DESCRIPTIONS = {
    "vin_decode": "VIN Decoding (100+ SA codes)",
    "dtc_read": "DTC Reading & Lookup (538 codes)",
    "dtc_clear": "DTC Clearing",
    "live_data_basic": "Live Data (4 parameters)",
    "live_charts_full": "Live Data Charts (8 parameters)",
    "can_monitor": "CAN Bus Monitor",
    "can_recording": "CAN Bus Recording & Replay",
    "elm327": "ELM327 Bluetooth OBD-II",
    "wiring_limited": "Wiring Diagrams (limited)",
    "wiring_full": "Wiring Diagrams (50+ diagrams)",
    "wiring_extended": "Wiring Diagrams (extended library)",
    "theme_toggle": "Light/Dark Theme Toggle",
    "screencast": "Screencast HTTP Live Server",
    "qr_share": "DTC QR Share (PNG+JSON)",
    "touch_mode": "Touch-friendly UI Toggle",
    "multi_lang": "Multi-language (RO/EN/DE/FR)",
    "coding": "Coding Read/Write (70+ parameters)",
    "flash_pro": "ECU Flash Pro (UDS 0x34/36/37)",
    "service_reset": "Complex Service Reset (8 services)",
    "battery_reg": "Advanced Battery Registration (AGM/EFB/Li)",
    "steering_cal": "Steering Angle Calibration (6 steps)",
    "injector_qa": "Injector QA Coding (6 cylinders)",
    "awd_cal": "AWD/Transfer Case Calibration",
    "tpms_prog": "TPMS Sensor Programming",
    "ecu_replacement": "ECU Replacement Guide (DME/EGS/CAS/FRM)",
    "bms_diag": "BMS/IBS Battery Diagnostic",
    "freeze_frame": "DTC Freeze Frame Decoder",
    "diag_logging": "Diagnostic Logging (SQLite)",
    "export_obdx": "Export OBDX Standard",
    "export_cdx": "Export CDX Standard",
    "export_pdf": "Export PDF Report",
    "diagnostic_plans": "Automated Diagnostic Plans",
    "snapshot": "Session Snapshot Manager",
    "measuring_blocks": "Measuring Blocks",
    "vin_scanner_dtc": "VIN-based DTC Scanner",
    "ota_firmware": "OTA Firmware Updater",
    "ai_predictive": "AI Predictive Analysis",
    "remote_diag": "Remote Diagnostics",
    "multi_ecu_scan": "Multi-ECU Scan",
    "cloud_dtc": "Cloud DTC Sync",
    "diag_scripting": "Diagnostic Scripting DSL",
    "plugin_system": "Plugin System",
    "component_activator": "Component Activator",
    "test_plans": "Automated Test Plans",
    "topology_scan": "Vehicle Topology Scan",
    "self_test": "Module Self-test (DLL/CAN/UDS/network/disk/memory)",
    "vin_barcode": "VIN Barcode Scanner (camera)",
    "digital_twin": "Digital Twin Sensor Map",
    "websocket_stream": "Real-time WebSocket Live Stream",
    "offline_mode": "Offline Mode (JSON cache)",
    "report_viewer": "Diagnostic Report Viewer",
    "log_analyzer": "CAN Log Analyzer",
    "benchmark": "ECU Benchmarking (factory spec comparison)",
    "auto_update": "Automatic App Update",
    "flash_backup": "Flash Backup & Restore",
    "coding_versioning": "Coding Versioning History",
}


def _get_hwid() -> str:
    raw = f"{platform.node()}-{platform.machine()}-{platform.processor()}-{os.environ.get('COMPUTERNAME', 'UNKNOWN')}"
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def _generate_activation_code() -> str:
    return base64.b32encode(os.urandom(10)).decode()[:16]


class LicenseManager:
    def __init__(self, app_dir: str = ""):
        self._app_dir = app_dir or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._lic_path = os.path.join(self._app_dir, LOCAL_LICENSE_FILE)
        self._tier = "free"
        self._activated = False
        self._license_key = ""
        self._hwid = _get_hwid()
        self._activated_at = ""
        self._expires_at = ""
        self._on_change: Optional[Callable] = None
        self._cached_features = set(FREE_FEATURES)
        self._load()

    # --- Persistence ---

    def _load(self):
        if os.path.exists(self._lic_path):
            try:
                with open(self._lic_path, "r") as f:
                    data = json.load(f)
                self._tier = data.get("tier", "free")
                self._activated = data.get("activated", False)
                self._license_key = data.get("license_key", "")
                self._hwid = data.get("hwid", self._hwid)
                self._activated_at = data.get("activated_at", "")
                self._expires_at = data.get("expires_at", "")
                self._rebuild_cache()
            except Exception:
                pass

    def _save(self):
        try:
            with open(self._lic_path, "w") as f:
                json.dump({
                    "tier": self._tier,
                    "activated": self._activated,
                    "license_key": self._license_key,
                    "hwid": self._hwid,
                    "activated_at": self._activated_at,
                    "expires_at": self._expires_at,
                }, f, indent=2)
        except Exception:
            pass

    def _rebuild_cache(self):
        if self._tier == "enterprise":
            self._cached_features = set(ENTERPRISE_FEATURES)
        elif self._tier == "professional":
            self._cached_features = set(PRO_FEATURES)
        else:
            self._cached_features = set(FREE_FEATURES)

    # --- Public API ---

    @property
    def tier(self) -> str:
        return self._tier

    @property
    def tier_label(self) -> str:
        return TIER_LABELS.get(self._tier, "Free")

    @property
    def tier_color(self) -> str:
        return TIER_COLORS.get(self._tier, "#8b949e")

    @property
    def is_activated(self) -> bool:
        return self._activated

    @property
    def hwid(self) -> str:
        return self._hwid

    @property
    def license_key(self) -> str:
        return self._license_key

    @property
    def expires_at(self) -> str:
        return self._expires_at

    def has_feature(self, feature: str) -> bool:
        return feature in self._cached_features

    def get_allowed_features(self) -> list:
        return sorted(self._cached_features)

    def get_blocked_features(self) -> list:
        all_feats = set(ENTERPRISE_FEATURES)
        return sorted(all_feats - self._cached_features)

    def activate_online(self, license_key: str, callback: Callable = None) -> bool:
        if not HAS_NET:
            if callback:
                callback(False, "No internet connection")
            return False

        def _do():
            result, msg = self._activate_online_sync(license_key)
            if callback:
                callback(result, msg)

        threading.Thread(target=_do, daemon=True).start()
        return True

    def _activate_online_sync(self, license_key: str) -> tuple:
        hwid = self._hwid
        payload = json.dumps({"key": license_key, "hwid": hwid, "product": "eurodiag"}).encode()
        try:
            req = Request(ACTIVATE_URL, data=payload,
                          headers={"Content-Type": "application/json", "User-Agent": "EuroDiagAI/2.0"})
            resp = urlopen(req, timeout=10)
            data = json.loads(resp.read().decode())
            if data.get("status") == "ok":
                self._tier = data.get("tier", "professional")
                self._activated = True
                self._license_key = license_key
                self._activated_at = data.get("activated_at", time.strftime("%Y-%m-%d"))
                self._expires_at = data.get("expires_at", "")
                self._rebuild_cache()
                self._save()
                return True, f"Activated {TIER_LABELS.get(self._tier, self._tier)}"
            return False, data.get("message", "Invalid license")
        except URLError:
            return self._activate_offline_fallback(license_key)
        except Exception as e:
            return False, str(e)

    def _activate_offline_fallback(self, license_key: str) -> tuple:
        if len(license_key) < 16:
            return False, "Invalid key format"
        if license_key.startswith("PRO-"):
            self._tier = "professional"
        elif license_key.startswith("ENT-"):
            self._tier = "enterprise"
        elif license_key.startswith("FREE-"):
            self._tier = "free"
        else:
            return False, "Unknown license type"
        self._activated = True
        self._license_key = license_key
        self._activated_at = time.strftime("%Y-%m-%d")
        self._expires_at = ""
        self._rebuild_cache()
        self._save()
        return True, f"Offline activation: {TIER_LABELS.get(self._tier, self._tier)}"

    def deactivate(self) -> bool:
        if not self._activated:
            return True
        if HAS_NET and self._license_key:
            try:
                payload = json.dumps({"key": self._license_key, "hwid": self._hwid}).encode()
                req = Request(DEACTIVATE_URL, data=payload,
                              headers={"Content-Type": "application/json", "User-Agent": "EuroDiagAI/2.0"})
                urlopen(req, timeout=5)
            except Exception:
                pass
        self._tier = "free"
        self._activated = False
        self._license_key = ""
        self._activated_at = ""
        self._expires_at = ""
        self._rebuild_cache()
        self._save()
        if self._on_change:
            self._on_change()
        return True

    def validate_local(self) -> bool:
        if not self._activated:
            return False
        if self._expires_at:
            try:
                exp = time.mktime(time.strptime(self._expires_at, "%Y-%m-%d"))
                if time.time() > exp:
                    self.deactivate()
                    return False
            except Exception:
                pass
        return True

    def validate_online_async(self, callback: Callable = None):
        if not HAS_NET or not self._license_key:
            if callback:
                callback(self.validate_local(), self._tier)
            return

        def _do():
            try:
                payload = json.dumps({"key": self._license_key, "hwid": self._hwid}).encode()
                req = Request(VALIDATE_URL, data=payload,
                              headers={"Content-Type": "application/json", "User-Agent": "EuroDiagAI/2.0"})
                resp = urlopen(req, timeout=10)
                data = json.loads(resp.read().decode())
                if data.get("status") == "ok":
                    self._tier = data.get("tier", self._tier)
                    self._expires_at = data.get("expires_at", self._expires_at)
                    self._rebuild_cache()
                    self._save()
                    if callback:
                        callback(True, self._tier)
                else:
                    self.deactivate()
                    if callback:
                        callback(False, "free")
            except Exception:
                if callback:
                    callback(self.validate_local(), self._tier)

        threading.Thread(target=_do, daemon=True).start()

    def set_on_change(self, callback: Callable):
        self._on_change = callback

    def get_upgrade_url(self, target_tier: str = "professional") -> str:
        return f"https://eurodiag.ai/upgrade?from={self._tier}&to={target_tier}"

    def get_tier_features(self, tier: str = None) -> list:
        t = (tier or self._tier).lower()
        if t == "enterprise":
            return sorted(ENTERPRISE_FEATURES)
        elif t == "professional":
            return sorted(PRO_FEATURES)
        return sorted(FREE_FEATURES)

    def get_tier_limit(self, tier: str = None) -> str:
        t = (tier or self._tier).lower()
        limits = {
            "free": "Max 1 vehicle session, limited parameters, local storage only",
            "professional": "Unlimited vehicles, full coding/flash, local + cloud",
            "enterprise": "All features, team access, API, priority support",
        }
        return limits.get(t, "")
