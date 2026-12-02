# Entrega Final E4: Demo Day, Pitch y Reporte Técnico Ejecutivo

- **Proyecto:** Observatorio de Precios y Disponibilidad para la Pescadería Valencia
- **Etapa:** `[E4]` Demo Day, Pitch y Reporte Final
- **Autor / Lead PSP:** Felipe Sandoval
- **Tag Git Objetivo:** `e4`
- **Fecha de Entrega:** 1 de diciembre de 2026 (Demo Day: miércoles 2 de diciembre de 2026)

---

## 1. Enlaces Directos a los Entregables E4

- **Reporte Técnico Ejecutivo (PDF):** [docs/reporte-final.pdf](../reporte-final.pdf)
- **Fuente Markdown del Reporte:** [docs/E4/reporte-final.md](reporte-final.md)
- **Generador Automatizado de PDF:** [src/generar_reporte_pdf.py](../../src/generar_reporte_pdf.py)
- **Guion de Pitch (7 min) + 10 Preguntas de Jurado + Plan B:** [docs/E4/pitch_demo_day.md](pitch_demo_day.md)
- **Script de Demo en Vivo (< 5s):** [src/demo_en_vivo.py](../../src/demo_en_vivo.py)
- **Tablero Interactivo Streamlit (4 Pestañas):** [tablero/app.py](../../tablero/app.py) (`streamlit run tablero/app.py`)
- **Laboratorio Estadístico (U3–U5):** [01_series_tiempo_e1.ipynb](../../laboratorio/01_series_tiempo_e1.ipynb), [02_experimento_factorial_e2.ipynb](../../laboratorio/02_experimento_factorial_e2.ipynb) y [03_multivariado_pca_manova_e3.ipynb](../../laboratorio/03_multivariado_pca_manova_e3.ipynb)
- **Dataset Publicado (CC BY 4.0):** [data/publicado/observatorio_pescaderia_valencia_oro.csv](../../data/publicado/observatorio_pescaderia_valencia_oro.csv)

---

## 2. Tabla de Cumplimiento de la Rúbrica E4

| Criterio de Evaluación | Entregable / Evidencia en el Repositorio | Estado |
| :--- | :--- | :---: |
| **1. Reporte Técnico Ejecutivo PDF** | `docs/reporte-final.pdf` y fuente `docs/E4/reporte-final.md` generados con ReportLab | ✅ Completo |
| **2. Las 3 Preguntas del Cliente** | Respondidas con evidencia real (SNIIM/Open-Meteo, Pandera/IQR/SHA-256, 0 nulos/0 PII/CI-CD) | ✅ Completo |
| **3. Arquitectura y Reproducibilidad** | Diagrama Medallion, `requirements.txt`, `.github/workflows/extractor.yml` y guía paso a paso | ✅ Completo |
| **4. Resultados Consolidados E0–E3** | Métricas de E1, 5 nodos reales E2 (Marimar, Manzanillo), tabla comparativa real `metricas_optimizacion_e3.csv` y CC BY 4.0 | ✅ Completo |
| **5. Modelo de Negocio y Costos** | Segmentos B2B, suscripción DaaS y operación `$0 MXN/mes` en infraestructura | ✅ Completo |
| **6. Guion Pitch 7 min + 10 Q&A** | `docs/E4/pitch_demo_day.md` cronometrado (0:00–7:00), 10 preguntas difíciles y Plan B | ✅ Completo |
| **7. Demo en Vivo Ejecutable** | `src/demo_en_vivo.py` validado en consola (< 5s) con Cuarentena, SHA-256 y métricas E3 | ✅ Completo |
| **8. Bitácoras PSP y Cierre Git** | `calidad/tiempo-felipe.csv`, `calidad/defectos-felipe.csv`, `README.md` y Tag `e4` | ✅ Completo |

---

## 3. Comandos de Verificación Rápida para Demo Day

```bash
# Ejecutar demostración en vivo (consola)
python src/demo_en_vivo.py

# Regenerar reporte ejecutivo PDF
python src/generar_reporte_pdf.py
```
