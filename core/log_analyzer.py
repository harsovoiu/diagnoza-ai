import re, collections, json, os

CAN_PATTERNS = {
    r"0x0A0": {"name": "DME RPM", "unit": "RPM", "bytes": slice(0, 2), "scale": 1.0},
    r"0x130": {"name": "Vehicle Speed", "unit": "km/h", "bytes": slice(0, 1), "scale": 1.0},
    r"0x0B0": {"name": "Brake Pressure", "unit": "bar", "bytes": slice(0, 1), "scale": 0.5},
    r"0x330": {"name": "Steering Angle", "unit": "deg", "bytes": slice(2, 4), "scale": 0.1},
}

class CanLogAnalyzer:
    def __init__(self):
        self._freq = collections.Counter()
        self._anomalies = []
        self._timestamps = []

    def analyze(self, log_lines: list) -> dict:
        self._freq.clear()
        self._anomalies.clear()
        self._timestamps.clear()
        can_ids = set()
        total = len(log_lines)
        error_count = 0
        gap_detected = 0
        last_ts = None

        for line in log_lines:
            parts = line.strip().split()
            if len(parts) < 2:
                continue
            try:
                ts = float(parts[0].strip("[]"))
            except ValueError:
                ts = 0
            self._timestamps.append(ts)
            if last_ts and (ts - last_ts) > 0.5:
                gap_detected += 1
            last_ts = ts
            can_part = parts[-1] if "#" in parts[-1] else (parts[1] if len(parts) > 1 else "")
            if "#" in can_part:
                can_id_str = can_part.split("#")[0]
                try:
                    can_id = int(can_id_str, 16)
                    can_ids.add(can_id)
                    self._freq[can_id] += 1
                except ValueError:
                    pass
            if "error" in line.lower() or "ERR" in line:
                error_count += 1

        duration = self._timestamps[-1] - self._timestamps[0] if len(self._timestamps) > 1 else 0
        bus_load = min(100, total // 10) if duration > 0 else 0
        missing_ids = [id_ for id_ in can_ids if self._freq[id_] < 3]
        if missing_ids:
            self._anomalies.append(f"Sporadic IDs: {[hex(x) for x in missing_ids[:5]]}")

        top_ids = self._freq.most_common(10)
        return {
            "total_messages": total,
            "unique_ids": len(can_ids),
            "errors": error_count,
            "bus_load_pct": bus_load,
            "duration_sec": round(duration, 1),
            "gaps_detected": gap_detected,
            "anomalies": self._anomalies[:5],
            "top_ids": [(f"0x{id_:03X}", count) for id_, count in top_ids],
            "suspicious_ids": [f"0x{id_:03X}" for id_ in can_ids if self._freq[id_] == 1],
        }

    def get_report_text(self, log_lines: list) -> str:
        analysis = self.analyze(log_lines)
        text = "CAN LOG ANALYSIS REPORT\n"
        text += "=" * 55 + "\n"
        text += f"Total messages:    {analysis['total_messages']}\n"
        text += f"Unique CAN IDs:    {analysis['unique_ids']}\n"
        text += f"Errors detected:   {analysis['errors']}\n"
        text += f"Bus load:          {analysis['bus_load_pct']}%\n"
        text += f"Duration:          {analysis['duration_sec']}s\n"
        text += f"Gaps (>500ms):     {analysis['gaps_detected']}\n\n"
        if analysis["anomalies"]:
            text += "ANOMALII:\n"
            for a in analysis["anomalies"]:
                text += f"  ⚠ {a}\n"
        text += "\nTOP IDs:\n"
        for id_, count in analysis["top_ids"][:8]:
            text += f"  {id_}: {count} msgs\n"
        suspicious = analysis.get("suspicious_ids", [])
        if suspicious:
            text += f"\nSuspicious (single occurrence): {', '.join(suspicious[:5])}\n"
        return text
