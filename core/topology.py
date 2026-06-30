import time
from typing import Optional

ECU_DATABASE = {
    # BMW
    "0x7E0": {"name": "DME / DDE", "system": "Engine", "bus": "PT-CAN", "brand": ["BMW", "MERCEDES"]},
    "0x7E1": {"name": "EGS / EDC", "system": "Transmission", "bus": "PT-CAN", "brand": ["BMW", "MERCEDES"]},
    "0x7E2": {"name": "ABS / DSC", "system": "Brakes", "bus": "F-CAN", "brand": ["BMW", "MERCEDES"]},
    "0x7E3": {"name": "FRM / SAM", "system": "Body", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7E4": {"name": "CAS / EIS", "system": "Access", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7E5": {"name": "NFRM", "system": "Body", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7E6": {"name": "KOMBI / IC", "system": "Instrumentation", "bus": "K-CAN", "brand": ["BMW", "MERCEDES"]},
    "0x7E7": {"name": "IHKA / AC", "system": "Climate", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7E8": {"name": "MEGA", "system": "Engine", "bus": "PT-CAN", "brand": ["BMW"]},
    "0x7E9": {"name": "SZL", "system": "Steering", "bus": "F-CAN", "brand": ["BMW"]},
    "0x7EA": {"name": "DSC", "system": "Brakes", "bus": "F-CAN", "brand": ["BMW"]},
    "0x7EB": {"name": "RDC / TPM", "system": "Tires", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7EC": {"name": "REM", "system": "Body", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7ED": {"name": "JBBF", "system": "Body", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7EE": {"name": "EPS", "system": "Steering", "bus": "F-CAN", "brand": ["BMW", "MERCEDES"]},
    "0x7EF": {"name": "EDC / EHC", "system": "Suspension", "bus": "F-CAN", "brand": ["BMW"]},
    "0x7C0": {"name": "CAS / BDC", "system": "Access", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7C4": {"name": "FRM", "system": "Body", "bus": "K-CAN", "brand": ["BMW"]},
    "0x7D0": {"name": "ESP", "system": "Brakes", "bus": "PT-CAN", "brand": ["MERCEDES"]},
    "0x7D1": {"name": "SRS / AB", "system": "Safety", "bus": "PT-CAN", "brand": ["MERCEDES"]},
    "0x7D2": {"name": "NAG / EGS", "system": "Transmission", "bus": "PT-CAN", "brand": ["MERCEDES"]},
    "0x7D3": {"name": "IC / KOMBI", "system": "Instrumentation", "bus": "PT-CAN", "brand": ["MERCEDES"]},
    "0x7D4": {"name": "EIS / KGO", "system": "Access", "bus": "PT-CAN", "brand": ["MERCEDES"]},
    "0x7D5": {"name": "ACC / DTR", "system": "Driver Assist", "bus": "PT-CAN", "brand": ["MERCEDES"]},
    "0x7D6": {"name": "AIRMATIC", "system": "Suspension", "bus": "F-CAN", "brand": ["MERCEDES"]},
    "0x7B0": {"name": "COMAND / NTG", "system": "Infotainment", "bus": "MOST", "brand": ["MERCEDES"]},
    "0x7B1": {"name": "AUDIO / AMP", "system": "Audio", "bus": "MOST", "brand": ["MERCEDES"]},
    "0x7B2": {"name": "TELEMATICS", "system": "Communication", "bus": "MOST", "brand": ["MERCEDES"]},
    "0x7B3": {"name": "HU / CID", "system": "Display", "bus": "MOST", "brand": ["MERCEDES"]},
    "0x7C1": {"name": "SAM LF", "system": "Body", "bus": "CAN-B", "brand": ["MERCEDES"]},
    "0x7C2": {"name": "SAM RF", "system": "Body", "bus": "CAN-B", "brand": ["MERCEDES"]},
    "0x7C3": {"name": "SAM LR", "system": "Body", "bus": "CAN-B", "brand": ["MERCEDES"]},
    "0x7C4": {"name": "SAM RR", "system": "Body", "bus": "CAN-B", "brand": ["MERCEDES"]},
}

class TopologyScanner:
    def __init__(self, j2534, uds=None):
        self._j2534 = j2534
        self._uds = uds
        self.found_ecus = []
        self.buses = set()

    def scan(self, marca: str = "BMW", timeout_per_ecu: float = 0.15) -> list:
        self.found_ecus = []
        self.buses = set()
        brand = marca.upper()
        ecus = [(int(k, 16), v) for k, v in ECU_DATABASE.items() if brand in v.get("brand", [])]
        from core.uds.client import UDSClient
        for addr, info in ecus:
            try:
                uds = UDSClient(self._j2534, tx_id=addr, rx_id=addr + 8)
                uds._setup_filters()
                uds.open_session(0x03, timeout=timeout_per_ecu)
                vin = ""
                hw = ""
                sw = ""
                try:
                    r = uds.read_data_by_id(0xF190)
                    if r:
                        vin = r.decode("utf-8", errors="replace").strip("\x00 ")
                except Exception:
                    pass
                try:
                    r = uds.read_data_by_id(0xF180)
                    if r:
                        hw = r.hex().upper()
                except Exception:
                    pass
                try:
                    r = uds.read_data_by_id(0xF1A0)
                    if r:
                        sw = r.hex().upper()
                except Exception:
                    pass
                try:
                    uds.close_session()
                except Exception:
                    pass
                ecu_entry = {
                    "address": f"0x{addr:03X}",
                    "name": info["name"],
                    "system": info["system"],
                    "bus": info["bus"],
                    "vin": vin,
                    "hw": hw,
                    "sw": sw,
                    "present": True,
                }
                self.found_ecus.append(ecu_entry)
                self.buses.add(info["bus"])
            except Exception:
                continue
        return self.found_ecus

    def summary(self) -> dict:
        return {
            "total_ecus": len(self.found_ecus),
            "buses": list(self.buses),
            "ecus": self.found_ecus,
        }

    def topology_text(self) -> str:
        bus_order = ["PT-CAN", "F-CAN", "K-CAN", "CAN-B", "MOST"]
        text = "VEHICLE TOPOLOGY\n"
        text += "=" * 55 + "\n"
        for bus in bus_order:
            ecus_on_bus = [e for e in self.found_ecus if e["bus"] == bus]
            if not ecus_on_bus:
                continue
            text += f"\n  [{bus}]\n"
            for e in ecus_on_bus:
                text += f"    {e['address']}  {e['name']:20s} [{e['system']}]\n"
                if e["vin"]:
                    text += f"      VIN: {e['vin']}\n"
        text += f"\nTotal ECUs found: {len(self.found_ecus)}\n"
        return text
