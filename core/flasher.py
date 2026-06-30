import time, struct
from typing import Optional

class ECUFlash:
    def __init__(self, uds_client):
        self._uds = uds_client
        self._block_size = 0x100
        self._memory_size = 0
        self._addr = 0x80000000
        self._session = None

    def start_flash(self, data_len: int, addr: int = 0x80000000, fmt: int = 0x00) -> bool:
        self._uds.open_session(0x02)
        self._uds._setup_filters()
        req = bytes([0x34, fmt]) + struct.pack(">I", addr)[-3:] + struct.pack(">I", data_len)[-3:]
        resp = self._uds.send_raw(req)
        if not resp or resp[0] != 0x74:
            return False
        max_block = (resp[2] << 8) | resp[3] if len(resp) >= 4 else self._block_size
        self._block_size = min(max_block, 0x1000)
        self._memory_size = data_len
        self._addr = addr
        return True

    def upload_block(self, data: bytes, seq: int) -> Optional[bytes]:
        hdr = bytes([0x36, seq & 0xFF])
        pkt = hdr + data[:self._block_size]
        resp = self._uds.send_raw(pkt)
        return resp

    def transfer_data(self, data: bytes, seq: int) -> bool:
        resp = self.upload_block(data, seq)
        return resp is not None and resp[0] == 0x76

    def request_exit(self, final_data: bytes = b"") -> bool:
        req = bytes([0x37]) + final_data
        resp = self._uds.send_raw(req)
        ok = resp is not None and resp[0] == 0x77
        self._uds.close_session()
        return ok

    def flash_complete(self, data: bytes, progress_cb=None) -> bool:
        if not self.start_flash(len(data), self._addr):
            return False
        seq = 1
        pos = 0
        total_blocks = (len(data) + self._block_size - 1) // self._block_size
        while pos < len(data):
            chunk = data[pos:pos + self._block_size]
            if not self.transfer_data(chunk, seq):
                return False
            pos += len(chunk)
            seq = (seq + 1) & 0xFF
            if progress_cb:
                progress_cb(pos, len(data), seq, total_blocks)
        time.sleep(0.1)
        return self.request_exit()

    def read_memory(self, addr: int, size: int) -> Optional[bytes]:
        self._uds.open_session(0x02)
        self._uds._setup_filters()
        result = bytearray()
        remaining = size
        pos = addr
        while remaining > 0:
            chunk_size = min(remaining, self._block_size)
            req = bytes([0x23, 0x44]) + struct.pack(">I", pos)[-3:] + struct.pack(">I", chunk_size)[-3:]
            resp = self._uds.send_raw(req)
            if not resp or resp[0] != 0x63:
                return None
            data = resp[4:] if len(resp) > 4 else resp[1:]
            result.extend(data)
            pos += len(data)
            remaining -= len(data)
        return bytes(result)

    @staticmethod
    def verify_crc32(data: bytes, expected: int) -> bool:
        import binascii
        return binascii.crc32(data) & 0xFFFFFFFF == expected
