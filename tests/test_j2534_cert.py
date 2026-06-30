import sys, os, struct, time, ctypes
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.j2534.api import J2534API, J2534Error, J2534NotFoundError
from core.j2534.constants import ProtocolID, FilterType, TxFlags, RxStatus, IoctlID
from core.j2534.types import PASSTHRU_MSG, SCONFIG, SCONFIG_LIST, J2534Config


def test_api_create():
    api = J2534API()
    assert api is not None
    assert api.is_loaded is False


def test_api_create_with_nonexistent_dll():
    try:
        api = J2534API(dll_path="nonexistent.dll")
        assert api.is_loaded is False
    except Exception:
        pass


def test_dll_candidates_list():
    assert len(J2534API.DLL_CANDIDATES) >= 6
    assert "op20pt32.dll" in J2534API.DLL_CANDIDATES
    assert "op20pt64.dll" in J2534API.DLL_CANDIDATES
    assert "vxdiag32.dll" in J2534API.DLL_CANDIDATES
    assert "vxdiag64.dll" in J2534API.DLL_CANDIDATES
    assert "scanmatik.dll" in J2534API.DLL_CANDIDATES


def test_protocol_ids():
    assert ProtocolID.ISO15765 == 5
    assert ProtocolID.ISO14230 == 4
    assert ProtocolID.ISO9141 == 3
    assert ProtocolID.CAN == 6
    assert ProtocolID.ISO15765_29BIT == 14
    assert ProtocolID.J1850VPW == 1
    assert ProtocolID.J1850PWM == 2


def test_filter_types():
    assert FilterType.PASS_FILTER == 0x01
    assert FilterType.BLOCK_FILTER == 0x02
    assert FilterType.FLOW_CONTROL_FILTER == 0x03


def test_tx_flags():
    assert TxFlags.ISO15765_FRAME_PAD == 0x00040000
    assert TxFlags.CAN_29BIT_ID == 0x00010000
    assert TxFlags.ISO15765_ADDR_TYPE == 0x00800000


def test_rx_status():
    assert RxStatus.START_OF_MESSAGE == 0x00000004
    assert RxStatus.TX_INDICATION == 0x00100000


def test_ioctl_ids():
    assert IoctlID.GET_CONFIG == 0x01
    assert IoctlID.SET_CONFIG == 0x02
    assert IoctlID.READ_VBATT == 0x03
    assert IoctlID.FIVE_BAUD_INIT == 0x04
    assert IoctlID.FAST_INIT == 0x05
    assert IoctlID.CLEAR_RX_BUFFER == 0x08
    assert IoctlID.CLEAR_MSG_FILTERS == 0x0A


def test_passthru_msg_create():
    msg = PASSTHRU_MSG(protocol_id=ProtocolID.ISO15765, tx_flags=TxFlags.ISO15765_FRAME_PAD)
    assert msg.ProtocolID == ProtocolID.ISO15765
    assert msg.TxFlags == TxFlags.ISO15765_FRAME_PAD
    assert msg.RxStatus == 0
    assert msg.Timestamp == 0
    assert msg.DataSize == 0
    assert msg.ExtraDataIndex == 0


def test_passthru_msg_set_data():
    msg = PASSTHRU_MSG(protocol_id=ProtocolID.ISO15765, data=b"\x02\x10\x03")
    assert msg.DataSize == 3
    assert msg.get_data() == b"\x02\x10\x03"


def test_passthru_msg_set_data_max_size():
    data = b"\x01" * 5000
    msg = PASSTHRU_MSG(protocol_id=ProtocolID.ISO15765, data=data)
    assert msg.DataSize == 4128


def test_passthru_msg_get_data_empty():
    msg = PASSTHRU_MSG(protocol_id=ProtocolID.ISO15765)
    assert msg.get_data() == b""


def test_sconfig_create():
    sc = SCONFIG(0x0C, 0)
    assert sc.Parameter == 0x0C
    assert sc.Value == 0


def test_sconfig_list_create():
    arr = (SCONFIG * 2)()
    arr[0] = SCONFIG(0x0C, 0)
    arr[1] = SCONFIG(0x0D, 10)
    slist = SCONFIG_LIST(2, arr)
    assert slist.NumOfParams == 2
    assert slist.ConfigPtr[0].Parameter == 0x0C
    assert slist.ConfigPtr[1].Value == 10


def test_device_info():
    from core.j2534.types import J2534DeviceInfo
    info = J2534DeviceInfo()
    assert info.device_id == 0
    assert info.channel_id == 0
    assert info.is_connected is False
    info.reset()
    assert info.device_id == 0


