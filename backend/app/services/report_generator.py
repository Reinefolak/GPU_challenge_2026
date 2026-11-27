import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from backend.app.core.config import settings

class InvestigationReportGenerator:
    """
    Generates professional compliance & forensic investigation PDF reports.
    """
    def __init__(self, investigation_data: dict):
        self.data = investigation_data
        self.filename = f"RAPPORT_INVESTIGATION_{self.data.get('id', 'N_A')[:8].upper()}.pdf"
        self.output_path = os.path.join(settings.REPORTS_DIR, self.filename)

    def generate(self) -> str:
        doc = SimpleDocTemplate(
            self.output_path,
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()
        # Custom styles
        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor('#0B1220'),
            fontName='Helvetica-Bold'
        )
        subtitle_style = ParagraphStyle(
            'DocSubtitle',
            parent=styles['Normal'],
            fontSize=11,
            leading=15,
            textColor=colors.HexColor('#2563EB'),
            fontName='Helvetica-Bold'
        )
        h2_style = ParagraphStyle(
            'SectionH2',
            parent=styles['Heading2'],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor('#0B1220'),
            fontName='Helvetica-Bold',
            spaceBefore=14,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#1E293B')
        )
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=8,
            leading=11,
            textColor=colors.HexColor('#64748B'),
            fontName='Helvetica-Oblique'
        )

        elements = []

        # Header Banner
        header_data = [
            [
                Paragraph("<b>FLUXORA AI</b><br/><font size=8 color='#2563EB'>AI-POWERED FINANCIAL INVESTIGATION PLATFORM</font>", title_style),
                Paragraph(f"<b>DOSSIER N° :</b> {self.data.get('id', 'N/A')[:13]}<br/><b>DATE :</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}<br/><b>STATUT :</b> {self.data.get('status', 'ANALYZED')}", body_style)
            ]
        ]
        header_table = Table(header_data, colWidths=[330, 190])
        header_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10)
        ]))
        elements.append(header_table)
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#2563EB'), spaceAfter=15))

        # Title Section
        elements.append(Paragraph(f"RAPPORT D'INVESTIGATION FINANCIÈRE ET CONFORMITÉ", subtitle_style))
        elements.append(Paragraph(f"Titre : {self.data.get('title', 'Investigation sans titre')}", title_style))
        if self.data.get('description'):
            elements.append(Paragraph(f"<i>Contexte :</i> {self.data.get('description')}", body_style))
        elements.append(Spacer(1, 12))

        # Executive Summary Box with Risk Level
        risk_score = self.data.get("overall_risk_score", 0.0)
        risk_level = self.data.get("risk_level", "UNKNOWN")
        analyst_notes = self.data.get("analyst_notes")
        bg_color = colors.HexColor('#FEE2E2') if risk_level in ['CRITICAL', 'HIGH'] else colors.HexColor('#FEF3C7')

        summary_box = [
            [
                Paragraph(f"<b>SCORE DE RISQUE GLOBAL :</b> <font size=16 color='#DC2626'><b>{risk_score}/100</b></font>", body_style),
                Paragraph(f"<b>NIVEAU D'ALERTE :</b> <b>{risk_level}</b>", body_style),
                Paragraph("<b>REVUE HUMAINE REQUISE :</b> OUI", body_style)
            ]
        ]
        sum_table = Table(summary_box, colWidths=[200, 160, 160])
        sum_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), bg_color),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#DC2626')),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER')
        ]))
        elements.append(sum_table)
        elements.append(Spacer(1, 10))

        if analyst_notes:
            elements.append(Paragraph("<b>NOTE DE L'ANALYSTE :</b>", subtitle_style))
            elements.append(Paragraph(f"<i>{analyst_notes}</i>", body_style))
            elements.append(Spacer(1, 10))

        # Key Findings
        elements.append(Paragraph("1. SYNTHÈSE DES MOTEURS D'INTELLIGENCE", h2_style))
        findings_data = [
            ["Moteur", "Score", "Indicateurs Clés"],
            [
                "TRUSTGRAPH (Moteur Relationnel)",
                f"{self.data.get('graph_score', 'N/A')}/100",
                f"{self.data.get('graph_findings', {}).get('suspicious_accounts', 0)} comptes suspects, {self.data.get('graph_findings', {}).get('suspicious_patterns', 0)} schémas topologiques (Smurfing, Fan-In, Cycles)"
            ],
            [
                "KPAYOTRACE (Moteur Documentaire)",
                f"{self.data.get('evidence_score', 'N/A')}/100",
                f"{self.data.get('evidence_findings', {}).get('matched', 0)} concordants, {self.data.get('evidence_findings', {}).get('inconsistent', 0)} discordants / falsifiés"
            ]
        ]
        f_table = Table(findings_data, colWidths=[160, 80, 280])
        f_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0B1220')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('PADDING', (0, 0), (-1, -1), 6)
        ]))
        elements.append(f_table)
        elements.append(Spacer(1, 14))

        # Explanations Section
        elements.append(Paragraph("2. MOTIFS DÉTAILLÉS DES ALERTES & EXPLICATIONS", h2_style))
        explanations = self.data.get("explanations", [])
        if explanations:
            for exp in explanations:
                elements.append(Paragraph(f"• {exp}", body_style))
                elements.append(Spacer(1, 4))
        else:
            elements.append(Paragraph("Aucune explication d'alerte spécifique générée.", body_style))
        elements.append(Spacer(1, 14))

        # Anomalies Table
        anomalies = self.data.get("anomalies", [])
        if anomalies:
            elements.append(Paragraph("3. REGISTRE DES ANOMALIES DÉTECTÉES", h2_style))
            ano_rows = [["Type Cible", "Identifiant", "Sévérité", "Typologie d'Anomalie", "Explication Synthétique"]]
            for a in anomalies[:12]:
                ano_rows.append([
                    Paragraph(str(a.get("target_type", "")), body_style),
                    Paragraph(str(a.get("target_id", "")), body_style),
                    Paragraph(f"<b>{a.get('severity', '')}</b>", body_style),
                    Paragraph(str(a.get("anomaly_type", "")), body_style),
                    Paragraph(str(a.get("explanation", ""))[:140], body_style)
                ])
            ano_table = Table(ano_rows, colWidths=[70, 100, 60, 90, 200])
            ano_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                ('PADDING', (0, 0), (-1, -1), 5),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            elements.append(ano_table)
            elements.append(Spacer(1, 14))

        # Methodology & Legal Disclaimer
        elements.append(Spacer(1, 10))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#94A3B8'), spaceAfter=8))
        elements.append(Paragraph(
            "<b>AVERTISSEMENT LÉGAL ET LIMITES MÉTHODOLOGIQUES :</b><br/>"
            "Les résultats, scores de risque et alertes générés par la plateforme FLUXORA AI constituent exclusivement des "
            "indicateurs algorithmiques d'aide à la décision et de priorisation pour les équipes de conformité et d'audit. "
            "Aucune personne physique ou morale ne saurait être présumée coupable d'infraction financière, de blanchiment "
            "ou d'escroquerie sur le seul fondement d'un score automatisé. Une investigation contradictoire et une vérification "
            "humaine des pièces originales demeurent strictement obligatoires avant toute saisine des autorités judiciaires ou régulatrices.",
            disclaimer_style
        ))

        doc.build(elements)
        return self.output_path
