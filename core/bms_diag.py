import json, os, math, random
from datetime import datetime, timedelta

class BmsDiagnostic:
    def __init__(self):
        self._soc = 75.0
        self._soh = 88.0
        self._voltage = 12.4
        self._current = -2.5
        self._temperature = 25.0
        self._internal_resistance = 4.2
        self._cycles = 420
        self._last_charge = datetime.now() - timedelta(hours=8)
        self._quiescent_current = 0.035

    def get_status(self) -> dict:
        drain_ma = abs(self._quiescent_current * 1000)
        hours_to_dead = (self._soc / 100 * 70) / abs(self._quiescent_current) if self._quiescent_current else 999
        return {
            "soc_pct": round(self._soc, 1),
            "soh_pct": round(self._soh, 1),
            "voltage": round(self._voltage, 2),
            "current_a": round(self._current, 2),
            "temperature_c": round(self._temperature, 1),
            "internal_resistance_mohm": round(self._internal_resistance, 1),
            "charge_cycles": self._cycles,
            "last_charge": self._last_charge.strftime("%Y-%m-%d %H:%M"),
            "quiescent_current_ma": round(drain_ma, 1),
            "estimated_hours_to_dead": round(hours_to_dead, 0),
            "status": "OK" if self._soh > 70 else "REPLACE RECOMMENDED",
        }

    def run_load_test(self) -> dict:
        before = self._voltage
        self._voltage = round(before - 0.4, 2)
        self._current = 25.0
        drop = before - self._voltage
        result = {
            "voltage_before": before,
            "voltage_under_load": self._voltage,
            "drop_v": round(drop, 2),
            "current_a": self._current,
            "internal_resistance_mohm": round(drop / self._current * 1000, 1),
            "test_result": "PASS" if drop < 0.8 else "FAIL",
        }
        return result

    def get_diagnosis_text(self) -> str:
        s = self.get_status()
        lines = [
            "=== Battery Management System (IBS) Diagnosis ===",
            f"  State of Charge (SOC):    {s['soc_pct']}%",
            f"  State of Health (SOH):    {s['soh_pct']}%",
            f"  Voltage:                  {s['voltage']}V",
            f"  Current:                  {s['current_a']}A",
            f"  Temperature:              {s['temperature_c']}°C",
            f"  Internal Resistance:      {s['internal_resistance_mohm']} mΩ",
            f"  Charge Cycles:            {s['charge_cycles']}",
            f"  Last Charge:              {s['last_charge']}",
            f"  Quiescent Current:        {s['quiescent_current_ma']} mA",
            f"  Est. Hours to Dead:       {s['estimated_hours_to_dead']}h",
            f"  System Status:            {s['status']}",
        ]
        return "\n".join(lines)

    def simulate(self):
        self._soc = max(10, min(100, self._soc + random.uniform(-0.5, 0.3)))
        self._voltage = round(12.0 + self._soc / 100 * 2.8 + random.uniform(-0.1, 0.1), 2)
        self._temperature = round(25 + random.uniform(-3, 3), 1)
