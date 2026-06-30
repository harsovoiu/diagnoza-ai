import json, os

_DB = None
_PATH = os.path.join(os.path.dirname(__file__), "live_data.json")

def _load():
    global _DB
    if _DB is not None:
        return
    if os.path.isfile(_PATH):
        try:
            with open(_PATH, "r", encoding="utf-8") as f:
                _DB = json.load(f)
            return
        except Exception:
            pass
    _DB = _builtin()

def lookup(did: int) -> dict:
    _load()
    key = f"0x{did:04X}"
    return dict(_DB[key]) if key in _DB else {}

def lookup_by_ecu(ecu: str) -> list:
    _load()
    ecu_u = ecu.upper()
    return [{"did": k, **v} for k, v in _DB.items() if ecu_u in v.get("ecus", [])]

def search(query: str) -> list:
    _load()
    q = query.upper()
    return [{"did": k, **v} for k, v in _DB.items() if q in k or q in v.get("name", "").upper()]

def decode(did: int, raw: bytes) -> dict:
    info = lookup(did)
    if not info:
        return {"value": raw.hex(), "unit": "", "name": f"0x{did:04X}"}
    fmt = info.get("format", "raw")
    r = raw.ljust(4, b'\x00')
    val = raw
    try:
        if fmt == "uint8":
            val = raw[0] if raw else 0
        elif fmt == "uint16":
            val = (r[0] << 8) | r[1]
        elif fmt == "uint32":
            val = (r[0] << 24) | (r[1] << 16) | (r[2] << 8) | r[3]
        elif fmt == "int16":
            v = (r[0] << 8) | r[1]
            val = v - 0x10000 if v > 0x7FFF else v
        elif fmt == "float":
            import struct
            val = round(struct.unpack('>f', r[:4])[0], 2)
        elif fmt == "string":
            val = raw.decode("utf-8", errors="replace").strip("\x00 ")
        elif fmt == "hex":
            val = raw.hex().upper()
        if "formula" in info:
            val = eval(info["formula"], {"v": val})
    except Exception:
        val = raw.hex()
    return {"name": info.get("name", f"0x{did:04X}"), "value": val, "unit": info.get("unit", ""), "raw": raw.hex()}

def all_params() -> list:
    _load()
    return [{"did": k, **v} for k, v in _DB.items()]

def count() -> int:
    _load()
    return len(_DB)

def _builtin() -> dict:
    return {}

