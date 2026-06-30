import json, os, math
from typing import Optional

BENCHMARK_DB = {}

def _load_benchmark_db():
    global BENCHMARK_DB
    if BENCHMARK_DB:
        return
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fpath = os.path.join(base, "core", "benchmark_data.json")
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            BENCHMARK_DB = json.load(f)
    else:
        BENCHMARK_DB = {
            "BMW": {
                "DME": {
                    "coolant_temp": {"min": 80, "max": 100, "unit": "°C", "label": "Coolant temperature"},
                    "oil_temp": {"min": 90, "max": 120, "unit": "°C", "label": "Oil temperature"},
                    "intake_temp": {"min": 10, "max": 50, "unit": "°C", "label": "Intake air temperature"},
                    "rpm": {"min": 650, "max": 850, "unit": "rpm", "label": "Idle RPM"},
                    "boost_pressure": {"min": 0.8, "max": 1.5, "unit": "bar", "label": "Boost pressure (idle)"},
                    "lambda": {"min": 0.97, "max": 1.03, "unit": "λ", "label": "Lambda sensor"},
                    "battery_voltage": {"min": 12.0, "max": 14.8, "unit": "V", "label": "Battery voltage"},
                    "fuel_pressure": {"min": 4.5, "max": 6.5, "unit": "bar", "label": "Fuel pressure (returnless)"},
                },
                "EGS": {
                    "trans_oil_temp": {"min": 70, "max": 100, "unit": "°C", "label": "Transmission oil temperature"},
                    "tcc_slip": {"min": 0, "max": 50, "unit": "rpm", "label": "TCC slip speed (lockup)"},
                },
                "DSC": {
                    "yaw_rate": {"min": -30, "max": 30, "unit": "°/s", "label": "Yaw rate sensor (zero offset)"},
                    "lateral_accel": {"min": -1.5, "max": 1.5, "unit": "m/s²", "label": "Lateral acceleration (zero offset)"},
                },
            },
            "MERCEDES": {
                "ME": {
                    "coolant_temp": {"min": 80, "max": 100, "unit": "°C", "label": "Coolant temperature"},
                    "oil_temp": {"min": 85, "max": 115, "unit": "°C", "label": "Oil temperature"},
                    "intake_temp": {"min": 10, "max": 50, "unit": "°C", "label": "Intake air temperature"},
                    "rpm": {"min": 680, "max": 880, "unit": "rpm", "label": "Idle RPM"},
                    "lambda": {"min": 0.97, "max": 1.04, "unit": "λ", "label": "Lambda sensor"},
                    "battery_voltage": {"min": 12.0, "max": 14.7, "unit": "V", "label": "Battery voltage"},
                    "rail_pressure": {"min": 250, "max": 2000, "unit": "bar", "label": "Common rail pressure (CDI)"},
                },
                "ESP": {
                    "yaw_rate": {"min": -30, "max": 30, "unit": "°/s", "label": "Yaw rate sensor (zero offset)"},
                    "steering_angle": {"min": -3, "max": 3, "unit": "°", "label": "Steering angle (zero offset)"},
                },
            },
        }

class EcuBenchmark:
    def __init__(self):
        _load_benchmark_db()

    def get_benchmarks(self, marca: str, ecu: str) -> dict:
        return BENCHMARK_DB.get(marca.upper(), {}).get(ecu.upper(), {})

    def compare_value(self, marca: str, ecu: str, param: str, value: float) -> dict:
        spec = self.get_benchmarks(marca, ecu).get(param)
        if not spec:
            return {"status": "unknown", "param": param, "value": value, "spec": None}
        in_range = spec["min"] <= value <= spec["max"]
        deviation = 0
        midpoint = (spec["min"] + spec["max"]) / 2
        if midpoint != 0:
            deviation = abs(value - midpoint) / midpoint * 100
        return {
            "status": "ok" if in_range else "out_of_range",
            "param": spec["label"],
            "value": f"{value} {spec['unit']}",
            "spec": f"{spec['min']}–{spec['max']} {spec['unit']}",
            "unit": spec["unit"],
            "deviation_pct": round(deviation, 1),
        }

    def compare_all(self, marca: str, ecu: str, values: dict) -> list:
        specs = self.get_benchmarks(marca, ecu)
        results = []
        for param, value in values.items():
            result = self.compare_value(marca, ecu, param, value)
            if result["status"] != "unknown":
                results.append(result)
        return results

    def get_system_health(self, marca: str, ecu: str, values: dict) -> dict:
        results = self.compare_all(marca, ecu, values)
        ok_count = sum(1 for r in results if r["status"] == "ok")
        fail_count = sum(1 for r in results if r["status"] == "out_of_range")
        total = len(results)
        health = 100.0 if total == 0 else round(ok_count / total * 100, 1)
        return {
            "health_pct": health,
            "ok": ok_count,
            "out_of_range": fail_count,
            "total": total,
            "details": results,
        }
