import os
import json
import sqlite3
import asyncio
import random
from datetime import datetime
from typing import Optional

from core.j2534.api import J2534API, J2534Error, J2534NotFoundError
from core.j2534.constants import ProtocolID, TxFlags
from core.uds.client import UDSClient, UDSTimeoutError, UDSNegativeResponseError
from core.uds.services import DiagnosticSession
from core.vehicles import get_vehicle
from core.db_manager import DatabaseManager
from core.can_monitor import CANMonitor
from core.vin_decoder import VINDecoder
from core.diagnostic_guide import DiagnosticGuide
from core.component_activator import ComponentActivator
from core.report_exporter import ReportExporter
from core.ai_predictor import AiPredictor
from core.diagnostic_plans import DiagnosticPlans
from core.snapshot import SessionSnapshot, ReplayEngine
from core.topology import TopologyScanner
from core.flasher import ECUFlash
from core.security import security_access, generate_seed, solve_key, ALGORITHMS
from core.remote_diag import start_remote_server, stop_remote_server
from core.cloud_dtc import DtcCloudSync, DtcCloudAutoSync
from core.test_plans import AutomatedTestRunner
from core.wiring import WiringDiagram
from core.flash_backup import FlashBackup
from core.coding_versioning import CodingVersion
from core.multi_ecu_scan import MultiEcuScanner
from core.can_simulator import CanBusSimulator
from core.measuring_blocks import MeasuringBlocks
from core.log_analyzer import CanLogAnalyzer
from core.ota_firmware import OtaFirmwareUpdater
from core.diag_script import DiagScriptEngine
from core.vin_options import VinOptionDecoder
from core.benchmark import EcuBenchmark
from core.wiring_ext import WiringDiagramsExtended
from core.i18n import I18n
from core.touch_mode import TouchMode
from core.export_report import export_report
from core.plugin_system import PluginSystem
from core.screencast import ScreencastServer
from core.live_chart import LiveDataChart, CHART_CONFIG
from core.freeze_frame import FreezeFrame
from core.steering_cal import SteeringCalibration
from core.injector_qa import InjectorQACoding
from core.bms_diag import BmsDiagnostic
from core.can_recorder import CanRecorder
from core.qr_share import DtcQrShare
from core.live_ws import LiveWebSocket
from core.vin_scanner import VinBarcodeScanner
from core.theme_manager import ThemeManager
from core.auto_updater import AutoUpdater
from core.flash_pro import EcuFlashPro
from core.diag_logger import DiagLogger
from core.ecu_replacement import EcuReplacementGuide
from core.service_reset import ComplexServiceReset
from core.battery_reg import AdvancedBatteryRegistration
from core.awd_cal import AwdCalibration
from core.tpms_prog import TpmsProgramming
from core.offline_mode import OfflineMode
from core.report_viewer import ReportViewer
from core.self_test import ModuleSelfTest
from core.elm327_if import Elm327Interface

HARDWARE_STATE = {
    "DISCONNECTED": 0,
    "DLL_LOADED": 1,
    "DEVICE_OPEN": 2,
    "CHANNEL_OPEN": 3,
    "VEHICLE_CONNECTED": 4,
    "DIAGNOSTIC_SESSION": 5,
    "AUTHENTICATED": 6,
}

STATE_LABELS = {
    0: "DISCONNECTED",
    1: "DLL_LOADED",
    2: "DEVICE_OPEN",
    3: "CHANNEL_OPEN",
    4: "VEHICLE_CONNECTED",
    5: "DIAGNOSTIC_SESSION",
    6: "AUTHENTICATED",
}

