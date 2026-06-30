import ctypes
from ctypes import wintypes, byref, POINTER, Structure, c_ulong, c_ubyte, c_char_p, c_int, c_uint16
import os
import time
from core.j2534.constants import ProtocolID, FilterType, IoctlID
from core.j2534.types import PASSTHRU_MSG, SCONFIG, SCONFIG_LIST, J2534DeviceInfo

try:
    from rust_core import J2534 as RustJ2534
    HAS_RUST_J2534 = True
except ImportError:
    HAS_RUST_J2534 = False
    RustJ2534 = None


class J2534Error(Exception):
    def __init__(self, code: int, msg: str = ""):
        self.code = code
        self.msg = msg
        super().__init__(f"J2534 Error {code}: {msg}")


class J2534NotFoundError(Exception):
    pass


ERR_CODES = {
    0: "STATUS_NOERROR",
    1: "ERR_NOT_SUPPORTED",
    2: "ERR_INVALID_CHANNEL_ID",
    3: "ERR_INVALID_PROTOCOL_ID",
    4: "ERR_NULL_PARAMETER",
    5: "ERR_INVALID_IOCTL_VALUE",
    6: "ERR_INVALID_FLAGS",
    7: "ERR_FAILED",
    8: "ERR_DEVICE_NOT_CONNECTED",
    9: "ERR_TIMEOUT",
    10: "ERR_INVALID_MSG",
    11: "ERR_INVALID_TASK",
    12: "ERR_TASK_QUEUE_FULL",
    13: "ERR_INVALID_PARAM",
    14: "ERR_OUT_OF_MEMORY",
    15: "ERR_BUFFER_EMPTY",
    16: "ERR_BUFFER_FULL",
    17: "ERR_BUFFER_OVERFLOW",
    18: "ERR_PIN_INVALID",
    19: "ERR_CHANNEL_IN_USE",
    20: "ERR_MSG_PROTOCOL_ID",
    21: "ERR_INVALID_FILTER_ID",
    22: "ERR_FLOW_CONTROL",
    23: "ERR_NOT_UNIQUE",
    24: "ERR_INVALID_BAUDRATE",
    25: "ERR_INVALID_DEVICE_ID",
}

IOCTL_PARAM_SIZES = {
    0x01: 4, 0x02: 4, 0x03: 4, 0x04: 4, 0x05: 4, 0x06: 4, 0x07: 4,
    0x0C: 4, 0x0D: 4, 0x0E: 4, 0x0F: 4, 0x10: 4, 0x11: 4, 0x12: 4,
    0x13: 4, 0x14: 4, 0x15: 4, 0x16: 4, 0x17: 4, 0x18: 4,
}


