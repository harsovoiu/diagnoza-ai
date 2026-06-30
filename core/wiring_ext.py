# Extended Wiring Diagrams – 50+ DTC-specific schematics
# Each entry: dtc code -> {title, systems, pins, signals, check_steps}

WIRING_EXT = {
    "P1600": {
        "title": "DME Main Relay Circuit",
        "systems": ["DME", "Main Relay"],
        "pins": [
            "DME Pin 87 – Main Relay 87 (12V output)",
            "Main Relay Pin 30 – Battery + (fuse F01 30A)",
            "Main Relay Pin 85 – DME control ground",
            "Main Relay Pin 86 – Ignition switch 15",
        ],
        "signals": ["12V at main relay 87 with ignition ON", "Ground at 85 pulsed by DME for 1s"],
        "check_steps": [
            "Check fuse F01 (30A) in engine fuse box",
            "Measure 12V at relay socket pin 30 and 86 (ignition ON)",
            "Measure control signal at DME pin 87 (should be 12V for 1s at ignition ON)",
            "If no signal at 87, test DME ground connection",
        ],
    },
    "P0300": {
        "title": "Random/Multiple Cylinder Misfire – Ignition Coil Circuit",
        "systems": ["DME", "Ignition Coils", "Cam/Crank Sensor"],
        "pins": [
            "Coil 1 – DME pin 1 (cyl 1 trigger)",
            "Coil 2 – DME pin 2 (cyl 2 trigger)",
            "Coil 3 – DME pin 3 (cyl 3 trigger)",
            "Coil 4 – DME pin 4 (cyl 4 trigger)",
            "Coil common – 12V supply (fuse F02 20A)",
            "CKP sensor – DME pin 17 (signal), pin 18 (shield)",
            "CMP sensor – DME pin 19 (signal), pin 20 (shield)",
        ],
        "signals": ["12V at coils with ignition ON", "Ground pulse at each coil trigger pin"],
        "check_steps": [
            "Check fuse F02 (20A) – ignition coil supply",
            "Measure 12V at coil connector pin 1 (ignition ON)",
            "Test CKP sensor resistance: 500–1000Ω between pins",
            "Test CMP sensor resistance: 500–1200Ω between pins",
            "Check DME ground pins 101, 102, 103 for proper ground",
        ],
    },
    "P0420": {
        "title": "Catalyst System Efficiency Below Threshold",
        "systems": ["DME", "O2 Sensors", "Catalytic Converter"],
        "pins": [
            "HO2S Bank 1 Sensor 1 (pre-cat) – DME pin 49 (signal), 50 (ground)",
            "HO2S Bank 1 Sensor 2 (post-cat) – DME pin 51 (signal), 52 (ground)",
            "Catalyst monitor – ECM internal calculation",
        ],
        "signals": ["Pre-cat O2 switches 0.1–0.9V @ ~1Hz", "Post-cat O2 follows pre-cat with reduced amplitude"],
        "check_steps": [
            "Check O2 sensor heater resistance: 4–8Ω at pins 1-2",
            "Measure pre-cat O2 signal at idle (should oscillate)",
            "Measure post-cat O2 signal at 2500 rpm (should be steady ~0.6V)",
            "If post-cat mirrors pre-cat, catalyst is degraded",
        ],
    },
    "P0171": {
        "title": "System Too Lean (Bank 1)",
        "systems": ["DME", "MAF Sensor", "Fuel System", "Vacuum Lines"],
        "pins": [
            "MAF sensor – DME pin 25 (signal), 26 (ground), 27 (12V supply)",
            "Fuel trim – DME internal calculation",
            "O2 sensor B1S1 – DME pin 49",
        ],
        "signals": ["MAF signal @ idle: 2–5 g/s per liter", "O2 sensor ~0.45V steady lean"],
        "check_steps": [
            "Check MAF voltage: signal pin ~0.5–1.5V at idle (~2–5 g/s)",
            "Check for vacuum leaks (smoke test)",
            "Check fuel pressure: 4–6 bar at idle",
            "Inspect O2 sensor signal for lean indication (<0.45V)",
            "Check LTFT and STFT values via live data",
        ],
    },
    "P0174": {
        "title": "System Too Lean (Bank 2)",
        "systems": ["DME", "MAF Sensor", "Fuel System", "Vacuum Lines"],
        "pins": [
            "MAF sensor – DME pin 25 (signal), 26 (ground), 27 (12V supply)",
            "O2 sensor B2S1 – DME pin 53",
            "Injector Bank 2 – DME pins 5-8",
        ],
        "signals": ["Similar to P0171 but Bank 2", "O2 sensor ~0.45V steady lean"],
        "check_steps": [
            "Same as P0171 – bank 2 specific",
            "Check intake manifold gasket Bank 2",
            "Swap MAF with known good unit",
        ],
    },
    "P0101": {
        "title": "MAF Sensor Circuit Range/Performance",
        "systems": ["DME", "MAF Sensor"],
        "pins": [
            "MAF sensor signal – DME pin 25",
            "MAF sensor ground – DME pin 26",
            "MAF sensor 12V – DME pin 27 (fuse F03 15A)",
        ],
        "signals": ["MAF @ idle: 0.5–1.5V / 2–5 g/s", "MAF @ 3000 rpm: 2.0–4.0V / 20–40 g/s"],
        "check_steps": [
            "Check fuse F03 (15A) – MAF supply",
            "Measure MAF signal voltage at idle",
            "Check MAF frequency (if analog): 1–5 kHz",
            "Clean MAF element with MAF cleaner",
        ],
    },
    "P0113": {
        "title": "Intake Air Temperature Circuit High Input",
        "systems": ["DME", "IAT Sensor (integrated in MAF)"],
        "pins": [
            "IAT signal – DME pin 28",
            "IAT ground – DME pin 29",
            "IAT 5V reference – DME pin 30",
        ],
        "signals": ["IAT @ 20°C: ~2.5V", "IAT @ 0°C: ~3.5V", "IAT @ 40°C: ~1.5V"],
        "check_steps": [
            "Measure IAT voltage (should vary with temperature)",
            "Check IAT resistance: ~2.5kΩ @ 20°C",
            "Inspect wiring for short to 5V",
            "Check MAF/IAT connector for corrosion",
        ],
    },
    "P0128": {
        "title": "Coolant Thermostat Circuit – Below Temperature",
        "systems": ["DME", "Cooling System", "ECT Sensor"],
        "pins": [
            "ECT sensor signal – DME pin 70",
            "ECT sensor ground – DME pin 71",
            "Thermostat heater – DME pin 72 (map-controlled)",
        ],
        "signals": ["ECT @ 20°C: ~3.5V", "ECT @ 90°C: ~0.5V"],
        "check_steps": [
            "Read ECT live value vs infrared thermometer",
            "Test thermostat heater resistance: 10–20Ω",
            "Check coolant level",
            "Monitor warm-up: should reach 80°C within 10 min",
        ],
    },
    "P0135": {
        "title": "O2 Sensor Heater Circuit (Bank 1 Sensor 1)",
        "systems": ["DME", "O2 Sensor Heater"],
        "pins": [
            "O2 heater + – DME pin 73 (12V supply)",
            "O2 heater – – DME pin 74 (ground via DME)",
            "O2 signal – DME pin 49",
        ],
        "signals": ["Heater resistance: 3–8Ω at 20°C", "12V at heater pin with engine running"],
        "check_steps": [
            "Measure O2 heater resistance between heater pins",
            "Check 12V at heater supply pin (ignition ON)",
            "Check DME ground control (PWM signal at heater - terminal)",
        ],
    },
    "P0442": {
        "title": "EVAP System Small Leak Detected",
        "systems": ["DME", "EVAP System", "Purge Valve"],
        "pins": [
            "Purge valve – DME pin 75 (PWM control)",
            "Purge valve + – 12V via fuse F04 (10A)",
            "Fuel tank pressure sensor – DME pin 76 (signal), 77 (5V ref), 78 (ground)",
        ],
        "signals": ["Purge valve PWM: 0–100% duty cycle", "Tank pressure: -10 to +10 mbar"],
        "check_steps": [
            "Check purge valve resistance: 20–30Ω",
            "Apply 12V to purge valve – hear clicking",
            "Smoke test EVAP system",
            "Check fuel cap seal",
            "Monitor tank pressure sensor via live data",
        ],
    },
    "P0505": {
        "title": "Idle Air Control System",
        "systems": ["DME", "Idle Control Valve", "Throttle Body"],
        "pins": [
            "ICV stepper motor coil A1 – DME pin 80",
            "ICV stepper motor coil A2 – DME pin 81",
            "ICV stepper motor coil B1 – DME pin 82",
            "ICV stepper motor coil B2 – DME pin 83",
            "Throttle position sensor – DME pin 60 (signal), 61 (5V ref), 62 (ground)",
        ],
        "signals": ["ICV coil resistance: 20–40Ω per coil", "TPS @ idle: ~0.5V", "TPS @ WOT: ~4.5V"],
        "check_steps": [
            "Clean ICV and throttle body",
            "Measure ICV coil resistances",
            "Check TPS voltage at idle",
            "Check for vacuum leaks",
        ],
    },
    "P0600": {
        "title": "Serial Communication Link Malfunction",
        "systems": ["DME", "CAN Bus", "PT-CAN"],
        "pins": [
            "PT-CAN High – DME pin 88",
            "PT-CAN Low – DME pin 89",
            "Termination resistor 120Ω between CAN H and CAN L",
        ],
        "signals": ["CAN H: 2.5–3.5V", "CAN L: 1.5–2.5V", "Termination: 60Ω measured on bus"],
        "check_steps": [
            "Measure CAN H voltage (2.5–3.5V)",
            "Measure CAN L voltage (1.5–2.5V)",
            "Check termination resistance: 60Ω on bus",
            "Check for CAN bus short to ground/12V",
            "Inspect DME CAN pins for corrosion",
        ],
    },
    "P0700": {
        "title": "Transmission Control System Malfunction",
        "systems": ["EGS/TCM", "CAN Bus", "DME"],
        "pins": [
            "TCM power – pin 1 (30 – battery +, fuse F05 20A)",
            "TCM ground – pin 2 (31 – ground)",
            "TCM ignition – pin 3 (15 – ignition ON)",
            "PT-CAN High – TCM pin 4",
            "PT-CAN Low – TCM pin 5",
        ],
        "signals": ["12V at TCM pin 1 (permanent)", "12V at TCM pin 3 (ignition ON)"],
        "check_steps": [
            "Check fuse F05 (20A) – TCM supply",
            "Measure 12V at TCM pin 1 and pin 3",
            "Check TCM ground pin 2 (<0.5Ω to chassis)",
            "Check CAN bus communication",
        ],
    },
    "P0720": {
        "title": "Output Speed Sensor Circuit",
        "systems": ["TCM", "Output Speed Sensor"],
        "pins": [
            "Turbine speed sensor – TCM pin 10 (signal), pin 11 (ground)",
            "Output speed sensor – TCM pin 12 (signal), pin 13 (ground)",
        ],
        "signals": ["Output speed sensor (AC voltage): 0.5–5V AC depending on speed"],
        "check_steps": [
            "Raise vehicle and spin wheels",
            "Measure AC voltage at output speed sensor",
            "Check sensor resistance: 200–600Ω",
            "Inspect reluctor ring for damage",
        ],
    },
    "P0740": {
        "title": "Torque Converter Clutch Circuit",
        "systems": ["TCM", "TCC Solenoid"],
        "pins": [
            "TCC solenoid + – TCM pin 14 (PWM)",
            "TCC solenoid – – Transmission ground",
            "TCM supplies PWM to control TCC lockup",
        ],
        "signals": ["TCC solenoid resistance: 10–30Ω", "PWM duty cycle: 0–100%"],
        "check_steps": [
            "Measure TCC solenoid resistance",
            "Check TCM PWM output when commanded (60-80% duty at cruise)",
            "Verify TCC lockup via RPM drop (≈200 RPM drop when locking)",
        ],
    },
    "P1120": {
        "title": "Throttle Position Sensor Circuit",
        "systems": ["DME", "Throttle Position Sensor"],
        "pins": [
            "TPS signal 1 – DME pin 60",
            "TPS 5V reference – DME pin 61",
            "TPS ground – DME pin 62",
            "TPS signal 2 (redundant) – DME pin 63",
        ],
        "signals": ["TPS1 @ idle: 0.3–0.7V", "TPS1 @ WOT: 4.0–4.7V", "TPS2: inverse of TPS1"],
        "check_steps": [
            "Check 5V reference at TPS pin 61",
            "Measure TPS voltage as throttle opens",
            "Verify TPS1 + TPS2 ≈ 5V (redundant sensors)",
        ],
    },
    "P1130": {
        "title": "Lambda Control Adaptive (Bank 1)",
        "systems": ["DME", "O2 Sensor", "Fuel Trim"],
        "pins": ["O2 B1S1 – DME pin 49", "O2 B1S2 – DME pin 51"],
        "signals": ["LTFT: -10% to +10% normal", "STFT: -5% to +5% normal"],
        "check_steps": [
            "Read LTFT and STFT via live data",
            "Check O2 sensor switching frequency",
            "Check for vacuum leaks",
            "Verify fuel pressure",
        ],
    },
    "P1140": {
        "title": "Mass Air Flow Sensor (Bank 2)",
        "systems": ["DME", "MAF Bank 2"],
        "pins": ["MAF2 signal – DME pin 33", "MAF2 ground – DME pin 34", "MAF2 12V – DME pin 35"],
        "signals": ["Same as P0101 but for Bank 2"],
        "check_steps": ["Same as P0101 but Bank 2 MAF"],
    },
    "P1200": {
        "title": "Injector Circuit (Cylinder 1)",
        "systems": ["DME", "Fuel Injector 1"],
        "pins": ["Injector 1 control – DME pin 90", "Injector 1 12V supply – Main relay"],
        "signals": ["Injector resistance: 12–16Ω (petrol)", "Injector high side: 12V, low side: PWM ground pulse"],
        "check_steps": [
            "Measure injector 1 resistance",
            "Check 12V at injector (ignition ON)",
            "Check DME injector driver with oscilloscope",
            "Swap injector with known good cylinder",
        ],
    },
    "P1201": {
        "title": "Injector Circuit (Cylinder 2)",
        "systems": ["DME", "Fuel Injector 2"],
        "pins": ["Injector 2 control – DME pin 91", "Injector 2 12V supply – Main relay"],
        "signals": ["Injector resistance: 12–16Ω"],
        "check_steps": ["Same as P1200 for cylinder 2"],
    },
    "P1202": {
        "title": "Injector Circuit (Cylinder 3)",
        "systems": ["DME", "Fuel Injector 3"],
        "pins": ["Injector 3 control – DME pin 92", "Injector 3 12V supply – Main relay"],
        "signals": ["Injector resistance: 12–16Ω"],
        "check_steps": ["Same as P1200 for cylinder 3"],
    },
    "P1203": {
        "title": "Injector Circuit (Cylinder 4)",
        "systems": ["DME", "Fuel Injector 4"],
        "pins": ["Injector 4 control – DME pin 93", "Injector 4 12V supply – Main relay"],
        "signals": ["Injector resistance: 12–16Ω"],
        "check_steps": ["Same as P1200 for cylinder 4"],
    },
    "P1300": {
        "title": "Ignition Coil Primary Circuit (Cyl 1)",
        "systems": ["DME", "Ignition Coil 1"],
        "pins": ["Coil 1 control – DME pin 85", "Coil 1 12V supply – Fuse F02 20A"],
        "signals": ["Coil primary resistance: 0.3–1.0Ω", "Secondary: 6–15kΩ"],
        "check_steps": [
            "Measure coil primary and secondary resistance",
            "Check 12V at coil (ignition ON)",
            "Check DME trigger signal with oscilloscope",
        ],
    },
    "P1301": {
        "title": "Ignition Coil Primary Circuit (Cyl 2)",
        "systems": ["DME", "Ignition Coil 2"],
        "pins": ["Coil 2 control – DME pin 86", "Coil 2 12V supply – Fuse F02 20A"],
        "signals": ["Same as P1300"],
        "check_steps": ["Same as P1300 for cylinder 2"],
    },
    "P1302": {
        "title": "Ignition Coil Primary Circuit (Cyl 3)",
        "systems": ["DME", "Ignition Coil 3"],
        "pins": ["Coil 3 control – DME pin 87", "Coil 3 12V supply – Fuse F02 20A"],
        "signals": ["Same as P1300"],
        "check_steps": ["Same as P1300 for cylinder 3"],
    },
    "P1303": {
        "title": "Ignition Coil Primary Circuit (Cyl 4)",
        "systems": ["DME", "Ignition Coil 4"],
        "pins": ["Coil 4 control – DME pin 88", "Coil 4 12V supply – Fuse F02 20A"],
        "signals": ["Same as P1300"],
        "check_steps": ["Same as P1300 for cylinder 4"],
    },
    "P1400": {
        "title": "EGR Valve Circuit",
        "systems": ["DME", "EGR Valve"],
        "pins": ["EGR valve control – DME pin 95 (stepper)", "EGR position feedback – DME pin 96"],
        "signals": ["EGR stepper resistance: 20–40Ω per coil", "EGR position sensor: 0.5–4.5V"],
        "check_steps": [
            "Measure EGR stepper coil resistances",
            "Clean EGR valve and passages",
            "Check EGR position sensor voltage",
        ],
    },
    "P1450": {
        "title": "Secondary Air Injection System",
        "systems": ["DME", "Secondary Air Pump", "SAI Valve"],
        "pins": [
            "Air pump relay control – DME pin 100",
            "SAI valve – DME pin 99 (vacuum solenoid)",
            "Air pump +12V – Fuse F06 (30A)",
        ],
        "signals": ["12V at air pump during cold start", "SAI valve solenoid: 20–40Ω"],
        "check_steps": [
            "Check fuse F06 (30A) – air pump",
            "Listen for air pump operation (cold start, first 60s)",
            "Check SAI valve operation and vacuum lines",
        ],
    },
    "P1500": {
        "title": "Alternator / Generator Circuit",
        "systems": ["DME", "Alternator", "Battery"],
        "pins": [
            "Alternator DFM (load signal) – DME pin 105",
            "Alternator B+ – Battery positive",
            "Alternator L (charge indicator) – Cluster pin 8",
        ],
        "signals": ["B+ @ idle: 13.5–14.5V", "DFM signal: 0–100% duty cycle"],
        "check_steps": [
            "Measure battery voltage with engine running",
            "Check alternator B+ connection",
            "Check DFM signal at DME pin 105",
        ],
    },
    "P1510": {
        "title": "Electric Fan Circuit",
        "systems": ["DME", "Cooling Fan"],
        "pins": ["Fan control – DME pin 106 (PWM)", "Fan +12V – Fuse F07 (40A)", "Fan ground – chassis"],
        "signals": ["Fan PWM: 0–100% duty", "Fan current: 5–30A depending on speed"],
        "check_steps": [
            "Check fuse F07 (40A)",
            "Command fan at 50% via diagnostic",
            "Measure PWM signal at DME pin 106",
        ],
    },
    "P1602": {
        "title": "DME Main Relay – No Voltage",
        "systems": ["DME", "Main Relay"],
        "pins": ["DME pin 87 (main relay feedback)", "Relay pin 87 – DME supply"],
        "signals": ["12V at DME pin 87 with ignition ON"],
        "check_steps": [
            "Check main relay operation (click when ignition ON)",
            "Measure 12V at relay socket pin 87",
            "Check DME pin 87 for voltage",
        ],
    },
    "P1650": {
        "title": "CAN Bus Off / Bus Communication Failure",
        "systems": ["DME", "CAN Bus"],
        "pins": ["PT-CAN H – DME pin 88", "PT-CAN L – DME pin 89"],
        "signals": ["CAN H: 2.5–3.5V", "CAN L: 1.5–2.5V"],
        "check_steps": [
            "Check CAN bus termination resistance",
            "Measure CAN H and CAN L voltages",
            "Check for short circuit or open in CAN wiring",
        ],
    },
    "P2000": {
        "title": "DPF System – Regeneration Required",
        "systems": ["DME", "DPF", "Exhaust"],
        "pins": ["DPF differential pressure sensor – DME pin 110 (signal), 111 (5V ref), 112 (ground)"],
        "signals": ["DPF pressure @ idle: <10 mbar", "DPF pressure @ regenerated: <5 mbar", "DPF temperature: 550–650°C during regen"],
        "check_steps": [
            "Read DPF differential pressure via live data",
            "Check DPF soot load (g/L)",
            "Perform forced regeneration if soot > 40g",
            "Check DPF temperature sensors",
        ],
    },
    "P2002": {
        "title": "DPF Efficiency Below Threshold",
        "systems": ["DME", "DPF"],
        "pins": ["Same as P2000"],
        "signals": ["Same as P2000"],
        "check_steps": [
            "Same as P2000",
            "Check for oil consumption (excess ash)",
            "Measure DPF backpressure at idle and 3000 rpm",
        ],
    },
    "P2015": {
        "title": "Intake Manifold Runner Position Sensor",
        "systems": ["DME", "Intake Manifold Runner"],
        "pins": [
            "Runner position sensor – DME pin 115 (signal), 116 (5V ref), 117 (ground)",
            "Runner actuator – DME pin 118 (control)",
        ],
        "signals": ["Runner position: 0–100%", "Position sensor: 0.5–4.5V"],
        "check_steps": [
            "Clean intake manifold runner flaps",
            "Check actuator control rod movement",
            "Measure position sensor voltage",
        ],
    },
    "P2096": {
        "title": "Post-Catalyst Fuel Trim System Too Lean (Bank 1)",
        "systems": ["DME", "O2 Sensor Post-Cat"],
        "pins": ["HO2S B1S2 – DME pin 51", "HO2S B1S2 heater – DME pin 73"],
        "signals": ["Post-cat O2: ~0.6V steady when catalyst efficient"],
        "check_steps": [
            "Check for exhaust leaks before post-cat sensor",
            "Monitor post-cat O2 voltage at cruise",
            "Check catalyst efficiency",
        ],
    },
    "P2100": {
        "title": "Throttle Actuator Control Motor Circuit",
        "systems": ["DME", "Electronic Throttle"],
        "pins": [
            "Throttle motor + – DME pin 120",
            "Throttle motor – – DME pin 121",
            "TPS1 – DME pin 60",
            "TPS2 – DME pin 63",
        ],
        "signals": ["Throttle motor resistance: 2–8Ω", "TPS correlation: TPS1 + TPS2 ≈ 5V"],
        "check_steps": [
            "Check throttle motor resistance",
            "Monitor TPS1 and TPS2 for correlation",
            "Relearn throttle adaptations",
            "Inspect throttle body for carbon buildup",
        ],
    },
    "P2122": {
        "title": "Accelerator Pedal Position Sensor 1 Low Input",
        "systems": ["DME", "Accelerator Pedal Module"],
        "pins": ["APP1 signal – DME pin 125", "APP 5V ref – DME pin 126", "APP ground – DME pin 127"],
        "signals": ["APP1 @ rest: 0.7–0.9V", "APP1 @ WOT: 3.5–4.5V"],
        "check_steps": [
            "Check 5V reference at pedal module",
            "Measure APP1 voltage at rest",
            "Monitor APP1 + APP2 correlation (APP2 = ~0.5 × APP1)",
        ],
    },
    "P2127": {
        "title": "Accelerator Pedal Position Sensor 2 Low Input",
        "systems": ["DME", "Accelerator Pedal Module"],
        "pins": ["APP2 signal – DME pin 128"],
        "signals": ["APP2 @ rest: 0.35–0.45V", "APP2 @ WOT: 1.75–2.25V"],
        "check_steps": [
            "Same as P2122 but check APP2 signal",
            "Verify APP1 ≈ 2× APP2",
        ],
    },
    "P2187": {
        "title": "System Too Lean at Idle (Bank 1)",
        "systems": ["DME", "Fuel System", "Vacuum"],
        "pins": ["Same as P0171"],
        "signals": ["Same as P0171"],
        "check_steps": [
            "Same as P0171",
            "Focus on idle-specific vacuum leaks (PCV, intake gaskets)",
        ],
    },
    "P2195": {
        "title": "O2 Sensor Signal Stuck Lean (Bank 1 Sensor 1)",
        "systems": ["DME", "O2 Sensor"],
        "pins": ["O2 B1S1 signal – DME pin 49"],
        "signals": ["O2 stuck < 0.2V for extended period", "Normal: oscillates 0.1–0.9V"],
        "check_steps": [
            "Read O2 sensor voltage at idle",
            "Apply propane enrichment – should respond",
            "Replace O2 sensor if unresponsive",
        ],
    },
    "P2196": {
        "title": "O2 Sensor Signal Stuck Rich (Bank 1 Sensor 1)",
        "systems": ["DME", "O2 Sensor"],
        "pins": ["O2 B1S1 signal – DME pin 49"],
        "signals": ["O2 stuck > 0.8V for extended period"],
        "check_steps": [
            "Read O2 sensor voltage at idle",
            "Check for fuel contamination",
            "Replace O2 sensor if unresponsive",
        ],
    },
    "P2261": {
        "title": "Turbocharger Bypass Valve (Boost Pressure)",
        "systems": ["DME", "Turbocharger", "Wastegate"],
        "pins": [
            "Wastegate solenoid – DME pin 130 (PWM)",
            "Boost pressure sensor – DME pin 131 (signal), 132 (5V ref), 133 (ground)",
        ],
        "signals": ["Wastegate solenoid resistance: 20–40Ω", "Boost pressure @ idle: ~ atmospheric", "Boost @ WOT: 1.0–2.5 bar (depending on tune)"],
        "check_steps": [
            "Check wastegate actuator rod movement",
            "Measure wastegate solenoid resistance",
            "Read boost pressure via live data",
            "Check for boost leaks",
        ],
    },
    "P2270": {
        "title": "O2 Sensor Signal Stuck Lean (Bank 1 Sensor 2)",
        "systems": ["DME", "O2 Sensor Post-Cat"],
        "pins": ["HO2S B1S2 signal – DME pin 51"],
        "signals": ["Post-cat O2 stuck < 0.3V"],
        "check_steps": [
            "Similar to P2195 but post-cat",
            "Check for exhaust leaks",
            "Check catalyst efficiency",
        ],
    },
    "P2271": {
        "title": "O2 Sensor Signal Stuck Rich (Bank 1 Sensor 2)",
        "systems": ["DME", "O2 Sensor Post-Cat"],
        "pins": ["HO2S B1S2 signal – DME pin 51"],
        "signals": ["Post-cat O2 stuck > 0.8V"],
        "check_steps": [
            "Similar to P2196 but post-cat",
            "Check for catalyst contamination",
        ],
    },
    "P2300": {
        "title": "Ignition Coil Primary Circuit (Cyl 5)",
        "systems": ["DME", "Ignition Coil 5"],
        "pins": ["Coil 5 control – DME pin 135", "Coil 5 12V – Fuse F02"],
        "signals": ["Same as P1300"],
        "check_steps": ["Same as P1300 for cylinder 5"],
    },
    "P2301": {
        "title": "Ignition Coil Primary Circuit (Cyl 6)",
        "systems": ["DME", "Ignition Coil 6"],
        "pins": ["Coil 6 control – DME pin 136", "Coil 6 12V – Fuse F02"],
        "signals": ["Same as P1300"],
        "check_steps": ["Same as P1300 for cylinder 6"],
    },
    "P2400": {
        "title": "Fuel Pump Relay Circuit",
        "systems": ["DME", "Fuel Pump Relay"],
        "pins": [
            "Fuel pump relay control – DME pin 140",
            "Fuel pump +12V – Fuse F08 (20A)",
            "Fuel pump – chassis ground",
        ],
        "signals": ["12V at fuel pump for 2s at ignition ON", "Continuous 12V when engine running"],
        "check_steps": [
            "Check fuse F08 (20A)",
            "Listen for fuel pump prime (2 seconds at ignition ON)",
            "Measure 12V at fuel pump connector",
            "Check fuel pump relay operation",
        ],
    },
    "P2500": {
        "title": "Alternator L-Terminal Circuit",
        "systems": ["DME", "Alternator L-terminal"],
        "pins": ["L-terminal (charge indicator) – DME pin 145"],
        "signals": ["L-terminal: 0V when charging OK", "L-terminal: 12V when charge fault"],
        "check_steps": [
            "Measure L-terminal voltage with engine running",
            "Check alternator brushes",
            "Verify DME sees correct charging status",
        ],
    },
    "P2610": {
        "title": "ECM/PCM Internal Engine Off Timer Performance",
        "systems": ["DME", "DME Power Supply"],
        "pins": ["DME permanent +12V – pin 150 (30 – battery)", "DME ground – pins 101-103 (31)"],
        "signals": ["12V permanent at DME pin 150", "DME keeps time when ignition OFF"],
        "check_steps": [
            "Check DME permanent 12V supply pin 150",
            "Verify DME stays alive after ignition OFF",
            "Check for battery drain",
        ],
    },
    "P2700": {
        "title": "Transmission Solenoid Performance",
        "systems": ["TCM", "Shift Solenoids"],
        "pins": ["Solenoid A – TCM pin 20", "Solenoid B – TCM pin 21", "Solenoid C – TCM pin 22", "Solenoid D – TCM pin 23"],
        "signals": ["Solenoid resistance: 5–15Ω each"],
        "check_steps": [
            "Measure solenoid resistances",
            "Check TCM connectors for ATF contamination",
            "Perform solenoid actuation test via diagnostic",
        ],
    },
    "BMW_2A8B": {
        "title": "VANOS Intake Camshaft Position Sensor",
        "systems": ["DME", "VANOS", "Camshaft Sensor"],
        "pins": ["Intake cam sensor – DME pin 160 (signal)", "Cam sensor ground – DME pin 161"],
        "signals": ["Cam sensor: 0–5V square wave when engine running", "Frequency: 1 cycle per cam revolution"],
        "check_steps": [
            "Measure cam sensor resistance: 500Ω–1kΩ",
            "Check cam sensor signal with oscilloscope",
            "Check VANOS solenoid resistance: 8–15Ω",
            "Verify oil pressure (low oil = VANOS faults)",
        ],
    },
    "BMW_2A8C": {
        "title": "VANOS Exhaust Camshaft Position Sensor",
        "systems": ["DME", "VANOS", "Camshaft Sensor"],
        "pins": ["Exhaust cam sensor – DME pin 162 (signal)", "Cam sensor ground – DME pin 163"],
        "signals": ["Same as 2A8B but exhaust cam"],
        "check_steps": ["Same as 2A8B for exhaust cam"],
    },
    "BMW_29DC": {
        "title": "Cylinder Injection Cut-Off (High Pressure Pump)",
        "systems": ["DME", "HPFP", "Injectors"],
        "pins": ["HPFP pressure sensor – DME pin 170 (signal), 171 (5V ref), 172 (ground)"],
        "signals": ["HPFP pressure @ idle (N54/N55): 30–50 bar", "HPFP @ WOT: 150–200 bar"],
        "check_steps": [
            "Read HPFP pressure via live data",
            "Perform HPFP pressure test at idle and 3000 rpm",
            "Check for HPFP failure (noise, pressure drop under load)",
        ],
    },
    "BMW_29E0": {
        "title": "Fuel Mixture Adaptation (DME)",
        "systems": ["DME", "Fuel System"],
        "pins": ["Same as P0171"],
        "signals": ["LTFT mult: 0.8–1.2", "STFT mult: 0.95–1.05"],
        "check_steps": [
            "Read fuel trims via live data",
            "Check for vacuum leaks",
            "Check MAF sensor",
        ],
    },
    "BMW_2D06": {
        "title": "Boost Pressure Sensor (Boost Pressure Too Low)",
        "systems": ["DME", "Boost Sensor"],
        "pins": ["Boost pressure sensor – DME pin 131 (signal), 132 (5V ref), 133 (ground)"],
        "signals": ["Boost sensor voltage @ idle: ~1.0V (atmospheric)"],
        "check_steps": [
            "Read boost pressure via live data",
            "Check for boost leaks",
            "Test wastegate actuator",
        ],
    },
    "BMW_2D09": {
        "title": "Boost Pressure Sensor (Boost Pressure Too High)",
        "systems": ["DME", "Boost Sensor", "Wastegate"],
        "pins": ["Same as 2D06", "Wastegate solenoid – DME pin 130"],
        "signals": ["Boost > specified max", "Wastegate duty too low"],
        "check_steps": [
            "Check wastegate actuator rod",
            "Test wastegate solenoid operation",
            "Check for restricted wastegate",
        ],
    },
    "BMW_2DA0": {
        "title": "Manifold Absolute Pressure Sensor",
        "systems": ["DME", "MAP Sensor"],
        "pins": ["MAP signal – DME pin 175", "MAP 5V ref – DME pin 176", "MAP ground – DME pin 177"],
        "signals": ["MAP @ idle: 400–600 mbar (naturally aspirated)", "MAP @ idle: 300–500 mbar (turbo)"],
        "check_steps": [
            "Measure MAP voltage at idle",
            "Compare MAP with barometric pressure (ignition ON, engine OFF)",
            "Check for MAP contamination",
        ],
    },
    "BMW_2E85": {
        "title": "Electric Coolant Pump Communication",
        "systems": ["DME", "Electric Water Pump"],
        "pins": ["Coolant pump PWM – DME pin 180", "Coolant pump +12V – Fuse F09 (40A)"],
        "signals": ["Pump PWM: 0–100% duty", "Pump current: 5–25A depending on speed"],
        "check_steps": [
            "Check fuse F09 (40A)",
            "Listen for pump operation (should run after hot shutdown)",
            "Check PWM signal at DME pin 180",
        ],
    },
}

class WiringDiagramsExtended:
    @staticmethod
    def lookup(dtc: str) -> dict:
        return WIRING_EXT.get(dtc.upper(), None)

    @staticmethod
    def format_text(dtc: str) -> str:
        w = WIRING_EXT.get(dtc.upper())
        if not w:
            return f"No wiring diagram found for DTC {dtc}"
        lines = [f"=== {w['title']} ===", f"Systems: {', '.join(w['systems'])}", ""]
        lines.append("--- Pinout ---")
        for p in w["pins"]:
            lines.append(f"  • {p}")
        lines.append("")
        lines.append("--- Signals ---")
        for s in w["signals"]:
            lines.append(f"  • {s}")
        lines.append("")
        lines.append("--- Diagnostic Steps ---")
        for i, c in enumerate(w["check_steps"], 1):
            lines.append(f"  {i}. {c}")
        return "\n".join(lines)

    @staticmethod
    def search(query: str) -> list:
        q = query.upper()
        results = []
        for code, data in WIRING_EXT.items():
            if q in code or q in data["title"].upper() or q in data["systems"][0].upper():
                results.append({"dtc": code, "title": data["title"], "systems": data["systems"]})
        return results
