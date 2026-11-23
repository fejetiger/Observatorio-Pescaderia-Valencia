# Observatorio de Precios y Disponibilidad: Pescadería Valencia

[![Pipeline Medallion & Linaje](https://github.com/usuario/observatorio-pescaderia-valencia/actions/workflows/extractor.yml/badge.svg)](https://github.com/usuario/observatorio-pescaderia-valencia/actions/workflows/extractor.yml)
[![Entrega E0](https://img.shields.io/badge/Entrega-E0%20(Completado)-brightgreen.svg)](#)
[![Entrega E1](https://img.shields.io/badge/Entrega-E1%20(Completado)-brightgreen.svg)](#)
[![Entrega E2](https://img.shields.io/badge/Entrega-E2%20(Completado)-brightgreen.svg)](#)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](#)
[![GeoPandas](https://img.shields.io/badge/Geoespacial-GeoPandas%20%7C%20Folium-green.svg)](#)
[![Linaje de Datos](https://img.shields.io/badge/Linaje-SHA--256%20W3C%20PROV-blueviolet.svg)](#)

> **Trusted Data Lab:** Plataforma de analítica predictiva, observabilidad de la cadena de suministro marina y gobernanza de datos para **Pescadería Valencia** en Colima y Manzanillo, México.

---

## 🎯 Objetivo General
Anticipar y mitigar el desabasto y la volatilidad imprevista en el precio de adquisición de pescados frescos clave (**Mojarra Fresca Entera**, **Huachinango del Pacífico** y **Filete de Pez Vela**) mediante la ingesta continua, modelado, correlación analítica entre precios mayoristas (SNIIM) y variables hidrometeorológicas del litoral de Colima, respaldado por trazabilidad criptográfica de datos y análisis geoespacial de la red de abasto.

---

## 📁 Estructura del Repositorio

```
observatorio-pescaderia-valencia/
│
├── .github/
│   └── workflows/
│       └── extractor.yml         # GitHub Actions: Orquestador Medallion, Geoespacial y Linaje
│
├── calidad/
│   ├── tiempo-felipe.csv        # Bitácora PSP de gestión de tiempos por fase (E0, E1 y E2)
│   └── defectos-felipe.csv      # Bitácora PSP de registro y remoción de defectos (E0, E1 y E2)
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
│   └── oro/
│       ├── dataset_analitico.csv            # Dataset analítico enriquecido con columnas de linaje
│       ├── linaje_registros.csv             # Bitácora formal de procedencia registro a registro
│       ├── grafo_linaje_e2.json             # Grafo formal de linaje (W3C PROV / OpenLineage)
│       └── metadatos_pipeline_e1.json       # Auditoría de calidad de Capa Plata
│
├── docs/
│   ├── etica-datos.md           # Declaración maestro de Ética, Legalidad, ToS y Cero PII
│   ├── relatoria-E1.md          # Relatoría técnica de la entrega E1
│   ├── relatoria-E2.md          # Relatoría técnica de la entrega E2 (Geoespacial y Linaje)
│   ├── E0/
│   │   ├── propuesta.md         # Documento maestro de propuesta y arquitectura E0
│   │   └── ENTREGA.md           # Ficha técnica y checklist de git tag e0
│   ├── E1/
│   │   ├── limpieza.ipynb       # Notebook interactivo de limpieza y calidad Pandera
│   │   └── ENTREGA.md           # Ficha técnica y checklist de git tag e1
│   └── E2/
│       ├── geoespacial.ipynb    # Notebook interactivo de análisis geoespacial
│       ├── mapa_observatorio.html # Mapa interactivo Folium de la red de abasto
│       ├── mapa_observatorio.png  # Cartografía estática de alta resolución
│       └── ENTREGA.md           # Ficha técnica y checklist de git tag e2
│
├── src/
│   ├── extractor_bronce.py      # Motor de extracción y captura capa Bronce
│   ├── pipeline_plata_oro.py    # Pipeline de integración, Calidad Pandera y Capa Oro base
│   ├── fuente_geoespacial.py    # Módulo de integración vectorial geoespacial y mapas
│   └── linaje_e2.py             # Motor de linaje criptográfico SHA-256 y trazabilidad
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

# 3. Ejecutar el flujo completo de datos
python src/extractor_bronce.py
python src/pipeline_plata_oro.py
python src/fuente_geoespacial.py
python src/linaje_e2.py
```

---

## 📋 Documentación de Entregas
- **[Entrega E0 - Propuesta y Arranque](docs/E0/propuesta.md)** | **[Ficha E0](docs/E0/ENTREGA.md)**
- **[Entrega E1 - Capa Plata y Puerta de Calidad](docs/E1/ENTREGA.md)** | **[Relatoría E1](docs/relatoria-E1.md)** | **[Notebook E1](docs/E1/limpieza.ipynb)**
- **[Entrega E2 - Geoespacial, Ética y Linaje](docs/E2/ENTREGA.md)** | **[Relatoría E2](docs/relatoria-E2.md)** | **[Declaración Ética](docs/etica-datos.md)** | **[Mapa Interactivo](docs/E2/mapa_observatorio.html)**

---
**Responsable del Proyecto:** Felipe Sandoval | Lead Data Engineer  
**Contacto Operativo:** Pescadería Valencia (Colima / Manzanillo)
