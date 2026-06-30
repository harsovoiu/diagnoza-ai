MEASURING_BLOCKS = {
    "Engine (DME)": {
        "groups": [
            {"name": "Basic", "params": ["ENGINE_RPM", "COOLANT_TEMP", "INTAKE_TEMP", "MAF", "THROTTLE_POS"]},
            {"name": "Fuel System", "params": ["FUEL_PRESSURE", "LAMBDA_S1", "LAMBDA_S2", "FUEL_TRIM_B1", "FUEL_TRIM_B2"]},
            {"name": "Ignition", "params": ["IGNITION_ANGLE", "KNOCK_1", "KNOCK_2", "MISFIRE_CNT_1", "MISFIRE_CNT_2"]},
            {"name": "VANOS", "params": ["VANOS_INLET_1", "VANOS_EXHAUST_1", "VANOS_INLET_2", "VANOS_EXHAUST_2"]},
            {"name": "Boost (Turbo)", "params": ["BOOST_PRESSURE", "WASTEGATE_DUTY", "MAP", "CHARGE_AIR_TEMP", "TURBO_SPEED"]},
        ],
    },
    "Transmission (EGS)": {
        "groups": [
            {"name": "Gearbox", "params": ["GEAR_SELECTED", "TURBINE_RPM", "OUTPUT_RPM", "TCC_SLIP", "ATF_TEMP"]},
            {"name": "Adaptation", "params": ["ADAPT_CLUTCH_A", "ADAPT_CLUTCH_B", "ADAPT_CLUTCH_C", "ADAPT_CLUTCH_D", "ADAPT_CLUTCH_E"]},
        ],
    },
    "ABS/DSC": {
        "groups": [
            {"name": "Wheel Speeds", "params": ["WHEEL_SPEED_FL", "WHEEL_SPEED_FR", "WHEEL_SPEED_RL", "WHEEL_SPEED_RR"]},
            {"name": "Brakes", "params": ["BRAKE_PRESSURE", "YAW_RATE", "LAT_ACCEL", "LONG_ACCEL", "STEERING_ANGLE"]},
        ],
    },
    "Climate (IHKA)": {
        "groups": [
            {"name": "AC System", "params": ["EVAPORATOR_TEMP", "REFRIGERANT_PRESSURE", "COMPRESSOR_SPEED", "INSIDE_TEMP", "OUTSIDE_TEMP"]},
            {"name": "HVAC", "params": ["BLOWER_SPEED", "TEMP_FLAP_POS", "DEFROST_FLAP", "FOOT_FLAP", "RECIRC_FLAP"]},
        ],
    },
}

class MeasuringBlocks:
    @staticmethod
    def get_groups(system: str = "") -> list:
        if system:
            return MEASURING_BLOCKS.get(system, {}).get("groups", [])
        all_groups = []
        for sys_name, sys_data in MEASURING_BLOCKS.items():
            for g in sys_data.get("groups", []):
                all_groups.append({"system": sys_name, **g})
        return all_groups

    @staticmethod
    def get_systems() -> list:
        return list(MEASURING_BLOCKS.keys())

    @staticmethod
    def format_group(system: str, group_name: str) -> str:
        for sys_name, sys_data in MEASURING_BLOCKS.items():
            if sys_name == system:
                for g in sys_data.get("groups", []):
                    if g["name"] == group_name:
                        text = f">> {sys_name} — {g['name']}\n"
                        text += "=" * 55 + "\n"
                        for p in g["params"]:
                            from core.live_data import lookup as ll
                            info = ll(p)
                            if info:
                                val = f"{{ {info.get('name', p)} }}"
                                unit = info.get("unit", "")
                                text += f"  {val:30s}  {unit}\n"
                            else:
                                text += f"  {p:30s}  --\n"
                        return text
        return "Group not found"

    @staticmethod
    def format_all() -> str:
        text = "MEASURING BLOCKS — VCDS STYLE\n"
        text += "=" * 55 + "\n"
        for sys_name, sys_data in MEASURING_BLOCKS.items():
            text += f"\n[{sys_name}]\n"
            for g in sys_data.get("groups", []):
                text += f"  {g['name']}: {', '.join(g['params'])}\n"
        return text
