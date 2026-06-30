import hashlib, random
from typing import Optional, Tuple

ALGORITHMS = {
    0x01: "BMW DME 2000",
    0x02: "BMW CAS3+",
    0x03: "BMW FRM",
    0x11: "Mercedes EIS 2008",
    0x12: "Mercedes XENTRY",
    0x21: "GM / Opel",
    0x31: "VAG CP4",
}

def generate_seed(algo_id: int) -> Tuple[int, bytes]:
    seed = random.randbytes(4)
    return algo_id, seed

def solve_key(algo_id: int, seed: bytes, vin: str = "") -> Optional[bytes]:
    if algo_id == 0x01:
        v = int.from_bytes(seed, "little")
        v = ((v ^ 0x5A5A5A5A) + 0x3C3C3C3C) & 0xFFFFFFFF
        v = (v << 3 | v >> 29) & 0xFFFFFFFF
        return v.to_bytes(4, "little")

    elif algo_id == 0x02:
        v = int.from_bytes(seed, "little")
        key = 0
        for i in range(32):
            bit = (v >> i) & 1
            key |= (bit ^ (i & 1)) << i
        key = (key ^ 0xA5A5A5A5) & 0xFFFFFFFF
        return key.to_bytes(4, "little")

    elif algo_id == 0x03:
        h = hashlib.sha256(seed + vin.encode()).digest()[:4]
        return h

    elif algo_id == 0x11:
        v = int.from_bytes(seed, "little")
        key = ((v >> 16) | (v << 16)) & 0xFFFFFFFF
        key ^= 0x1A2B3C4D
        return key.to_bytes(4, "little")

    elif algo_id == 0x12:
        h = hashlib.sha1(seed + b"\xDE\xAD\xBE\xEF").digest()[:4]
        return h

    elif algo_id == 0x21:
        v = int.from_bytes(seed, "little")
        key = (~v ^ 0x12345678) & 0xFFFFFFFF
        return key.to_bytes(4, "little")

    elif algo_id == 0x31:
        v = int.from_bytes(seed, "little")
        key = 0
        for i in range(4):
            b = (v >> (i * 8)) & 0xFF
            b = ((b << 4) | (b >> 4)) & 0xFF
            key |= b << (i * 8)
        return key.to_bytes(4, "little")

    return None

def security_access(uds, algo_id: int, vin: str = "") -> bool:
    seed = uds.security_seed(algo_id)
    if not seed:
        return False
    key = solve_key(algo_id, seed, vin)
    if not key:
        return False
    return uds.security_key(key)

def routine_control(uds, routine_id: int, data: bytes = b"") -> bool:
    rq = bytes([0x31, 0x01]) + struct.pack(">H", routine_id) + data
    resp = uds.send_raw(rq)
    return resp is not None and resp[0] == 0x71
