import json, os

_DB = None
_PATH = os.path.join(os.path.dirname(__file__), "coding_data.json")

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
    _DB = _build()

def lookup_param(ecu: str, nume_param: str) -> dict:
    _load()
    ecu_u = ecu.upper()
    if ecu_u in _DB and nume_param in _DB[ecu_u]:
        return dict(_DB[ecu_u][nume_param])
    return {}

def encode_params(ecu: str, params: dict) -> str:
    _load()
    ecu_u = ecu.upper()
    if ecu_u not in _DB:
        return ""
    blocks = {}
    for param, val in params.items():
        info = _DB[ecu_u].get(param)
        if not info:
            continue
        offset = info.get("offset", 0)
        blk = info.get("block", 0)
        vmap = info.get("values", {})
        if val in vmap:
            hex_val = vmap[val]
            key = (blk, offset)
            if key not in blocks:
                blocks[key] = bytearray(4)
            b = bytes.fromhex(hex_val.zfill(2))
            blocks[key][:len(b)] = b
    result = bytearray()
    for (blk, off), data in sorted(blocks.items()):
        result.extend(data)
    return result.hex().upper() if result else ""

def decode_hex(ecu: str, hex_data: str) -> dict:
    _load()
    ecu_u = ecu.upper()
    if ecu_u not in _DB:
        return {}
    raw = bytes.fromhex(hex_data.replace(" ", ""))
    result = {}
    for param, info in _DB[ecu_u].items():
        offset = info.get("offset", 0)
        blk = info.get("block", 0)
        blk_start = blk * 4
        start = blk_start + offset
        if start + 1 <= len(raw):
            byte_val = raw[start]
            vmap = info.get("values", {})
            for display, hex_str in vmap.items():
                if int(hex_str, 16) == byte_val:
                    result[param] = display
                    break
            else:
                result[param] = f"0x{byte_val:02X}"
    return result

def get_params(ecu: str) -> list:
    _load()
    ecu_u = ecu.upper()
    if ecu_u not in _DB:
        return []
    return [{"nume": k, **v} for k, v in _DB[ecu_u].items()]

def count() -> int:
    _load()
    return sum(len(v) for v in _DB.values())

