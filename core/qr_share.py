import os, json, base64, io
from typing import Optional

try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
    HAS_QR = True
except ImportError:
    HAS_QR = False

class DtcQrShare:
    _QR_DIR = None

    @classmethod
    def _get_dir(cls):
        if cls._QR_DIR is None:
            cls._QR_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports", "qr")
            os.makedirs(cls._QR_DIR, exist_ok=True)
        return cls._QR_DIR

    @classmethod
    def generate(cls, vin: str, marca: str, dtcs: list, model: str = "", year: str = "") -> Optional[str]:
        if not HAS_QR:
            return None
        data = {
            "vin": vin,
            "brand": marca,
            "model": model,
            "year": year,
            "dtcs": [{"code": d["code"] if isinstance(d, dict) else str(d)} for d in dtcs],
            "tool": "AI Diag 2.0",
        }
        payload = json.dumps(data, indent=2)
        qr = qrcode.QRCode(box_size=6, border=2)
        qr.add_data(payload)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#0d1117", back_color="#f0f0f0")
        out_dir = cls._get_dir()
        fname = f"qr_dtc_{vin[:8]}_{len(dtcs)}codes.png"
        fpath = os.path.join(out_dir, fname)
        img.save(fpath)
        # Also save JSON sidecar
        json_path = fpath.replace(".png", ".json")
        with open(json_path, "w", encoding="utf-8") as f:
            f.write(payload)
        return fpath

    @classmethod
    def generate_base64(cls, vin: str, marca: str, dtcs: list) -> Optional[str]:
        if not HAS_QR:
            return None
        data = {"vin": vin, "brand": marca, "dtcs": [{"code": d["code"] if isinstance(d, dict) else str(d)} for d in dtcs]}
        payload = json.dumps(data)
        qr = qrcode.QRCode(box_size=6, border=2)
        qr.add_data(payload)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#0d1117", back_color="#f0f0f0")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode()

    @classmethod
    def generate_svg(cls, vin: str, marca: str, dtcs: list) -> Optional[str]:
        """Generate inline SVG QR data URI for HTML display"""
        b64 = cls.generate_base64(vin, marca, dtcs)
        if b64:
            return f"data:image/png;base64,{b64}"
        return None
