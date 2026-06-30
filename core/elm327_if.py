import os, json, random, struct, time, threading
from typing import Optional, Callable

try:
    import serial
    HAS_SERIAL = True
except ImportError:
    HAS_SERIAL = False

ELM_OBD_COMMANDS = {
    "0100": "PIDs supported 01-20",
    "0101": "Monitor status since DTCs cleared",
    "0103": "Fuel system status",
    "0104": "Calculated engine load",
    "0105": "Engine coolant temperature",
    "0106": "Short term fuel trim Bank 1",
    "0107": "Long term fuel trim Bank 1",
    "010B": "Intake manifold absolute pressure",
    "010C": "Engine RPM",
    "010D": "Vehicle speed",
    "010E": "Timing advance",
    "010F": "Intake air temperature",
    "0110": "MAF air flow rate",
    "0111": "Throttle position",
    "0112": "O2 sensor 1 voltage",
    "0131": "O2 sensor 1 (wide range)",
    "0902": "VIN (mode 9 pid 02)",
}

class Elm327Interface:
    def __init__(self, port: str = "COM5", baud: int = 38400):
        self.port = port
        self.baud = baud
        self._serial = None
        self._connected = False
        self._vin = ""

    def connect(self) -> bool:
        if not HAS_SERIAL:
            return False
        try:
            self._serial = serial.Serial(self.port, self.baud, timeout=2)
            self._serial.write(b"ATZ\r\n")
            time.sleep(1)
            self._serial.write(b"ATE0\r\n")  # Echo off
            time.sleep(0.1)
            self._serial.write(b"ATL0\r\n")  # Linefeeds off
            time.sleep(0.1)
            self._serial.write(b"ATS0\r\n")  # Spaces off
            time.sleep(0.1)
            self._connected = True
            return True
        except Exception:
            self._connected = False
            return False

    def disconnect(self):
        if self._serial:
            try:
                self._serial.close()
            except Exception:
                pass
        self._connected = False

    def send_command(self, cmd: str) -> Optional[str]:
        if not self._connected:
            return None
        try:
            self._serial.write(f"{cmd}\r\n".encode())
            time.sleep(0.1)
            resp = self._serial.read(1024).decode().strip()
            return resp
        except Exception:
            return None

    def read_vin(self) -> Optional[str]:
        resp = self.send_command("0902")
        if resp:
            try:
                hex_str = resp.replace(" ", "")
                vin_bytes = bytes.fromhex(hex_str[-34:])
                vin = vin_bytes.decode("ascii", errors="replace")
                if len(vin) == 17:
                    self._vin = vin
                    return vin
            except Exception:
                pass
        return None

    def read_rpm(self) -> Optional[int]:
        resp = self.send_command("010C")
        if resp:
            try:
                parts = resp.split()
                a = int(parts[-2], 16)
                b = int(parts[-1], 16)
                return (a * 256 + b) // 4
            except Exception:
                pass
        return None

    def read_speed(self) -> Optional[int]:
        resp = self.send_command("010D")
        if resp:
            try:
                parts = resp.split()
                return int(parts[-1], 16)
            except Exception:
                pass
        return None

    def read_coolant(self) -> Optional[int]:
        resp = self.send_command("0105")
        if resp:
            try:
                parts = resp.split()
                return int(parts[-1], 16) - 40
            except Exception:
                pass
        return None

    def read_dtc(self) -> list:
        resp = self.send_command("03")
        if not resp:
            return []
        dtcs = []
        try:
            codes = resp.strip().split()
            for i in range(0, len(codes), 2):
                if i + 1 < len(codes):
                    val = int(codes[i] + codes[i+1], 16)
                    if val > 0:
                        prefix = ["P", "C", "B", "U"][(val >> 14) & 3]
                        num = val & 0x3FFF
                        dtcs.append({"code": f"{prefix}{num:04X}"})
        except Exception:
            pass
        return dtcs

    def clear_dtc(self) -> bool:
        resp = self.send_command("04")
        return resp is not None

    def is_connected(self) -> bool:
        return self._connected

    def get_info(self) -> str:
        if not self._connected:
            return "ELM327: Not connected"
        return f"ELM327 on {self.port} @ {self.baud} baud"

    def simulate(self) -> dict:
        return {
            "rpm": random.randint(750, 6500),
            "speed": random.randint(0, 180),
            "coolant": random.randint(75, 105),
            "load": random.randint(10, 100),
            "vin": "WBA3A5C50DF123456",
            "dtcs": [{"code": "P0420"}, {"code": "P0300"}] if random.random() > 0.6 else [],
        }
