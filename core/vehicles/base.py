from typing import Optional
from core.uds.client import UDSClient
from core.uds.services import DiagnosticSession

class BaseVehicle:
    MARCA = "GENERIC"
    DEFAULT_SESSION = DiagnosticSession.EXTENDED
    CAN_TX_ID = 0x7E0
    CAN_RX_ID = 0x7E8

    def __init__(self, uds: UDSClient = None):
        self._uds = uds

    def get_can_ids(self) -> tuple:
        return self.CAN_TX_ID, self.CAN_RX_ID

    def pre_connect_hook(self):
        pass

    def get_security_algorithm(self, seed: bytes) -> bytes:
        return seed

    def get_vin(self) -> str:
        if not self._uds:
            return ""
        return self._uds.read_vin()

    def scan_all_ecus(self) -> list:
        return []

    def get_diagnostic_trouble_codes(self) -> list:
        if not self._uds:
            return []
        return self._uds.read_dtc()

    def clear_diagnostic_trouble_codes(self):
        if not self._uds:
            return
        self._uds.clear_dtc()

    def get_ecu_info(self) -> dict:
        info = {}
        if not self._uds:
            return info
        data_identifiers = [0xF180, 0xF190, 0xF1A0, 0xF1C0]
        for did in data_identifiers:
            try:
                data = self._uds.read_data_by_id(did)
                if data:
                    info[hex(did)] = data.hex()
            except Exception:
                pass
        return info

    def service_reset(self):
        raise NotImplementedError

    def battery_registration(self, capacity: str = "90Ah"):
        raise NotImplementedError

    def dpf_regeneration(self):
        raise NotImplementedError

    def brake_caliper_retract(self, mode: str = "retract"):
        raise NotImplementedError

    def adblue_reset(self):
        raise NotImplementedError

    def tire_pressure_reset(self):
        raise NotImplementedError

    def coding_read(self, ecu: str = "") -> str:
        raise NotImplementedError("Coding not implemented for this vehicle")

    def coding_write(self, ecu: str = "", data: str = ""):
        raise NotImplementedError("Coding not implemented for this vehicle")
