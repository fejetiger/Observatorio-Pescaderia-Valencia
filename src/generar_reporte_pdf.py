#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
ENTREGA:  [E4] Demo Day, Pitch y Reporte Final
AUTOR:    Felipe Sandoval (Lead Data Engineer & PSP)
ARCHIVO:  src/generar_reporte_pdf.py
DESCRIPCIÓN:
    Generador profesional del Reporte Técnico Ejecutivo en PDF
    (docs/reporte-final.pdf) a partir de la arquitectura, métricas reales
    y resultados consolidados de E0 a E4 usando ReportLab Platypus.
=============================================================================
"""

import os
import sys
import pandas as pd
from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)

BASE_DIR = Path(__file__).resolve().parent.parent
PATH_PDF = BASE_DIR / "docs" / "reporte-final.pdf"
PATH_METRICAS = BASE_DIR / "data" / "oro" / "metricas_optimizacion_e3.csv"

NAVY = colors.HexColor("#1B365D")
TEAL = colors.HexColor("#007A87")
SLATE = colors.HexColor("#334155")
LIGHT_BG = colors.HexColor("#F1F5F9")
ALT_ROW = colors.HexColor("#F8FAFC")
BORDER_GRAY = colors.HexColor("#CBD5E1")
SUCCESS_GREEN = colors.HexColor("#166534")


def footer_canvas(canvas, doc):
    """Dibuja encabezado sutil y pie de página con numeración en cada hoja."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(
        0.75 * inch,
        0.5 * inch,
        "Observatorio Pescadería Valencia (Trusted Data Lab) — Reporte Técnico Ejecutivo E4 | Licencia CC BY 4.0"
    )
    canvas.drawRightString(
        letter[0] - 0.75 * inch,
        0.5 * inch,
        f"Página {doc.page}"
    )
    canvas.restoreState()


def construir_estilos():
    styles = getSampleStyleSheet()
    custom = {
        "TitleExec": ParagraphStyle(
            "TitleExec", parent=styles["Title"], fontName="Helvetica-Bold",
            fontSize=19, leading=24, textColor=NAVY, alignment=TA_LEFT, spaceAfter=6
        ),
        "SubtitleExec": ParagraphStyle(
            "SubtitleExec", parent=styles["Normal"], fontName="Helvetica",
            fontSize=10.5, leading=14, textColor=TEAL, spaceAfter=12
        ),
        "H1": ParagraphStyle(
            "H1", parent=styles["Heading1"], fontName="Helvetica-Bold",
            fontSize=13.5, leading=18, textColor=NAVY, spaceBefore=14, spaceAfter=6
        ),
        "H2": ParagraphStyle(
            "H2", parent=styles["Heading2"], fontName="Helvetica-Bold",
            fontSize=11, leading=15, textColor=TEAL, spaceBefore=10, spaceAfter=4
        ),
        "Body": ParagraphStyle(
            "Body", parent=styles["Normal"], fontName="Helvetica",
            fontSize=9.5, leading=13.5, textColor=SLATE, alignment=TA_JUSTIFY, spaceAfter=6
        ),
        "Bullet": ParagraphStyle(
            "Bullet", parent=styles["Normal"], fontName="Helvetica",
            fontSize=9.3, leading=13, textColor=SLATE, leftIndent=14, firstLineIndent=-8, spaceAfter=4
        ),
        "CodeBlock": ParagraphStyle(
            "CodeBlock", parent=styles["Code"], fontName="Courier",
            fontSize=8, leading=10.5, textColor=NAVY, backColor=LIGHT_BG,
            borderPadding=6, leftIndent=6, rightIndent=6, spaceBefore=4, spaceAfter=8
        ),
        "Callout": ParagraphStyle(
            "Callout", parent=styles["Normal"], fontName="Helvetica-Oblique",
            fontSize=9.2, leading=13, textColor=NAVY, backColor=LIGHT_BG,
            borderPadding=8, leftIndent=8, rightIndent=8, spaceBefore=6, spaceAfter=8
        ),
        "TableCell": ParagraphStyle(
            "TableCell", parent=styles["Normal"], fontName="Helvetica",
            fontSize=8.2, leading=10.5, textColor=SLATE
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=8.2, leading=10.5, textColor=colors.white
        ),
    }
    return custom


