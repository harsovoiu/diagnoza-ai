import os, re, subprocess, tempfile, threading
from typing import Optional, Callable

try:
    import cv2
    from pyzbar import pyzbar
    HAS_CAM = True
except ImportError:
    HAS_CAM = False

class VinBarcodeScanner:
    def __init__(self):
        self._running = False
        self._thread = None
        self._callback = None
        self._last_vin = ""

    def scan_from_image(self, image_path: str) -> Optional[str]:
        if not HAS_CAM:
            return None
        try:
            img = cv2.imread(image_path)
            if img is None:
                return None
            barcodes = pyzbar.decode(img)
            for b in barcodes:
                data = b.data.decode("utf-8").strip()
                if self._is_valid_vin(data):
                    self._last_vin = data
                    return data
        except Exception:
            return None
        return None

    def scan_from_camera(self, callback: Callable[[str], None], camera_id: int = 0):
        if not HAS_CAM:
            callback("")
            return
        if self._running:
            return
        self._callback = callback
        self._running = True
        self._thread = threading.Thread(target=self._camera_loop, args=(camera_id,), daemon=True)
        self._thread.start()

    def _camera_loop(self, camera_id: int):
        cap = cv2.VideoCapture(camera_id)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        while self._running:
            ret, frame = cap.read()
            if not ret:
                break
            barcodes = pyzbar.decode(frame)
            for b in barcodes:
                data = b.data.decode("utf-8").strip()
                if self._is_valid_vin(data):
                    self._last_vin = data
                    if self._callback:
                        self._callback(data)
                    self._running = False
                    break
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        cap.release()
        cv2.destroyAllWindows()

    def stop_camera(self):
        self._running = False

    def _is_valid_vin(self, vin: str) -> bool:
        if not vin or len(vin) != 17:
            return False
        if not re.match(r"^[A-HJ-NPR-Z0-9]{17}$", vin.upper()):
            return False
        return True

    def get_last_vin(self) -> str:
        return self._last_vin

    def is_available(self) -> bool:
        return HAS_CAM
