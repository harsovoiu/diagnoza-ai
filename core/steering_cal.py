import json, os, math

STEERING_CALIBRATION_STEPS = [
    {"step": 1, "wheel_angle": 0, "instruction": "Center steering wheel (straight ahead)", "expected_yaw": 0, "expected_steering_angle": 0},
    {"step": 2, "wheel_angle": -90, "instruction": "Turn steering wheel 90° LEFT", "expected_yaw": -90, "expected_steering_angle": -90},
    {"step": 3, "wheel_angle": 90, "instruction": "Turn steering wheel 90° RIGHT", "expected_yaw": 90, "expected_steering_angle": 90},
    {"step": 4, "wheel_angle": -180, "instruction": "Turn steering wheel 180° LEFT (full lock)", "expected_yaw": -180, "expected_steering_angle": -180},
    {"step": 5, "wheel_angle": 180, "instruction": "Turn steering wheel 180° RIGHT (full lock)", "expected_yaw": 180, "expected_steering_angle": 180},
    {"step": 6, "wheel_angle": 0, "instruction": "Return to center (straight ahead)", "expected_yaw": 0, "expected_steering_angle": 0},
]

class SteeringCalibration:
    def __init__(self):
        self._current_step = 0
        self._completed = False
        self._results = []

    @property
    def current_step(self) -> int:
        return self._current_step

    @property
    def total_steps(self) -> int:
        return len(STEERING_CALIBRATION_STEPS)

    def get_step(self, step_idx: int = None) -> dict:
        idx = step_idx if step_idx is not None else self._current_step
        if 0 <= idx < len(STEERING_CALIBRATION_STEPS):
            return STEERING_CALIBRATION_STEPS[idx]
        return {"step": -1, "instruction": "Calibration complete"}

    def validate_position(self, actual_angle: float, expected_angle: float, tolerance: float = 5.0) -> bool:
        return abs(actual_angle - expected_angle) <= tolerance

    def record_step(self, actual_angle: float, actual_yaw: float = 0):
        step_data = self.get_step()
        if not step_data or step_data["step"] == -1:
            return {"status": "complete"}
        expected = step_data["expected_steering_angle"]
        passed = self.validate_position(actual_angle, expected)
        result = {
            "step": step_data["step"],
            "instruction": step_data["instruction"],
            "expected": expected,
            "actual": round(actual_angle, 1),
            "passed": passed,
        }
        self._results.append(result)
        if passed:
            if self._current_step + 1 >= len(STEERING_CALIBRATION_STEPS):
                self._completed = True
                return {"status": "complete", "results": self._results, "calibration": "PASSED"}
            self._current_step += 1
            return {"status": "next", "next_step": self.get_step(), "result": result}
        else:
            return {"status": "retry", "message": f"Expected {expected}°, got {round(actual_angle,1)}°", "result": result}

    def get_results(self) -> list:
        return self._results

    def is_completed(self) -> bool:
        return self._completed

    def reset(self):
        self._current_step = 0
        self._completed = False
        self._results = []

    def get_summary(self) -> str:
        if not self._results:
            return "No calibration performed"
        total = len(self._results)
        passed = sum(1 for r in self._results if r["passed"])
        lines = [f"=== Steering Calibration: {passed}/{total} steps passed ==="]
        for r in self._results:
            icon = "✓" if r["passed"] else "✗"
            lines.append(f"  {icon} Step {r['step']}: expected {r['expected']}°, actual {r['actual']}°")
        lines.append(f"\nOverall: {'PASSED' if self._completed else 'INCOMPLETE'}")
        return "\n".join(lines)
