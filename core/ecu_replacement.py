import os, json, random

ECU_REPLACEMENT_GUIDES = {
    "DME": {
        "brands": ["BMW", "Mercedes"],
        "steps": [
            "1. Identify the original DME part number and software version (via UDS 0x22 F190)",
            "2. Read and save original coding data (UDS 0x22 F020)",
            "3. Read VIN from original DME (UDS 0x22 F190)",
            "4. Install new/replacement DME",
            "5. Write VIN to new DME (UDS 0x2E F190)",
            "6. Perform security access (seed/key algorithm)",
            "7. Flash latest firmware to new DME (use ECU Flash module)",
            "8. Write original coding parameters back (UDS 0x2E)",
            "9. Perform DME adaptations reset (UDS 0x31 0xFF00)",
            "10. Perform throttle adaptation (engine off -> ignition ON 30s -> OFF 30s)",
            "11. Clear all DTCs and verify communication",
        ],
        "required_tools": ["ECU Flash Pro", "Coding Module", "Security Access"],
        "risks": ["Vehicle may not start until coding is complete", "Incorrect VIN = immobilizer active"],
        "estimated_time": "45-90 minutes",
    },
    "EGS": {
        "brands": ["BMW", "Mercedes"],
        "steps": [
            "1. Read original EGS part number and variant coding",
            "2. Read VIN from original EGS",
            "3. Install new transmission control module",
            "4. Write VIN to new EGS",
            "5. Perform security access",
            "6. Flash transmission firmware",
            "7. Write variant coding (gear ratios, clutch characteristics)",
            "8. Perform transmission adaptation reset",
            "9. Perform clutch calibration (drive cycle required)",
            "10. Test all gears in stationary and driving conditions",
        ],
        "required_tools": ["ECU Flash Pro", "Transmission Coding"],
        "risks": ["Transmission may not shift until adaptation is complete", "Vehicle may not move"],
        "estimated_time": "60-120 minutes",
    },
    "CAS": {
        "brands": ["BMW"],
        "steps": [
            "1. Read original CAS part number and EEPROM data",
            "2. Backup complete CAS EEPROM (512 bytes via UDS 0x22)",
            "3. Read VIN and ISN from original CAS",
            "4. Install new CAS module",
            "5. Write VIN to new CAS",
            "6. Program ISN (Individual Security Number) to match DME",
            "7. Synchronize CAS with DME (immobilizer pairing)",
            "8. Code key fobs (up to 8 keys)",
            "9. Verify engine start and all key functions",
            "10. Test remote locking, central locking, comfort access",
        ],
        "required_tools": ["CAS Programmer", "Key Coding Tool", "Security Access"],
        "risks": ["Vehicle may be immobilized if ISN mismatch", "Keys may need recoding"],
        "estimated_time": "60-180 minutes",
    },
    "FRM": {
        "brands": ["BMW"],
        "steps": [
            "1. Read original FRM part number and EEPROM",
            "2. Backup FRM EEPROM data",
            "3. Install new FRM",
            "4. Write VIN to new FRM",
            "5. Code FRM with vehicle options (SA codes via coding_db)",
            "6. Test all exterior lights",
            "7. Test window regulators and sunroof",
            "8. Test mirror folding and adjustment",
            "9. Perform initialization of window anti-trap function",
        ],
        "required_tools": ["Coding Module", "FRM EEPROM Tool"],
        "risks": ["Windows may lose anti-trap function until initialization"],
        "estimated_time": "30-60 minutes",
    },
}

class EcuReplacementGuide:
    @staticmethod
    def get_guide(ecu: str) -> dict:
        return ECU_REPLACEMENT_GUIDES.get(ecu.upper(), None)

    @staticmethod
    def list_ecus() -> list:
        return list(ECU_REPLACEMENT_GUIDES.keys())

    @staticmethod
    def format_text(ecu: str) -> str:
        guide = ECU_REPLACEMENT_GUIDES.get(ecu.upper())
        if not guide:
            return f"No replacement guide for {ecu}"
        lines = [f"=== ECU Replacement Guide: {ecu.upper()} ===",
                 f"Estimated Time: {guide['estimated_time']}",
                 f"Brands: {', '.join(guide['brands'])}", ""]
        lines.append("--- Steps ---")
        for s in guide["steps"]:
            lines.append(f"  {s}")
        lines.append("")
        lines.append("--- Required Tools ---")
        for t in guide["required_tools"]:
            lines.append(f"  • {t}")
        lines.append("")
        lines.append("--- Risks ---")
        for r in guide["risks"]:
            lines.append(f"  ⚠ {r}")
        return "\n".join(lines)

    @staticmethod
    def get_steps(ecu: str) -> list:
        guide = ECU_REPLACEMENT_GUIDES.get(ecu.upper())
        return guide["steps"] if guide else []
