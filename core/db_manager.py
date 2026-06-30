import sqlite3
import os
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base, "backups", "diagnoza_atelier.db")
        self.db_name = db_path
        os.makedirs(os.path.dirname(self.db_name), exist_ok=True)
        self.init_db()

    def init_db(self):
        with sqlite3.connect(self.db_name) as c:
            c.cursor().execute("""
                CREATE TABLE IF NOT EXISTS scanari (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vin TEXT, marca TEXT, model TEXT, an TEXT,
                    coduri_eroare TEXT, solutie_ai TEXT, data_scanare TEXT
                )
            """)
            c.commit()

    def salveaza_scanare(self, vin, marca, model, an, coduri, solutie_dict):
        with sqlite3.connect(self.db_name) as c:
            c.cursor().execute("""
                INSERT INTO scanari (vin, marca, model, an, coduri_eroare, solutie_ai, data_scanare)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (vin, marca, model, an, ",".join(coduri), json.dumps(solutie_dict), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            c.commit()

    def cauta_istoric_vin(self, vin):
        with sqlite3.connect(self.db_name) as c:
            r = c.cursor().execute("SELECT coduri_eroare, solutie_ai, data_scanare FROM scanari WHERE vin = ? ORDER BY id DESC LIMIT 1", (vin,)).fetchone()
            if r:
                return {"coduri": r[0].split(","), "solutie_ai": json.loads(r[1]), "data": r[2]}
            return None
