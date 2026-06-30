import random

# Pattern matching simplu pentru predicție pe baza DTC + live data
DIAG_PATTERNS = [
    {
        "dtc_prefix": ["P0171", "P0174", "P0300"],
        "systems": ["engine"],
        "prediction": "Vacuum leak or MAF sensor failure — check intake boot, PCV valve",
        "confidence": 0.82,
        "fix": ["Check for unmetered air leaks", "Clean or replace MAF sensor", "Smoke test intake system"],
    },
    {
        "dtc_prefix": ["P0011", "P0012", "P0014", "P0015", "P0016"],
        "systems": ["engine"],
        "prediction": "VANOS / VVT solenoid or timing chain stretch — high mileage indicator",
        "confidence": 0.78,
        "fix": ["Read VANOS adaptation values", "Check oil pressure and level", "Replace VANOS solenoids if stuck"],
    },
    {
        "dtc_prefix": ["P0420", "P0430"],
        "systems": ["engine", "exhaust"],
        "prediction": "Catalytic converter efficiency below threshold — failed cat or O2 sensor",
        "confidence": 0.85,
        "fix": ["Check O2 sensor response", "Perform catalytic converter test", "Replace cat if confirmed failed"],
    },
    {
        "dtc_prefix": ["P0301", "P0302", "P0303", "P0304", "P0305", "P0306"],
        "systems": ["engine"],
        "prediction": "Engine misfire — spark plug, ignition coil, or injector fault on affected cylinder",
        "confidence": 0.88,
        "fix": ["Swap coil to another cylinder and retest", "Check spark plug condition", "Perform compression test"],
    },
    {
        "dtc_prefix": ["P0500", "P0501", "P0722"],
        "systems": ["trans", "chassis"],
        "prediction": "Vehicle speed sensor fault — check wheel speed sensors or transmission output sensor",
        "confidence": 0.75,
        "fix": ["Read wheel speed sensor values live", "Check sensor wiring for damage", "Replace faulty sensor"],
    },
    {
        "dtc_prefix": ["P0128", "P0116"],
        "systems": ["engine", "climate"],
        "prediction": "Thermostat stuck open or coolant temp sensor drift — slow warm-up",
        "confidence": 0.80,
        "fix": ["Check coolant temperature rise after start", "Read thermostat adaptation", "Replace thermostat if stuck"],
    },
    {
        "dtc_prefix": ["P2096", "P2098", "P0171"],
        "systems": ["engine"],
        "prediction": "Post-catalyst fuel trim lean — exhaust leak or O2 sensor degradation",
        "confidence": 0.76,
        "fix": ["Inspect exhaust system for leaks", "Check O2 sensor heater circuit", "Check fuel pressure"],
    },
    {
        "dtc_prefix": ["P1600", "P1601", "P1602", "P1603"],
        "systems": ["body", "engine"],
        "prediction": "ECU power supply or relay fault — check DME relay and battery voltage",
        "confidence": 0.72,
        "fix": ["Check battery voltage with engine off", "Inspect DME main relay", "Check for corrosion in ECU connectors"],
    },
    {
        "dtc_prefix": ["P0480", "P0481", "P0691", "P0692"],
        "systems": ["engine", "climate"],
        "prediction": "Cooling fan circuit fault — relay or fan motor failure",
        "confidence": 0.79,
        "fix": ["Command fan ON and measure current draw", "Check fan relay", "Replace fan assembly if seized"],
    },
    {
        "dtc_prefix": ["U0100", "U0101", "U0121", "U0140"],
        "systems": ["body", "chassis"],
        "prediction": "Lost communication with ECU module — check CAN bus wiring and module power",
        "confidence": 0.83,
        "fix": ["Verify module power and ground", "Check CAN bus termination", "Inspect for damaged wiring in harness"],
    },
    {
        "dtc_prefix": ["P0700", "P0715", "P0730"],
        "systems": ["trans"],
        "prediction": "Transmission control system fault — check fluid level, valve body or speed sensors",
        "confidence": 0.81,
        "fix": ["Check transmission fluid level and condition", "Read transmission adaptation values",
                "Perform transmission adaptation reset"],
    },
    {
        "dtc_prefix": ["P0490", "P04DB"],
        "systems": ["engine"],
        "prediction": "Crankcase ventilation system leak — replace PCV valve or vent hose",
        "confidence": 0.74,
        "fix": ["Check PCV valve function", "Inspect crankcase vent hoses for cracks", "Replace PCV system"],
    },
]

DTC_CACHE = {}

class AiPredictor:
    def __init__(self, controller):
        self._ctrl = controller
        self._history = []

    def predict(self, dtc_codes: list, marca: str = "", live_data: dict = None) -> dict:
        dtc_strs = [f"{d >> 16:04X}" if isinstance(d, int) else str(d).upper() for d in dtc_codes]
        matches = []
        for pattern in DIAG_PATTERNS:
            score = 0
            for prefix in pattern["dtc_prefix"]:
                for dtc in dtc_strs:
                    if dtc.startswith(prefix):
                        score += 1
            if score > 0:
                confidence = pattern["confidence"] * min(score / len(pattern["dtc_prefix"]) + 0.1, 1.0)
                matches.append({
                    "prediction": pattern["prediction"],
                    "confidence": round(confidence, 2),
                    "fix": pattern["fix"],
                    "match_score": score,
                })
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        result = {
            "predictions": matches[:3],
            "top_prediction": matches[0]["prediction"] if matches else "No known pattern matched",
            "confidence": matches[0]["confidence"] if matches else 0.0,
            "total_dtc": len(dtc_codes),
            "marca": marca,
        }
        self._history.append(result)
        return result

    def get_health_score(self, dtc_codes: list) -> int:
        if not dtc_codes:
            return 100
        dtc_strs = [f"{d >> 16:04X}" if isinstance(d, int) else str(d).upper() for d in dtc_codes]
        base = 100
        base -= len(dtc_codes) * 8
        critical = [d for d in dtc_strs if d.startswith(("P0", "P1", "U"))]
        base -= len(critical) * 5
        return max(0, min(100, base))
