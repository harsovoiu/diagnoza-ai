import struct
from core.vehicles.base import BaseVehicle
from core.uds.client import UDSClient
from core.uds.services import DiagnosticSession, RoutineControlType
from core.uds.security import SecurityAlgorithms

ECU_ADDRESSES_BMW = {
    "DME": 0x7E0,
    "EGS": 0x7E1,
    "ABS": 0x7E2,
    "FRM": 0x7E3,
    "CAS": 0x7E4,
    "NFRM": 0x7E5,
    "KOMBI": 0x7E6,
    "IHKA": 0x7E7,
    "MEGA": 0x7E8,
    "SZL": 0x7E9,
    "DSC": 0x7EA,
    "RDC": 0x7EB,
    "REM": 0x7EC,
    "JBBF": 0x7ED,
    "EPS": 0x7EE,
}

ROUTINE_IDS_BMW = {
    "DPF_REGEN": 0x2101,
    "SERVICE_RESET": 0x3101,
    "BATTERY_REG": 0x2201,
    "BRAKE_RETRACT": 0x2301,
    "ADBLUE_RESET": 0x2401,
    "TPM_RESET": 0x2501,
}

DID_BMW = {
    "VIN": 0xF190,
    "HW_NUMBER": 0xF180,
    "SW_NUMBER": 0xF1A0,
    "CODING_DATA": 0xCAFE,
    "VARIANT_CODE": 0xCBFE,
}

class BMWVehicle(BaseVehicle):
    MARCA = "BMW"
    DEFAULT_SESSION = DiagnosticSession.EXTENDED

    def __init__(self, uds: UDSClient = None, generatie: str = "F"):
        super().__init__(uds)
        self._generatie = generatie.upper()
        self._auth_level = 0

    @property
    def generatie(self) -> str:
        return self._generatie

    def get_security_algorithm(self, seed: bytes) -> bytes:
        return SecurityAlgorithms.get_for_vehicle("BMW", self._generatie)(seed)

    def get_can_ids(self) -> tuple:
        return 0x7E0, 0x7E8

    def pre_connect_hook(self):
        if not self._uds:
            return
        try:
            self._uds.open_session(DiagnosticSession.EXTENDED)
        except Exception:
            self._uds.open_session(DiagnosticSession.PROGRAMMING)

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
        for name, addr in ECU_ADDRESSES_BMW.items():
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
        rid = ROUTINE_IDS_BMW["SERVICE_RESET"]
        self._uds.routine_control(RoutineControlType.START, rid)

    def battery_registration(self, capacity: str = "90Ah"):
        if not self._uds:
            return
        ah_map = {"70Ah": 0x00, "80Ah": 0x01, "90Ah": 0x02, "105Ah": 0x03}
        ah_val = ah_map.get(capacity.upper(), 0x02)
        battery_data = struct.pack("<BB", ah_val, 0x01)
        self._uds.write_data_by_id(DID_BMW["CODING_DATA"], battery_data)

    def dpf_regeneration(self):
        if not self._uds:
            return
        if self._auth_level < 1:
            self.authenticate()
        rid = ROUTINE_IDS_BMW["DPF_REGEN"]
        self._uds.routine_control(RoutineControlType.START, rid, bytes([0x01]))

    def brake_caliper_retract(self, mode: str = "retract"):
        if not self._uds:
            return
        if self._auth_level < 1:
            self.authenticate()
        rid = ROUTINE_IDS_BMW["BRAKE_RETRACT"]
        mode_val = 0x01 if mode == "retract" else 0x02
        self._uds.routine_control(RoutineControlType.START, rid, bytes([mode_val]))

    def adblue_reset(self):
        if not self._uds:
            return
        if self._auth_level < 1:
            self.authenticate()
        rid = ROUTINE_IDS_BMW["ADBLUE_RESET"]
        self._uds.routine_control(RoutineControlType.START, rid, bytes([0x01]))

    def tire_pressure_reset(self):
        if not self._uds:
            return
        rid = ROUTINE_IDS_BMW["TPM_RESET"]
        self._uds.routine_control(RoutineControlType.START, rid, bytes([0x01]))

    def coding_read(self, ecu: str = "FRM") -> str:
        if not self._uds:
            return ""
        addr = ECU_ADDRESSES_BMW.get(ecu.upper(), 0x7E0)
        coding_uds = self._uds
        if addr != self._uds._tx_id:
            coding_uds = UDSClient(self._uds._j2534, tx_id=addr, rx_id=addr + 8)
            coding_uds.open_session(DiagnosticSession.EXTENDED)
        data = coding_uds.read_data_by_id(DID_BMW["CODING_DATA"])
        return data.hex() if data else ""

    def coding_write(self, ecu: str = "FRM", data: str = ""):
        if not self._uds:
            return
        addr = ECU_ADDRESSES_BMW.get(ecu.upper(), 0x7E0)
        coding_uds = self._uds
        if addr != self._uds._tx_id:
            coding_uds = UDSClient(self._uds._j2534, tx_id=addr, rx_id=addr + 8)
            coding_uds.open_session(DiagnosticSession.EXTENDED)
        data_bytes = bytes.fromhex(data)
        if self._auth_level < 1:
            self.authenticate()
        coding_uds.write_data_by_id(DID_BMW["CODING_DATA"], data_bytes)
