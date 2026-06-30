from core.vin_decoder import VINDecoder

def test_decode_bmw():
    d = VINDecoder.decodeaza("WBAEX90000BMWTEST1")
    assert d["producator"] == "BMW AG"
    assert d["an_model"] == "2000"

def test_decode_mercedes():
    d = VINDecoder.decodeaza("WDD2050421R123456")
    assert "Mercedes" in d["producator"]

def test_decode_short_vin():
    d = VINDecoder.decodeaza("WBA")
    assert "error" in d

def test_an_before_2000():
    d = VINDecoder.decodeaza("WBAEA1101X1234567")
    assert d["an_model"] in ("1999", "2029")

def test_an_after_2010():
    d = VINDecoder.decodeaza("WBA3A5C52DF123456")
    assert d["an_model"] in ("1983", "2013", "2043")
