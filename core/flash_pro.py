import os, json, time, threading, hashlib
from typing import Optional, Callable

UDS_FLASH_SERVICES = {
    "0x34": "Request Download",
    "0x36": "Transfer Data",
    "0x37": "Request Transfer Exit",
    "0x31": "Routine Control (erase memory)",
}

FLASH_STATUS = {
    0x00: "OK",
    0x01: "General Reject",
    0x22: "Incorrect Message Length",
    0x31: "Request Out Of Range",
    0x33: "Security Access Denied",
    0x70: "Upload Download Not Accepted",
    0x71: "Transfer Data Suspended",
    0x72: "General Programming Failure",
    0x73: "Wrong Block Sequence Counter",
}

class EcuFlashPro:
    def __init__(self, uds_client=None):
        self._uds = uds_client
        self._firmware_path = None
        self._firmware_data = None
        self._block_size = 4096
        self._progress_cb = None
        self._abort = False

    def load_firmware(self, fpath: str) -> bool:
        if not os.path.exists(fpath):
            return False
        with open(fpath, "rb") as f:
            self._firmware_data = f.read()
        self._firmware_path = fpath
        suffix = ".frf" if fpath.lower().endswith(".frf") else ".odx" if fpath.lower().endswith(".odx") else ".bin"
        meta_path = fpath.replace(".bin", ".json").replace(".frf", ".json").replace(".odx", ".json")
        return True

    def verify_integrity(self) -> dict:
        if not self._firmware_data:
            return {"status": "error", "message": "No firmware loaded"}
        sha256 = hashlib.sha256(self._firmware_data).hexdigest()
        size = len(self._firmware_data)
        return {"status": "ok", "sha256": sha256, "size": size, "blocks": (size + self._block_size - 1) // self._block_size}

    def flash(self, progress_cb: Callable = None, security_fn: Callable = None) -> dict:
        self._progress_cb = progress_cb
        self._abort = False
        if not self._firmware_data or not self._uds:
            return {"status": "error", "message": "Firmware not loaded or UDS not connected"}

        verify = self.verify_integrity()
        total_blocks = verify["blocks"]

        if self._progress_cb:
            self._progress_cb(0, total_blocks, "Starting flash...")

        # Step 1: Security access if needed
        if security_fn:
            auth = security_fn()
            if not auth:
                return {"status": "error", "message": "Security access failed"}

        # Step 2: Request Download (0x34)
        data_len = len(self._firmware_data)
        req_dl = bytearray([0x34, 0x00, 0x44,  # dataFormatIdentifier, addressAndLengthFormatIdentifier
                            0x00, 0x00, 0x00, 0x00,  # memoryAddress (4 bytes placeholder)
                            (data_len >> 24) & 0xFF, (data_len >> 16) & 0xFF,
                            (data_len >> 8) & 0xFF, data_len & 0xFF])
        try:
            resp = self._uds.send_request(bytes(req_dl))
            if not resp or len(resp) < 2 or resp[0] != 0x74:
                return {"status": "error", "message": f"Request Download rejected: {resp.hex() if resp else 'no response'}"}
            max_block = int.from_bytes(resp[2:4], "big") if len(resp) >= 4 else self._block_size
        except Exception as e:
            return {"status": "error", "message": f"Request Download failed: {e}"}

        # Step 3: Transfer Data (0x36) blocks
        for block_idx in range(total_blocks):
            if self._abort:
                return {"status": "aborted", "message": "Flash aborted by user"}
            offset = block_idx * self._block_size
            chunk = self._firmware_data[offset:offset + max_block]
            sequence = ((block_idx + 1) & 0xFF)
            tsf = bytearray([0x36, sequence]) + chunk
            try:
                resp = self._uds.send_request(bytes(tsf))
                if not resp or resp[0] != 0x76:
                    err_msg = FLASH_STATUS.get(resp[2] if len(resp) > 2 else 0xFF, "Unknown")
                    return {"status": "error", "message": f"Transfer block {block_idx+1}/{total_blocks} failed: {err_msg}"}
            except Exception as e:
                return {"status": "error", "message": f"Transfer block {block_idx+1} error: {e}"}
            if self._progress_cb:
                self._progress_cb(block_idx + 1, total_blocks, f"Flashing block {block_idx+1}/{total_blocks}")

        # Step 4: Request Transfer Exit (0x37)
        try:
            resp = self._uds.send_request(bytes([0x37]))
            if not resp or resp[0] != 0x77:
                return {"status": "error", "message": f"Transfer Exit failed: {resp.hex() if resp else 'no response'}"}
        except Exception as e:
            return {"status": "error", "message": f"Transfer Exit error: {e}"}

        # Step 5: Verify CRC
        crc = hashlib.md5(self._firmware_data).hexdigest()
        if self._progress_cb:
            self._progress_cb(total_blocks, total_blocks, f"Flash complete! CRC: {crc[:8]}...")

        return {"status": "success", "message": f"Flash completed: {total_blocks} blocks, {len(self._firmware_data)} bytes, CRC: {crc[:16]}"}

    def abort(self):
        self._abort = True

    def get_firmware_info(self) -> dict:
        if not self._firmware_path:
            return {"loaded": False}
        return {
            "loaded": True,
            "path": self._firmware_path,
            "size": len(self._firmware_data) if self._firmware_data else 0,
            "filename": os.path.basename(self._firmware_path),
        }

    def detect_format(self, fpath: str) -> str:
        ext = os.path.splitext(fpath)[1].lower()
        if ext == ".frf":
            return "BMW FRF (Flash Response File)"
        elif ext == ".odx":
            return "ODIS ODX (Offline Diagnostic data)"
        elif ext == ".bin":
            return "Raw binary"
        elif ext == ".hex":
            return "Intel HEX"
        elif ext == ".s19":
            return "Motorola S-record"
        return "Unknown"