def _build() -> dict:
    db = {}
    def add(ecu, nume, offset, block, values, desc=""):
        ecu_u = ecu.upper()
        if ecu_u not in db:
            db[ecu_u] = {}
        db[ecu_u][nume] = {"offset": offset, "block": block, "values": values, "description": desc}

    # ---- FRM (Footwell Module) ----
    add("FRM", "KOMFORTSCHLIESSUNG_TRAP", 0x00, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Comfort close sunroof via remote")
    add("FRM", "REGEN_SCHLIESSEN", 0x01, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Auto close windows/sunroof when rain detected")
    add("FRM", "SCHLIESSEN_NACH_KOMP_FB", 0x02, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Close after comfort via remote")
    add("FRM", "COMING_HOME_LEUCHTEN", 0x03, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Coming home lights activation")
    add("FRM", "WEGFAHRSPERRE_HELL_TFL", 0x04, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Daytime running light via blocking")
    add("FRM", "HELLIGKEIT_TAGFAHRLICHT", 0x05, 0, {"wert_01": "0A", "wert_02": "14", "wert_03": "1E"}, "DRL brightness level")
    add("FRM", "BLINKER_ZYKLEN_ANZAHL", 0x06, 0, {"1": "01", "2": "02", "3": "03", "4": "04", "5": "05"}, "Number of blinker cycles")
    add("FRM", "CORNERING_LIGHT", 0x07, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Cornering fog light activation")
    add("FRM", "KOMFORTOEFFNEN_FB", 0x08, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Comfort open windows via remote")
    add("FRM", "KOMFORTSCHLIESSEN_FB", 0x09, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Comfort close windows via remote")
    add("FRM", "FENSTERHEBER_OFFEN_WARN", 0x0A, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Window open warning on dash")
    add("FRM", "VERRIEGELN_AUTOMATISCH", 0x0B, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Auto lock doors when driving")
    add("FRM", "ENTRIEGELN_AUS_ZUENDUNG", 0x0C, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Auto unlock when ignition off")
    add("FRM", "TUEROEFFNEN_WARNUNG", 0x0D, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Door open warning")
    add("FRM", "AUSSENSPIEGEL_KLAPPEN", 0x0E, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Fold mirrors on lock")
    add("FRM", "START_STOP_MEMORY", 0x0F, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Save start-stop last state")
    add("FRM", "GURTWARNUNG_DEAKTIV", 0x10, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Disable seatbelt chime")
    add("FRM", "HUBSCHIEBEDACH_KLAPPEN", 0x11, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Fold sunroof on lock")
    add("FRM", "RECHTSVERKEHR_LINKSVERKEHR", 0x12, 0, {"rechts": "00", "links": "01"}, "Right/left hand traffic headlight adjust")

    # ---- FRM Block 2 ----
    add("FRM", "M_HEIZUNG_SITZHEIZUNG", 0x00, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "Seat heating memory")
    add("FRM", "LENKRADHEIZUNG_MEMORY", 0x01, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "Steering wheel heating memory")
    add("FRM", "AUTOMATIK_LICHT", 0x02, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "Automatic light activation")
    add("FRM", "NEBELNEBELSCHLUSSLEUCHTE", 0x03, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "Rear fog light activation")
    add("FRM", "TAGFAHRLICHT_AUS", 0x04, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "DRL off option")
    add("FRM", "BATTERIE_LEER_WARNUNG", 0x05, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "Battery discharge warning")
    add("FRM", "REGENLIGHT_SENSOR", 0x06, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "Rain light sensor sensitivity")
    add("FRM", "PARKLICHT_AUTOMATIK", 0x07, 1, {"nicht_aktiv": "00", "aktiv": "01"}, "Auto parking light")

    # ---- CAS (Car Access System) ----
    add("CAS", "KOMFORTSCHLIESSUNG", 0x00, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Comfort close windows/sunroof via remote")
    add("CAS", "FENSTERHEBER_DAUER", 0x01, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Window lifter duration after lock")
    add("CAS", "SCHLUESSEL_ENTRIEGELN", 0x02, 0, {"alle": "00", "fahrer": "01"}, "Key unlock all or only driver")
    add("CAS", "AUTOMATIK_VERRIEGELUNG", 0x03, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Auto lock at speed")
    add("CAS", "START_STOP_DEAKTIV", 0x04, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Enable/disable start-stop")
    add("CAS", "AUSSENSPIEGEL_ANSTEUERN", 0x05, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Mirror control activation")
    add("CAS", "REGENSENSOR_EMPFINDLICH", 0x06, 0, {"niedrig": "00", "mittel": "01", "hoch": "02"}, "Rain sensor sensitivity setting")
    add("CAS", "KOMFORTOEFFNEN_FB", 0x07, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Comfort open via remote")
    add("CAS", "BEIFAHRER_FENSTER_SPERREN", 0x08, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Block passenger window control")
    add("CAS", "KINDERSICHERUNG_AUTOMATIK", 0x09, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Auto child lock")
    add("CAS", "NOTRUEF_SIGNAL", 0x0A, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Emergency call signal activation")
    add("CAS", "WARNBLINKER_BEI_BREMSE", 0x0B, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Hazard lights on heavy braking")

    # ---- KOMBI (Instrument Cluster) ----
    add("KOMBI", "GURTWARNUNG", 0x00, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Seatbelt warning on/off")
    add("KOMBI", "START_STOP_HINWEIS", 0x01, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Start-stop display in cluster")
    add("KOMBI", "KLEMMWEG_ANZEIGE", 0x02, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Terminal status display")
    add("KOMBI", "BATTERIE_SPANNUNG", 0x03, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Battery voltage display in cluster")
    add("KOMBI", "DIGITAL_TACHO", 0x04, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Digital speedometer display")
    add("KOMBI", "ECO_DISPLAY", 0x05, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Eco driving display")
    add("KOMBI", "CHECK_CONTROL_TEXTE", 0x06, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Check control text messages")
    add("KOMBI", "OELTEMPERATUR_ANZEIGE", 0x07, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Oil temperature display")
    add("KOMBI", "BEGRUESSUNGSANIMATION", 0x08, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Welcome animation in cluster")
    add("KOMBI", "LIMIT_GESCHWINDIGKEIT", 0x09, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Speed limit display")
    add("KOMBI", "NAVI_ANZEIGE_KOMBI", 0x0A, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Navigation display in cluster")

    # ---- DME (Engine) ----
    add("DME", "SOUND_SYMPOSIUM", 0x00, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Active sound design")
    add("DME", "FAHRSCHULE_MODE", 0x01, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Driving school mode limiter")
    add("DME", "DREHZAHLBEGRENZER", 0x02, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "RPM limiter activation")
    add("DME", "SOUND_START", 0x03, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Enhanced engine start sound")
    add("DME", "DYNAMIK_ANZEIGE", 0x04, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Dynamic performance display")
    add("DME", "LIMIT_ANZEIGE", 0x05, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Speed limit indicator in DME")
    add("DME", "SPORT_ANZEIGE", 0x06, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Sport display gauges")

    # ---- EGS (Transmission) ----
    add("EGS", "START_VERRIEGELUNG", 0x00, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Gear lock on start")
    add("EGS", "SCHALTPUNKT_SPORT", 0x01, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Sport shift points")
    add("EGS", "SCHALTPUNKT_KOMFORT", 0x02, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Comfort shift points")
    add("EGS", "WINTER_MODE", 0x03, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Winter driving mode")
    add("EGS", "ANHANGER_MODE", 0x04, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Trailer mode shift pattern")
    add("EGS", "KICKDOWN_DEAKTIV", 0x05, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Disable kickdown function")
    add("EGS", "SCHALTANZEIGE", 0x06, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Gear indicator display")

    # ---- DSC (Stability) ----
    add("DSC", "SOFT_SPORT_MODUS", 0x00, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Sport mode softer DSC")
    add("DSC", "ANHANGER_STABILISIERUNG", 0x01, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Trailer stability control")
    add("DSC", "DSC_OFF_MEMORY", 0x02, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Save DSC Off state")
    add("DSC", "RDC_ANZEIGE", 0x03, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Tire pressure display")
    add("DSC", "ABS_SCHWELLE", 0x04, 0, {"niedrig": "00", "mittel": "01", "hoch": "02"}, "ABS threshold sensitivity")
    add("DSC", "BREMSASSISTENT", 0x05, 0, {"nicht_aktiv": "00", "aktiv": "01"}, "Brake assistant activation")

    return db

def build_and_save():
    db = _build()
    with open(_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    print(f"Saved {count()} coding params to {_PATH}")
