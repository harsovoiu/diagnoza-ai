import json, os, random

BATTERY_TYPES = {
    "AGM": {"voltage_max": 14.8, "voltage_min": 12.0, "description": "Absorbent Glass Mat (standard for start-stop)"},
    "EFB": {"voltage_max": 14.6, "voltage_min": 11.8, "description": "Enhanced Flooded Battery (economy start-stop)"},
    "Lithium": {"voltage_max": 14.2, "voltage_min": 12.8, "description": "Lithium-Ion (lightweight, high performance)"},
    "Standard": {"voltage_max": 14.5, "voltage_min": 11.5, "description": "Standard lead-acid (older vehicles)"},
}

BATTERY_MANUFACTURERS = ["BMW", "Varta", "Bosch", "Exide", "Moll", "Tudor", "Delkor", "ACDelco", "Yuasa", "Panasonic"]
BATTERY_CAPACITIES = ["60Ah", "70Ah", "80Ah", "90Ah", "92Ah", "105Ah", "110Ah", "120Ah"]

class AdvancedBatteryRegistration:
    def __init__(self):
        self._battery_type = "AGM"
        self._capacity = "90Ah"
        self._manufacturer = "BMW"
        self._voltage = 12.4
        self._soc = 75.0
        self._soh = 88.0
        self._serial = ""

    def get_types(self) -> list:
        return list(BATTERY_TYPES.keys())

    def get_manufacturers(self) -> list:
        return BATTERY_MANUFACTURERS

    def get_capacities(self) -> list:
        return BATTERY_CAPACITIES

    def set_params(self, batt_type: str, capacity: str, manufacturer: str, serial: str = ""):
        self._battery_type = batt_type
        self._capacity = capacity
        self._manufacturer = manufacturer
        self._serial = serial

    def register(self, vin: str, mileage: int = 0) -> dict:
        result = {
            "status": "success",
            "vin": vin,
            "battery_type": self._battery_type,
            "capacity": self._capacity,
            "manufacturer": self._manufacturer,
            "serial": self._serial or f"AI-{random.randint(10000,99999)}",
            "mileage": mileage,
            "message": f"Battery registered: {self._battery_type} {self._capacity} by {self._manufacturer}",
            "uds_commands": [
                f"0x2E F190: VIN write",
                f"0x2E F1A0: Battery type = {self._battery_type}",
                f"0x2E F1A1: Battery capacity = {self._capacity}",
                f"0x2E F1A2: Battery manufacturer = {self._manufacturer}",
                f"0x2E F1A3: Battery serial = {self._serial}",
            ],
        }
        return result

    def get_info(self) -> str:
        t = BATTERY_TYPES.get(self._battery_type, {})
        return (
            f"Battery Type: {self._battery_type} - {t.get('description','')}\n"
            f"Capacity: {self._capacity}\n"
            f"Manufacturer: {self._manufacturer}\n"
            f"Voltage Range: {t.get('voltage_min','?')}V - {t.get('voltage_max','?')}V"
        )

    def simulate_health(self) -> dict:
        self._voltage = round(random.uniform(12.0, 14.8), 2)
        self._soc = round(random.uniform(40, 100), 1)
        self._soh = round(random.uniform(60, 100), 1)
        return {
            "voltage": self._voltage,
            "soc": self._soc,
            "soh": self._soh,
            "status": "OK" if self._soh > 70 else "REPLACE RECOMMENDED",
        }
