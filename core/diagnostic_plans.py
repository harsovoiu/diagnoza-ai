PLANS = {
    "engine_no_start": {
        "name": "Engine No Start",
        "steps": [
            "1. Check battery voltage (minimum 12.4V)",
            "2. Attempt OBD communication — if no comms, check DLC power and ground",
            "3. Read DTCs — check for immobilizer (P1600-P1603) or crank sensor codes",
            "4. Verify fuel pump operation — listen for prime on key-on",
            "5. Check crankshaft position sensor signal",
            "6. Verify engine ground strap continuity",
            "7. Check starter motor supply voltage during crank",
        ],
        "dtcs": ["P0335", "P0336", "P0340", "P1600", "P1601", "P1602"],
    },
    "engine_misfire": {
        "name": "Engine Misfire",
        "steps": [
            "1. Read DTCs — identify affected cylinder(s) from P030x codes",
            "2. Swap ignition coil with another cylinder and clear DTCs",
            "3. If misfire follows coil — replace coil",
            "4. If misfire stays — check spark plug condition and gap",
            "5. Check fuel injector pulse and resistance",
            "6. Perform compression test on affected cylinder",
            "7. Check VANOS/VVT adaptation values (BMW specific)",
        ],
        "dtcs": ["P0300", "P0301", "P0302", "P0303", "P0304", "P0305", "P0306", "P0011", "P0012"],
    },
    "transmission_shift": {
        "name": "Transmission Shift Problem",
        "steps": [
            "1. Read DTCs — check for P0700-P0799 range",
            "2. Check transmission fluid level and condition (temp 30-50°C)",
            "3. Read adaptation values — reset if out of spec",
            "4. Perform gear adaptation reset (service routine)",
            "5. Check transmission speed sensors (input/output)",
            "6. Inspect valve body electrical connector for ATF contamination",
            "7. Update TCM firmware if available",
        ],
        "dtcs": ["P0700", "P0715", "P0720", "P0722", "P0730", "P0731", "P0732", "P0733", "P0734"],
    },
    "abs_brake": {
        "name": "ABS / Brake System",
        "steps": [
            "1. Read ABS DTCs — check for wheel speed sensor codes",
            "2. Read live wheel speed values at all 4 wheels while driving",
            "3. Compare left vs right speeds — look for deviation > 15 km/h",
            "4. Check sensor air gap and magnet contamination",
            "5. Inspect tone ring for damage",
            "6. Check ABS pump/modulator operation (component test)",
            "7. Perform brake bleed if ABS module was replaced",
        ],
        "dtcs": ["C0020", "C0035", "C0040", "C0045", "C0050", "C1010", "C1020"],
    },
    "emission_exceeded": {
        "name": "Emission / DPF Issue",
        "steps": [
            "1. Read DTCs — check for P0420, P0430, P2002, P2463",
            "2. Read DPF soot load (g/l) and ash volume",
            "3. Perform DPF regeneration if soot load > 25g",
            "4. Check exhaust gas temperature sensors",
            "5. Read NOx sensor values before and after SCR",
            "6. Check AdBlue/SCR system (level, pump, injector)",
            "7. Perform forced DPF regen and verify soot reduction",
        ],
        "dtcs": ["P0420", "P0430", "P2002", "P2463", "P0401", "P0404", "P0490"],
    },
    "ac_not_cooling": {
        "name": "A/C Not Cooling",
        "steps": [
            "1. Read IHKA/AC system DTCs",
            "2. Read refrigerant pressure via IHKA live data",
            "3. Command compressor ON via component activation",
            "4. Check compressor current draw and clutch engagement",
            "5. Check evaporator temperature sensor",
            "6. Verify blend door actuator operation",
            "7. Measure high and low side pressures",
        ],
        "dtcs": ["P0530", "P0531", "P0532", "P0533", "B1400", "B1401", "B1402"],
    },
    "battery_drain": {
        "name": "Battery Drain / Electrical",
        "steps": [
            "1. Read DTCs — check for undervoltage or CAN communication codes",
            "2. Read battery voltage with engine off and running",
            "3. Check IBS (Intelligent Battery Sensor) communication",
            "4. Perform parasitic draw test (standby current < 40mA)",
            "5. Register new battery if battery was replaced",
            "6. Check alternator voltage regulation (13.5-14.8V)",
            "7. Update CAS/BDC firmware if sleep issues persist",
        ],
        "dtcs": ["P1600", "P1601", "P1602", "P0562", "P0563", "U0001", "U0140"],
    },
    "steering_vibration": {
        "name": "Steering Vibration / EPS Fault",
        "steps": [
            "1. Read EPS DTCs",
            "2. Read steering angle sensor live value (center: 0°)",
            "3. Check EPS motor current draw during steering",
            "4. Perform steering angle sensor calibration",
            "5. Check front suspension components for wear",
            "6. Verify tire balance and alignment",
            "7. Recalibrate EPS end-stops",
        ],
        "dtcs": ["P0606", "P1604", "C2000", "C2001", "C2005", "C2010"],
    },
}

class DiagnosticPlans:
    @staticmethod
    def get_plan(plan_id: str) -> dict:
        return PLANS.get(plan_id)

    @staticmethod
    def find_plan_for_dtcs(dtc_codes: list) -> list:
        dtc_strs = [f"{d >> 16:04X}" if isinstance(d, int) else str(d).upper() for d in dtc_codes]
        matched = []
        for pid, plan in PLANS.items():
            score = sum(1 for d in plan["dtcs"] if d in dtc_strs)
            if score > 0:
                matched.append({"id": pid, "name": plan["name"], "score": score, "plan": plan})
        matched.sort(key=lambda x: x["score"], reverse=True)
        return matched

    @staticmethod
    def get_all_plans() -> list:
        return [{"id": k, "name": v["name"]} for k, v in PLANS.items()]
