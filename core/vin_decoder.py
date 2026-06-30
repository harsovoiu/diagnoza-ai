class VINDecoder:
    PRODUCATORI = {
        "WBA": "BMW AG", "WBS": "BMW M GmbH", "WBY": "BMW i",
        "WDA": "Mercedes-Benz", "WDB": "Mercedes-Benz", "WDC": "Mercedes-Benz",
        "WDD": "Mercedes-Benz", "WDF": "Mercedes-Benz",
        "WMW": "MINI", "W0L": "Opel", "WV1": "VW",
        "X4": "BMW (USA)", "5UX": "BMW (USA)",
        "4JG": "Mercedes-Benz (USA)",
    }

    TIPURI_COMBUSTIBIL = {
        0: "Benzină", 1: "Diesel", 2: "GPL", 3: "Metan",
        4: "Hibrid", 5: "Electric", 6: "Hidrogen",
    }

    @staticmethod
    def decodeaza(vin: str) -> dict:
        vin = vin.upper().strip()
        if len(vin) < 11:
            return {"error": "VIN prea scurt", "vin": vin}

        producator_prefix = vin[:3]
        producator = "Necunoscut"
        for prefix, nume in VINDecoder.PRODUCATORI.items():
            if producator_prefix.startswith(prefix):
                producator = nume
                break

        an_str = VINDecoder._decodifica_an(vin[9]) if len(vin) >= 10 else "?"
        result = {
            "vin": vin,
            "producator": producator,
            "tara": VINDecoder._decodifica_tara(vin[0]),
            "an_model": an_str,
            "fabrica": vin[10] if len(vin) >= 11 else "?",
            "seria": vin[4:8] if len(vin) >= 8 else "?",
        }

        if len(vin) >= 8:
            result["descriere"] = VINDecoder._descrie_seria(vin[4:8], producator)

        if len(vin) >= 10:
            try:
                result["decade"] = an_str[:3] + "0" if len(an_str) >= 4 else an_str
            except (ValueError, IndexError):
                result["decade"] = an_str

        return result

    @staticmethod
    def _decodifica_tara(c: str) -> str:
        map = {
            "W": "Germania", "X": "Olanda", "Y": "Suedia",
            "Z": "Italia", "1": "SUA", "2": "Canada",
            "3": "Mexic", "J": "Japonia", "K": "Coreea",
            "L": "China", "V": "Austria", "S": "Anglia",
        }
        return map.get(c, "Necunoscută")

    @staticmethod
    def _decodifica_an(c: str, current_model_year: str = None) -> str:
        base = {
            "A": 0, "B": 1, "C": 2, "D": 3, "E": 4, "F": 5, "G": 6, "H": 7,
            "J": 8, "K": 9, "L": 10, "M": 11, "N": 12, "P": 13, "R": 14,
            "S": 15, "T": 16, "V": 17, "W": 18, "X": 19, "Y": 20,
            "1": 21, "2": 22, "3": 23, "4": 24, "5": 25, "6": 26, "7": 27, "8": 28, "9": 29,
        }
        c = c.upper()
        if c == "0":
            return "2000"
        if c not in base:
            return "?"
        val = base[c]
        candidates = [1980 + val, 2010 + val, 2040 + val]
        if current_model_year:
            try:
                cy = int(current_model_year[:4])
                best = min(candidates, key=lambda x: abs(x - cy))
                return str(best)
            except (ValueError, TypeError):
                pass
        return str(candidates[0])

    @staticmethod
    def _descrie_seria(seria: str, producator: str) -> str:
        if "BMW" in producator:
            map = {
                "E46": "3 Series E46 (1998-2005)",
                "E90": "3 Series E90 (2005-2012)",
                "F30": "3 Series F30 (2012-2019)",
                "G20": "3 Series G20 (2019-)",
                "E60": "5 Series E60 (2003-2010)",
                "F10": "5 Series F10 (2010-2017)",
                "G30": "5 Series G30 (2017-)",
                "E70": "X5 E70 (2006-2013)",
                "F15": "X5 F15 (2013-2018)",
                "G05": "X5 G05 (2018-)",
                "E65": "7 Series E65 (2001-2008)",
                "F01": "7 Series F01 (2008-2015)",
                "G11": "7 Series G11 (2015-2022)",
                "F20": "1 Series F20 (2011-2019)",
                "F22": "2 Series F22 (2014-)",
            }
            for k, v in map.items():
                if seria.startswith(k[:3]) or k.startswith(seria):
                    return v
            return f"BMW Series {seria}"
        if "Mercedes" in producator:
            map = {
                "W203": "C-Class W203 (2000-2007)",
                "W204": "C-Class W204 (2007-2014)",
                "W205": "C-Class W205 (2014-2021)",
                "W206": "C-Class W206 (2021-)",
                "W210": "E-Class W210 (1995-2002)",
                "W211": "E-Class W211 (2002-2009)",
                "W212": "E-Class W212 (2009-2016)",
                "W213": "E-Class W213 (2016-2023)",
                "W214": "E-Class W214 (2023-)",
                "W220": "S-Class W220 (1998-2005)",
                "W221": "S-Class W221 (2005-2013)",
                "W222": "S-Class W222 (2013-2020)",
                "W223": "S-Class W223 (2020-)",
            }
            for k, v in map.items():
                if seria.startswith(k[:4]) or k.startswith(seria):
                    return v
            return f"Mercedes Series {seria}"
        return f"Cod serie: {seria}"

    @staticmethod
    def _detect_model_from_vin(vin: str, marca: str) -> str:
        vin_u = vin.upper()
        if marca == "BMW":
            pos4 = vin_u[3] if len(vin_u) >= 4 else ""
            pos10 = vin_u[9] if len(vin_u) >= 10 else ""
            yr = VINDecoder._an_din_char(pos10)
            pos4_yr = (pos4, yr)
            exact_map = {
                ("A", 1998): "3 Series (E46)", ("A", 1999): "3 Series (E46)",
                ("A", 2000): "3 Series (E46)", ("A", 2001): "3 Series (E46)",
                ("A", 2002): "3 Series (E46)", ("A", 2003): "3 Series (E46)",
                ("A", 2004): "3 Series (E46)", ("A", 2005): "3 Series (E90)",
                ("P", 2005): "3 Series (E90)", ("P", 2006): "3 Series (E90)",
                ("P", 2007): "3 Series (E90)", ("P", 2008): "3 Series (E90)",
                ("P", 2009): "3 Series (E90)", ("P", 2010): "3 Series (E90)",
                ("P", 2011): "3 Series (F30)", ("P", 2012): "3 Series (F30)",
                ("P", 2013): "3 Series (F30)", ("P", 2014): "3 Series (F30)",
                ("P", 2016): "3 Series (F30)", ("P", 2017): "3 Series (F30)",
                ("P", 2018): "3 Series (G20)",
                ("A", 2011): "1 Series (F20)", ("A", 2012): "1 Series (F20)",
                ("A", 2013): "1 Series (F20)", ("A", 2014): "1 Series (F20)",
                ("A", 2015): "1 Series (F20)", ("A", 2016): "1 Series (F20)",
                ("K", 2017): "1 Series (F40)", ("K", 2018): "1 Series (F40)",
                ("K", 2019): "1 Series (F40)", ("K", 2020): "1 Series (F40)",
                ("B", 2003): "5 Series (E60)", ("B", 2004): "5 Series (E60)",
                ("B", 2005): "5 Series (E60)", ("B", 2006): "5 Series (E60)",
                ("B", 2007): "5 Series (E60)", ("B", 2008): "5 Series (E60)",
                ("B", 2009): "5 Series (F10)", ("B", 2010): "5 Series (F10)",
                ("B", 2011): "5 Series (F10)", ("B", 2012): "5 Series (F10)",
                ("B", 2013): "5 Series (F10)", ("B", 2014): "5 Series (F10)",
                ("B", 2015): "5 Series (F10)", ("B", 2016): "5 Series (G30)",
                ("B", 2017): "5 Series (G30)", ("B", 2018): "5 Series (G30)",
                ("L", 2008): "5 Series (F10)", ("L", 2009): "5 Series (F10)",
                ("L", 2010): "5 Series (F10)", ("L", 2011): "5 Series (F10)",
                ("L", 2012): "5 Series (F10)", ("L", 2013): "5 Series (F10)",
                ("L", 2014): "5 Series (F10)", ("L", 2015): "5 Series (F10)",
                ("L", 2016): "5 Series (G30)", ("L", 2017): "5 Series (G30)",
                ("L", 2018): "5 Series (G30)",
                ("D", 2001): "7 Series (E65)", ("D", 2002): "7 Series (E65)",
                ("D", 2003): "7 Series (E65)", ("D", 2004): "7 Series (E65)",
                ("D", 2005): "7 Series (E65)", ("D", 2006): "7 Series (E65)",
                ("D", 2007): "7 Series (E65)", ("D", 2008): "7 Series (F01)",
                ("D", 2009): "7 Series (F01)", ("D", 2010): "7 Series (F01)",
                ("D", 2011): "7 Series (F01)", ("D", 2012): "7 Series (F01)",
                ("D", 2013): "7 Series (F01)", ("D", 2014): "7 Series (F01)",
                ("N", 2015): "7 Series (G11)", ("N", 2016): "7 Series (G11)",
                ("N", 2017): "7 Series (G11)", ("N", 2018): "7 Series (G11)",
                ("F", 2006): "X5 (E70)", ("F", 2007): "X5 (E70)",
                ("F", 2008): "X5 (E70)", ("F", 2009): "X5 (E70)",
                ("F", 2010): "X5 (E70)", ("F", 2011): "X5 (E70)",
                ("F", 2012): "X5 (E70)", ("F", 2013): "X5 (F15)",
                ("F", 2014): "X5 (F15)", ("F", 2015): "X5 (F15)",
                ("F", 2017): "X5 (F15)", ("F", 2018): "X5 (G05)",
                ("E", 2004): "X3 (E83)", ("E", 2005): "X3 (E83)",
                ("E", 2006): "X3 (E83)", ("E", 2007): "X3 (E83)",
                ("E", 2008): "X3 (E83)", ("E", 2009): "X3 (E83)",
                ("E", 2010): "X3 (F25)", ("E", 2011): "X3 (F25)",
                ("E", 2012): "X3 (F25)", ("E", 2013): "X3 (F25)",
                ("E", 2014): "X3 (F25)", ("E", 2015): "X3 (F25)",
                ("E", 2016): "X3 (F25)", ("E", 2017): "X3 (G01)",
                ("G", 2017): "X3 (G01)", ("G", 2018): "X3 (G01)",
                ("C", 2003): "6 Series (E63)", ("C", 2004): "6 Series (E63)",
                ("C", 2005): "6 Series (E63)", ("C", 2006): "6 Series (E63)",
                ("C", 2007): "6 Series (E63)", ("C", 2008): "6 Series (E63)",
                ("C", 2009): "6 Series (E63)",
                ("M", 2010): "6 Series (F12)", ("M", 2011): "6 Series (F12)",
                ("M", 2012): "6 Series (F12)", ("M", 2013): "6 Series (F12)",
                ("M", 2014): "6 Series (F12)", ("M", 2015): "6 Series (F12)",
                ("M", 2016): "6 Series (F12)", ("M", 2017): "6 Series (F12)",
                ("E", 2007): "X6 (E71)", ("E", 2008): "X6 (E71)",
                ("H", 2014): "X4 (F26)", ("H", 2015): "X4 (F26)",
                ("H", 2016): "X4 (F26)", ("H", 2017): "X4 (F26)",
            }
            if pos4_yr in exact_map:
                return exact_map[pos4_yr]
            series_map = {
                "A": "1 Series", "K": "1 Series",
                "P": "3 Series", "B": "5 Series", "L": "5 Series",
                "C": "6 Series", "M": "6 Series",
                "D": "7 Series", "N": "7 Series",
                "F": "X5 / X6",
                "E": "X3 / X Series", "G": "X3 / X Series",
                "H": "X Series",
                "S": "Z Series",
                "J": "i Series",
            }
            if pos4 in series_map:
                return series_map[pos4]
            return f"Model {vin_u[3:7]}"
        elif marca == "MERCEDES":
            plat = vin_u[3:6] if len(vin_u) >= 6 else ""
            platform_map = {
                "168": "A-Class (W168)", "169": "A-Class (W169)",
                "176": "A-Class (W176)", "177": "A-Class (W177)",
                "245": "B-Class (W245)", "246": "B-Class (W246)", "247": "B-Class (W247)",
                "202": "C-Class (W202)", "203": "C-Class (W203)",
                "204": "C-Class / GLK / C-Coupe (W204/C204/X204)",
                "205": "C-Class (W205)", "206": "C-Class (W206)",
                "117": "CLA (C117)", "118": "CLA (C118)",
                "219": "CLS (C219)", "218": "CLS (C218)", "257": "CLS (C257)",
                "210": "E-Class (W210)", "211": "E-Class (W211)",
                "212": "E-Class (W212)", "213": "E-Class (W213)", "214": "E-Class (W214)",
                "207": "E-Class Coupe/Cabrio (C207/A207)",
                "238": "E-Class Coupe (C238)",
                "140": "S-Class (W140)", "220": "S-Class (W220)",
                "221": "S-Class (W221)", "222": "S-Class (W222)", "223": "S-Class (W223)",
                "215": "S-Class Coupe (C215)", "216": "S-Class Coupe (C216)",
                "217": "S-Class Coupe (C217)",
                "460": "G-Class (W460)", "461": "G-Class (W461)",
                "463": "G-Class (W463)", "464": "G-Class (W464)", "465": "G-Class (W465)",
                "156": "GLA (X156)", "174": "GLA (H247)",
                "253": "GLC (X253)", "254": "GLC (X254)",
                "163": "ML (W163)", "164": "ML / GL (W164/X164)",
                "166": "ML / GL / GLE / GLS (W166/X166)",
                "167": "GLE / GLS (W167/X167)",
                "251": "R-Class (W251)",
                "129": "SL (R129)", "230": "SL (R230)",
                "231": "SL (R231)", "232": "SL (R232)",
                "170": "SLK (R170)", "171": "SLK (R171)",
                "172": "SLK (R172)", "174": "SLC (R174)",
                "199": "SLR (C199)", "197": "SLS (C197)",
                "190": "AMG GT (C190)", "192": "AMG GT (R192)",
                "295": "EQS (V295)", "296": "EQS SUV (X296)",
                "297": "EQE (V297)", "294": "EQE SUV (X294)",
                "243": "EQA (H243)", "420": "EQB (X243)",
                "293": "EQC (N293)", "290": "EQV",
                "447": "V-Class (W447)", "448": "V-Class (W448)",
                "906": "Sprinter (W906)", "907": "Sprinter (W907)",
            }
            if plat in platform_map:
                return platform_map[plat]
            if len(plat) >= 3:
                return f"Platform {plat}"
            return plat
        return ""

    @staticmethod
    def _an_din_char(c: str) -> int:
        if not c or c == " ":
            return 0
        cu = c.upper()
        if cu.isdigit():
            return 2000 + int(cu)
        an_map = {
            "A": 2010, "B": 2011, "C": 2012, "D": 2013, "E": 2014,
            "F": 2015, "G": 2016, "H": 2017, "J": 2018, "K": 2019,
            "L": 2020, "M": 2021, "N": 2022, "P": 2023, "R": 2024,
            "S": 2025, "T": 2026, "V": 2027, "W": 2028, "X": 2029,
            "Y": 2030,
        }
        return an_map.get(cu, 0)

    @staticmethod
    def auto_detect_from_vin(vin: str) -> dict:
        decoded = VINDecoder.decodeaza(vin)
        if "error" in decoded:
            return decoded
        producator = decoded.get("producator", "")
        if "BMW" in producator:
            marca = "BMW"
        elif "Mercedes" in producator:
            marca = "MERCEDES"
        else:
            return {"status": "error", "message": f"Unsupported: {producator}"}
        model = VINDecoder._detect_model_from_vin(vin, marca)
        return {
            "status": "success",
            "vin": vin.upper(),
            "marca": marca,
            "model": model,
            "producator": producator,
            "an": decoded.get("an_model", "?"),
        }