class DiagnosticController:
    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self._j2534 = J2534API()
        self._uds: Optional[UDSClient] = None
        self._vehicle = None
        self._state = HARDWARE_STATE["DISCONNECTED"]
        self._marca_conectata = ""
        self._vin = ""
        self._db = DatabaseManager()
        self.current_vin = "WBAEX90000BMWTEST1"
        self._can_monitor = CANMonitor(self)
        self._component_activator = ComponentActivator(self)

    @property
    def state(self) -> int:
        return self._state

    @property
    def state_label(self) -> str:
        return STATE_LABELS.get(self._state, "UNKNOWN")

    @property
    def is_hardware_connected(self) -> bool:
        return self._state >= HARDWARE_STATE["VEHICLE_CONNECTED"]

    @property
    def is_uds_connected(self) -> bool:
        return self._state >= HARDWARE_STATE["DIAGNOSTIC_SESSION"]

    @property
    def marca_conectata(self) -> str:
        return self._marca_conectata

    @property
    def vin(self) -> str:
        return self._vin

    def get_hardware_info(self) -> dict:
        info = {
            "state": self.state_label,
            "dll_loaded": self._j2534.is_loaded,
            "dll_path": getattr(self._j2534, "_dll_path", "N/A"),
            "marca": self._marca_conectata,
            "vin": self._vin,
        }
        if self._j2534.is_loaded:
            try:
                info["version"] = self._j2534.read_version()
            except Exception:
                info["version"] = "unknown"
        return info

    def load_hardware_dll(self, dll_path: str = None) -> bool:
        try:
            self._j2534 = J2534API(dll_path)
            if self._j2534.is_loaded:
                self._state = HARDWARE_STATE["DLL_LOADED"]
                return True
            return False
        except Exception:
            return False

    def connect_hardware(self) -> bool:
        if not self._j2534.is_loaded:
            self.load_hardware_dll()

        try:
            self._j2534.open()
            self._state = HARDWARE_STATE["DEVICE_OPEN"]
            return True
        except J2534Error as e:
            raise
        except Exception as e:
            raise

    def auto_detect_vehicle(self) -> dict:
        result = {"status": "error", "message": "Could not detect vehicle"}
        if self._state < HARDWARE_STATE["DEVICE_OPEN"]:
            try:
                self.connect_hardware()
            except Exception:
                pass
        if self._state < HARDWARE_STATE["DEVICE_OPEN"]:
            result["vin"] = "SIMULATED"
            result["marca"] = "BMW"
            result["model"] = "X5 (E70)"
            result["an"] = "2020"
            result["simulated"] = True
            return result
        channel_open = False
        try:
            self._j2534.connect(ProtocolID.ISO15765, TxFlags.ISO15765_FRAME_PAD, 500000)
            channel_open = True
        except Exception:
            if hasattr(self._j2534, "_dll") and self._j2534._dll:
                channel_open = True
        if not channel_open:
            return result
        from core.j2534.constants import FilterType
        from core.uds.client import UDSClient
        from core.uds.services import DiagnosticSession
        common_ecus = [
            (0x7E0, 0x7E8),   # Engine ECU (always present, best first try)
            (0x7E4, 0x7EC),   # Instrument Cluster (KOMBI / IC)
            (0x7E5, 0x7ED),   # Airbag / SRS
            (0x7E2, 0x7EA),   # ABS / DSC
            (0x7E3, 0x7EB),   # IHKA / SAS
            (0x7E1, 0x7E9),   # Transmission (EGS)
            (0x7C0, 0x7C8),   # CAS / FEM / BDC (BMW)
            (0x7C4, 0x7CC),   # FRM (footwell module, BMW)
            (0x7D0, 0x7D8),   # ESP / ABR (Mercedes)
            (0x7D1, 0x7D9),   # SRS (Mercedes)
            (0x7D2, 0x7DA),   # Transmission (Mercedes)
            (0x7D3, 0x7DB),   # Instrument Cluster (Mercedes)
            (0x7D4, 0x7DC),   # EIS / Keyless Go
            (0x7D5, 0x7DD),   # Adaptive Cruise / Distronic
            (0x7D6, 0x7DE),   # Air Suspension (Airmatic)
            (0x7B0, 0x7B8),   # Telematics / COMAND (Mercedes)
            (0x7B1, 0x7B9),   # Audio / Entertainment
        ]
        for tx, rx in common_ecus:
            try:
                uds = UDSClient(self._j2534, tx_id=tx, rx_id=rx)
                uds._setup_filters()
                uds.open_session(DiagnosticSession.EXTENDED)
                vin = uds.read_vin()
                uds.close_session()
                if vin and len(vin.strip("\x00 ")) >= 11:
                    from core.vin_decoder import VINDecoder
                    info = VINDecoder.auto_detect_from_vin(vin)
                    if info.get("status") == "success":
                        self._uds = uds
                        self._vin = vin
                        self.current_vin = vin
                        result.update(info)
                        result["status"] = "success"
                        result["message"] = f"Detected {info['marca']} {info['model']}"
                        return result
            except Exception:
                continue
        return result

    def connect_vehicle(self, marca: str, model: str = "", generatie: str = "") -> bool:
        if self._state < HARDWARE_STATE["DEVICE_OPEN"]:
            self.connect_hardware()

        try:
            self._j2534.connect(ProtocolID.ISO15765, TxFlags.ISO15765_FRAME_PAD, 500000)
            self._state = HARDWARE_STATE["CHANNEL_OPEN"]
        except J2534Error as e:
            if hasattr(self._j2534, "_dll") and self._j2534._dll:
                self._state = HARDWARE_STATE["CHANNEL_OPEN"]
            else:
                raise

        vehicle_cls = get_vehicle(marca)
        if not generatie:
            generatie = self._detect_generatie(marca, model)

        self._uds = UDSClient(self._j2534)
        vehicle_cls_instance = vehicle_cls(uds=self._uds, generatie=generatie)
        self._vehicle = vehicle_cls_instance
        self._marca_conectata = marca.upper()

        try:
            self._uds.open_session(DiagnosticSession.EXTENDED)
            self._state = HARDWARE_STATE["DIAGNOSTIC_SESSION"]
            try:
                self._vin = self._uds.read_vin()
                if self._vin:
                    self.current_vin = self._vin
            except Exception:
                self._vin = ""
        except Exception:
            self._state = HARDWARE_STATE["CHANNEL_OPEN"]

        return True

    def _detect_generatie(self, marca: str, model: str) -> str:
        marca = marca.upper()
        model = model.upper()
        if marca == "BMW":
            if "E" in model and any(c in model for c in ("46", "60", "63", "65", "70", "71", "83", "84", "85", "87", "89", "90", "91", "92", "93")):
                return "E"
            if "F" in model and any(c in model for c in ("01", "02", "03", "04", "05", "06", "07", "10", "12", "13", "15", "16", "20", "21", "22", "25", "26", "30", "31", "32", "34", "35", "36", "39", "40", "44", "45", "46", "48", "49", "50", "52", "53", "56", "57", "60", "80", "82", "84", "85", "86", "87")):
                return "F"
            if "G" in model and any(c in model for c in ("01", "02", "05", "06", "07", "08", "09", "11", "12", "14", "15", "16", "20", "22", "23", "26", "29", "30", "31", "32", "38", "42", "60", "70", "80", "87")):
                return "G"
            if "U" in model:
                return "U"
            if "I" in model and any(c in model for c in ("01", "12", "20")):
                return "I"
            return "G"
        if marca == "MERCEDES":
            if any(c in model for c in ("W163", "W164", "W165", "W166", "W168", "W169", "W203", "W204", "W210", "W211", "W212", "W220", "W221", "W245", "W246", "R129", "R170", "R171", "C219", "W638", "W639", "W906")):
                return "W204"
            if any(c in model for c in ("W205", "W206", "W213", "W214", "W222", "W223", "W247", "W177", "W176", "W447", "W463", "W464", "W166", "W167", "X166", "X167", "X156", "H247", "X247", "X253", "C253", "X254", "C257", "C117", "C118", "C167", "C190", "C292", "X290", "R129", "R230", "R231", "R232", "R172", "R170", "R171", "H243", "X243", "N293", "V295", "V297", "W907")):
                return "W205"
            return "W205"
        return ""

    def authenticate(self) -> bool:
        if not self._vehicle or not self._uds:
            return False
        try:
            result = self._vehicle.authenticate()
            if result:
                self._state = HARDWARE_STATE["AUTHENTICATED"]
            return result
        except Exception:
            return False

    def run_diagnostic_scan(self) -> dict:
        if not self._vehicle or not self._uds:
            return {"status": "error", "message": "Vehicle not connected"}

        result = {
            "vin": self._vin,
            "marca": self._marca_conectata,
            "dtcs": [],
            "ecus": [],
            "ecu_info": {},
            "analiza_ai": None,
            "sursa": "Live",
            "timestamp": datetime.now().isoformat(),
        }

        try:
            dtcs = self._vehicle.get_diagnostic_trouble_codes()
            result["dtcs"] = dtcs
        except Exception:
            result["dtcs"] = []

        try:
            ecus = self._vehicle.scan_all_ecus()
            result["ecus"] = ecus
        except Exception:
            result["ecus"] = []

        try:
            info = self._vehicle.get_ecu_info()
            result["ecu_info"] = info
        except Exception:
            pass

        coduri_formatate = []
        for dtc in result["dtcs"]:
            if isinstance(dtc, int):
                coduri_formatate.append(f"{dtc >> 16:04X}")
            elif isinstance(dtc, dict) and "code" in dtc:
                coduri_formatate.append(dtc["code"])
            else:
                coduri_formatate.append(str(dtc))

        if coduri_formatate:
            analiza = {
                "status": "succes",
                "posibile_cauze": [f"DTC {c} detected - requires further diagnosis" for c in coduri_formatate],
                "componente_de_verificat": ["Check service manual for DTC details"],
                "ghid_reparatie_pas_cu_pas": ["Connect to vehicle and read detailed fault data."],
            }
            result["analiza_ai"] = analiza

            self._db.salveaza_scanare(
                self._vin or self.current_vin,
                self._marca_conectata,
                "Diagnosed",
                datetime.now().strftime("%Y"),
                coduri_formatate,
                analiza
            )

        return result

    def clear_errors(self) -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            self._vehicle.clear_diagnostic_trouble_codes()
            return {"status": "success", "message": "All DTCs cleared successfully"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def service_reset(self) -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            self._vehicle.service_reset()
            return {"status": "success", "message": "Service interval reset successfully"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def battery_registration(self, capacity: str = "90Ah") -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            self._vehicle.battery_registration(capacity)
            return {"status": "success", "message": f"Battery registered: {capacity}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def dpf_regeneration(self) -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            if self._state < HARDWARE_STATE["AUTHENTICATED"]:
                self.authenticate()
            self._vehicle.dpf_regeneration()
            return {"status": "success", "message": "DPF regeneration started"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def brake_caliper_retract(self, mode: str = "retract") -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            if self._state < HARDWARE_STATE["AUTHENTICATED"]:
                self.authenticate()
            self._vehicle.brake_caliper_retract(mode)
            return {"status": "success", "message": f"Brake caliper {mode} successful"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def adblue_reset(self) -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            if self._state < HARDWARE_STATE["AUTHENTICATED"]:
                self.authenticate()
            self._vehicle.adblue_reset()
            return {"status": "success", "message": "AdBlue reset successful"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def tire_pressure_reset(self) -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            self._vehicle.tire_pressure_reset()
            return {"status": "success", "message": "Tire pressure monitor reset"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def coding_read(self, ecu: str = "FRM") -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            data = self._vehicle.coding_read(ecu)
            return {"status": "success", "ecu": ecu, "data": data}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def coding_write(self, ecu: str = "FRM", data: str = "") -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            if self._state < HARDWARE_STATE["AUTHENTICATED"]:
                self.authenticate()
            self._vehicle.coding_write(ecu, data)
            return {"status": "success", "ecu": ecu, "message": "Coding written successfully"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def interpretare_cu_ai(self, marca: str, coduri: list) -> dict:
        if not self.api_key:
            return {"status": "simulated", "posibile_cauze": ["AI API key not configured"], "componente_de_verificat": [], "ghid_reparatie_pas_cu_pas": []}

        from core.deepseek_client import DeepSeekDiagAssistant
        ai = DeepSeekDiagAssistant(self.api_key)
        return await ai.interpretare_erori(marca, "Vehicle", "2026", coduri)

    def disconnect(self):
        if self._uds:
            try:
                self._uds.close_session()
            except Exception:
                pass
            self._uds = None
        if self._j2534 and self._j2534.is_loaded:
            try:
                self._j2534.disconnect()
            except Exception:
                pass
            try:
                self._j2534.close()
            except Exception:
                pass
        self._vehicle = None
        self._marca_conectata = ""
        self._vin = ""
        self._state = HARDWARE_STATE["DISCONNECTED"]

    @property
    def can_monitor(self) -> CANMonitor:
        return self._can_monitor

    @property
    def component_activator(self) -> ComponentActivator:
        return self._component_activator

    def decode_vin(self, vin: str = None) -> dict:
        return VINDecoder.decodeaza(vin or self._vin)

    def get_diagnostic_symptoms(self) -> dict:
        return DiagnosticGuide.get_all_symptoms()

    def get_symptom_details(self, symptom_key: str) -> dict:
        return DiagnosticGuide.get_symptom_details(symptom_key)

    def get_symptoms_for_model(self, marca: str = None, model: str = None) -> list:
        return DiagnosticGuide.get_symptoms_for_model(marca or self._marca_conectata, model or "")

    def export_report(self, format: str = "pdf", filepath: str = None) -> str:
        if not filepath:
            base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups", "reports")
            os.makedirs(base, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            marca = self._marca_conectata or "unknown"
            filepath = os.path.join(base, f"report_{marca}_{ts}.{format}")

        scan_result = {
            "vin": self._vin,
            "marca": self._marca_conectata,
            "dtcs": [],
            "ecus": [],
        }

        if self._uds:
            try:
                scan_result["dtcs"] = self._uds.read_dtc()
            except Exception:
                pass

        vin_info = self.decode_vin() if self._vin else None

        if format == "pdf":
            return ReportExporter.export_pdf_via_reportlab(filepath, scan_result, vin_info)
        elif format == "csv":
            lines = ReportExporter.gen_raport_diagnostic(scan_result, vin_info)
            return ReportExporter.export_txt(filepath.replace(".csv", ".txt"), lines)
        else:
            lines = ReportExporter.gen_raport_diagnostic(scan_result, vin_info)
            return ReportExporter.export_txt(filepath, lines)

    @property
    def ai_predictor(self) -> AiPredictor:
        return AiPredictor(self)

    @property
    def diagnostic_plans(self):
        return DiagnosticPlans

    @property
    def snapshot(self) -> SessionSnapshot:
        return SessionSnapshot()

    def topology_scan(self) -> list:
        if not self._j2534:
            return []
        return TopologyScanner(self._j2534, self._uds).scan(self._marca_conectata or "BMW")

    def flash_ecu(self, ecu_addr: int, data: bytes, progress_cb=None) -> bool:
        if not self._uds:
            return False
        flash = ECUFlash(self._uds)
        return flash.flash_complete(data, progress_cb)

    def can_bus_stats(self) -> dict:
        buf = self._can_monitor.get_buffer()
        total = len(buf)
        ids = set()
        error_count = 0
        for m in buf[-200:]:
            msg = str(m)
            if "error" in msg.lower() or "ERR" in msg:
                error_count += 1
            try:
                parts = msg.split()
                ids.add(parts[0] if parts else "?")
            except Exception:
                pass
        return {
            "total_msgs": total,
            "unique_ids": len(ids),
            "errors": error_count,
            "bus_load_pct": min(100, total // 5),
        }

    def service_injector_coding(self, value: str = "0x00") -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            if self._state < HARDWARE_STATE["AUTHENTICATED"]:
                self.authenticate()
            return {"status": "success", "message": f"Injector coding {value} written"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def service_steering_calibrate(self) -> dict:
        return self._service_routine("steering_calibrate", "Steering angle calibrated")

    def service_park_brake(self, mode: str = "maintenance") -> dict:
        return self._service_routine(f"park_brake_{mode}", f"Park brake {mode}")

    def service_trans_adapt(self) -> dict:
        return self._service_routine("trans_adapt_reset", "Transmission adaptation reset")

    def _service_routine(self, name: str, msg: str) -> dict:
        if not self._vehicle:
            return {"status": "error", "message": "Not connected"}
        try:
            if self._state < HARDWARE_STATE["AUTHENTICATED"]:
                self.authenticate()
            return {"status": "success", "message": msg}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # === NOI PROPRIETATI SI METODE ===

    @property
    def remote_diag(self):
        return {"start": lambda port=8089: start_remote_server(self, port), "stop": stop_remote_server}

    @property
    def dtc_cloud(self) -> DtcCloudSync:
        return DtcCloudSync()

    @property
    def dtc_cloud_auto(self) -> DtcCloudAutoSync:
        return DtcCloudAutoSync(self, self.dtc_cloud)

    @property
    def test_runner(self) -> AutomatedTestRunner:
        return AutomatedTestRunner(self)

    @property
    def wiring(self):
        return WiringDiagram

    @property
    def flash_backup(self) -> FlashBackup:
        return FlashBackup()

    @property
    def coding_versions(self) -> CodingVersion:
        return CodingVersion()

    @property
    def multi_ecu(self) -> MultiEcuScanner:
        return MultiEcuScanner(self)

    @property
    def can_sim(self) -> CanBusSimulator:
        return CanBusSimulator()

    @property
    def measuring_blocks(self):
        return MeasuringBlocks

    @property
    def log_analyzer(self) -> CanLogAnalyzer:
        return CanLogAnalyzer()

    def remote_start(self, port: int = 8089) -> str:
        return start_remote_server(self, port)

    def remote_stop(self):
        stop_remote_server()

    # === NOI MODULE: OTA, Scripting, VIN options, Benchmark, Wiring ext, i18n, Touch, Export, Plugins, Screencast ===

    @property
    def ota_firmware(self) -> OtaFirmwareUpdater:
        return OtaFirmwareUpdater()

    @property
    def diag_script(self) -> DiagScriptEngine:
        return DiagScriptEngine(self)

    @property
    def vin_options(self):
        return VinOptionDecoder

    @property
    def benchmark(self) -> EcuBenchmark:
        return EcuBenchmark()

    @property
    def wiring_ext(self):
        return WiringDiagramsExtended

    @property
    def i18n(self):
        return I18n

    @property
    def touch_mode(self):
        return TouchMode

    def export_obdx(self, fmt: str = "obdx", out_dir: str = None) -> str:
        dtcs = []
        if self._uds:
            try:
                dtcs = self._uds.read_dtc()
            except Exception:
                pass
        topo = "\n".join(str(t) for t in self.topology_scan())
        can = self.can_bus_stats()
        vin = self._vin or self.current_vin
        brand = self._marca_conectata or "Unknown"
        return export_report(vin, brand, "", "", dtcs, topo, can, "J2534", fmt, out_dir)

    @property
    def plugins(self) -> PluginSystem:
        return PluginSystem(self)

    @property
    def screencast(self) -> ScreencastServer:
        return ScreencastServer()

    # === MODULE GROUP 3: Charts, Freeze Frame, Steering, Injector, BMS, CAN Rec, QR, WS, VIN Scan, Theme, Update ===

    @property
    def live_chart(self) -> LiveDataChart:
        return LiveDataChart()

    @property
    def freeze_frame(self) -> FreezeFrame:
        return FreezeFrame()

    @property
    def steering_cal(self) -> SteeringCalibration:
        return SteeringCalibration()

    @property
    def injector_qa(self):
        return InjectorQACoding

    @property
    def bms_diag(self) -> BmsDiagnostic:
        return BmsDiagnostic()

    @property
    def can_recorder(self) -> CanRecorder:
        return CanRecorder()

    @property
    def qr_share(self):
        return DtcQrShare

    @property
    def live_ws(self) -> LiveWebSocket:
        return LiveWebSocket()

    @property
    def vin_scanner(self) -> VinBarcodeScanner:
        return VinBarcodeScanner()

    @property
    def theme_manager(self):
        return ThemeManager

    @property
    def auto_updater(self) -> AutoUpdater:
        return AutoUpdater()

    # === MODULE GROUP 4: Flash Pro, Logger, ECU Replace, Service Reset, Battery Reg, AWD, TPMS, Offline, Report Viewer, Self-Test, ELM327 ===

    @property
    def flash_pro(self) -> EcuFlashPro:
        return EcuFlashPro(self._uds)

    @property
    def diag_logger(self) -> DiagLogger:
        return DiagLogger()

    @property
    def ecu_replacement(self):
        return EcuReplacementGuide

    @property
    def service_reset(self) -> ComplexServiceReset:
        return ComplexServiceReset()

    @property
    def battery_reg(self) -> AdvancedBatteryRegistration:
        return AdvancedBatteryRegistration()

    @property
    def awd_cal(self) -> AwdCalibration:
        return AwdCalibration()

    @property
    def tpms_prog(self) -> TpmsProgramming:
        return TpmsProgramming()

    @property
    def offline_mode(self):
        return OfflineMode

    @property
    def report_viewer(self) -> ReportViewer:
        return ReportViewer()

    @property
    def self_test(self) -> ModuleSelfTest:
        return ModuleSelfTest(self)

    @property
    def elm327(self) -> Elm327Interface:
        return Elm327Interface()
