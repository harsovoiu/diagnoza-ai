from core.vehicles.base import BaseVehicle
from core.vehicles.bmw import BMWVehicle
from core.vehicles.mercedes import MercedesVehicle

VEHICLE_REGISTRY = {
    "BMW": BMWVehicle,
    "MERCEDES": MercedesVehicle,
}

def get_vehicle(marca: str) -> type:
    return VEHICLE_REGISTRY.get(marca.upper(), BaseVehicle)