def build_and_save():
    db = {}
    def add(did, name, unit, fmt, ecus, formula=None, desc=""):
        db[f"0x{did:04X}"] = {"name": name, "unit": unit, "format": fmt, "ecus": ecus if isinstance(ecus, list) else [ecus], "description": desc}
        if formula:
            db[f"0x{did:04X}"]["formula"] = formula

    # ---- Engine (DME/DDE) ----
    add(0xF190, "VIN", "", "string", ["DME","EGS","DSC","CAS","FRM","KOMBI","SRS","IHKA"], desc="Vehicle Identification Number (17 characters)")
    add(0xF180, "Hardware Number", "", "hex", ["DME","EGS","DSC","CAS","FRM","KOMBI"], desc="ECU hardware part number")
    add(0xF1A0, "Software Number", "", "hex", ["DME","EGS","DSC","CAS","FRM","KOMBI"], desc="ECU software part number")
    add(0xF1C0, "Coding Data", "", "hex", ["DME","CAS","FRM","KOMBI"], desc="ECU coding data block")
    add(0x2211, "Odometer", "km", "uint32", ["KOMBI","DME"], formula="round(v * 0.1, 1)", desc="Total vehicle mileage")
    add(0x2212, "Fuel Level", "%", "uint8", ["KOMBI","FRM"], formula="round(v * 100 / 255, 1)", desc="Current fuel tank level")
    add(0x2213, "Engine RPM", "rpm", "uint16", ["DME"], formula="round(v * 0.25, 0)", desc="Engine rotational speed")
    add(0x2214, "Vehicle Speed", "km/h", "uint16", ["DME","DSC","KOMBI"], formula="round(v * 0.01, 1)", desc="Current vehicle speed")
    add(0x2215, "Coolant Temperature", "°C", "uint8", ["DME"], formula="v - 40", desc="Engine coolant temperature")
    add(0x2216, "Intake Air Temperature", "°C", "uint8", ["DME"], formula="v - 40", desc="Intake air temperature")
    add(0x2217, "Ambient Air Temperature", "°C", "uint8", ["IHKA","KOMBI"], formula="v - 40", desc="Outside air temperature")
    add(0x2218, "MAF Air Flow", "kg/h", "uint16", ["DME"], formula="round(v * 0.1, 1)", desc="Mass air flow rate")
    add(0x2219, "Throttle Position", "%", "uint8", ["DME"], desc="Electronic throttle position")
    add(0x221A, "Accelerator Pedal Position", "%", "uint8", ["DME"], desc="Accelerator pedal angle")
    add(0x221B, "Barometric Pressure", "hPa", "uint16", ["DME"], desc="Ambient barometric pressure")
    add(0x221C, "Boost Pressure", "hPa", "uint16", ["DME"], formula="round(v, 0)", desc="Turbo boost absolute pressure")
    add(0x221D, "Fuel Rail Pressure", "bar", "uint16", ["DME"], formula="round(v * 0.01, 2)", desc="Fuel rail absolute pressure")
    add(0x221E, "Engine Oil Temperature", "°C", "uint8", ["DME"], formula="v - 40", desc="Engine oil temperature")
    add(0x221F, "Engine Load", "%", "uint8", ["DME"], desc="Calculated engine load")
    add(0x2220, "Timing Advance", "°BTDC", "int16", ["DME"], formula="round(v * 0.5 - 64, 1)", desc="Ignition timing advance")
    add(0x2221, "Fuel Trim Bank 1 ST", "%", "int16", ["DME"], desc="Short term fuel trim bank 1")
    add(0x2222, "Fuel Trim Bank 1 LT", "%", "int16", ["DME"], desc="Long term fuel trim bank 1")
    add(0x2223, "Fuel Trim Bank 2 ST", "%", "int16", ["DME"], desc="Short term fuel trim bank 2")
    add(0x2224, "Fuel Trim Bank 2 LT", "%", "int16", ["DME"], desc="Long term fuel trim bank 2")
    add(0x2225, "O2 Sensor B1S1 Voltage", "V", "uint16", ["DME"], formula="round(v * 0.005, 3)", desc="Oxygen sensor voltage bank 1 sensor 1")
    add(0x2226, "O2 Sensor B1S2 Voltage", "V", "uint16", ["DME"], formula="round(v * 0.005, 3)", desc="Oxygen sensor voltage bank 1 sensor 2")
    add(0x2227, "O2 Sensor B2S1 Voltage", "V", "uint16", ["DME"], formula="round(v * 0.005, 3)", desc="Oxygen sensor voltage bank 2 sensor 1")
    add(0x2228, "O2 Sensor B2S2 Voltage", "V", "uint16", ["DME"], formula="round(v * 0.005, 3)", desc="Oxygen sensor voltage bank 2 sensor 2")
    add(0x2229, "Calculated Lambda B1", "", "uint16", ["DME"], formula="round(v * 0.0000305, 4)", desc="Calculated lambda value bank 1")
    add(0x222A, "Calculated Lambda B2", "", "uint16", ["DME"], formula="round(v * 0.0000305, 4)", desc="Calculated lambda value bank 2")
    add(0x222B, "Battery Voltage", "V", "uint16", ["DME","CAS","KOMBI"], formula="round(v * 0.01, 2)", desc="System battery voltage")
    add(0x222C, "Absolute Load", "%", "uint16", ["DME"], formula="round(v * 0.01, 1)", desc="Absolute engine load value")
    add(0x222D, "Relative Throttle Position", "%", "uint8", ["DME"], desc="Relative throttle position")
    add(0x222E, "Commanded EGR", "%", "uint8", ["DME"], formula="round(v * 100 / 255, 1)", desc="Commanded EGR valve position")
    add(0x222F, "EGR Error", "%", "int16", ["DME"], desc="EGR flow error")
    add(0x2230, "Fuel Level Sensor 1", "L", "uint16", ["KOMBI"], desc="Fuel level sensor 1 raw")
    add(0x2231, "Catalyst Temperature B1", "°C", "uint8", ["DME"], formula="v * 2", desc="Catalyst temperature bank 1")
    add(0x2232, "Catalyst Temperature B2", "°C", "uint8", ["DME"], formula="v * 2", desc="Catalyst temperature bank 2")
    add(0x2233, "Injection Timing", "µs", "uint16", ["DME"], desc="Current injection duration")
    add(0x2234, "Rail Pressure Actual", "bar", "uint16", ["DME"], formula="round(v * 0.1, 1)", desc="Actual fuel rail pressure (diesel)")
    add(0x2235, "Rail Pressure Setpoint", "bar", "uint16", ["DME"], formula="round(v * 0.1, 1)", desc="Target fuel rail pressure")
    add(0x2236, "Rail Pressure Controller", "", "int16", ["DME"], desc="Rail pressure control deviation")
    add(0x2237, "Boost Pressure Setpoint", "hPa", "uint16", ["DME"], formula="round(v * 0.1, 1)", desc="Target boost pressure")
    add(0x2238, "Charge Air Temperature", "°C", "uint8", ["DME"], formula="v - 40", desc="Charge air cooler outlet temp")
    add(0x2239, "VANOS Intake Angle", "°", "uint8", ["DME"], formula="round((v - 128) * 0.5, 1)", desc="VANOS intake camshaft actual angle")
    add(0x223A, "VANOS Exhaust Angle", "°", "uint8", ["DME"], formula="round((v - 128) * 0.5, 1)", desc="VANOS exhaust camshaft actual angle")
    add(0x223B, "VANOS Intake Target", "°", "uint8", ["DME"], formula="round((v - 128) * 0.5, 1)", desc="VANOS intake camshaft target angle")
    add(0x223C, "VANOS Exhaust Target", "°", "uint8", ["DME"], formula="round((v - 128) * 0.5, 1)", desc="VANOS exhaust camshaft target angle")
    add(0x223D, "VANOS Intake PWM", "%", "uint8", ["DME"], desc="VANOS intake solenoid PWM duty cycle")
    add(0x223E, "VANOS Exhaust PWM", "%", "uint8", ["DME"], desc="VANOS exhaust solenoid PWM duty cycle")
    add(0x223F, "Valvetronic Position", "mm", "uint16", ["DME"], formula="round(v * 0.01, 2)", desc="Valvetronic eccentric shaft position")
    add(0x2240, "Valvetronic Target", "mm", "uint16", ["DME"], formula="round(v * 0.01, 2)", desc="Valvetronic target position")
    add(0x2241, "Valvetronic Motor Current", "A", "uint16", ["DME"], formula="round(v * 0.001, 3)", desc="Valvetronic actuator motor current")
    add(0x2242, "Turbine Speed", "rpm", "uint16", ["DME"], desc="Turbocharger turbine RPM")
    add(0x2243, "Wastegate Position", "%", "uint8", ["DME"], desc="Turbo wastegate position")
    add(0x2244, "Fuel Pressure Low", "bar", "uint16", ["DME"], formula="round(v * 0.01, 2)", desc="Low pressure fuel system")
    add(0x2245, "Oil Level", "mm", "uint16", ["DME"], desc="Engine oil level")
    add(0x2246, "Oil Level Valid", "", "uint8", ["DME"], desc="Oil level measurement valid flag")
    add(0x2247, "Knock Cylinder 1", "°", "uint8", ["DME"], desc="Knock retard cylinder 1")
    add(0x2248, "Knock Cylinder 2", "°", "uint8", ["DME"], desc="Knock retard cylinder 2")
    add(0x2249, "Knock Cylinder 3", "°", "uint8", ["DME"], desc="Knock retard cylinder 3")
    add(0x224A, "Knock Cylinder 4", "°", "uint8", ["DME"], desc="Knock retard cylinder 4")
    add(0x224B, "Knock Cylinder 5", "°", "uint8", ["DME"], desc="Knock retard cylinder 5")
    add(0x224C, "Knock Cylinder 6", "°", "uint8", ["DME"], desc="Knock retard cylinder 6")
    add(0x224D, "Knock Cylinder 7", "°", "uint8", ["DME"], desc="Knock retard cylinder 7")
    add(0x224E, "Knock Cylinder 8", "°", "uint8", ["DME"], desc="Knock retard cylinder 8")
    add(0x224F, "Catalyst Temperature Estimated", "°C", "uint16", ["DME"], formula="round(v * 0.1 - 40, 1)", desc="Calculated catalyst temperature")
    add(0x2250, "NOx Sensor B1", "ppm", "uint16", ["DME"], desc="NOx concentration bank 1")
    add(0x2251, "O2 Sensor Heater Duty B1S1", "%", "uint8", ["DME"], desc="O2 sensor heater duty cycle")
    add(0x2252, "O2 Sensor Heater Duty B1S2", "%", "uint8", ["DME"], desc="O2 sensor heater bank 1 sensor 2")
    add(0x2253, "DPF Differential Pressure", "hPa", "uint16", ["DME"], formula="round(v * 0.01, 2)", desc="DPF differential pressure")
    add(0x2254, "DPF Soot Mass", "g", "uint16", ["DME"], formula="round(v * 0.001, 3)", desc="Calculated soot mass in DPF")
    add(0x2255, "DPF Ash Mass", "g", "uint16", ["DME"], formula="round(v * 0.001, 3)", desc="Ash mass accumulated in DPF")
    add(0x2256, "DPF Temperature", "°C", "uint16", ["DME"], formula="round(v * 0.1 - 40, 1)", desc="DPF inlet temperature")
    add(0x2257, "DPF Regeneration Status", "", "uint8", ["DME"], desc="0=Off, 1=Passive, 2=Active, 3=Interrupted")
    add(0x2258, "SCR Temperature", "°C", "uint16", ["DME"], formula="round(v * 0.1 - 40, 1)", desc="SCR catalyst temperature")
    add(0x2259, "AdBlue Level", "%", "uint8", ["DME"], desc="AdBlue tank fill level")
    add(0x225A, "AdBlue Consumption", "L/100km", "uint16", ["DME"], formula="round(v * 0.01, 2)", desc="Average AdBlue consumption")
    add(0x225B, "AdBlue Dosing Valve Temp", "°C", "int16", ["DME"], formula="round(v * 0.75 - 48, 1)", desc="AdBlue dosing valve temperature")

    # ---- Transmission (EGS) ----
    add(0x2300, "Transmission Gear", "", "uint8", ["EGS"], desc="Current gear (0=neutral, 1-8, 255=park)")
    add(0x2301, "Transmission Selector Position", "", "uint8", ["EGS"], desc="P=1, R=2, N=3, D=4, S/M=5")
    add(0x2302, "Input Shaft Speed", "rpm", "uint16", ["EGS"], desc="Torque converter turbine speed")
    add(0x2303, "Output Shaft Speed", "rpm", "uint16", ["EGS"], desc="Transmission output speed")
    add(0x2304, "Transmission Fluid Temperature", "°C", "uint8", ["EGS"], formula="v - 40", desc="ATF temperature")
    add(0x2305, "Torque Converter Slip", "rpm", "uint16", ["EGS"], desc="Torque converter slip speed")
    add(0x2306, "TCC Duty Cycle", "%", "uint8", ["EGS"], desc="Torque converter clutch PWM")
    add(0x2307, "Line Pressure", "bar", "uint16", ["EGS"], formula="round(v * 0.01, 2)", desc="Transmission line pressure")
    add(0x2308, "Transmission Ratio", "", "uint16", ["EGS"], formula="round(v * 0.001, 3)", desc="Current gear ratio")
    add(0x2309, "Clutch Slip Speed A", "rpm", "uint16", ["EGS"], desc="Clutch A slip")
    add(0x230A, "TCM Adaptation Status", "", "uint8", ["EGS"], desc="Transmission adaptation status")
    add(0x230B, "Driving Mode", "", "uint8", ["EGS"], desc="1=Comfort, 2=Sport, 3=Manual, 4=Eco")
    add(0x230C, "Shift Time Last", "ms", "uint16", ["EGS"], desc="Duration of last gear shift")
    add(0x230D, "Shift Quality", "", "uint8", ["EGS"], desc="Shift quality evaluation")
    add(0x230E, "Torque Reduction Active", "", "uint8", ["EGS"], desc="Torque reduction during shift")
    add(0x230F, "TCM ISN Status", "", "uint8", ["EGS"], desc="Individual Serial Number status")

    # ---- Chassis (DSC) ----
    add(0x2400, "Wheel Speed LF", "km/h", "uint16", ["DSC"], formula="round(v * 0.01, 2)", desc="Left front wheel speed")
    add(0x2401, "Wheel Speed RF", "km/h", "uint16", ["DSC"], formula="round(v * 0.01, 2)", desc="Right front wheel speed")
    add(0x2402, "Wheel Speed LR", "km/h", "uint16", ["DSC"], formula="round(v * 0.01, 2)", desc="Left rear wheel speed")
    add(0x2403, "Wheel Speed RR", "km/h", "uint16", ["DSC"], formula="round(v * 0.01, 2)", desc="Right rear wheel speed")
    add(0x2404, "Steering Wheel Angle", "°", "int16", ["DSC"], formula="round(v * 0.1, 1)", desc="Steering wheel angle positive=left")
    add(0x2405, "Yaw Rate", "°/s", "int16", ["DSC"], formula="round(v * 0.01, 2)", desc="Vehicle yaw rate")
    add(0x2406, "Lateral Acceleration", "m/s²", "int16", ["DSC"], formula="round(v * 0.01, 2)", desc="Lateral acceleration")
    add(0x2407, "Longitudinal Acceleration", "m/s²", "int16", ["DSC"], formula="round(v * 0.01, 2)", desc="Forward/backward acceleration")
    add(0x2408, "Brake Pressure MC", "bar", "uint16", ["DSC"], formula="round(v * 0.05, 2)", desc="Master cylinder brake pressure")
    add(0x2409, "Brake Pressure Wheel LF", "bar", "uint16", ["DSC"], formula="round(v * 0.05, 2)", desc="Wheel brake pressure LF")
    add(0x240A, "Brake Pressure Wheel RF", "bar", "uint16", ["DSC"], formula="round(v * 0.05, 2)", desc="Wheel brake pressure RF")
    add(0x240B, "Brake Pressure Wheel LR", "bar", "uint16", ["DSC"], formula="round(v * 0.05, 2)", desc="Wheel brake pressure LR")
    add(0x240C, "Brake Pressure Wheel RR", "bar", "uint16", ["DSC"], formula="round(v * 0.05, 2)", desc="Wheel brake pressure RR")
    add(0x240D, "DSC Intervention Active", "", "uint8", ["DSC"], desc="0=off, 1=TCS active, 2=ABS active, 3=ESC active")
    add(0x240E, "DSC Mode", "", "uint8", ["DSC"], desc="0=On, 1=TRACTION, 2=OFF, 3=M Dynamic")
    add(0x240F, "Vehicle Longitudinal Angle", "°", "int16", ["DSC"], formula="round(v * 0.1, 1)", desc="Vehicle pitch angle")
    add(0x2410, "Vehicle Lateral Angle", "°", "int16", ["DSC"], formula="round(v * 0.1, 1)", desc="Vehicle roll angle")
    add(0x2411, "Brake Pad Wear LF", "mm", "uint8", ["DSC"], formula="round(v * 0.1, 1)", desc="Left front brake pad thickness")
    add(0x2412, "Brake Pad Wear RF", "mm", "uint8", ["DSC"], formula="round(v * 0.1, 1)", desc="Right front brake pad thickness")
    add(0x2413, "Brake Pad Wear LR", "mm", "uint8", ["DSC"], formula="round(v * 0.1, 1)", desc="Left rear brake pad thickness")
    add(0x2414, "Brake Pad Wear RR", "mm", "uint8", ["DSC"], formula="round(v * 0.1, 1)", desc="Right rear brake pad thickness")

    # ---- EPS ----
    add(0x2420, "EPS Torque", "Nm", "int16", ["EPS"], formula="round(v * 0.01, 2)", desc="Steering assist torque")
    add(0x2421, "EPS Motor Current", "A", "uint16", ["EPS"], formula="round(v * 0.01, 2)", desc="EPS motor current")
    add(0x2422, "EPS Temperature", "°C", "uint8", ["EPS"], formula="v - 40", desc="EPS module temperature")
    add(0x2423, "EPS Assist Level", "%", "uint8", ["EPS"], desc="Current assist level")
    add(0x2424, "EPS Speed", "rpm", "uint16", ["EPS"], desc="EPS motor speed")

    # ---- EHC (Air Suspension) ----
    add(0x2430, "Vehicle Height LF", "mm", "uint16", ["EHC"], desc="Left front ride height")
    add(0x2431, "Vehicle Height RF", "mm", "uint16", ["EHC"], desc="Right front ride height")
    add(0x2432, "Vehicle Height LR", "mm", "uint16", ["EHC"], desc="Left rear ride height")
    add(0x2433, "Vehicle Height RR", "mm", "uint16", ["EHC"], desc="Right rear ride height")
    add(0x2434, "Level Control Status", "", "uint8", ["EHC"], desc="0=Off, 1=Leveling, 2=Low, 3=High, 4=Loading")
    add(0x2435, "Reservoir Pressure", "bar", "uint16", ["EHC"], formula="round(v * 0.01, 2)", desc="Air tank pressure")
    add(0x2436, "Compressor Runtime", "s", "uint16", ["EHC"], desc="Compressor total runtime counter")
    add(0x2437, "Compressor Temperature", "°C", "int16", ["EHC"], formula="round(v * 0.75 - 48, 1)", desc="Compressor temperature")

    # ---- Body (CAS/FRM/KOMBI) ----
    add(0x2500, "Battery Voltage CAS", "V", "uint16", ["CAS"], formula="round(v * 0.01, 2)", desc="Battery voltage read by CAS")
    add(0x2501, "Ignition State", "", "uint8", ["CAS"], desc="0=Off, 1=ACC, 2=Ign On, 3=Start")
    add(0x2502, "Remote Key 1 Battery", "", "uint8", ["CAS"], desc="Key 1 battery status 0=OK 1=Low")
    add(0x2503, "Remote Key 2 Battery", "", "uint8", ["CAS"], desc="Key 2 battery status")
    add(0x2504, "Remote Key 3 Battery", "", "uint8", ["CAS"], desc="Key 3 battery status")
    add(0x2505, "Key 1 Present", "", "uint8", ["CAS"], desc="Key 1 detected in vehicle")
    add(0x2506, "Door Contact LF", "", "uint8", ["FRM","CAS"], desc="0=Closed, 1=Open")
    add(0x2507, "Door Contact RF", "", "uint8", ["FRM","CAS"], desc="Door status right front")
    add(0x2508, "Door Contact LR", "", "uint8", ["FRM","CAS"], desc="Door status left rear")
    add(0x2509, "Door Contact RR", "", "uint8", ["FRM","CAS"], desc="Door status right rear")
    add(0x250A, "Hood Contact", "", "uint8", ["FRM"], desc="Hood/bonnet open status")
    add(0x250B, "Trunk Contact", "", "uint8", ["FRM"], desc="Trunk/boot open status")
    add(0x250C, "Wiper Status", "", "uint8", ["FRM"], desc="Wiper current stage")
    add(0x250D, "Light Switch Position", "", "uint8", ["FRM"], desc="0=Off, 1=Parking, 2=Low Beam, 3=Auto")
    add(0x250E, "Interior Light Brightness", "%", "uint8", ["FRM"], desc="Interior lighting dim level")
    add(0x250F, "Rain Sensor Intensity", "", "uint8", ["FRM"], desc="Rain sensor detected rain level")

    # ---- IHKA (Climate) ----
    add(0x2600, "IHKA Set Temperature Left", "°C", "uint8", ["IHKA"], formula="round(v * 0.5 + 14, 1)", desc="Driver set temperature")
    add(0x2601, "IHKA Set Temperature Right", "°C", "uint8", ["IHKA"], formula="round(v * 0.5 + 14, 1)", desc="Passenger set temperature")
    add(0x2602, "IHKA Interior Temp", "°C", "int16", ["IHKA"], formula="round(v * 0.75 - 48, 1)", desc="Cabin air temperature")
    add(0x2603, "IHKA Evaporator Temp", "°C", "int16", ["IHKA"], formula="round(v * 0.75 - 48, 1)", desc="AC evaporator temperature")
    add(0x2604, "IHKA Blower Speed", "", "uint8", ["IHKA"], desc="Blower fan speed level 0-10")
    add(0x2605, "IHKA Compressor Status", "", "uint8", ["IHKA"], desc="AC compressor ON/OFF")
    add(0x2606, "IHKA Air Distribution", "", "uint8", ["IHKA"], desc="0=Defrost, 1=Panel, 2=Footwell, 3=Bi-level")
    add(0x2607, "IHKA Recirculation Status", "", "uint8", ["IHKA"], desc="0=Fresh air, 1=Recirc")
    add(0x2608, "IHKA Refrigerant Pressure", "bar", "uint16", ["IHKA"], formula="round(v * 0.01, 2)", desc="AC high side pressure")
    add(0x2609, "IHKA Heater Water Valve", "%", "uint8", ["IHKA"], desc="Heater valve position")
    add(0x260A, "IHKA Aux Heater Status", "", "uint8", ["IHKA"], desc="PTC or fuel heater status")

    # ---- SRS ----
    add(0x2700, "SRS Driver Airbag Resistance", "Ω", "uint16", ["SRS"], formula="round(v * 0.01, 2)", desc="Driver airbag squib resistance")
    add(0x2701, "SRS Passenger Airbag Resistance", "Ω", "uint16", ["SRS"], formula="round(v * 0.01, 2)", desc="Passenger airbag squib resistance")
    add(0x2702, "SRS Belt Pretensioner Driver", "Ω", "uint16", ["SRS"], formula="round(v * 0.01, 2)", desc="Pretensioner resistance driver")
    add(0x2703, "SRS Belt Pretensioner Passenger", "Ω", "uint16", ["SRS"], formula="round(v * 0.01, 2)", desc="Pretensioner resistance passenger")
    add(0x2704, "SRS Seat Occupied Driver", "", "uint8", ["SRS"], desc="Driver seat occupancy")
    add(0x2705, "SRS Seat Occupied Passenger", "", "uint8", ["SRS"], desc="Passenger seat occupancy")
    add(0x2706, "SRS Passenger Seat Mat Status", "", "uint8", ["SRS"], desc="0=Empty, 1=Child, 2=Adult")
    add(0x2707, "SRS Warning Lamp", "", "uint8", ["SRS"], desc="Airbag warning lamp state")

    # ---- SZL ----
    add(0x2800, "SZL Steering Angle Raw", "°", "int16", ["SZL"], formula="round(v * 0.1, 1)", desc="Raw steering angle from SZL")
    add(0x2801, "SZL Steering Torque", "Nm", "int16", ["SZL"], formula="round(v * 0.01, 2)", desc="Steering torque sensor")
    add(0x2802, "SZL Clock Spring Fault", "", "uint8", ["SZL"], desc="Clock spring fault status")

    # ---- TPMS (RDC) ----
    add(0x2900, "Tire Pressure LF", "bar", "uint16", ["RDC"], formula="round(v * 0.01, 2)", desc="Left front tire pressure")
    add(0x2901, "Tire Pressure RF", "bar", "uint16", ["RDC"], formula="round(v * 0.01, 2)", desc="Right front tire pressure")
    add(0x2902, "Tire Pressure LR", "bar", "uint16", ["RDC"], formula="round(v * 0.01, 2)", desc="Left rear tire pressure")
    add(0x2903, "Tire Pressure RR", "bar", "uint16", ["RDC"], formula="round(v * 0.01, 2)", desc="Right rear tire pressure")
    add(0x2904, "Tire Temperature LF", "°C", "int16", ["RDC"], formula="round(v * 0.75 - 48, 1)", desc="Tire temperature LF")
    add(0x2905, "Tire Temperature RF", "°C", "int16", ["RDC"], formula="round(v * 0.75 - 48, 1)", desc="Tire temperature RF")
    add(0x2906, "Tire Temperature LR", "°C", "int16", ["RDC"], formula="round(v * 0.75 - 48, 1)", desc="Tire temperature LR")
    add(0x2907, "Tire Temperature RR", "°C", "int16", ["RDC"], formula="round(v * 0.75 - 48, 1)", desc="Tire temperature RR")
    add(0x2908, "TPMS Pressure Warning", "", "uint8", ["RDC"], desc="0=OK, 1=Low, 2=Flat, 3=Sensor faulty")

    # ---- KOMBI Additional ----
    add(0x2A00, "Total Mileage", "km", "uint32", ["KOMBI"], desc="Total vehicle mileage (raw)")
    add(0x2A01, "Average Speed", "km/h", "uint16", ["KOMBI"], desc="Average speed since last reset")
    add(0x2A02, "Average Fuel Consumption", "L/100km", "uint16", ["KOMBI","DME"], formula="round(v * 0.01, 2)", desc="Average fuel consumption")
    add(0x2A03, "Instant Fuel Consumption", "L/100km", "uint16", ["DME"], formula="round(v * 0.01, 2)", desc="Instant fuel consumption")
    add(0x2A04, "Range", "km", "uint16", ["KOMBI"], desc="Estimated remaining range")
    add(0x2A05, "Distance to Service", "km", "uint16", ["KOMBI"], desc="Remaining distance to service")
    add(0x2A06, "Days to Service", "days", "uint16", ["KOMBI"], desc="Remaining days to service")
    add(0x2A07, "Service Type Due", "", "uint8", ["KOMBI"], desc="0=None, 1=Oil, 2=Brake Fluid, 3=Mixed")
    add(0x2A08, "Outside Temperature", "°C", "int16", ["KOMBI"], formula="round(v * 0.75 - 48, 1)", desc="External temperature display")
    add(0x2A09, "Battery SOC", "%", "uint8", ["KOMBI"], desc="Battery state of charge")

    # ---- Mercedes SAM specific ----
    add(0x2B00, "SAM Voltage Terminal 30", "V", "uint16", ["SAM"], formula="round(v * 0.01, 2)", desc="SAM permanent power")
    add(0x2B01, "SAM Voltage Terminal 15", "V", "uint16", ["SAM"], formula="round(v * 0.01, 2)", desc="SAM ignition power")
    add(0x2B02, "SAM Current Consumption", "mA", "uint16", ["SAM"], desc="SAM standby current")
    add(0x2B03, "SAM Light Output Current Left", "mA", "uint16", ["SAM"], desc="Left headlight current")
    add(0x2B04, "SAM Light Output Current Right", "mA", "uint16", ["SAM"], desc="Right headlight current")

    with open(_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(db)} parameters to {_PATH}")
