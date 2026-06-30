import json, os, random, struct

TPMS_WHEEL_POSITIONS = ["FL", "FR", "RL", "RR", "Spare"]

class TpmsProgramming:
    def __init__(self):
        self._sensors = {}
        for pos in TPMS_WHEEL_POSITIONS[:4]:
            self._sensors[pos] = {
                "id": f"0x{random.randint(0x10000000, 0xFFFFFFFF):08X}",
                "pressure_bar": round(random.uniform(2.0, 2.8), 2),
                "temperature_c": round(random.uniform(15, 45), 1),
                "battery_pct": random.randint(30, 100),
                "status": "OK",
            }

    def get_positions(self) -> list:
        return TPMS_WHEEL_POSITIONS

    def get_sensor(self, position: str) -> dict:
        return self._sensors.get(position, {"error": f"No sensor at {position}"})

    def get_all_sensors(self) -> dict:
        return self._sensors

    def set_sensor_id(self, position: str, sensor_id: str):
        if position in self._sensors:
            self._sensors[position]["id"] = sensor_id

    def generate_sensor_id(self) -> str:
        return f"0x{random.randint(0x10000000, 0xFFFFFFFF):08X}"

    def learn_positions(self) -> dict:
        results = []
        for pos in TPMS_WHEEL_POSITIONS[:4]:
            success = random.random() > 0.1
            results.append({
                "position": pos,
                "id": self._sensors[pos]["id"],
                "learned": success,
            })
        all_ok = all(r["learned"] for r in results)
        return {
            "status": "success" if all_ok else "partial",
            "results": results,
            "message": f"All {len(results)} sensors learned" if all_ok else f"{sum(1 for r in results if r['learned'])}/{len(results)} sensors learned",
        }

    def format_sensor(self, position: str) -> str:
        s = self.get_sensor(position)
        if "error" in s:
            return f"No sensor at {position}"
        return (
            f"Position: {position}\n"
            f"  ID:       {s['id']}\n"
            f"  Pressure: {s['pressure_bar']} bar\n"
            f"  Temp:     {s['temperature_c']}°C\n"
            f"  Battery:  {s['battery_pct']}%\n"
            f"  Status:   {s['status']}"
        )

    def format_all(self) -> str:
        lines = ["=== TPMS Sensors ==="]
        for pos in TPMS_WHEEL_POSITIONS[:4]:
            lines.append("")
            lines.append(self.format_sensor(pos))
        return "\n".join(lines)
