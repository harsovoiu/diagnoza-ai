from core.uds.services import RoutineControlType

class ComponentActivator:
    COMPONENTE = {
        "POMPA_COMBUSTIBIL": {
            "nume": "Pompă combustibil",
            "rid": 0x0101,
            "descriere": "Activează pompa de combustibil 10 secunde",
            "marca": "BMW",
        },
        "VENTILATOR_RACIRE": {
            "nume": "Ventilator răcire",
            "rid": 0x0102,
            "descriere": "Pornește ventilatorul la viteză mică/medie/mare",
            "marca": "BMW",
        },
        "POMPA_ADBLUE": {
            "nume": "Pompă AdBlue",
            "rid": 0x0103,
            "descriere": "Activează pompa de AdBlue pentru test",
            "marca": "BMW",
        },
        "RELEU_AC": {
            "nume": "Releu AC / compresor",
            "rid": 0x0104,
            "descriere": "Cuplează electromagnetic compresorul AC",
            "marca": "BMW",
        },
        "SUPAPA_EGR": {
            "nume": "Supapă EGR",
            "rid": 0x0105,
            "descriere": "Deschide/închide supapa EGR",
            "marca": "BMW",
        },
        "VENTILATOR_HABITACLU": {
            "nume": "Ventilator habitaclu",
            "rid": 0x0106,
            "descriere": "Pornește ventilatorul habitaclu (viteză 1-4)",
            "marca": "BMW",
        },
        "POMPA_APA": {
            "nume": "Pompă apă auxiliară",
            "rid": 0x0107,
            "descriere": "Activează pompa de apă auxiliară (Webasto/etc)",
            "marca": "BMW",
        },
        "SERVO_DIRECTIE": {
            "nume": "Servo direcție",
            "rid": 0x0201,
            "descriere": "Test actuator servo direcție EPS",
            "marca": "Mercedes",
        },
        "SUPAPA_SOLENOID": {
            "nume": "Supapă solenoid",
            "rid": 0x0202,
            "descriere": "Test solenoid VANOS / camshaft",
            "marca": "Mercedes",
        },
        "INCALZIRE_ADBLUE": {
            "nume": "Încălzire AdBlue",
            "rid": 0x0203,
            "descriere": "Activează rezistența de încălzire AdBlue",
            "marca": "Mercedes",
        },
    }

    def __init__(self, controller):
        self._controller = controller

    def get_componente_available(self, marca: str) -> dict:
        marca = marca.upper()
        return {k: v for k, v in self.COMPONENTE.items() if v["marca"] == marca or v["marca"] == "generic"}

    def activeaza_componenta(self, key: str, parametru: int = 0x01) -> dict:
        comp = self.COMPONENTE.get(key)
        if not comp:
            return {"status": "error", "message": f"Componentă necunoscută: {key}"}
        if not self._controller._uds:
            return {"status": "simulated", "message": f"Component activat (simulat): {comp['nume']}"}
        try:
            self._controller._uds.routine_control(RoutineControlType.START, comp["rid"], bytes([parametru]))
            return {"status": "success", "message": f"Activat: {comp['nume']} (RID 0x{comp['rid']:04X})"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def dezactiveaza_componenta(self, key: str) -> dict:
        comp = self.COMPONENTE.get(key)
        if not comp:
            return {"status": "error", "message": f"Componentă necunoscută: {key}"}
        if not self._controller._uds:
            return {"status": "simulated", "message": f"Component dezactivat (simulat): {comp['nume']}"}
        try:
            self._controller._uds.routine_control(RoutineControlType.STOP, comp["rid"])
            return {"status": "success", "message": f"Dezactivat: {comp['nume']}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def test_pompare(self, key: str) -> dict:
        comp = self.COMPONENTE.get(key)
        if not comp:
            return {"status": "error", "message": "Necunoscut"}
        if not self._controller._uds:
            return {"status": "simulated", "message": f"Test pompare (simulat): {comp['nume']}"}
        try:
            resp = self._controller._uds.routine_control(RoutineControlType.START, comp["rid"], bytes([0xFF]))
            return {"status": "success", "message": f"Test pompare: {comp['nume']}", "response": resp.hex()}
        except Exception as e:
            return {"status": "error", "message": str(e)}
