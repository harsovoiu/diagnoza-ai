from core.can_monitor import CANMonitor, CANMessage

def test_create():
    m = CANMonitor()
    assert not m.is_running

def test_add_message():
    m = CANMonitor()
    msg = CANMessage(0x316, b"\x01\x02\x03\x04")
    m._add_message(msg)
    buf = m.get_buffer(10)
    assert len(buf) == 1
    if hasattr(buf[0], 'arb_id'):
        assert buf[0].arb_id == 0x316
    else:
        assert buf[0]['arb_id'] == 0x316

def test_filter():
    m = CANMonitor()
    m.set_filter(0x316)
    m._add_message(CANMessage(0x316, b"\x01"))
    m._add_message(CANMessage(0x329, b"\x02"))
    assert len(m.get_buffer(10)) == 1

def test_clear_filter():
    m = CANMonitor()
    m.set_filter(0x316)
    m.clear_filter()
    assert not m._filter_active

def test_message_str():
    msg = CANMessage(0x316, b"\x01\x02")
    s = str(msg)
    assert "0x316" in s
    assert "01 02" in s

def test_message_to_csv():
    msg = CANMessage(0x316, b"\x01\x02")
    csv = msg.to_csv()
    assert "316" in csv
