from core.controller import DiagnosticController, HARDWARE_STATE

def test_controller_create():
    c = DiagnosticController()
    assert c.state == HARDWARE_STATE["DISCONNECTED"]
    assert c.state_label == "DISCONNECTED"

def test_decode_vin():
    c = DiagnosticController()
    d = c.decode_vin("WBAEX90000BMWTEST1")
    assert d.get("producator") == "BMW AG"

def test_get_symptoms():
    c = DiagnosticController()
    s = c.get_diagnostic_symptoms()
    assert len(s) > 0

def test_get_symptom_details():
    c = DiagnosticController()
    s = c.get_diagnostic_symptoms()
    if s:
        key = list(s.keys())[0]
        d = c.get_symptom_details(key)
        assert d is not None
