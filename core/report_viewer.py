import json, os, datetime
from typing import Optional

class ReportViewer:
    def __init__(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._reports_dir = os.path.join(base, "reports")
        self._backup_dir = os.path.join(base, "backups", "reports")
        os.makedirs(self._reports_dir, exist_ok=True)
        os.makedirs(self._backup_dir, exist_ok=True)

    def list_reports(self, report_type: str = "all") -> list:
        reports = []
        directories = []
        if report_type in ("all", "reports"):
            directories.append(self._reports_dir)
        if report_type in ("all", "backups"):
            directories.append(self._backup_dir)

        for d in directories:
            if not os.path.isdir(d):
                continue
            for fname in sorted(os.listdir(d), reverse=True):
                fpath = os.path.join(d, fname)
                if os.path.isfile(fpath):
                    ext = os.path.splitext(fname)[1].lower()
                    size = os.path.getsize(fpath)
                    mtime = datetime.datetime.fromtimestamp(os.path.getmtime(fpath)).isoformat()
                    reports.append({
                        "name": fname,
                        "path": fpath,
                        "size": size,
                        "size_kb": round(size / 1024, 1),
                        "type": ext.lstrip("."),
                        "modified": mtime,
                        "source": "reports" if d == self._reports_dir else "backups",
                    })
        return reports[:100]

    def read_report(self, fpath: str) -> Optional[str]:
        if not os.path.exists(fpath):
            return None
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            try:
                with open(fpath, "r", encoding="latin-1") as f:
                    return f.read()
            except Exception:
                return None

    def get_report_info(self, fpath: str) -> dict:
        name = os.path.basename(fpath)
        ext = os.path.splitext(name)[1].lower()
        size = os.path.getsize(fpath) if os.path.exists(fpath) else 0
        mtime = datetime.datetime.fromtimestamp(os.path.getmtime(fpath)) if os.path.exists(fpath) else None
        return {
            "name": name,
            "path": fpath,
            "size": size,
            "size_kb": round(size / 1024, 1),
            "type": ext.lstrip("."),
            "modified": mtime.isoformat() if mtime else "unknown",
        }

    def search_reports(self, query: str) -> list:
        q = query.lower()
        results = []
        for r in self.list_reports("all"):
            if q in r["name"].lower():
                results.append(r)
        return results

    def delete_report(self, fpath: str) -> bool:
        if os.path.exists(fpath):
            os.remove(fpath)
            return True
        return False
