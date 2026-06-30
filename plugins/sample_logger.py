# Sample AI Diag Plugin
# Drop .py files in plugins/ to extend functionality

HOOKS = {"on_scan_complete", "on_connect"}

def on_scan_complete(ctrl, scan_result: dict) -> dict:
    """Called after each diagnostic scan"""
    dtc_count = len(scan_result.get("dtcs", []))
    print(f"[Plugin: SampleLogger] Scan complete: {dtc_count} DTCs found")
    return {"status": "logged"}

def on_connect(ctrl, marca: str) -> dict:
    """Called when vehicle connects"""
    print(f"[Plugin: SampleLogger] Connected to {marca}")
    return {"status": "greeted"}
