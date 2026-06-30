import struct
from core.vehicles.base import BaseVehicle
from core.uds.client import UDSClient
from core.uds.services import DiagnosticSession, RoutineControlType
from core.uds.security import SecurityAlgorithms

ECU_ADDRESSES_MERCEDES = {
    "ECM": 0x7E0,
    "TCM": 0x7E1,
    "ABS": 0x7E2,
    "SAM": 0x7E3,
    "ESP": 0x7E4,
    "AIRBAG": 0x7E5,
    "IC": 0x7E6,
    "AC": 0x7E7,
    "TPM": 0x7E8,
}

ROUTINE_IDS_MERCEDES = {
    "DPF_REGEN": 0x2102,
    "SERVICE_RESET": 0x3102,
    "BATTERY_REG": 0x2202,
    "BRAKE_RETRACT": 0x2302,
    "ADBLUE_RESET": 0x2402,
    "TPM_RESET": 0x2502,
}

class MercedesVehicle(BaseVehicle):
    MARCA = "MERCEDES"
    DEFAULT_SESSION = DiagnosticSession.EXTENDED

    def __init__(self, uds: UDSClient = None, generatie: str = "W205"):
        super().__init__(uds)
        self._generatie = generatie.upper()
        self._auth_level = 0

    @property
    def generatie(self) -> str:
        return self._generatie

    def get_security_algorithm(self, seed: bytes) -> bytes:
        return SecurityAlgorithms.get_for_vehicle("MERCEDES", self._generatie)(seed)

    def get_can_ids(self) -> tuple:
        return 0x7E0, 0x7E8

    def pre_connect_hook(self):
        if not self._uds:
            return
        try:
            self._uds.open_session(DiagnosticSession.EXTENDED)
        except Exception:
            pass

    def authenticate(self) -> bool:
        if not self._uds:
            return False
        try:
            seed = self._uds.security_access(0x01)
            if len(seed) == 0:
                return False
            key = self.get_security_algorithm(seed)
            self._uds.security_access(0x02, key)
            self._auth_level = 1
            return True
        except Exception:
            return False

    def scan_all_ecus(self) -> list:
        found = []
        for name, addr in ECU_ADDRESSES_MERCEDES.items():
            try:
                test_uds = UDSClient(self._uds._j2534, tx_id=addr, rx_id=addr + 8)
                test_uds.open_session(DiagnosticSession.EXTENDED)
                vin = test_uds.read_vin()
                found.append({"ecu": name, "address": hex(addr), "vin": vin})
            except Exception:
                pass
        return found

    def service_reset(self):
        if not self._uds:
            return
        rid = ROUTINE_IDS_MERCEDES["SERVICE_RESET"]
        self._uds.routine_control(RoutineControlType.START, rid)

    def battery_registration(self, capacity: str = "90Ah"):
        if not self._uds:
            return
        was = self._auth_level
        if was < 1:
            self.authenticate()
        capacity_bytes = capacity.encode("utf-8").ljust(8, b"\x00")[:8]
        self._uds.write_data_by_id(0xF180, capacity_bytes)

    def dpf_regeneration(self):
        if not self._uds:
            return
        if self._auth_level < 1:
            self.authenticate()
        rid = ROUTINE_IDS_MERCEDES["DPF_REGEN"]
        self._uds.routine_control(RoutineControlType.START, rid, bytes([0x01, 0x00]))

    def brake_caliper_retract(self, mode: str = "retract"):
        if not self._uds:
            return
        if self._auth_level < 1:
            self.authenticate()
        rid = ROUTINE_IDS_MERCEDES["BRAKE_RETRACT"]
        mode_val = 0x01 if mode == "retract" else 0x02
        self._uds.routine_control(RoutineControlType.START, rid, bytes([mode_val]))

    def adblue_reset(self):
        if not self._uds:
            return
        if self._auth_level < 1:
            self.authenticate()
        rid = ROUTINE_IDS_MERCEDES["ADBLUE_RESET"]
        self._uds.routine_control(RoutineControlType.START, rid, bytes([0x01]))

    def tire_pressure_reset(self):
        if not self._uds:
            return
        rid = ROUTINE_IDS_MERCEDES["TPM_RESET"]
        self._uds.routine_control(RoutineControlType.START, rid, bytes([0x01]))

    def coding_read(self, ecu: str = "ECM") -> str:
        if not self._uds:
            return ""
        addr = ECU_ADDRESSES_MERCEDES.get(ecu.upper(), 0x7E0)
        coding_uds = self._uds
        if addr != self._uds._tx_id:
            coding_uds = UDSClient(self._uds._j2534, tx_id=addr, rx_id=addr + 8)
            coding_uds.open_session(DiagnosticSession.EXTENDED)
        data = coding_uds.read_data_by_id(0xF1C0)
        return data.hex() if data else ""

    def coding_write(self, ecu: str = "ECM", data: str = ""):
        if not self._uds:
            return
        addr = ECU_ADDRESSES_MERCEDES.get(ecu.upper(), 0x7E0)
        coding_uds = self._uds
        if addr != self._uds._tx_id:
            coding_uds = UDSClient(self._uds._j2534, tx_id=addr, rx_id=addr + 8)
            coding_uds.open_session(DiagnosticSession.EXTENDED)
        data_bytes = bytes.fromhex(data)
        if self._auth_level < 1:
            self.authenticate()
        coding_uds.write_data_by_id(0xF1C0, data_bytes)
