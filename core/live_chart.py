import json, os, math, random
from datetime import datetime

CHART_CONFIG = {
    "RPM": {"max": 7000, "color": "#58a6ff", "label": "Engine RPM", "unit": "rpm"},
    "COOLANT": {"max": 130, "color": "#da3633", "label": "Coolant Temp", "unit": "°C"},
    "OIL_TEMP": {"max": 150, "color": "#d29922", "label": "Oil Temp", "unit": "°C"},
    "INTAKE_TEMP": {"max": 80, "color": "#3fb950", "label": "Intake Air", "unit": "°C"},
    "BOOST": {"max": 2.5, "color": "#7b2d8e", "label": "Boost Pressure", "unit": "bar"},
    "LAMBDA": {"max": 2.0, "color": "#1f6feb", "label": "Lambda", "unit": "λ"},
    "BATTERY": {"max": 16, "color": "#3fb950", "label": "Battery Voltage", "unit": "V"},
    "FUEL_TRIM": {"max": 25, "color": "#da3633", "label": "Fuel Trim LTFT", "unit": "%"},
}

class LiveDataChart:
    def __init__(self, max_points: int = 200):
        self._max = max_points
        self._series = {k: {"data": [], "ts": []} for k in CHART_CONFIG}

    def push(self, key: str, value: float):
        if key not in self._series:
            return
        s = self._series[key]
        s["data"].append(value)
        s["ts"].append(datetime.now().timestamp())
        if len(s["data"]) > self._max:
            s["data"].pop(0)
            s["ts"].pop(0)

    def get_series(self, key: str) -> dict:
        return self._series.get(key, {"data": [], "ts": []})

    def get_normalized(self, key: str, width: int = 400) -> list:
        s = self._series.get(key)
        if not s or not s["data"]:
            return []
        cfg = CHART_CONFIG.get(key, {"max": 100, "color": "#fff", "label": "", "unit": ""})
        max_val = cfg["max"]
        data = s["data"]
        if not data:
            return []
        mn, mx = min(data), max(data)
        span = max(mx - mn, max_val * 0.05)
        return [(v - mn) / span * width for v in data]

    def get_statistics(self, key: str) -> dict:
        s = self._series.get(key)
        if not s or not s["data"]:
            return {"min": 0, "max": 0, "avg": 0, "current": 0}
        d = s["data"]
        return {
            "min": round(min(d), 1),
            "max": round(max(d), 1),
            "avg": round(sum(d) / len(d), 1),
            "current": round(d[-1], 1),
        }

    def chart_info(self) -> list:
        return [{"key": k, **v} for k, v in CHART_CONFIG.items()]

    def push_many(self, values: dict):
        for k, v in values.items():
            self.push(k, v)
