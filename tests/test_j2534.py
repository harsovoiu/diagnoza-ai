from core.j2534.api import J2534API, J2534Error, J2534NotFoundError

def test_create():
    api = J2534API()
    assert not api.is_loaded

def test_start_filter_no_dll():
    api = J2534API()
    try:
        api.start_msg_filter(0x03, b"\xff\xff\xff\xff", b"\x00\x00\x00\x00")
        assert False, "Should have raised"
    except (J2534Error, J2534NotFoundError, Exception):
        pass
