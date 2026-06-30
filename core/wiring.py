WIRING_DATA = {
    "P0010": {
        "title": "VANOS Intake Solenoid Circuit Bank 1",
        "components": ["DME", "VANOS Solenoid Bank 1 Intake", "Wiring harness X60001"],
        "pinout": "DME pin 12 → solenoid pin 1, solenoid pin 2 → ground",
        "signal": "12V PWM, duty cycle 0-100%",
        "check": [
            "Measure resistance at solenoid: 10-15 Ohms",
            "Check 12V supply at solenoid with engine running",
            "Verify ground continuity at pin 2",
        ],
    },
    "P0011": {
        "title": "VANOS Intake Timing Over-Advanced",
        "components": ["DME", "VANOS solenoid", "Oil check valve", "Timing chain"],
        "pinout": "DME pin 12 → solenoid, oil pressure supply via check valve",
        "signal": "VANOS position sensor feedback 0.5-4.5V",
        "check": [
            "Check oil level and pressure",
            "Verify VANOS solenoid operation with INPA",
            "Inspect timing chain tension",
        ],
    },
    "P0300": {
        "title": "Engine Misfire Detected",
        "components": ["DME", "Ignition coils", "Spark plugs", "Injectors", "Crankshaft sensor"],
        "pinout": "Coil A: DME pin 1 → coil pin 1, Coil B: DME pin 20 → coil pin 1",
        "signal": "Primary ignition: 12V switched, secondary: 15-25kV",
        "check": [
            "Swap coil to different cylinder, clear codes, retest",
            "Check spark plug gap: 0.8-1.0mm",
            "Measure injector resistance: 12-17 Ohms",
            "Verify crankshaft sensor air gap: 0.5-1.5mm",
        ],
    },
    "P0420": {
        "title": "Catalyst Efficiency Bank 1",
        "components": ["Catalytic converter", "O2 sensor bank 1 sensor 1", "O2 sensor bank 1 sensor 2", "Exhaust system"],
        "pinout": "Pre-cat O2: DME pins 5-6, Post-cat O2: DME pins 7-8",
        "signal": "Pre-cat: 0.1-0.9V cycling, Post-cat: steady ~0.7V when warm",
        "check": [
            "Compare pre and post cat O2 signals at 2500 RPM",
            "Check for exhaust leaks before or after cat",
            "Inspect catalytic converter for physical damage",
        ],
    },
    "P0335": {
        "title": "Crankshaft Position Sensor Circuit",
        "components": ["CKP sensor", "DME", "Tone ring", "Wiring"],
        "pinout": "DME pin 24 → sensor sig, pin 25 → sensor shield, pin 26 → 5V ref",
        "signal": "AC sine wave 0.5-5V amplitude, frequency varies with RPM",
        "check": [
            "Measure sensor resistance: 500-600 Ohms",
            "Check air gap between sensor and tone ring: 0.5-1.5mm",
            "Verify tone ring not damaged",
            "Scope signal while cranking",
        ],
    },
    "P0700": {
        "title": "Transmission Control System",
        "components": ["EGS/TCM", "Valve body", "Transmission harness", "Shift solenoids"],
        "pinout": "EGS connector X-2000, pins 1-12 for solenoids",
        "signal": "Solenoid resistance: 5-7 Ohms, PWM control 0-100%",
        "check": [
            "Check transmission fluid level and condition",
            "Read EGS fault memory with diagnostic tool",
            "Perform solenoid resistance test at EGS connector",
        ],
    },
    "U0100": {
        "title": "Lost Communication with ECM/PCM",
        "components": ["DME", "CAN bus high", "CAN bus low", "Termination resistors"],
        "pinout": "CAN-H: pin 6 OBD, CAN-L: pin 14 OBD, 120 Ohm termination at each end",
        "signal": "CAN-H: 2.5V recessive, 3.5V dominant. CAN-L: 2.5V recessive, 1.5V dominant",
        "check": [
            "Measure CAN bus resistance: 60 Ohms (two 120 Ohm in parallel)",
            "Check CAN-H voltage: 2.5V key-on",
            "Check CAN-L voltage: 2.5V key-on",
            "Verify DME power supply and ground",
        ],
    },
    "P1600": {
        "title": "ECU Power Supply Relay",
        "components": ["DME main relay", "DME", "Battery", "Fuse"],
        "pinout": "Relay pin 30 → battery, pin 85 → DME control, pin 86 → ground, pin 87 → DME power",
        "signal": "12V at pin 30 always, 12V at pin 87 when relay activated",
        "check": [
            "Check fuse for DME main relay",
            "Verify relay clicks when key is turned ON",
            "Measure voltage at DME power pins with key ON",
        ],
    },
}

class WiringDiagram:
    @staticmethod
    def get_for_dtc(dtc_code: str) -> dict:
        return WIRING_DATA.get(dtc_code.upper(), {})

    @staticmethod
    def search(query: str) -> list:
        q = query.upper()
        results = []
        for code, data in WIRING_DATA.items():
            if q in code or q in data.get("title", "").upper():
                results.append({"code": code, "title": data.get("title", "")})
        return results

    @staticmethod
    def format_text(dtc_code: str) -> str:
        data = WIRING_DATA.get(dtc_code.upper())
        if not data:
            return f"No wiring data for {dtc_code}"
        t = f"SCHEMA ELECTRICA: {data['title']}\n"
        t += "=" * 55 + "\n"
        t += f"Componente: {', '.join(data['components'])}\n"
        t += f"Pinout: {data['pinout']}\n"
        t += f"Semnale: {data['signal']}\n\n"
        t += "PASII DE VERIFICARE:\n"
        for i, c in enumerate(data["check"], 1):
            t += f"  {i}. {c}\n"
        return t
