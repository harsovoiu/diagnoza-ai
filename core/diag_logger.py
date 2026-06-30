import os, json, sqlite3, datetime
from typing import Optional

class DiagLogger:
    def __init__(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._db_path = os.path.join(base, "backups", "diagnostics", "session_log.db")
        os.makedirs(os.path.dirname(self._db_path), exist_ok=True)
        self._init_db()
        self._current_session_id = None

    def _init_db(self):
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE,
                timestamp TEXT,
                vin TEXT,
                brand TEXT,
                model TEXT,
                interface TEXT,
                duration_s REAL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS dtc_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                dtc_code TEXT,
                dtc_desc TEXT,
                ecu TEXT,
                timestamp TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS live_data_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp TEXT,
                parameter TEXT,
                value REAL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS freeze_frame_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                dtc_code TEXT,
                parameter TEXT,
                value TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                timestamp TEXT,
                event TEXT,
                details TEXT
            )
        """)
        conn.commit()
        conn.close()

    def start_session(self, vin: str, brand: str, model: str = "", interface: str = "") -> str:
        session_id = f"SES-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}-{vin[:6] if vin else 'UNKN'}"
        self._current_session_id = session_id
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("INSERT INTO sessions (session_id, timestamp, vin, brand, model, interface, duration_s) VALUES (?,?,?,?,?,?,0)",
                  (session_id, datetime.datetime.now().isoformat(), vin, brand, model, interface))
        conn.commit()
        conn.close()
        return session_id

    def end_session(self):
        if not self._current_session_id:
            return
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("UPDATE sessions SET duration_s = ? WHERE session_id = ?",
                  (self._get_session_duration(), self._current_session_id))
        conn.commit()
        conn.close()
        self._current_session_id = None

    def _get_session_duration(self) -> float:
        if not self._current_session_id:
            return 0
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("SELECT timestamp FROM sessions WHERE session_id = ?", (self._current_session_id,))
        row = c.fetchone()
        conn.close()
        if row:
            start = datetime.datetime.fromisoformat(row[0])
            return (datetime.datetime.now() - start).total_seconds()
        return 0

    def log_dtc(self, dtc_code: str, dtc_desc: str = "", ecu: str = ""):
        if not self._current_session_id:
            return
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("INSERT INTO dtc_log (session_id, dtc_code, dtc_desc, ecu, timestamp) VALUES (?,?,?,?,?)",
                  (self._current_session_id, dtc_code, dtc_desc, ecu, datetime.datetime.now().isoformat()))
        conn.commit()
        conn.close()

    def log_dtcs(self, dtcs: list):
        for d in dtcs:
            code = d["code"] if isinstance(d, dict) else str(d)
            desc = d.get("desc", "") if isinstance(d, dict) else ""
            ecu = d.get("ecu", "") if isinstance(d, dict) else ""
            self.log_dtc(code, desc, ecu)

    def log_live_data(self, parameter: str, value: float):
        if not self._current_session_id:
            return
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("INSERT INTO live_data_log (session_id, timestamp, parameter, value) VALUES (?,?,?,?)",
                  (self._current_session_id, datetime.datetime.now().isoformat(), parameter, value))
        conn.commit()
        conn.close()

    def log_freeze_frame(self, dtc_code: str, ff_data: dict):
        if not self._current_session_id:
            return
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        for k, v in ff_data.items():
            c.execute("INSERT INTO freeze_frame_log (session_id, dtc_code, parameter, value) VALUES (?,?,?,?)",
                      (self._current_session_id, dtc_code, k, str(v)))
        conn.commit()
        conn.close()

    def log_event(self, event: str, details: str = ""):
        if not self._current_session_id:
            return
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("INSERT INTO events (session_id, timestamp, event, details) VALUES (?,?,?,?)",
                  (self._current_session_id, datetime.datetime.now().isoformat(), event, details))
        conn.commit()
        conn.close()

    def get_sessions(self, limit: int = 50) -> list:
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("SELECT session_id, timestamp, vin, brand, model, duration_s FROM sessions ORDER BY id DESC LIMIT ?", (limit,))
        rows = c.fetchall()
        conn.close()
        return [{"session_id": r[0], "timestamp": r[1], "vin": r[2], "brand": r[3], "model": r[4], "duration_s": r[5]} for r in rows]

    def get_dtcs_for_session(self, session_id: str) -> list:
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("SELECT dtc_code, dtc_desc, ecu, timestamp FROM dtc_log WHERE session_id = ?", (session_id,))
        rows = c.fetchall()
        conn.close()
        return [{"code": r[0], "desc": r[1], "ecu": r[2], "timestamp": r[3]} for r in rows]

    def get_events_for_session(self, session_id: str) -> list:
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("SELECT timestamp, event, details FROM events WHERE session_id = ? ORDER BY id", (session_id,))
        rows = c.fetchall()
        conn.close()
        return [{"timestamp": r[0], "event": r[1], "details": r[2]} for r in rows]

    def search_by_vin(self, vin: str) -> list:
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("SELECT session_id, timestamp, vin, brand, model, duration_s FROM sessions WHERE vin LIKE ? ORDER BY id DESC", (f"%{vin}%",))
        rows = c.fetchall()
        conn.close()
        return [{"session_id": r[0], "timestamp": r[1], "vin": r[2], "brand": r[3], "model": r[4], "duration_s": r[5]} for r in rows]

    def search_by_dtc(self, dtc: str) -> list:
        conn = sqlite3.connect(self._db_path)
        c = conn.cursor()
        c.execute("""
            SELECT s.session_id, s.timestamp, s.vin, s.brand, s.model, d.dtc_code, d.dtc_desc, d.ecu
            FROM sessions s JOIN dtc_log d ON s.session_id = d.session_id
            WHERE d.dtc_code LIKE ? ORDER BY s.id DESC
        """, (f"%{dtc}%",))
        rows = c.fetchall()
        conn.close()
        return [{"session_id": r[0], "timestamp": r[1], "vin": r[2], "brand": r[3], "model": r[4], "dtc": r[5], "desc": r[6], "ecu": r[7]} for r in rows]
