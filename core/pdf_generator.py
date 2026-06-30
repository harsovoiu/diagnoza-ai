import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

class PDFReportGenerator:
    @staticmethod
    def genereaza_raport(marca: str, model: str, an: str, date_predictie: dict):
        desktop_path = os.path.join(os.environ['USERPROFILE'], 'Desktop')
        if not os.path.exists(desktop_path):
            desktop_path = os.path.join(os.environ['USERPROFILE'], 'OneDrive', 'Desktop')
            if not os.path.exists(desktop_path):
                desktop_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nume_fisier = f"Raport_Predictiv_APDS_{marca}_{timestamp}.pdf"
        cale_completa = os.path.join(desktop_path, nume_fisier)

        doc = SimpleDocTemplate(cale_completa, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        story = []

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('CyberTitle', parent=styles['Heading1'], fontSize=20, textColor=colors.HexColor('#0070f3'), spaceAfter=15)
        meta_style = ParagraphStyle('TechnicalMeta', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#555555'), spaceAfter=20)
        section_style = ParagraphStyle('SectionHeader', parent=styles['Heading2'], fontSize=13, textColor=colors.HexColor('#0b0d13'), spaceBefore=15, spaceAfter=10)
        body_style = ParagraphStyle('ReportBody', parent=styles['Normal'], fontSize=11, leading=16, spaceAfter=10)

        story.append(Paragraph("SISTEMUL AUTONOM DE DIAGNOZĂ PREDICTIVĂ (APDS)", title_style))
        story.append(Paragraph(f"Generat la: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')} // Cyber-Pass-Thru", meta_style))
        story.append(Spacer(1, 10))

        date_vehicul = [
            [Paragraph("<b>PARAMETRU VEHICUL</b>", body_style), Paragraph("<b>VALOARE CAN-BUS</b>", body_style)],
            [Paragraph("Grup / Marcă Auto:", body_style), Paragraph(marca, body_style)],
            [Paragraph("Model / Platformă:", body_style), Paragraph(model, body_style)],
            [Paragraph("An Fabricație:", body_style), Paragraph(an, body_style)]
        ]
        t_vehicul = Table(date_vehicul, colWidths=[200, 300])
        t_vehicul.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (1,0), colors.HexColor('#10141f')),
            ('TEXTCOLOR', (0,0), (1,0), colors.white),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dddddd')),
        ]))
        story.append(t_vehicul)
        story.append(Spacer(1, 15))

        story.append(Paragraph("REZULTATE EVALUARE NEURONALĂ AI", section_style))

        stare_sanatate = date_predictie.get('stare_sanatate_procente', 100)
        uzuri = ", ".join(date_predictie.get('uzura_detectata', ['Nicio anomalie']))
        km_estimati = date_predictie.get('predictie_defect_urmatorii_km', 0)
        actiune = date_predictie.get('actiune_recomandata', 'Nu este necesară nicio intervenție.')

        date_ai = [
            [Paragraph("<b>INDICE CRITIC</b>", body_style), Paragraph("<b>ANALIZĂ NEURONALĂ</b>", body_style)],
            [Paragraph("Scor Sănătate Motor:", body_style), Paragraph(f"<b>{stare_sanatate}%</b>", body_style)],
            [Paragraph("Micro-Uzuri Detectate:", body_style), Paragraph(uzuri, body_style)],
            [Paragraph("Predicție Defectare:", body_style), Paragraph(f"Aproximativ {km_estimati} KM", body_style)]
        ]
        t_ai = Table(date_ai, colWidths=[200, 300])
        t_ai.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (1,0), colors.HexColor('#0070f3')),
            ('TEXTCOLOR', (0,0), (1,0), colors.white),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dddddd')),
        ]))
        story.append(t_ai)
        story.append(Spacer(1, 15))

        story.append(Paragraph("PLAN DE ACȚIUNE PREVENTIVĂ RECOMANDAT", section_style))
        story.append(Paragraph(actiune, body_style))

        doc.build(story)
        return nume_fisier
