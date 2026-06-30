import os
import csv
import json
from datetime import datetime

class ReportExporter:
    @staticmethod
    def export_csv(filepath: str, data: list, headers: list = None) -> str:
        if not data:
            return ""
        if headers is None:
            headers = list(data[0].keys()) if isinstance(data[0], dict) else []
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for row in data:
                if isinstance(row, dict):
                    writer.writerow([row.get(h, "") for h in headers])
                elif isinstance(row, (list, tuple)):
                    writer.writerow(row)
        return filepath

    @staticmethod
    def export_json(filepath: str, data: dict) -> str:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return filepath

    @staticmethod
    def export_txt(filepath: str, lines: list) -> str:
        with open(filepath, "w", encoding="utf-8") as f:
            for line in lines:
                f.write(line + "\n")
        return filepath

    @staticmethod
    def gen_raport_diagnostic(scan_result: dict, vin_info: dict = None, guide: dict = None) -> list:
        lines = []
        lines.append("=" * 70)
        lines.append("  AI Diag Professional - RAPORT DIAGNOSTIC COMPLET")
        lines.append(f"  Data: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")
        lines.append("=" * 70)
        lines.append("")

        vin = scan_result.get("vin", "")
        if vin:
            lines.append(f"  VIN: {vin}")
            if vin_info:
                lines.append(f"  Producator: {vin_info.get('producator', 'N/A')}")
                lines.append(f"  An model: {vin_info.get('an_model', 'N/A')}")
                lines.append(f"  Descriere: {vin_info.get('descriere', 'N/A')}")
        else:
            lines.append(f"  VIN: Necunoscut")
        lines.append(f"  Marca: {scan_result.get('marca', 'N/A')}")
        lines.append("")

        dtcs = scan_result.get("dtcs", [])
        lines.append(f"  CODURI DE EROARE ({len(dtcs)}):")
        lines.append("  " + "-" * 50)
        if dtcs:
            for dtc in dtcs:
                code = f"{dtc >> 16:04X}" if isinstance(dtc, int) else str(dtc)
                lines.append(f"    ⚠ {code}")
        else:
            lines.append("    Niciun DTC găsit.")
        lines.append("")

        ecus = scan_result.get("ecus", [])
        if ecus:
            lines.append(f"  ECU-uri DETECTATE ({len(ecus)}):")
            lines.append("  " + "-" * 50)
            for ecu in ecus:
                if isinstance(ecu, dict):
                    lines.append(f"    [{ecu.get('address', '??')}] {ecu.get('ecu', '?')}")
            lines.append("")

        if guide:
            lines.append("  GHID DIAGNOSTIC:")
            lines.append("  " + "-" * 50)
            for cauza in guide.get("cauze_posibile", []):
                lines.append(f"    • {cauza}")
            if guide.get("componente_de_verificat"):
                lines.append("")
                lines.append("  Componente de verificat:")
                for comp in guide["componente_de_verificat"]:
                    lines.append(f"    → {comp}")
            if guide.get("recomandare"):
                lines.append("")
                lines.append(f"  Recomandare: {guide['recomandare']}")
            lines.append("")

        lines.append("=" * 70)
        lines.append("  Generat de AI Diag Professional v2.0")
        lines.append("=" * 70)
        return lines

    @staticmethod
    def export_pdf_via_reportlab(filepath: str, scan_result: dict, vin_info: dict = None, guide: dict = None) -> str:
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors

            doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
            story = []
            styles = getSampleStyleSheet()

            title = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, textColor=colors.HexColor('#0070f3'))
            subtitle = ParagraphStyle('Sub', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#555555'))
            body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=14)

            story.append(Paragraph("AI Diag Professional - Raport Diagnostic", title))
            story.append(Paragraph(f"Generat: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", subtitle))
            story.append(Spacer(1, 12))

            vin = scan_result.get("vin", "Necunoscut")
            data_veh = [["Parametru", "Valoare"], ["VIN", vin]]
            if vin_info:
                data_veh.append(["Producator", vin_info.get("producator", "N/A")])
                data_veh.append(["An model", vin_info.get("an_model", "N/A")])
            data_veh.append(["Marca", scan_result.get("marca", "N/A")])

            t = Table(data_veh, colWidths=[150, 300])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (1, 0), colors.HexColor('#10141f')),
                ('TEXTCOLOR', (0, 0), (1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
            ]))
            story.append(t)
            story.append(Spacer(1, 12))

            dtcs = scan_result.get("dtcs", [])
            if dtcs:
                story.append(Paragraph("Coduri de eroare:", styles['Heading2']))
                dtc_rows = [["DTC"]]
                for dtc in dtcs:
                    code = f"{dtc >> 16:04X}" if isinstance(dtc, int) else str(dtc)
                    dtc_rows.append([code])
                t2 = Table(dtc_rows, colWidths=[200])
                t2.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, 0), colors.HexColor('#cc1133')),
                    ('TEXTCOLOR', (0, 0), (0, 0), colors.white),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
                ]))
                story.append(t2)

            doc.build(story)
            return filepath
        except ImportError:
            lines = ReportExporter.gen_raport_diagnostic(scan_result, vin_info, guide)
            txt_path = filepath.replace(".pdf", ".txt")
            ReportExporter.export_txt(txt_path, lines)
            return txt_path
        except Exception:
            lines = ReportExporter.gen_raport_diagnostic(scan_result, vin_info, guide)
            txt_path = filepath.replace(".pdf", ".txt")
            ReportExporter.export_txt(txt_path, lines)
            return txt_path
