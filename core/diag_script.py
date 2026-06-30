import os, sys, json, traceback, io, contextlib
from typing import Optional

SCRIPT_DIR = None

def _get_script_dir():
    global SCRIPT_DIR
    if SCRIPT_DIR is None:
        SCRIPT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
        os.makedirs(SCRIPT_DIR, exist_ok=True)
    return SCRIPT_DIR

class DiagScriptEngine:
    def __init__(self, controller):
        self._ctrl = controller
        self._namespace = {
            "controller": controller,
            "scan": lambda: controller.run_diagnostic_scan(),
            "clear_dtc": lambda: controller.clear_errors(),
            "read_vin": lambda: controller.vin,
            "topology": lambda: controller.topology_scan(),
            "can_stats": lambda: controller.can_bus_stats(),
            "predict": lambda dtcs: controller.ai_predictor.predict(dtcs),
            "plans": lambda: controller.diagnostic_plans.get_all_plans(),
            "find_plan": lambda dtcs: controller.diagnostic_plans.find_plan_for_dtcs(dtcs),
            "get_plan": lambda pid: controller.diagnostic_plans.get_plan(pid),
            "wiring": lambda dtc: __import__("core.wiring", fromlist=["WiringDiagram"]).WiringDiagram.format_text(dtc),
            "log": lambda msg: None,
            "sleep": lambda s: __import__("time").sleep(s),
        }

    def execute(self, code: str) -> dict:
        output = io.StringIO()
        result = {"status": "ok", "output": "", "error": ""}
        ns = self._namespace.copy()
        ns["__builtins__"] = __builtins__
        try:
            with contextlib.redirect_stdout(output):
                exec(code, ns)
            result["output"] = output.getvalue()
        except Exception as e:
            result["status"] = "error"
            result["error"] = f"{type(e).__name__}: {e}"
            result["traceback"] = traceback.format_exc()
        return result

    def save_script(self, name: str, code: str) -> str:
        d = _get_script_dir()
        fpath = os.path.join(d, f"{name}.py")
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(code)
        return fpath

    def load_script(self, name: str) -> str:
        d = _get_script_dir()
        fpath = os.path.join(d, f"{name}.py")
        if not os.path.exists(fpath):
            fpath = name + ("" if name.endswith(".py") else ".py")
            if not os.path.exists(fpath):
                return ""
        with open(fpath, "r", encoding="utf-8") as f:
            return f.read()

    def list_scripts(self) -> list:
        d = _get_script_dir()
        return sorted([f.replace(".py", "") for f in os.listdir(d) if f.endswith(".py")])

    def run_script_file(self, name: str) -> dict:
        code = self.load_script(name)
        if not code:
            return {"status": "error", "error": f"Script '{name}' not found"}
        return self.execute(code)
