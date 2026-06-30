import ctypes
from ctypes import wintypes

PASSTHRU_MSG_DATA_SIZE = 4128


class PASSTHRU_MSG(ctypes.Structure):
    _fields_ = [
        ("ProtocolID", ctypes.c_ulong),
        ("RxStatus", ctypes.c_ulong),
        ("TxFlags", ctypes.c_ulong),
        ("Timestamp", ctypes.c_ulong),
        ("DataSize", ctypes.c_ulong),
        ("ExtraDataIndex", ctypes.c_ulong),
        ("Data", ctypes.c_ubyte * PASSTHRU_MSG_DATA_SIZE),
    ]

    def __init__(self, protocol_id=0, rx_status=0, tx_flags=0, data=None):
        super().__init__()
        self.ProtocolID = protocol_id
        self.RxStatus = rx_status
        self.TxFlags = tx_flags
        self.Timestamp = 0
        self.DataSize = 0
        self.ExtraDataIndex = 0
        if data:
            self.set_data(data)

    def set_data(self, data_bytes: bytes):
        length = min(len(data_bytes), PASSTHRU_MSG_DATA_SIZE)
        for i in range(length):
            self.Data[i] = data_bytes[i]
        self.DataSize = length

    def get_data(self) -> bytes:
        return bytes(self.Data[:self.DataSize])


class SCONFIG(ctypes.Structure):
    _fields_ = [
        ("Parameter", ctypes.c_ulong),
        ("Value", ctypes.c_ulong),
    ]


class SCONFIG_LIST(ctypes.Structure):
    _fields_ = [
        ("NumOfParams", ctypes.c_ulong),
        ("ConfigPtr", ctypes.POINTER(SCONFIG)),
    ]


class J2534Config:
    LOOPBACK = 0x01
    NODE_ADDRESS = 0x02
    NETWORK_ADDRESS = 0x03
    CAN_MIXED_FORMAT = 0x04
    J1850PWM_BIT = 0x05
    ISO9141_BS = 0x06
    ISO9141_W1 = 0x07
    ISO9141_TINIL = 0x08
    ISO9141_TWOB = 0x09
    ISO14230_TINIL = 0x0A
    ISO14230_TWOB = 0x0B
    ISO15765_BS = 0x0C
    ISO15765_STMIN = 0x0D
    ISO15765_FRAME_PAD = 0x0E
    ISO15765_WFT_MAX = 0x0F
    ISO15765_ADDR_TYPE = 0x10
    P1_MIN = 0x11
    P2_MIN = 0x12
    P2_MAX = 0x13
    P3_MIN = 0x14
    P4_MIN = 0x15
    CAN_PS = 0x16
    SOF_SYNC = 0x17
    ISO15765_FLOW_CONTROL = 0x18


class J2534DeviceInfo:
    def __init__(self):
        self.device_id = 0
        self.channel_id = 0
        self.protocol_id = 0
        self.firmware_version = ""
        self.dll_version = ""
        self.api_version = ""
        self.is_connected = False

    def reset(self):
        self.device_id = 0
        self.channel_id = 0
        self.protocol_id = 0
        self.firmware_version = ""
        self.dll_version = ""
        self.api_version = ""
        self.is_connected = False
