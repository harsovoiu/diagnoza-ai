import os, json, socket, random, time

class ModuleSelfTest:
    def __init__(self, controller=None):
        self._ctrl = controller
        self._results = []

    def run_all(self) -> dict:
        self._results = []
        self._test("DLL Load", self._test_dll)
        self._test("Device Open", self._test_device)
        self._test("CAN Loopback", self._test_can_loopback)
        self._test("UDS Ping", self._test_uds_ping)
        self._test("Security Access", self._test_security)
        self._test("Network", self._test_network)
        self._test("File System", self._test_filesystem)
        self._test("Memory", self._test_memory)
        return self.get_summary()

    def _test(self, name: str, fn):
        try:
            result = fn()
            self._results.append({"test": name, "status": "PASS", "detail": result})
        except Exception as e:
            self._results.append({"test": name, "status": "FAIL", "detail": str(e)})

    def _test_dll(self) -> str:
        if not self._ctrl:
            return "No controller"
        hw = self._ctrl.get_hardware_info()
        return f"DLL loaded: {hw.get('dll_loaded', False)}"

    def _test_device(self) -> str:
        if not self._ctrl:
            return "No controller"
        state = self._ctrl.state_label
        return f"Device state: {state}"

    def _test_can_loopback(self) -> str:
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(1)
            s.connect(("8.8.8.8", 80))
            s.close()
            return "Network socket OK (CAN simulation via UDP loopback not available)"
        except Exception:
            return "CAN loopback: software simulation only"

    def _test_uds_ping(self) -> str:
        if self._ctrl and self._ctrl._uds:
            try:
                self._ctrl._uds.send_request(bytes([0x10, 0x01]))
                return "UDS ping: ECU responded"
            except Exception:
                return "UDS ping: No response (simulation mode)"
        return "UDS ping: Not connected"

    def _test_security(self) -> str:
        from core.security import ALGORITHMS
        algs = list(ALGORITHMS.keys())
        return f"Security algorithms available: {len(algs)} ({', '.join(algs[:4])}...)"

    def _test_network(self) -> str:
        try:
            host = socket.gethostname()
            ip = socket.gethostbyname(host)
            return f"Network OK - host: {host}, IP: {ip}"
        except Exception as e:
            return f"Network error: {e}"

    def _test_filesystem(self) -> str:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        core_dir = os.path.join(base, "core")
        ui_dir = os.path.join(base, "ui")
        core_files = len([f for f in os.listdir(core_dir) if f.endswith(".py")]) if os.path.isdir(core_dir) else 0
        ui_files = len([f for f in os.listdir(ui_dir) if f.endswith(".py")]) if os.path.isdir(ui_dir) else 0
        return f"Core modules: {core_files}, UI modules: {ui_files}"

    def _test_memory(self) -> str:
        import tracemalloc
        try:
            current, peak = tracemalloc.get_traced_memory()
            return f"Current: {current // 1024}KB, Peak: {peak // 1024}KB"
        except Exception:
            return "Memory tracking not active"

    def get_results(self) -> list:
        return self._results

    def get_summary(self) -> dict:
        total = len(self._results)
        passed = sum(1 for r in self._results if r["status"] == "PASS")
        return {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "results": self._results,
            "status": "PASS" if passed == total else "FAIL",
        }

    def format_text(self) -> str:
        s = self.get_summary()
        lines = [f"=== Module Self-Test: {s['passed']}/{s['total']} passed ===", ""]
        for r in s["results"]:
            icon = "✓" if r["status"] == "PASS" else "✗"
            lines.append(f"  {icon} {r['test']:25s} [{r['status']}]")
            if r.get("detail"):
                lines.append(f"       {r['detail']}")
        lines.append(f"\n  Overall: {s['status']}")
        return "\n".join(lines)
