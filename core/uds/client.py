import struct
import time
from typing import Optional
from core.j2534.api import J2534API, J2534Error
from core.j2534.constants import ProtocolID, TxFlags, RxStatus, FilterType, IoctlID
from core.uds.services import (
    UDSServices, DiagnosticSession, DTCFormat,
    RoutineControlType, SecurityAccessType,
    NegativeResponseCode, NEGATIVE_RESPONSE_MESSAGES
)

ISO_TP_SF_MAX = 6
ISO_TP_FF = 0x10
ISO_TP_CF = 0x20
ISO_TP_FC = 0x30

FC_CTS = 0x30
FC_WAIT = 0x31
FC_OVFLW = 0x32


class UDSTimeoutError(Exception):
    pass


class UDSNegativeResponseError(Exception):
    def __init__(self, nrc: int, service_id: int = None):
        self.nrc = nrc
        self.service_id = service_id
        msg = NEGATIVE_RESPONSE_MESSAGES.get(nrc, f"Unknown NRC 0x{nrc:02X}")
        super().__init__(f"UDS NRC 0x{nrc:02X}: {msg}")


class UDSClient:
    CAN_ID_REQUEST = 0x7E0
    CAN_ID_RESPONSE = 0x7E8
    CAN_ID_FUNC_REQ = 0x7DF
    P2_TIMEOUT = 1500
    P3_TIMEOUT = 5000

    def __init__(self, j2534: J2534API, tx_id: int = None, rx_id: int = None):
        self._j2534 = j2534
        self._tx_id = tx_id or self.CAN_ID_REQUEST
        self._rx_id = rx_id or self.CAN_ID_RESPONSE
        self._p2_timeout = self.P2_TIMEOUT
        self._sess_open = False
        self._filter_id = None
        self._bs = 0
        self._stmin = 0

    @property
    def is_connected(self) -> bool:
        return self._j2534.is_loaded and self._sess_open

    def open_session(self, session_type: int = DiagnosticSession.EXTENDED):
        self._setup_filters()
        resp = self._send_request([UDSServices.DIAGNOSTIC_SESSION_CONTROL, session_type])
        self._sess_open = True
        return resp

    def close_session(self):
        if self._filter_id:
            try:
                self._j2534.stop_msg_filter(self._filter_id)
            except Exception:
                pass
        self._sess_open = False

    def _setup_filters(self):
        can_tx = self._tx_id.to_bytes(4, 'little')
        can_rx = self._rx_id.to_bytes(4, 'little')
        mask = (0xFFFFFFFF).to_bytes(4, 'little')
        self._filter_id = self._j2534.start_msg_filter(
            FilterType.FLOW_CONTROL_FILTER, mask, can_rx, can_tx
        )

    def set_config(self, bs: int = 0, stmin: int = 0):
        self._bs = bs
        self._stmin = stmin
        try:
            self._j2534.set_config([
                (0x0C, bs),
                (0x0D, stmin),
            ])
        except Exception:
            pass

    def tester_present(self):
        try:
            self._send_request([UDSServices.TESTER_PRESENT, 0x00])
        except UDSTimeoutError:
            pass

    def read_dtc(self, dtc_format: int = DTCFormat.ISO15031_6) -> list:
        resp = self._send_request([UDSServices.READ_DTC_INFORMATION, 0x02, dtc_format])
        dtcs = []
        if len(resp) > 2:
            data = resp[3:]
            for i in range(0, len(data), 4):
                if i + 4 <= len(data):
                    dtc_bytes = data[i:i+4]
                    dtc_val = (dtc_bytes[0] << 24) | (dtc_bytes[1] << 16) | (dtc_bytes[2] << 8) | dtc_bytes[3]
                    dtcs.append(dtc_val)
        return dtcs

    def clear_dtc(self):
        return self._send_request([UDSServices.CLEAR_DIAGNOSTIC_INFO, 0x00])

    def read_data_by_id(self, did: int) -> bytes:
        payload = [UDSServices.READ_DATA_BY_IDENTIFIER, (did >> 8) & 0xFF, did & 0xFF]
        resp = self._send_request(payload)
        if len(resp) > 2:
            return bytes(resp[3:])
        return b""

    def write_data_by_id(self, did: int, data: bytes):
        payload = [UDSServices.WRITE_DATA_BY_IDENTIFIER, (did >> 8) & 0xFF, did & 0xFF]
        payload.extend(data)
        self._send_request(payload)

    def security_access(self, access_type: int, data: bytes = None) -> bytes:
        payload = [UDSServices.SECURITY_ACCESS, access_type]
        if data:
            payload.extend(data)
        resp = self._send_request(payload)
        return bytes(resp[2:]) if len(resp) > 2 else b""

    def routine_control(self, rtype: int, rid: int, data: bytes = None) -> bytes:
        payload = [UDSServices.ROUTINE_CONTROL, rtype, (rid >> 8) & 0xFF, rid & 0xFF]
        if data:
            payload.extend(data)
        resp = self._send_request(payload)
        return bytes(resp[3:]) if len(resp) > 3 else b""

    def ecu_reset(self, reset_type: int) -> bytes:
        resp = self._send_request([UDSServices.ECU_RESET, reset_type])
        return bytes(resp[2:]) if len(resp) > 2 else b""

    def read_vin(self) -> str:
        data = self.read_data_by_id(0xF190)
        if not data:
            data = self.read_data_by_id(0x2211)
        if data:
            try:
                return data.decode("utf-8", errors="replace").strip("\x00 ")
            except Exception:
                return data.hex()
        return ""

    def _build_iso_tp_frame(self, data: list) -> bytes:
        payload = bytes(data)
        if len(payload) <= ISO_TP_SF_MAX:
            return bytes([len(payload)]) + payload
        total_len = len(payload)
        frame = bytes([ISO_TP_FF | (total_len >> 8), total_len & 0xFF])
        frame += payload[:ISO_TP_SF_MAX]
        offset = ISO_TP_SF_MAX
        seq = 1
        while offset < total_len:
            chunk = payload[offset:offset + ISO_TP_SF_MAX]
            frame += bytes([ISO_TP_CF | seq]) + chunk
            seq = (seq + 1) % 16
            offset += len(chunk)
        return frame

    def _extract_payload(self, raw_frames: list) -> list:
        if not raw_frames:
            return []
        all_data = bytearray()
        for frame in raw_frames:
            data = frame.get_data() if hasattr(frame, 'get_data') else bytes(frame)
            if len(data) < 4:
                continue
            pdu = data[4:]
            if len(pdu) == 0:
                continue
            pci = pdu[0]
            if pci <= ISO_TP_SF_MAX:
                all_data.extend(pdu[1:1 + pci])
            elif (pci & 0xF0) == ISO_TP_FF:
                total_len = ((pci & 0x0F) << 8) | pdu[1]
                block = pdu[2:2 + ISO_TP_SF_MAX]
                all_data.extend(block)
            elif (pci & 0xF0) == ISO_TP_CF:
                block_len = min(ISO_TP_SF_MAX, len(pdu) - 1)
                all_data.extend(pdu[1:1 + block_len])
        return list(all_data)

    def _send_request(self, payload: list) -> list:
        frame = self._build_iso_tp_frame(payload)
        msg_bytes = bytearray()
        msg_bytes.extend(self._tx_id.to_bytes(4, 'little'))
        msg_bytes.extend(frame)
        self._j2534.write_msg(bytes(msg_bytes), TxFlags.ISO15765_FRAME_PAD)
        raw = self._j2534.read_msgs(timeout=self._p2_timeout)
        if not raw:
            raise UDSTimeoutError("No response from ECU")
        resp_list = self._reassemble_multi_frame(raw)
        if not resp_list:
            raise UDSTimeoutError("Empty response")
        if resp_list[0] == 0x7F:
            nrc = resp_list[2] if len(resp_list) > 2 else 0x10
            raise UDSNegativeResponseError(nrc, resp_list[1] if len(resp_list) > 1 else None)
        return resp_list

    def _reassemble_multi_frame(self, raw_frames: list) -> list:
        all_data = bytearray()
        needs_fc = False
        total_len = 0
        received = 0
        for frame in raw_frames:
            data = frame.get_data() if hasattr(frame, 'get_data') else bytes(frame)
            if len(data) < 4:
                continue
            pdu = data[4:]
            if len(pdu) == 0:
                continue
            pci = pdu[0]
            if pci <= ISO_TP_SF_MAX:
                all_data.extend(pdu[1:1 + pci])
                return list(all_data)
            elif (pci & 0xF0) == ISO_TP_FF:
                total_len = ((pci & 0x0F) << 8) | pdu[1]
                block = pdu[2:2 + ISO_TP_SF_MAX]
                all_data.extend(block)
                received = len(block)
                needs_fc = True
                break
            elif (pci & 0xF0) == ISO_TP_CF:
                block_len = min(ISO_TP_SF_MAX, len(pdu) - 1)
                all_data.extend(pdu[1:1 + block_len])
                received += block_len
            elif (pci & 0xF0) == ISO_TP_FC:
                continue
        if not needs_fc:
            return list(all_data) if all_data else []
        self._send_flow_control(self._bs, self._stmin)
        timeout = self._p2_timeout
        deadline = time.time() + (timeout / 1000.0)
        expected_seq = 1
        while received < total_len and time.time() < deadline:
            more = self._j2534.read_msgs(timeout=min(200, max(50, int((deadline - time.time()) * 1000))))
            got_data = False
            for frame in more:
                data = frame.get_data() if hasattr(frame, 'get_data') else bytes(frame)
                if len(data) < 4:
                    continue
                pdu = data[4:]
                if len(pdu) == 0:
                    continue
                pci = pdu[0]
                if (pci & 0xF0) == ISO_TP_CF:
                    seq = pci & 0x0F
                    block_len = min(ISO_TP_SF_MAX, len(pdu) - 1)
                    all_data.extend(pdu[1:1 + block_len])
                    received += block_len
                    expected_seq = (expected_seq + 1) % 16
                    got_data = True
            if not got_data:
                self._send_flow_control(self._bs, self._stmin)
        return list(all_data[:total_len]) if all_data else []

    def _send_flow_control(self, bs: int = 0, stmin: int = 0):
        fc = bytes([ISO_TP_FC | FC_CTS, bs if bs > 0 else 0, stmin])
        fc_msg = bytearray()
        fc_msg.extend(self._tx_id.to_bytes(4, 'little'))
        fc_msg.extend(fc)
        try:
            self._j2534.write_msg(bytes(fc_msg), TxFlags.ISO15765_FRAME_PAD)
        except Exception:
            pass

    def send_raw(self, payload: bytes) -> bytes:
        tx_flags = TxFlags.ISO15765_FRAME_PAD
        msg_bytes = bytearray()
        msg_bytes.extend(self._tx_id.to_bytes(4, 'little'))
        msg_bytes.extend(payload)
        self._j2534.write_msg(bytes(msg_bytes), tx_flags)
        raw = self._j2534.read_msgs(timeout=self._p2_timeout)
        resp = self._extract_payload(raw)
        return bytes(resp)
