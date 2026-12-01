# Observatorio de Precios y Disponibilidad: Pescadería Valencia

[![Pipeline Medallion & Linaje](https://github.com/usuario/observatorio-pescaderia-valencia/actions/workflows/extractor.yml/badge.svg)](https://github.com/usuario/observatorio-pescaderia-valencia/actions/workflows/extractor.yml)
[![Entrega E0](https://img.shields.io/badge/Entrega-E0%20(Completado)-brightgreen.svg)](docs/E0/ENTREGA.md)
[![Entrega E1](https://img.shields.io/badge/Entrega-E1%20(Completado)-brightgreen.svg)](docs/E1/ENTREGA.md)
[![Entrega E2](https://img.shields.io/badge/Entrega-E2%20(Completado)-brightgreen.svg)](docs/E2/ENTREGA.md)
[![Entrega E3](https://img.shields.io/badge/Entrega-E3%20(Completado)-brightgreen.svg)](docs/E3/ENTREGA.md)
[![Entrega E4](https://img.shields.io/badge/Entrega-E4%20(Demo%20Day%20%26%20Final)-gold.svg)](docs/E4/ENTREGA.md)
[![Reporte PDF](https://img.shields.io/badge/Reporte%20Final-PDF-red.svg)](docs/reporte-final.pdf)
[![Licencia: CC BY 4.0](https://img.shields.io/badge/Licencia-CC%20BY%204.0-lightgrey.svg)](data/publicado/LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](#)

> **Trusted Data Lab:** Plataforma de analítica predictiva, observabilidad de la cadena de suministro marina y gobernanza de datos para **Pescadería Valencia** en Colima y Manzanillo, México.

---

## 🎯 Objetivo General
Anticipar y mitigar el desabasto y la volatilidad imprevista en el precio de adquisición de pescados frescos clave (**Mojarra Fresca Entera**, **Huachinango del Pacífico** y **Filete de Pez Vela**) mediante la ingesta continua, validación estricta con Pandera, correlación hidrometeorológica del litoral de Colima, trazabilidad criptográfica SHA-256 y publicación abierta documentada bajo el estándar *Datasheets for Datasets*.

---

## 📁 Estructura del Repositorio

```
observatorio-pescaderia-valencia/
│
├── .github/
│   └── workflows/
│       └── extractor.yml         # GitHub Actions: Pipeline Optimizado E3 + Benchmark
│
├── calidad/
│   ├── tiempo-felipe.csv        # Bitácora PSP de gestión de tiempos por fase (E0–E3)
│   └── defectos-felipe.csv      # Bitácora PSP de registro y remoción de defectos (E0–E3)
│
├── data/
│   ├── bronce/
│   │   ├── precios_clima_historico_36p.csv  # Serie cruda calibrada (36 periodos)
│   │   └── metadatos_extraccion.json        # Manifiesto y contrato de ingesta
│   ├── cuarentena/
│   │   └── registros_invalidos.csv          # Registros rechazados por la Puerta de Calidad
│   ├── plata/
│   │   ├── datos_limpios.csv                # Datos curados, imputados, escalados y discretizados
│   │   ├── nodos_logisticos_colima.csv      # Inventario geoespacial de la red pesquera
│   │   └── nodos_logisticos_colima.geojson  # Capa vectorial WGS84 para GIS
│   ├── oro/
│   │   ├── dataset_analitico.csv            # Dataset analítico enriquecido con linaje
│   │   ├── linaje_registros.csv             # Bitácora formal de procedencia registro a registro
│   │   ├── grafo_linaje_e2.json             # Grafo formal de linaje (W3C PROV / OpenLineage)
│   │   ├── metadatos_pipeline_e1.json       # Auditoría de calidad de Capa Plata
│   │   └── metricas_optimizacion_e3.csv     # Benchmark cuantitativo Antes vs. Después (E3)
│   └── publicado/
│       ├── observatorio_pescaderia_valencia_oro.csv  # Dataset final curado (0 PII, 0 nulos)
│       └── LICENSE                                   # Licencia Abierta CC BY 4.0
│
├── docs/
│   ├── etica-datos.md           # Declaración maestro de Ética, Legalidad, ToS y Cero PII
│   ├── relatoria-E1.md          # Relatoría técnica de la entrega E1
│   ├── relatoria-E2.md          # Relatoría técnica de la entrega E2 (Geoespacial y Linaje)
│   ├── relatoria-E3.md          # Relatoría técnica de la entrega E3 (Optimización y Publicación)
│   ├── E0/
│   │   ├── propuesta.md         # Documento maestro de propuesta y arquitectura E0
│   │   └── ENTREGA.md           # Ficha técnica y checklist de git tag e0
│   ├── E1/
│   │   ├── limpieza.ipynb       # Notebook interactivo de limpieza y calidad Pandera
│   │   └── ENTREGA.md           # Ficha técnica y checklist de git tag e1
│   ├── E2/
│   │   ├── geoespacial.ipynb    # Notebook interactivo de análisis geoespacial
│   │   ├── mapa_observatorio.html # Mapa interactivo Folium de la red de abasto
│   │   ├── mapa_observatorio.png  # Cartografía estática de alta resolución
│   │   └── ENTREGA.md           # Ficha técnica y checklist de git tag e2
│   └── E3/
│       ├── datasheet.md         # Datasheet for Datasets (Gebru et al.)
│       └── ENTREGA.md           # Ficha ejecutiva de optimización y checklist de git tag e3
│
├── src/
│   ├── extractor_bronce.py      # Motor de extracción y captura capa Bronce
│   ├── pipeline_plata_oro.py    # Pipeline vectorizado de Calidad Pandera y Capa Oro
│   ├── fuente_geoespacial.py    # Módulo geoespacial vectorizado y mapas Folium/PNG
│   ├── linaje_e2.py             # Motor de linaje criptográfico O(1) con SHA-256
│   └── benchmark_e3.py          # Auditoría y benchmark Antes vs. Después (E3)
│
├── requirements.txt             # Dependencias del proyecto
└── README.md                    # Documentación principal
```

---

## 🚀 Inicio Rápido

```bash
# 1. Clonar el repositorio
git clone https://github.com/<tu-usuario>/observatorio-pescaderia-valencia.git
cd observatorio-pescaderia-valencia

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar el flujo completo de datos optimizado y benchmark E3
python src/extractor_bronce.py
python src/pipeline_plata_oro.py
python src/fuente_geoespacial.py
python src/linaje_e2.py
python src/benchmark_e3.py
```

---

## 📋 Documentación de Entregas
- **[Entrega E0 - Propuesta y Arranque](docs/E0/propuesta.md)** | **[Ficha E0](docs/E0/ENTREGA.md)**
- **[Entrega E1 - Capa Plata y Puerta de Calidad](docs/E1/ENTREGA.md)** | **[Relatoría E1](docs/relatoria-E1.md)** | **[Notebook E1](docs/E1/limpieza.ipynb)**
- **[Entrega E2 - Geoespacial, Ética y Linaje](docs/E2/ENTREGA.md)** | **[Relatoría E2](docs/relatoria-E2.md)** | **[Declaración Ética](docs/etica-datos.md)** | **[Mapa Interactivo](docs/E2/mapa_observatorio.html)**
- **[Entrega E3 - Capa Oro, Optimización y Dataset Publicado](docs/E3/ENTREGA.md)** | **[Relatoría E3](docs/relatoria-E3.md)** | **[Datasheet for Datasets](docs/E3/datasheet.md)** | **[Dataset Publicado](data/publicado/observatorio_pescaderia_valencia_oro.csv)**
- **[Entrega Final E4 - Demo Day, Pitch y Reporte Ejecutivo](docs/E4/ENTREGA.md)** | **[Reporte Final PDF](docs/reporte-final.pdf)** | **[Guion Pitch 7 min](docs/E4/pitch_demo_day.md)**

---

## 🎤 Entrega Final E4: Demo en Vivo y Reporte Técnico Ejecutivo

- **Reporte Técnico Ejecutivo Completo (PDF):** [docs/reporte-final.pdf](docs/reporte-final.pdf)
- **Guion de Pitch (7 min) + 10 Preguntas de Jurado:** [docs/E4/pitch_demo_day.md](docs/E4/pitch_demo_day.md)

### Ejecutar Demo en Vivo (Demo Day < 5 segundos)
```bash
python src/demo_en_vivo.py
```

---

## 📊 Laboratorio Estadístico (U3–U5) y Tablero Público Streamlit

- **Unidad 3 — Series de Tiempo y Pronósticos:** [`laboratorio/01_series_tiempo_e1.ipynb`](laboratorio/01_series_tiempo_e1.ipynb) | [`src/modelos_series_tiempo.py`](src/modelos_series_tiempo.py)
- **Unidad 4 — Diseño de Experimentos Factorial:** [`laboratorio/02_experimento_factorial_e2.ipynb`](laboratorio/02_experimento_factorial_e2.ipynb) | [`src/experimento_factorial.py`](src/experimento_factorial.py)
- **Unidad 5 — Análisis Multivariado (PCA & MANOVA):** [`laboratorio/03_multivariado_pca_manova_e3.ipynb`](laboratorio/03_multivariado_pca_manova_e3.ipynb) | [`src/multivariado_e3.py`](src/multivariado_e3.py)

### Levantar el Tablero Interactivo en Streamlit
```bash
python -m streamlit run tablero/app.py
```
