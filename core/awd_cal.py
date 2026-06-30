import json, os, random

AWD_SYSTEMS = {
    "BMW_xDrive": {
        "brands": ["BMW"],
        "ecu": "VGSG (Transfer Case)",
        "adaptations": [
            "Actuator position learning",
            "Clutch pressure adaptation",
            "Torque distribution calibration",
            "Steering angle offset (AWD related)",
        ],
    },
    "Mercedes_4MATIC": {
        "brands": ["Mercedes"],
        "ecu": "ESP / TCU",
        "adaptations": [
            "Transfer case actuator reset",
            "ESP yaw rate calibration",
            "Steering angle zero position",
            "Torque vectoring adaptation",
        ],
    },
    "Audi_quattro": {
        "brands": ["Audi"],
        "ecu": "J492 (Transfer Case)",
        "adaptations": [
            "Clutch adaptation",
            "Oil wear counter reset",
            "Actuator calibration",
        ],
    },
}

class AwdCalibration:
    def __init__(self):
        self._system = "BMW_xDrive"
        self._current_step = 0

    def list_systems(self) -> list:
        return list(AWD_SYSTEMS.keys())

    def get_info(self, system: str = None) -> dict:
        s = system or self._system
        return AWD_SYSTEMS.get(s, AWD_SYSTEMS["BMW_xDrive"])

    def get_adaptations(self, system: str = None) -> list:
        info = self.get_info(system)
        return info.get("adaptations", [])

    def run_calibration(self, system: str = None) -> dict:
        s = system or self._system
        info = AWD_SYSTEMS.get(s, AWD_SYSTEMS["BMW_xDrive"])
        adaps = info.get("adaptations", [])
        results = []
        for adap in adaps:
            success = random.random() > 0.2
            results.append({"adaptation": adap, "status": "PASS" if success else "FAIL"})
        all_pass = all(r["status"] == "PASS" for r in results)
        return {
            "system": s,
            "ecu": info.get("ecu", ""),
            "adaptations": results,
            "overall": "PASS" if all_pass else "CHECK REQUIRED",
            "message": f"{s}: {len([r for r in results if r['status']=='PASS'])}/{len(results)} adaptations passed",
        }

    def format_result(self, result: dict) -> str:
        lines = [f"=== AWD Calibration: {result['system']} ===",
                 f"ECU: {result['ecu']}", ""]
        for r in result["adaptations"]:
            icon = "✓" if r["status"] == "PASS" else "✗"
            lines.append(f"  {icon} {r['adaptation']}")
        lines.append(f"\n  Overall: {result['overall']}")
        return "\n".join(lines)