def crear_tabla(data_rows, col_widths, st):
    """Construye una tabla ReportLab con estilo corporativo limpio."""
    formatted = []
    for r_idx, row in enumerate(data_rows):
        style_cell = st["TableHeader"] if r_idx == 0 else st["TableCell"]
        formatted.append([Paragraph(str(c), style_cell) for c in row])

    t = Table(formatted, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ALT_ROW]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def generar_pdf():
    PATH_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(PATH_PDF),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title="Reporte Técnico Ejecutivo - Observatorio Pescadería Valencia",
        author="Felipe Sandoval"
    )
    st = construir_estilos()
    story = []

    # --- PORTADA / ENCABEZADO EJECUTIVO ---
    story.append(Paragraph("Observatorio de Precios y Disponibilidad para la Pescadería Valencia", st["TitleExec"]))
    story.append(Paragraph("Reporte Técnico Ejecutivo Final — Entrega E4 (Demo Day & Pitch) | Tag Git: e4", st["SubtitleExec"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=TEAL, spaceAfter=8))

    meta_table = [
        ["Campo", "Detalle Oficial"],
        ["Autor / Lead Data Engineer & PSP", "Felipe Sandoval (Trusted Data Lab)"],
        ["Cliente / Región", "Pescadería Valencia — Colima y Manzanillo, Colima, México"],
        ["Especies Monitoreadas", "Mojarra Fresca Entera, Huachinango del Pacífico, Filete de Pez Vela"],
        ["Arquitectura y Licencia", "Medallion (Bronce -> Cuarentena/Plata -> Oro -> Publicado) | CC BY 4.0"],
        ["Fecha de Cierre", "1 de diciembre de 2026 (Demo Day: 2 de diciembre de 2026)"]
    ]
    story.append(crear_tabla(meta_table, [2.1 * inch, 4.9 * inch], st))
    story.append(Spacer(1, 10))

    # --- SECCIÓN 1: RESUMEN EJECUTIVO Y LAS 3 PREGUNTAS ---
    story.append(Paragraph("1. Resumen Ejecutivo y Las 3 Preguntas del Cliente", st["H1"]))
    story.append(Paragraph(
        "Pescadería Valencia enfrenta dos riesgos operativos críticos: la inestabilidad de abasto durante la temporada "
        "de lluvias y huracanes (septiembre–octubre) por cierres de puerto en Manzanillo, y la volatilidad imprevista de "
        "precios durante Semana Santa y Cuaresma (febrero–abril). Este observatorio transforma datos públicos abiertos en "
        "indicadores auditables de precio, riesgo climático y trazabilidad criptográfica.",
        st["Body"]
    ))

    story.append(Paragraph("(a) ¿De dónde salen los datos?", st["H2"]))
    story.append(Paragraph("• <b>Precios Mayoristas (SNIIM - Secretaría de Economía):</b> Cotizaciones semanales de referencia en el corredor Occidente, recolectadas con cortesía (Crawl-delay: 5s, User-Agent explícito).", st["Bullet"]))
    story.append(Paragraph("• <b>Variables Hidrometeorológicas (Open-Meteo Historical & Marine API):</b> Precipitación (mm), viento (km/h), ráfagas y oleaje (m) en el litoral de Manzanillo (19.0522° N, -104.3158° W), bajo licencia CC BY 4.0.", st["Bullet"]))
    story.append(Paragraph("• <b>Red Geoespacial (SEMAR / Capitanía / INEGI):</b> 5 nodos logísticos reales centrados en Pescadería Valencia (Av. Elías Zamora Verduzco, Marimar, Manzanillo), conectando San Pedrito, Cuyutlán, granjas de Armería/Tecomán y Zapopan en EPSG:4326.", st["Bullet"]))

    story.append(Paragraph("(b) ¿Cómo sabemos que es cierto?", st["H2"]))
    story.append(Paragraph("• <b>Puerta de Calidad Vectorizada (Pandera):</b> Evalúa tipos, especies permitidas, precios > 0, consistencia lógica (min <= freq <= max con tolerancia 0.05) y rangos físicos. De 111 registros evaluados, 108 fueron aprobados y 3 casos anómalos (2.70%) fueron aislados en <i>data/cuarentena/registros_invalidos.csv</i> con <i>motivo_rechazo</i> explícito.", st["Bullet"]))
    story.append(Paragraph("• <b>IQR Estratificado por (producto, temporada):</b> Preserva los picos legítimos de Cuaresma y huracanes mientras winsoriza ruido extremo (> 3.0 * IQR).", st["Bullet"]))
    story.append(Paragraph("• <b>Linaje Criptográfico SHA-256:</b> Cada una de las 27 filas de Capa Oro incluye un <i>linaje_id</i> y <i>hash_origen_chunk</i> verificables hasta Capa Bronce.", st["Bullet"]))

    story.append(Paragraph("(c) ¿Por qué se puede confiar en el sistema?", st["H2"]))
    story.append(Paragraph("• <b>Cero Nulos y Cero PII:</b> El dataset publicado contiene 0 valores faltantes y 0 datos personales identificables (cumplimiento LFPDPPP).", st["Bullet"]))
    story.append(Paragraph("• <b>CI/CD Autónomo:</b> GitHub Actions ejecuta semanalmente el pipeline completo con aserciones automáticas de integridad antes de persistir cambios.", st["Bullet"]))
    story.append(Paragraph("• <b>Eficiencia Medida:</b> La optimización E3 redujo el pico de RAM en <b>65.34%</b> y aceleró el tiempo total en <b>8.95%</b>.", st["Bullet"]))

    # --- SECCIÓN 2: ARQUITECTURA Y REPRODUCIBILIDAD ---
    story.append(Paragraph("2. Arquitectura Medallion y Guía de Reproducibilidad", st["H1"]))
    arch_text = (
        "1. CAPA BRONCE (src/extractor_bronce.py) -> data/bronce/precios_clima_historico_36p.csv (108 filas)<br/>"
        "2. PUERTA PANDERA (src/pipeline_plata_oro.py) -> Cuarentena (3) | Aprobados (108)<br/>"
        "3. CAPA PLATA (Imputación MCAR/MAR + IQR Estratificado + MinMax/ZScore + float32/int16)<br/>"
        "4. CAPA GEOESPACIAL (src/fuente_geoespacial.py) -> 5 nodos reales WGS84 + Mapa Folium HTML/PNG<br/>"
        "5. CAPA ORO + LINAJE O(1) (src/linaje_e2.py) -> 27 filas mensuales + SHA-256 W3C PROV<br/>"
        "6. BENCHMARK Y PUBLICACIÓN (src/benchmark_e3.py) -> data/publicado/ (CC BY 4.0 + Datasheet)"
    )
    story.append(Paragraph(arch_text, st["CodeBlock"]))
    story.append(Paragraph(
        "<b>Reproducción en 3 pasos:</b> (1) Clonar repositorio e instalar <i>pip install -r requirements.txt</i>; "
        "(2) Ejecutar secuencialmente <i>extractor_bronce.py</i>, <i>pipeline_plata_oro.py</i>, <i>fuente_geoespacial.py</i>, "
        "<i>linaje_e2.py</i> y <i>benchmark_e3.py</i>; (3) Correr <i>python src/demo_en_vivo.py</i>. "
        "En GitHub Actions (<i>.github/workflows/extractor.yml</i>), el flujo corre automáticamente cada lunes a las 06:00 UTC.",
        st["Body"]
    ))

    # --- SECCIÓN 3: RESULTADOS CONSOLIDADOS E0-E3 ---
    story.append(Paragraph("3. Resultados Consolidados de E0 a E3", st["H1"]))
    story.append(Paragraph(
        "• <b>E1 (Calidad y Estadística U3):</b> Rango limpio $74.38–$241.14 MXN/kg (0 nulos). Series de tiempo: Holt ganó en Mojarra (MAPE=1.50%) y Huachinango (MAPE=1.13%), SES en Pez Vela (MAPE=3.37%), con Ljung-Box p > 0.36 y correlación precio–oleaje r=0.733 en especies silvestres.<br/>"
        "• <b>E2 (Geoespacial, Linaje y Diseño Factorial U4):</b> 5 nodos reales (Marimar, Manzanillo), 100% trazabilidad SHA-256. Experimento 2³ (24 corridas, R²=90.35%, Levene p=0.561) validó Parquet (p<0.0001) e IQR_Estratificado en ANOVA 3×3; diseño fraccionado 2^(4-1) (I=ABCD) ahorró 50% de corridas.<br/>"
        "• <b>E3 (Optimización, Publicación y Multivariado U5):</b> Dataset publicado bajo CC BY 4.0. PCA (PC1+PC2 = 88.82% varianza) y MANOVA (Lambda de Wilks=0.0075, F=55.53, p<0.0001) confirman separación significativa de perfiles entre las 3 especies. Tablero interactivo en <i>tablero/app.py</i>.",
        st["Body"]
    ))

    # Cargar tabla real de metricas_optimizacion_e3.csv
    if PATH_METRICAS.exists():
        df_m = pd.read_csv(PATH_METRICAS)
        rows_m = [["Módulo", "T. Antes (s)", "T. Después (s)", "Mejora T.", "RAM Antes (KB)", "RAM Desp. (KB)", "Red. RAM"]]
        for r in df_m.itertuples():
            rows_m.append([
                r.modulo,
                f"{r.tiempo_antes_s:.4f}",
                f"{r.tiempo_despues_s:.4f}",
                f"{r.mejora_tiempo_pct:+.2f}%",
                f"{r.ram_pico_antes_kb:.2f}",
                f"{r.ram_pico_despues_kb:.2f}",
                f"{-r.reduccion_ram_pct:+.2f}%" if r.reduccion_ram_pct >= 0 else f"+{abs(r.reduccion_ram_pct):.2f}%"
            ])
        story.append(crear_tabla(
            rows_m,
            [1.85 * inch, 0.8 * inch, 0.85 * inch, 0.8 * inch, 0.9 * inch, 0.9 * inch, 0.9 * inch],
            st
        ))
        story.append(Spacer(1, 8))

    # --- SECCIÓN 4: MODELO DE NEGOCIO Y SOSTENIBILIDAD ---
    story.append(Paragraph("4. Modelo de Negocio y Sostenibilidad", st["H1"]))
    biz_rows = [
        ["Dimensión", "Estrategia del Observatorio"],
        ["Segmento de Clientes", "Pescaderías minoristas (Pescadería Valencia), distribuidores mayoristas del Pacífico Central, restaurantes costeros y cooperativas pesqueras."],
        ["Propuesta de Valor", "Mitigar mermas por desabasto y proteger margen bruto (5%–12% estimado) anticipando alzas de Semana Santa y cierres de puerto por huracanes."],
        ["Monetización (DaaS)", "Nivel abierto CC BY 4.0 (histórico mensual) + Suscripción B2B ($499–$1,499 MXN/mes por sucursal) con alertas semanales vía WhatsApp/API y pronóstico a 30 días."],
        ["Costos Operativos", "$0 MXN/mes en infraestructura cloud (GitHub Actions + Open-Meteo + SNIIM públicos) + 2 a 4 horas/mes de mantenimiento de ingeniería de datos."]
    ]
    story.append(crear_tabla(biz_rows, [1.7 * inch, 5.3 * inch], st))
    story.append(Spacer(1, 8))

    # --- SECCIÓN 5: RELATORÍA FINAL DE APRENDIZAJE ---
    story.append(Paragraph("5. Relatoría Final de Aprendizaje (E0 a E4)", st["H1"]))
    story.append(Paragraph(
        "El desarrollo incremental bajo PSP permitió evolucionar desde la entrevista de campo con Angel Montes Valencia (E0) "
        "hasta un pipeline optimizado, auditable y publicado (E3–E4). Se resolvieron más de 15 defectos documentados en "
        "<i>calidad/defectos-felipe.csv</i>, destacando:",
        st["Body"]
    ))
    story.append(Paragraph("• <b>DEF-01 y DEF-05 (Lógica de Datos):</b> Recalibración de fechas a junio 2025 para cubrir lluvias y Cuaresma, y migración de Z-Score global a IQR estratificado para no recortar picos reales de Semana Santa (+50%).", st["Bullet"]))
    story.append(Paragraph("• <b>DEF-07 y DEF-09 (Esquemas y Portabilidad):</b> Tolerancia flotante 0.05 en Pandera y exportación GeoJSON nativa con <i>gdf.to_json()</i> sin depender de binarios GDAL.", st["Bullet"]))
    story.append(Paragraph("• <b>DEF-13 y DEF-14 (Rendimiento):</b> Eliminación de <i>df.iterrows()</i> mediante máscaras vectorizadas y reemplazo de escaneos cuadráticos en linaje por índices O(1) con <i>groupby().indices</i>.", st["Bullet"]))
    story.append(Paragraph(
        "<b>Conclusión:</b> La confianza en analítica aplicada a PYMEs no depende de infraestructura costosa, sino de contratos "
        "de calidad estrictos, segregación transparente en cuarentena y trazabilidad criptográfica verificable.",
        st["Callout"]
    ))

    doc.build(story, onFirstPage=footer_canvas, onLaterPages=footer_canvas)
    print(f"PDF ejecutivo generado correctamente en: {PATH_PDF} ({os.path.getsize(PATH_PDF)} bytes)")


if __name__ == "__main__":
    generar_pdf()
