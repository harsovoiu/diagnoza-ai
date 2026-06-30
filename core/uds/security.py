class SecurityAlgorithms:
    @staticmethod
    def bmw_e_series(seed: bytes) -> bytes:
        if len(seed) < 2:
            return bytes([0x00, 0x00])
        seed_int = (seed[0] << 8) | seed[1]
        key_int = ((seed_int << 3) | (seed_int >> 13)) ^ 0xAA55
        key_int &= 0xFFFF
        return bytes([key_int >> 8, key_int & 0xFF])

    @staticmethod
    def bmw_f_series(seed: bytes) -> bytes:
        if len(seed) < 4:
            return bytes([0x00] * 4)
        dword = (seed[0] << 24) | (seed[1] << 16) | (seed[2] << 8) | seed[3]
        k1 = (dword ^ 0x5A7D4E3F) + 0x12345678
        k2 = ((dword >> 4) | (dword << 28)) ^ 0xAA55BB66
        key = (k1 & 0xFFFFFFFF) ^ (k2 & 0xFFFFFFFF)
        return bytes([
            (key >> 24) & 0xFF, (key >> 16) & 0xFF,
            (key >> 8) & 0xFF, key & 0xFF
        ])

    @staticmethod
    def bmw_g_series(seed: bytes) -> bytes:
        return SecurityAlgorithms.bmw_f_series(seed)

    @staticmethod
    def mercedes_w204(seed: bytes) -> bytes:
        if len(seed) < 2:
            return bytes([0x00, 0x00])
        seed_int = (seed[0] << 8) | seed[1]
        key_int = (seed_int * 0x313F) ^ 0xBEEF
        key_int &= 0xFFFF
        return bytes([key_int >> 8, key_int & 0xFF])

    @staticmethod
    def mercedes_w205(seed: bytes) -> bytes:
        if len(seed) < 4:
            return bytes([0x00] * 4)
        dword = (seed[0] << 24) | (seed[1] << 16) | (seed[2] << 8) | seed[3]
        key = (dword ^ 0xA5A5A5A5) + 0x5A5A5A5A
        key &= 0xFFFFFFFF
        return bytes([
            (key >> 24) & 0xFF, (key >> 16) & 0xFF,
            (key >> 8) & 0xFF, key & 0xFF
        ])

    @staticmethod
    def get_for_vehicle(marca: str, generatie: str = "E"):
        marca = marca.upper()
        if marca == "BMW":
            if generatie.upper() in ("E", "E-SERIES", "E90", "E60", "E87", "E46"):
                return SecurityAlgorithms.bmw_e_series
            elif generatie.upper() in ("F", "F-SERIES", "F10", "F30", "F20"):
                return SecurityAlgorithms.bmw_f_series
            elif generatie.upper() in ("G", "G-SERIES", "G30", "G20"):
                return SecurityAlgorithms.bmw_g_series
            return SecurityAlgorithms.bmw_f_series
        elif marca == "MERCEDES":
            if generatie.upper() in ("W204", "W203", "W211"):
                return SecurityAlgorithms.mercedes_w204
            elif generatie.upper() in ("W205", "W213", "W222"):
                return SecurityAlgorithms.mercedes_w205
            return SecurityAlgorithms.mercedes_w204
        return SecurityAlgorithms.bmw_e_series