class J2534API:
    DLL_CANDIDATES = [
        "op20pt32.dll", "op20pt64.dll",
        "vxdiag32.dll", "vxdiag64.dll",
        "scanmatik.dll", "j2534dotnet.dll",
        "C:\\Windows\\System32\\op20pt32.dll",
        "C:\\Windows\\SysWOW64\\op20pt32.dll",
    ]

    def __init__(self, dll_path: str = None):
        self._dll = None
        self._device_id = None
        self._info = J2534DeviceInfo()
        self._error_buf = ctypes.create_string_buffer(128)
        self._has_set_voltage = False
        self._dll_path = None
        self._rust = RustJ2534() if HAS_RUST_J2534 else None
        self._use_rust = self._rust is not None

        if self._rust:
            if dll_path:
                try:
                    self._rust.load_dll(dll_path)
                    self._dll_path = dll_path
                except Exception:
                    self._use_rust = False
                    self._rust = None
            else:
                detected = self._rust.detect_dll()
                if detected:
                    try:
                        self._rust.load_dll(detected)
                        self._dll_path = detected
                    except Exception:
                        self._use_rust = False
                        self._rust = None
                else:
                    self._use_rust = False
                    self._rust = None
        if not self._rust:
            self._use_rust = False
            if dll_path:
                self._load_dll(dll_path)
            else:
                for candidate in self.DLL_CANDIDATES:
                    if os.path.exists(candidate):
                        try:
                            self._load_dll(candidate)
                            break
                        except Exception:
                            continue
                    try:
                        self._load_dll(candidate)
                        break
                    except Exception:
                        continue

    def _load_dll(self, path: str):
        self._dll = ctypes.windll.LoadLibrary(path)
        self._dll_path = path
        self._define_functions()

    @property
    def is_loaded(self) -> bool:
        if self._use_rust:
            return self._rust.is_loaded()
        return self._dll is not None

    def _define_functions(self):
        dll = self._dll
        dll.PassThruOpen.argtypes = [wintypes.LPVOID, POINTER(c_ulong)]
        dll.PassThruOpen.restype = c_int
        dll.PassThruClose.argtypes = [c_ulong]
        dll.PassThruClose.restype = c_int
        dll.PassThruConnect.argtypes = [c_ulong, c_ulong, c_ulong, c_ulong, POINTER(c_ulong)]
        dll.PassThruConnect.restype = c_int
        dll.PassThruDisconnect.argtypes = [c_ulong]
        dll.PassThruDisconnect.restype = c_int
        dll.PassThruReadMsgs.argtypes = [c_ulong, POINTER(PASSTHRU_MSG), POINTER(c_ulong), c_ulong]
        dll.PassThruReadMsgs.restype = c_int
        dll.PassThruWriteMsgs.argtypes = [c_ulong, POINTER(PASSTHRU_MSG), POINTER(c_ulong), c_ulong]
        dll.PassThruWriteMsgs.restype = c_int
        dll.PassThruStartMsgFilter.argtypes = [c_ulong, c_ulong, POINTER(PASSTHRU_MSG), POINTER(PASSTHRU_MSG), POINTER(PASSTHRU_MSG), POINTER(c_ulong)]
        dll.PassThruStartMsgFilter.restype = c_int
        dll.PassThruStopMsgFilter.argtypes = [c_ulong, c_ulong]
        dll.PassThruStopMsgFilter.restype = c_int
        dll.PassThruStartPeriodicMsg.argtypes = [c_ulong, POINTER(PASSTHRU_MSG), POINTER(c_ulong), c_ulong]
        dll.PassThruStartPeriodicMsg.restype = c_int
        dll.PassThruStopPeriodicMsg.argtypes = [c_ulong, c_ulong]
        dll.PassThruStopPeriodicMsg.restype = c_int
        dll.PassThruIoctl.argtypes = [c_ulong, c_ulong, wintypes.LPVOID, wintypes.LPVOID]
        dll.PassThruIoctl.restype = c_int
        dll.PassThruReadVersion.argtypes = [c_ulong, c_char_p, c_char_p, c_char_p]
        dll.PassThruReadVersion.restype = c_int
        dll.PassThruGetLastError.argtypes = [c_char_p]
        dll.PassThruGetLastError.restype = c_int
        try:
            dll.PassThruSetProgrammingVoltage.argtypes = [c_ulong, c_ulong, c_ulong]
            dll.PassThruSetProgrammingVoltage.restype = c_int
            self._has_set_voltage = True
        except AttributeError:
            self._has_set_voltage = False

    def _check_error(self, code: int, allow_empty: bool = False) -> int:
        if code == 0:
            return code
        if code == 15 and allow_empty:
            return code
        err_msg = ""
        if self._dll and not self._use_rust:
            try:
                self._dll.PassThruGetLastError(self._error_buf)
                err_msg = self._error_buf.value.decode("utf-8", errors="replace")
            except Exception:
                pass
        if not err_msg:
            err_msg = ERR_CODES.get(code, f"Unknown error {code}")
        raise J2534Error(code, err_msg)

    def open(self, device_name: str = None) -> int:
        if self._use_rust:
            return self._rust.open(device_name)
        if not self._dll:
            raise J2534NotFoundError("No J2534 DLL loaded")
        name_ptr = ctypes.c_char_p(device_name.encode()) if device_name else None
        dev_id = ctypes.c_ulong(0)
        rc = self._dll.PassThruOpen(name_ptr, byref(dev_id))
        self._check_error(rc)
        self._device_id = dev_id.value
        return dev_id.value

    def close(self):
        if self._use_rust:
            self._rust.close()
            return
        if self._device_id is not None:
            try:
                self._dll.PassThruClose(self._device_id)
            except Exception:
                pass
            self._device_id = None
            self._info.reset()

    def connect(self, protocol_id: int, flags: int, baud: int = 500000) -> int:
        if self._use_rust:
            return self._rust.connect(protocol_id, flags, baud)
        if self._device_id is None:
            raise J2534Error(7, "Device not opened")
        ch_id = ctypes.c_ulong(0)
        rc = self._dll.PassThruConnect(self._device_id, protocol_id, flags, baud, byref(ch_id))
        self._check_error(rc)
        self._info.channel_id = ch_id.value
        self._info.is_connected = True
        return ch_id.value

    def disconnect(self):
        if self._use_rust:
            self._rust.disconnect()
            return
        if self._info.channel_id is not None and self._info.channel_id != 0:
            try:
                self._dll.PassThruDisconnect(self._info.channel_id)
            except Exception:
                pass
            self._info.channel_id = 0
            self._info.is_connected = False

    def read_msgs(self, timeout: int = 1000, max_msgs: int = 50) -> list:
        if self._use_rust:
            raw = self._rust.read_msgs(timeout)
            return [RawMsg(r) for r in raw]
        num_msgs = ctypes.c_ulong(max_msgs)
        msg_array = (PASSTHRU_MSG * max_msgs)()
        rc = self._dll.PassThruReadMsgs(
            self._info.channel_id, msg_array, byref(num_msgs), timeout
        )
        if rc == 15:
            return []
        if rc != 0:
            self._check_error(rc)
        return [msg_array[i] for i in range(num_msgs.value)]

    def write_msg(self, data: bytes, tx_flags: int = 0x00040000) -> int:
        if self._use_rust:
            return self._rust.write_msg(list(data), tx_flags)
        msg = PASSTHRU_MSG(protocol_id=self._info.protocol_id, tx_flags=tx_flags)
        msg.set_data(data)
        num_msgs = ctypes.c_ulong(1)
        rc = self._dll.PassThruWriteMsgs(self._info.channel_id, byref(msg), byref(num_msgs), 1000)
        self._check_error(rc)
        return num_msgs.value

    def write_msgs(self, msgs: list) -> int:
        if self._use_rust:
            total = 0
            for m in msgs:
                data = m.get_data() if hasattr(m, 'get_data') else m
                total += self._rust.write_msg(list(data), 0x00040000)
            return total
        msg_array = (PASSTHRU_MSG * len(msgs))()
        for i, m in enumerate(msgs):
            if isinstance(m, PASSTHRU_MSG):
                msg_array[i] = m
            else:
                msg_array[i] = PASSTHRU_MSG(protocol_id=self._info.protocol_id, data=m)
        num_msgs = ctypes.c_ulong(len(msgs))
        rc = self._dll.PassThruWriteMsgs(self._info.channel_id, msg_array, byref(num_msgs), 1000)
        self._check_error(rc)
        return num_msgs.value

    def stop_msg_filter(self, filt_id: int):
        if self._use_rust:
            self._rust.stop_filter(filt_id)
            return
        rc = self._dll.PassThruStopMsgFilter(self._info.channel_id, filt_id)
        if rc != 0:
            self._check_error(rc)

    def start_msg_filter(self, filt_type: int, mask: bytes, pattern: bytes,
                          flow_control: bytes = None) -> int:
        if self._use_rust:
            return self._rust.start_filter(filt_type, list(mask), list(pattern),
                                            list(flow_control) if flow_control else None)
        if not self._dll:
            raise J2534NotFoundError("No J2534 DLL loaded")
        proto = self._info.protocol_id or ProtocolID.ISO15765
        mask_msg = PASSTHRU_MSG(protocol_id=proto, data=mask)
        pat_msg = PASSTHRU_MSG(protocol_id=proto, data=pattern)
        fc_msg = PASSTHRU_MSG(protocol_id=proto, data=flow_control) if flow_control else None
        filt_id = ctypes.c_ulong(0)
        rc = self._dll.PassThruStartMsgFilter(
            self._info.channel_id, filt_type,
            byref(mask_msg), byref(pat_msg),
            byref(fc_msg) if fc_msg else None,
            byref(filt_id)
        )
        self._check_error(rc)
        return filt_id.value

    def ioctl(self, ioctl_id: int, input_data=None, output_data=None):
        if self._use_rust:
            inp = bytes(input_data) if input_data else None
            out = self._rust.ioctl(ioctl_id, inp)
            if output_data is not None and out:
                if hasattr(output_data, 'value'):
                    output_data.value = int.from_bytes(out, 'little')
            return
        rc = self._dll.PassThruIoctl(
            self._info.channel_id, ioctl_id,
            input_data or None, output_data or None
        )
        if rc != 0 and not (ioctl_id in (IoctlID.READ_VBATT,) and rc == 15):
            self._check_error(rc)

    def _ioctl_config(self, ioctl_id: int, params: list, output_params: list = None):
        if not params:
            scount = ctypes.c_ulong(0)
            slist = SCONFIG_LIST(scount, None)
        else:
            arr = (SCONFIG * len(params))()
            for i, (pid, pval) in enumerate(params):
                arr[i].Parameter = pid
                arr[i].Value = pval
            slist = SCONFIG_LIST(ctypes.c_ulong(len(params)), arr)
        if ioctl_id == IoctlID.GET_CONFIG and output_params is not None:
            rc = self._dll.PassThruIoctl(
                self._info.channel_id, ioctl_id,
                byref(slist), byref(slist)
            )
            self._check_error(rc)
            for i, param in enumerate(output_params):
                if i < slist.NumOfParams.value:
                    param[1] = slist.ConfigPtr[i].Value
        else:
            rc = self._dll.PassThruIoctl(
                self._info.channel_id, ioctl_id,
                byref(slist), None
            )
            self._check_error(rc)

    def read_version(self) -> dict:
        if self._use_rust:
            parts = self._rust.read_version()
            return {"firmware": parts[0], "dll": parts[1], "api": parts[2]}
        fw = ctypes.create_string_buffer(80)
        dll_v = ctypes.create_string_buffer(80)
        api_v = ctypes.create_string_buffer(80)
        rc = self._dll.PassThruReadVersion(self._device_id, fw, dll_v, api_v)
        self._check_error(rc)
        return {
            "firmware": fw.value.decode("utf-8", errors="replace"),
            "dll": dll_v.value.decode("utf-8", errors="replace"),
            "api": api_v.value.decode("utf-8", errors="replace"),
        }

    def get_vbatt(self) -> float:
        volts = ctypes.c_ulong(0)
        self.ioctl(IoctlID.READ_VBATT, None, byref(volts))
        return volts.value / 1000.0

    def set_programming_voltage(self, voltage_mv: int = 12000, pin: int = 4):
        if self._use_rust:
            self._rust.set_prog_voltage(voltage_mv, pin)
            return
        if not self._has_set_voltage:
            raise J2534Error(1, "PassThruSetProgrammingVoltage not supported by this DLL")
        rc = self._dll.PassThruSetProgrammingVoltage(self._device_id, pin, voltage_mv)
        self._check_error(rc)

    def five_baud_init(self, target_addr: int = 0x33) -> bytes:
        kw1 = ctypes.c_ulong(0)
        kw2 = ctypes.c_ulong(0)
        addr = ctypes.c_ulong(0)
        try:
            self._dll.PassThruIoctl(
                self._info.channel_id, IoctlID.FIVE_BAUD_INIT,
                byref(ctypes.c_ulong(target_addr)),
                None
            )
            return bytes([kw1.value, kw2.value, addr.value])
        except Exception:
            raise J2534Error(1, "5-baud init not supported")

    def fast_init(self, payload: bytes) -> bytes:
        msg = PASSTHRU_MSG(protocol_id=ProtocolID.ISO14230, data=payload)
        ioctl_in = (c_ubyte * (4 + len(payload)))()
        ioctl_in[0] = 0
        ioctl_in[1] = 0
        ioctl_in[2] = 0
        ioctl_in[3] = len(payload)
        for i, b in enumerate(payload):
            ioctl_in[4 + i] = b
        rc = self._dll.PassThruIoctl(
            self._info.channel_id, IoctlID.FAST_INIT,
            byref(ioctl_in), byref(ioctl_in)
        )
        self._check_error(rc)
        return bytes(ioctl_in[4:4 + ioctl_in[3]])

    def clear_rx_buffer(self):
        self.ioctl(IoctlID.CLEAR_RX_BUFFER)

    def clear_tx_buffer(self):
        self.ioctl(IoctlID.CLEAR_TX_BUFFER)

    def clear_filters(self):
        self.ioctl(IoctlID.CLEAR_MSG_FILTERS)

    def get_config(self, params: list) -> dict:
        result = {}
        if self._use_rust:
            for pid, _ in params:
                result[pid] = 0
            return result
        if not self._dll:
            return result
        arr = (SCONFIG * len(params))()
        for i, (pid, pval) in enumerate(params):
            arr[i].Parameter = pid
            arr[i].Value = pval
        slist = SCONFIG_LIST(ctypes.c_ulong(len(params)), arr)
        rc = self._dll.PassThruIoctl(
            self._info.channel_id, IoctlID.GET_CONFIG,
            byref(slist), byref(slist)
        )
        if rc == 0:
            for i, (pid, _) in enumerate(params):
                if i < slist.NumOfParams.value:
                    result[pid] = slist.ConfigPtr[i].Value
        return result

    def set_config(self, params: list):
        if self._use_rust:
            for pid, val in params:
                self._rust.set_config(pid, val)
            return
        if not self._dll:
            raise J2534NotFoundError("No J2534 DLL loaded")
        self._ioctl_config(IoctlID.SET_CONFIG, params)


class RawMsg:
    def __init__(self, data):
        self._data = data

    def get_data(self) -> bytes:
        return bytes(self._data) if isinstance(self._data, (bytes, bytearray, list)) else self._data

    def __bytes__(self) -> bytes:
        return self.get_data()
