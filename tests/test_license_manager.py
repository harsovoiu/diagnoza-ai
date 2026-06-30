import os, json, tempfile
from core.license_manager import LicenseManager, FREE_FEATURES, PRO_FEATURES, ENTERPRISE_FEATURES


def test_default_tier_free():
    lm = LicenseManager()
    assert lm.tier == "free"
    assert lm.tier_label == "Free"
    assert lm.is_activated is False


def test_feature_gating_free():
    lm = LicenseManager()
    assert lm.has_feature("vin_decode") is True
    assert lm.has_feature("flash_pro") is False
    assert lm.has_feature("ai_predictive") is False


def test_activate_professional():
    lm = LicenseManager()
    ok, msg = lm._activate_offline_fallback("PRO-TEST-1234-5678")
    assert ok is True
    assert lm.tier == "professional"
    assert lm.is_activated is True
    assert lm.has_feature("flash_pro") is True
    assert lm.has_feature("coding") is True
    assert lm.has_feature("service_reset") is True
    assert lm.has_feature("ai_predictive") is False
    lm.deactivate()


def test_activate_enterprise():
    lm = LicenseManager()
    ok, msg = lm._activate_offline_fallback("ENT-ABCD-EFGH-IJKL")
    assert ok is True
    assert lm.tier == "enterprise"
    assert lm.has_feature("ai_predictive") is True
    assert lm.has_feature("ota_firmware") is True
    assert lm.has_feature("diag_scripting") is True
    assert lm.has_feature("flash_pro") is True
    lm.deactivate()


def test_deactivate():
    lm = LicenseManager()
    lm._activate_offline_fallback("PRO-TEST-1234-5678")
    assert lm.is_activated is True
    lm.deactivate()
    assert lm.tier == "free"
    assert lm.is_activated is False
    assert lm.has_feature("flash_pro") is False


def test_invalid_key():
    lm = LicenseManager()
    ok, msg = lm._activate_offline_fallback("INVALID-KEY")
    assert ok is False


def test_persistence():
    lm = LicenseManager()
    lm.deactivate()
    lm._activate_offline_fallback("ENT-PERSIST-TEST-KEY")
    tier_before = lm.tier
    lm2 = LicenseManager()
    assert lm2.tier == tier_before
    assert lm2.is_activated is True
    lm2.deactivate()


def test_feature_counts():
    assert len(FREE_FEATURES) == 12
    assert len(PRO_FEATURES) == 34
    assert len(ENTERPRISE_FEATURES) == 56


def test_get_allowed_blocked():
    lm = LicenseManager()
    allowed = lm.get_allowed_features()
    blocked = lm.get_blocked_features()
    assert len(allowed) == 12
    assert len(blocked) > 0
    assert "flash_pro" in blocked
    assert "vin_decode" in allowed


def test_hwid_generated():
    lm = LicenseManager()
    assert len(lm.hwid) == 24
    assert isinstance(lm.hwid, str)


def test_tier_labels():
    from core.license_manager import TIER_LABELS, TIER_COLORS
    assert TIER_LABELS["free"] == "Free"
    assert TIER_LABELS["professional"] == "Professional"
    assert TIER_LABELS["enterprise"] == "Enterprise"
    assert "free" in TIER_COLORS
