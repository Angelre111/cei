#!/usr/bin/env python3
# =======================================================
#   GENERADOR DE ESTADÍSTICA MENSUAL EN BLANCO (MPPE)
#   C.E.I. "LA PARAGUA"
#
#   Uso:
#       python generar_estadistica_blanca.py
#
#   Genera: Estadistica_MPPE_BLANCA.pdf
#   en el directorio raíz del proyecto.
# =======================================================

import os
import sys
from io import BytesIO

# Asegurar encoding UTF-8 en Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# --- ReportLab ---
try:
    from reportlab.lib.pagesizes import letter, portrait
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle,
        Paragraph, Spacer, Image
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas
except ImportError:
    print("❌  ReportLab no está instalado.")
    print("    Ejecuta:  pip install reportlab")
    sys.exit(1)


# ------------------------------------------------------------------
# CONFIGURACIÓN
# ------------------------------------------------------------------
SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR     = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
LOGO_PATH    = os.path.join(ROOT_DIR, 'img', 'cei.png')
OUTPUT_FILE  = os.path.join(ROOT_DIR, 'Estadistica_MPPE_BLANCA.pdf')


class PageNumCanvas(canvas.Canvas):
    """Canvas personalizado para contar el número total de páginas generadas."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        page_count = len(self.pages)
        for page in self.pages:
            self.__dict__.update(page)
            super().showPage()
        super().save()


# ------------------------------------------------------------------
# FUNCIÓN PRINCIPAL
# ------------------------------------------------------------------
def generar_estadistica_blanca(output_target=None):
    """
    Genera el documento de estadística mensual en blanco formato PDF.
    - Bordes de celdas suavizados (#CBD5E1) para un acabado elegante.
    - Altura de celdas óptima para escritura a mano.
    - 23 filas en la tabla 1. CONTROL DE ASISTENCIA DIARIA.
    - Firmas posicionadas abajo.
    - Ajustado a 1 sola hoja formato carta.
    """
    is_bytes_io = isinstance(output_target, BytesIO)
    pdf_buffer = output_target if is_bytes_io else BytesIO()

    # Margen imprimible para 1 sola hoja de carta
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=portrait(letter),
        rightMargin=22,
        leftMargin=22,
        topMargin=10,
        bottomMargin=10,
    )
    elements = []
    styles = getSampleStyleSheet()

    # Color suavizado constante para todas las rejillas / bordes
    SOFT_BORDER_COLOR = colors.HexColor("#CBD5E1")  # Slate-300 suave

    # ── Estilos ───────────────────────────────────────────────────
    section_title_style = ParagraphStyle(
        name='SectionTitleStatLarge',
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=2,
        spaceAfter=0,
        leading=10
    )
    data_style = ParagraphStyle(
        name='DataStyleStatLarge',
        fontName='Helvetica',
        fontSize=8.5,
        textColor=colors.HexColor("#1E293B"),
        leading=9.5
    )
    bold_style = ParagraphStyle(
        name='BoldStyleStatLarge',
        fontName='Helvetica-Bold',
        fontSize=8.5,
        textColor=colors.HexColor("#0F172A"),
        leading=9.5
    )

    # ── Helpers ───────────────────────────────────────────────────
    def lbl(texto):
        return Paragraph(f"<b>{texto}</b>", bold_style)

    def campo():
        return Paragraph("&nbsp;", data_style)

    def create_section_header(title_text, width=7.6*inch):
        p = Paragraph(title_text, section_title_style)
        t = Table([[p]], colWidths=[width], rowHeights=[13])
        t.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
            ('BOX',           (0, 0), (-1, -1), 0.5, SOFT_BORDER_COLOR),
            ('TOPPADDING',    (0, 0), (-1, -1), 1),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
            ('LEFTPADDING',   (0, 0), (-1, -1), 5),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 5),
            ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        return t

    def get_premium_table_style():
        return TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8.5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
            ('TOPPADDING', (0, 0), (-1, -1), 1),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor("#334155")),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8.5),
            ('GRID', (0, 0), (-1, -1), 0.5, SOFT_BORDER_COLOR),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ])

    def get_field_underlines(num_rows):
        style_cmds = []
        for r in range(num_rows):
            style_cmds.append(('LINEBELOW', (1, r), (1, r), 0.6, SOFT_BORDER_COLOR))
            style_cmds.append(('LINEBELOW', (3, r), (3, r), 0.6, SOFT_BORDER_COLOR))
        return style_cmds

    # ── 1. ENCABEZADO CON LOGO ────────────────────────────────────
    if os.path.exists(LOGO_PATH):
        logo = Image(LOGO_PATH, width=0.8 * inch, height=0.8 * inch)
    else:
        logo = Paragraph("")

    header_text = """
    <para align="center">
        <font size="8.5" color="#475569"><b>REPÚBLICA BOLIVARIANA DE VENEZUELA</b></font><br/>
        <font size="8.5" color="#475569"><b>MINISTERIO DEL PODER POPULAR PARA LA EDUCACIÓN</b></font><br/>
        <font size="10.5" color="#1E293B"><b>C.E.I. "LA PARAGUA"</b></font><br/>
        <font size="7" color="#64748B">MUNICIPIO ANGOSTURA DEL ORINOCO - CIUDAD BOLÍVAR - ESTADO BOLÍVAR</font><br/>
        <font size="10" color="#2563EB"><b>ESTADÍSTICA MENSUAL (CONTROL Y MATRÍCULA)</b></font>
    </para>
    """
    p_header = Paragraph(header_text, styles['Normal'])
    t_header = Table(
        [[logo, p_header, ""]],
        colWidths=[0.85 * inch, 5.9 * inch, 0.85 * inch],
        rowHeights=[54]
    )
    t_header.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN',  (1, 0), (1,  0),  'CENTER'),
    ]))
    elements.append(t_header)
    elements.append(Spacer(1, 2))

    # ── 2. DATOS DEL AULA / IDENTIFICACIÓN ─────────────────────────
    meta_matrix = [
        [lbl("Mes:"),               campo(), lbl("Año Escolar:"),     campo()],
        [lbl("Sección / Nivel:"),   campo(), lbl("Días Hábiles:"),     campo()],
        [lbl("Docente(s):"),        campo(), lbl("Días Trabajados:"), campo()],
    ]
    t_meta = Table(
        meta_matrix,
        colWidths=[1.15 * inch, 2.65 * inch, 1.4 * inch, 2.4 * inch],
        rowHeights=[15] * 3
    )
    t_meta_style = [
        ('FONTNAME',      (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE',      (0, 0), (-1, -1), 8.5),
        ('TEXTCOLOR',     (0, 0), (-1, -1), colors.HexColor("#334155")),
        ('BACKGROUND',    (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ('BOX',           (0, 0), (-1, -1), 0.5, SOFT_BORDER_COLOR),
        ('INNERGRID',     (0, 0), (-1, -1), 0.5, SOFT_BORDER_COLOR),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING',   (0, 0), (-1, -1), 4),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 4),
        ('TOPPADDING',    (0, 0), (-1, -1), 1),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
    ] + get_field_underlines(3)
    t_meta.setStyle(TableStyle(t_meta_style))
    elements.append(t_meta)
    elements.append(Spacer(1, 2))

    # ── 3. ASISTENCIA DIARIA (23 FILAS CON BORDES SUAVES Y ALTURA ÓPTIMA) ────
    elements.append(create_section_header("1. CONTROL DE ASISTENCIA DIARIA"))
    asistencia_data = [["FECHA", "DÍA", "VARONES (V)", "HEMBRAS (H)", "TOTAL"]]
    
    for i in range(23):
        asistencia_data.append(["", "", "", "", ""])

    asistencia_data.append(["TOTAL", "", "", "", ""])
    asistencia_data.append(["PROM. MENSUAL", "", "", "", ""])

    t_asistencia = Table(
        asistencia_data,
        colWidths=[1.1 * inch, 1.625 * inch, 1.625 * inch, 1.625 * inch, 1.625 * inch],
        rowHeights=[13.5] + [13.5] * 23 + [14, 14]
    )
    style_asis = get_premium_table_style()
    style_asis.add('SPAN', (0, -2), (1, -2))
    style_asis.add('SPAN', (0, -1), (1, -1))
    style_asis.add('BACKGROUND', (0, -2), (-1, -1), colors.HexColor("#DBEAFE"))
    style_asis.add('TEXTCOLOR', (0, -2), (-1, -1), colors.HexColor("#1E3A8A"))
    style_asis.add('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold')
    style_asis.add('ALIGN', (0, -2), (1, -1), 'CENTER')
    style_asis.add('GRID', (0, 0), (-1, -1), 0.5, SOFT_BORDER_COLOR)
    
    t_asistencia.setStyle(style_asis)
    elements.append(t_asistencia)
    elements.append(Spacer(1, 2))

    # ── 4. EGRESOS E INGRESOS (LADO A LADO) ───────────────────────
    egresos_data = [["N°", "APELLIDO Y NOMBRE", "EDAD", "SEXO"]]
    for i in range(3):
        egresos_data.append([str(i+1), "", "", ""])
    
    t_egresos = Table(
        egresos_data,
        colWidths=[0.35 * inch, 2.2 * inch, 0.6 * inch, 0.6 * inch],
        rowHeights=[13] + [12] * 3
    )
    t_egresos.setStyle(get_premium_table_style())

    ingresos_data = [["N°", "APELLIDO Y NOMBRE", "EDAD", "SEXO"]]
    for i in range(3):
        ingresos_data.append([str(i+1), "", "", ""])
    
    t_ingresos = Table(
        ingresos_data,
        colWidths=[0.35 * inch, 2.2 * inch, 0.6 * inch, 0.6 * inch],
        rowHeights=[13] + [12] * 3
    )
    t_ingresos.setStyle(get_premium_table_style())

    wrapper_egresos = [create_section_header("2. EGRESOS (RETIRADOS)", 3.75*inch), t_egresos]
    wrapper_ingresos = [create_section_header("3. INGRESOS (MATRICULADOS)", 3.75*inch), t_ingresos]

    t_row2 = Table([[wrapper_egresos, wrapper_ingresos]], colWidths=[3.8 * inch, 3.8 * inch])
    t_row2.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    elements.append(t_row2)
    elements.append(Spacer(1, 2))

    # ── 5. RESUMEN MATRÍCULA Y EDADES (LADO A LADO) ───────────────
    mat_data = [
        ["DESCRIPCIÓN", "V", "H", "T"],
        ["Alumnos para 1ero del mes", "", "", ""],
        ["Matriculados en el mes (Ingresos)", "", "", ""],
        ["Suma", "", "", ""],
        ["Alumnos Retirados (Egresos)", "", "", ""],
        ["Alumnos último del mes (Mat. Final)", "", "", ""],
    ]
    t_mat = Table(
        mat_data,
        colWidths=[2.25 * inch, 0.5 * inch, 0.5 * inch, 0.55 * inch],
        rowHeights=[13] + [11.5] * 5
    )
    style_mat = get_premium_table_style()
    style_mat.add('ALIGN', (0, 1), (0, -1), 'LEFT')
    style_mat.add('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#DBEAFE"))
    style_mat.add('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor("#1E3A8A"))
    style_mat.add('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold')
    t_mat.setStyle(style_mat)

    edades_data = [
        ["EDAD", "V", "H", "T"],
        ["Maternal (<3 años)", "", "", ""],
        ["De 3 años", "", "", ""],
        ["De 4 años", "", "", ""],
        ["De 5 años", "", "", ""],
        ["De 6 años", "", "", ""],
        ["TOTAL", "", "", ""],
    ]
    t_edades = Table(
        edades_data,
        colWidths=[1.65 * inch, 0.7 * inch, 0.7 * inch, 0.75 * inch],
        rowHeights=[13] + [9.8] * 6
    )
    style_edades = get_premium_table_style()
    style_edades.add('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#DBEAFE"))
    style_edades.add('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor("#1E3A8A"))
    style_edades.add('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold')
    t_edades.setStyle(style_edades)

    wrapper_mat = [create_section_header("4. RESUMEN DE MATRÍCULA", 3.8*inch), t_mat]
    wrapper_edades = [create_section_header("5. DISTRIBUCIÓN POR EDADES", 3.8*inch), t_edades]

    t_row3 = Table([[wrapper_mat, wrapper_edades]], colWidths=[3.8 * inch, 3.8 * inch])
    t_row3.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    elements.append(t_row3)
    
    # ── ESPACIADOR PARA BAJAR MÁS LAS FIRMAS HASTA EL FONDO ──────
    elements.append(Spacer(1, 36))

    # ── 6. FIRMAS ─────────────────────────────────────────────────
    firmas_data = [
        [
            "___________________________",
            "___________________________",
            "___________________________",
        ],
        ["Docente(s) Responsable", "Sello del Plantel", "Director(a)"],
    ]
    t_firmas = Table(
        firmas_data,
        colWidths=[2.53 * inch, 2.53 * inch, 2.53 * inch],
        rowHeights=[14, 14]
    )
    t_firmas.setStyle(TableStyle([
        ('ALIGN',       (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME',    (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE',    (0, 0), (-1, -1), 8.5),
        ('TEXTCOLOR',   (0, 0), (-1, -1), colors.HexColor("#475569")),
        ('TOPPADDING',  (0, 1), (-1,  1), 2),
    ]))
    elements.append(t_firmas)

    # ── CONSTRUIR PDF ─────────────────────────────────────────────
    doc.build(elements, canvasmaker=PageNumCanvas)

    if not is_bytes_io:
        target_path = output_target if (output_target and isinstance(output_target, str)) else OUTPUT_FILE
        pdf_buffer.seek(0)
        with open(target_path, 'wb') as f:
            f.write(pdf_buffer.read())
        print(f"✅  Estadística en blanco generada correctamente (bordes suavizados #CBD5E1):")
        print(f"    {target_path}")
        return target_path
    else:
        pdf_buffer.seek(0)
        return pdf_buffer


# ------------------------------------------------------------------
# PUNTO DE ENTRADA
# ------------------------------------------------------------------
if __name__ == '__main__':
    generar_estadistica_blanca()
