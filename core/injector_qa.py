import json, os, math, random

INJECTOR_QA_REF = {
    "N47": {"correction_range": [-2.0, 2.0], "unit": "mg/str", "nominal": 0.0, "tolerance": 1.5},
    "M57": {"correction_range": [-3.0, 3.0], "unit": "mg/str", "nominal": 0.0, "tolerance": 2.0},
    "OM642": {"correction_range": [-2.5, 2.5], "unit": "mg/str", "nominal": 0.0, "tolerance": 1.8},
    "OM651": {"correction_range": [-2.0, 2.0], "unit": "mg/str", "nominal": 0.0, "tolerance": 1.5},
}

class InjectorQACoding:
    def __init__(self, engine_type: str = "N47"):
        self.engine = engine_type
        self._cylinders = 6
        self._values = {}
        self._coded = {}
        self._ref = INJECTOR_QA_REF.get(engine_type, INJECTOR_QA_REF["N47"])
        for i in range(1, self._cylinders + 1):
            self._values[i] = round(random.uniform(*self._ref["correction_range"]), 2)
            self._coded[i] = 0.0 if random.random() > 0.7 else round(random.uniform(-0.5, 0.5), 2)

    def get_cylinder(self, cyl: int) -> dict:
        return {
            "cylinder": cyl,
            "actual_correction": self._values.get(cyl, 0),
            "coded_value": self._coded.get(cyl, 0),
            "deviation": round(self._values.get(cyl, 0) - self._coded.get(cyl, 0), 2),
            "within_tolerance": abs(self._values.get(cyl, 0) - self._coded.get(cyl, 0)) <= self._ref["tolerance"],
            "nominal": self._ref["nominal"],
            "unit": self._ref["unit"],
        }

    def set_coded_value(self, cyl: int, value: float):
        self._coded[cyl] = value

    def get_all(self) -> list:
        return [self.get_cylinder(i) for i in range(1, self._cylinders + 1)]

    def get_summary(self) -> dict:
        all_c = self.get_all()
        ok = sum(1 for c in all_c if c["within_tolerance"])
        return {
            "engine": self.engine,
            "cylinders": self._cylinders,
            "ok": ok,
            "out_of_spec": self._cylinders - ok,
            "details": all_c,
            "unit": self._ref["unit"],
            "status": "PASS" if ok == self._cylinders else "CHECK REQUIRED",
        }

    def get_payload_for_ecu(self) -> bytes:
        payload = bytearray()
        for cyl in range(1, self._cylinders + 1):
            val = self._coded.get(cyl, 0)
            scaled = int((val + 3.0) * 100) & 0xFFFF
            payload.extend(scaled.to_bytes(2, "big"))
        return bytes(payload)

    def format_text(self) -> str:
        s = self.get_summary()
        lines = [f"=== Injector QA Coding: {self.engine} ===",
                 f"Tolerance: ±{self._ref['tolerance']} {self._ref['unit']}",
                 f"Status: {s['status']} ({s['ok']}/{s['cylinders']} OK)", ""]
        lines.append(f"{'Cyl':5s} {'Actual':10s} {'Coded':10s} {'Dev':10s} {'Status':10s}")
        lines.append("-" * 50)
        for c in s["details"]:
            ok = "✓" if c["within_tolerance"] else "✗"
            lines.append(f"{c['cylinder']:5d} {c['actual_correction']:>+8.2f}  {c['coded_value']:>+8.2f}  {c['deviation']:>+8.2f}  {ok:10s}")
        return "\n".join(lines)