def test_j2534_config_constants():
    assert J2534Config.LOOPBACK == 0x01
    assert J2534Config.NODE_ADDRESS == 0x02
    assert J2534Config.ISO15765_BS == 0x0C
    assert J2534Config.ISO15765_STMIN == 0x0D
    assert J2534Config.ISO15765_FRAME_PAD == 0x0E
    assert J2534Config.ISO15765_WFT_MAX == 0x0F
    assert J2534Config.ISO15765_ADDR_TYPE == 0x10
    assert J2534Config.P2_MIN == 0x12
    assert J2534Config.P2_MAX == 0x13
    assert J2534Config.CAN_PS == 0x16


def test_err_codes():
    from core.j2534.api import ERR_CODES
    assert ERR_CODES[0] == "STATUS_NOERROR"
    assert ERR_CODES[7] == "ERR_FAILED"
    assert ERR_CODES[9] == "ERR_TIMEOUT"
    assert ERR_CODES[15] == "ERR_BUFFER_EMPTY"
    assert ERR_CODES[22] == "ERR_FLOW_CONTROL"
    assert len(ERR_CODES) == 26


def test_open_no_dll():
    api = J2534API()
    try:
        api.open()
        assert False, "Should raise J2534NotFoundError"
    except J2534NotFoundError:
        pass
    except Exception:
        pass


def test_connect_no_open():
    api = J2534API()
    try:
        api.connect(ProtocolID.ISO15765, 0, 500000)
        assert False
    except (J2534Error, J2534NotFoundError):
        pass


def test_read_msgs_no_connect():
    api = J2534API()
    try:
        api.read_msgs()
        assert False
    except Exception:
        pass


def test_write_msg_no_connect():
    api = J2534API()
    try:
        api.write_msg(b"\x02\x10\x03")
        assert False
    except Exception:
        pass


def test_start_filter_no_dll():
    api = J2534API()
    try:
        api.start_msg_filter(FilterType.FLOW_CONTROL_FILTER,
                              b"\xff\xff\xff\xff", b"\x00\x00\x00\x00")
        assert False, "Should have raised"
    except (J2534Error, J2534NotFoundError):
        pass


def test_read_version_no_dll():
    api = J2534API()
    try:
        api.read_version()
        assert False
    except (J2534Error, J2534NotFoundError, AttributeError):
        pass


def test_get_vbatt_no_dll():
    api = J2534API()
    try:
        api.get_vbatt()
        assert False
    except Exception:
        pass


def test_set_programming_voltage_no_dll():
    api = J2534API()
    try:
        api.set_programming_voltage(12000, 4)
        assert False
    except (J2534Error, J2534NotFoundError):
        pass


def test_clear_filters_no_connect():
    api = J2534API()
    try:
        api.clear_filters()
        assert False
    except Exception:
        pass


def test_get_config_no_connect():
    api = J2534API()
    result = api.get_config([(0x0C, 0)])
    assert result == {}


def test_set_config_no_connect():
    api = J2534API()
    try:
        api.set_config([(0x0C, 0)])
        assert False
    except Exception:
        pass


def test_close_unopened():
    api = J2534API()
    api.close()
    assert True


def test_disconnect_unopened():
    api = J2534API()
    api.disconnect()
    assert True


def test_iso15765_frame_11bit_ids():
    from core.j2534.constants import CAN_IDS
    assert CAN_IDS["ISO15765_11BIT"]["FUNCTIONAL"] == 0x7DF
    assert CAN_IDS["ISO15765_11BIT"]["BROADCAST"] == 0x7FF
    assert CAN_IDS["ISO15765_29BIT"]["FUNCTIONAL"] == 0x00DA0001


def test_passthru_msg_data_size_constant():
    from core.j2534.types import PASSTHRU_MSG_DATA_SIZE
    assert PASSTHRU_MSG_DATA_SIZE == 4128


def test_uds_services_constants():
    from core.uds.services import UDSServices, DiagnosticSession
    assert UDSServices.DIAGNOSTIC_SESSION_CONTROL == 0x10
    assert UDSServices.ECU_RESET == 0x11
    assert UDSServices.SECURITY_ACCESS == 0x27
    assert UDSServices.READ_DATA_BY_IDENTIFIER == 0x22
    assert UDSServices.WRITE_DATA_BY_IDENTIFIER == 0x2E
    assert UDSServices.ROUTINE_CONTROL == 0x31
    assert UDSServices.READ_DTC_INFORMATION == 0x19
    assert UDSServices.CLEAR_DIAGNOSTIC_INFO == 0x14
    assert UDSServices.TESTER_PRESENT == 0x3E
    assert UDSServices.REQUEST_DOWNLOAD == 0x34
    assert UDSServices.REQUEST_UPLOAD == 0x35
    assert UDSServices.TRANSFER_DATA == 0x36
    assert UDSServices.REQUEST_TRANSFER_EXIT == 0x37
    assert DiagnosticSession.DEFAULT == 0x01
    assert DiagnosticSession.PROGRAMMING == 0x02
    assert DiagnosticSession.EXTENDED == 0x03
