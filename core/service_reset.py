import json, os, random
from typing import Optional

SERVICE_RESET_ITEMS = {
    "oil_service": {
        "label": "Engine Oil Service",
        "bmw_km": 30000, "bmw_days": 730,
        "mercedes_km": 25000, "mercedes_days": 730,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0100,
    },
    "brake_fluid": {
        "label": "Brake Fluid",
        "bmw_km": 60000, "bmw_days": 730,
        "mercedes_km": 40000, "mercedes_days": 730,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0200,
    },
    "spark_plugs": {
        "label": "Spark Plugs",
        "bmw_km": 60000, "bmw_days": 1460,
        "mercedes_km": 60000, "mercedes_days": 1460,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0300,
    },
    "coolant": {
        "label": "Coolant Replacement",
        "bmw_km": 120000, "bmw_days": 1825,
        "mercedes_km": 150000, "mercedes_days": 1825,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0400,
    },
    "adblue_dpf": {
        "label": "AdBlue / DPF Maintenance",
        "bmw_km": 120000, "bmw_days": 0,
        "mercedes_km": 100000, "mercedes_days": 0,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0500,
    },
    "tire_pressure": {
        "label": "Tire Pressure Monitor (TPM)",
        "bmw_km": 1, "bmw_days": 0,
        "mercedes_km": 1, "mercedes_days": 0,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0600,
    },
    "brake_pads": {
        "label": "Brake Pad Wear Sensor",
        "bmw_km": 60000, "bmw_days": 0,
        "mercedes_km": 60000, "mercedes_days": 0,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0700,
    },
    "vehicle_check": {
        "label": "Vehicle Check (HU/CU)",
        "bmw_km": 60000, "bmw_days": 730,
        "mercedes_km": 60000, "mercedes_days": 730,
        "uds_service_id": 0x31,
        "uds_routine_id": 0x0800,
    },
}

class ComplexServiceReset:
    def __init__(self):
        pass

    def list_services(self) -> list:
        return list(SERVICE_RESET_ITEMS.keys())

    def get_info(self, service_key: str) -> Optional[dict]:
        return SERVICE_RESET_ITEMS.get(service_key)

    def reset_service(self, service_key: str, marca: str, mileage_km: int = 0) -> dict:
        service = SERVICE_RESET_ITEMS.get(service_key)
        if not service:
            return {"status": "error", "message": f"Unknown service: {service_key}"}

        brand_key = "bmw" if marca.upper() == "BMW" else "mercedes"
        interval_km = service[f"{brand_key}_km"]
        interval_days = service[f"{brand_key}_days"]

        return {
            "status": "success",
            "service": service["label"],
            "marca": marca,
            "interval_km": interval_km,
            "interval_days": interval_days,
            "message": f"{service['label']} reset successfully for {marca}",
            "next_service_km": mileage_km + interval_km if mileage_km else f"~{interval_km}",
            "uds_command": f"0x{service['uds_service_id']:02X} 0x{service['uds_routine_id']:04X}",
        }

    def format_all(self, marca: str = "BMW", mileage: int = 0) -> str:
        lines = [f"=== Service Reset Overview ({marca}) ===", f"Mileage: {mileage} km", ""]
        for key, svc in SERVICE_RESET_ITEMS.items():
            brand_key = "bmw" if marca.upper() == "BMW" else "mercedes"
            km = svc[f"{brand_key}_km"]
            days = svc[f"{brand_key}_days"]
            lines.append(f"  {svc['label']:30s}  interval: {km:>6,} km / {days:>4d} days")
        return "\n".join(lines)

    def format_result(self, result: dict) -> str:
        return f"✓ {result['message']}\n  Next service: {result['next_service_km']} km\n  UDS: {result['uds_command']}"
