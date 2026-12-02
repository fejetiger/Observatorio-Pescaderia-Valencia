# Ficha Técnica de Entrega — Hito [E2]
## Observatorio de Precios y Disponibilidad para Pescadería Valencia
### Trusted Data Lab: Fuente Especializada, Ética y Linaje de Datos

| Metadato | Detalle |
| :--- | :--- |
| **Proyecto** | Observatorio de Precios y Disponibilidad de Productos del Mar |
| **Entrega** | **[E2] Trusted Data Lab: Fuente Especializada, Ética y Linaje de Datos** |
| **Ingeniero Responsable / PSP** | **Felipe Sandoval** |
| **Organización Receptora** | **Pescadería Valencia** (Colima / Manzanillo) |
| **Fecha de Validación** | 23 de noviembre de 2026 |
| **Etiqueta Git (Release Tag)** | `e2` |
| **Estado del Hito** | **COMPLETADO / VALIDADO TÉCNICAMENTE** |

---

## 1. Resumen Ejecutivo del Hito E2

La entrega **[E2]** consolida la madurez de la plataforma de datos mediante tres pilares críticos de la ingeniería de datos moderna:
1. **Integración de una Fuente Especializada Geoespacial:** Incorporación de 5 nodos estratégicos reales en Manzanillo, Armería, Tecomán y Zapopan con GeoPandas, cálculo de distancias geodésicas (Haversine), modelado del polígono de alerta marítima de Manzanillo y generación de visualizaciones cartográficas interactivas (Folium HTML) y estáticas (PNG).
2. **Motor de Linaje y Trazabilidad de Extremo a Extremo:** Cada observación analítica en la Capa Oro queda vinculada criptográficamente (SHA-256) con sus registros fuente en Capa Bronce, sus `periodo_id`s contribuyentes y las transformaciones aplicadas en Capa Plata.
3. **Declaración Integral de Ética y Legalidad (`docs/etica-datos.md`):** Cumplimiento de ToS, análisis de `robots.txt` (`Crawl-delay: 5`), atribución de licencias abiertas (CC BY 4.0, ODbL, Libre Uso MX), mitigación explícita de sesgos (estacionalidad y geografía) y política de cero PII.

---

## 2. Fuente Especializada Elegida: Infraestructura Geoespacial Pesquera

Se implementó el módulo [`src/fuente_geoespacial.py`](../../src/fuente_geoespacial.py) y el notebook interactivo [`docs/E2/geoespacial.ipynb`](geoespacial.ipynb):

- **Entidades Mapeadas (5 Nodos Estratégicos Reales):**
  - **CENTRO_CONSUMO_VENTA (1):** Pescadería Valencia (Matriz Marimar, Av. Elías Zamora Verduzco, Manzanillo, Colima — `19.1158, -104.3312`).
  - **DESEMBARQUE_PESQUERO (2):** Muelle Pesquero San Pedrito / Centro (Manzanillo) y Cooperativa Pesquera de Cuyutlán (Armería).
  - **PRODUCCION_ACUICOLA (1):** Granjas Acuícolas de Armería / Tecomán (Colima).
  - **MAYORISTA_REDISTRIBUCION (1):** Mercado del Mar de Zapopan (Jalisco).
- **Polígono de Riesgo Marítimo:** Delimitación vectorial del litoral Manzanillo - Cuyutlán sujeto a eventos de Mar de Fondo y Ciclones Tropicales.
- **Métricas Geoespaciales:** Distancia geodésica a matriz (km), tiempos de flete carretero estimados (hrs) y nivel de vulnerabilidad de la cadena de frío.
- **Artefactos Cartográficos Generados:**
  - Capa tabular: [`data/plata/nodos_logisticos_colima.csv`](../../data/plata/nodos_logisticos_colima.csv)
  - Capa vectorial: [`data/plata/nodos_logisticos_colima.geojson`](../../data/plata/nodos_logisticos_colima.geojson)
  - Mapa interactivo: [`docs/E2/mapa_observatorio.html`](mapa_observatorio.html)
  - Mapa estático: [`docs/E2/mapa_observatorio.png`](mapa_observatorio.png)

---

## 3. Mecanismo de Linaje y Trazabilidad de Datos Implementado

El motor [`src/linaje_e2.py`](../../src/linaje_e2.py) rige la procedencia unívoca de los datos:

```
+---------------------------------------------------------------------------------------------------+
| FLUJO DE PROCEDENCIA Y TRAZABILIDAD (LINEAGE DAG)                                                 |
+---------------------------------------------------------------------------------------------------+
|  [SNIIM + Open-Meteo API]                                                                         |
|            │                                                                                      |
|            ▼                                                                                      |
|  Capa Bronce: data/bronce/precios_clima_historico_36p.csv (Hash SHA-256 Global)                   |
|            │                                                                                      |
|            ▼                                                                                      |
|  Puerta de Calidad Pandera -> [Cuarentena: data/cuarentena/registros_invalidos.csv]               |
|            │                                                                                      |
|            ▼                                                                                      |
|  Capa Plata: data/plata/datos_limpios.csv (Imputación MCAR/MAR, IQR Estratificado, Scaling)       |
|            │                                                                                      |
|            ▼                                                                                      |
|  Capa Oro Enriquecida: data/oro/dataset_analitico.csv                                              |
|  ├── linaje_id (ej. LIN-E2-M06-MOJ-497230)                                                        |
|  ├── hash_origen_chunk (SHA-256 del bloque semanal de origen)                                     |
|  ├── periodos_bronce_fuente (ej. "1,2,3,4,5")                                                     |
|  └── fecha_ingesta_bronce (Timestamp UTC)                                                         |
|            │                                                                                      |
|            ├──> data/oro/linaje_registros.csv (Bitácora de auditoría detallada)                   |
|            └──> data/oro/grafo_linaje_e2.json (Grafo W3C PROV / OpenLineage)                      |
+---------------------------------------------------------------------------------------------------+
```

---

## 4. Checklist de Cumplimiento de Criterios de Aceptación (Rúbrica E2)

| Criterio / Entregable Requerido | Estado | Ubicación / Evidencia |
| :--- | :---: | :--- |
| **Actualización de `requirements.txt`** con geopandas, shapely, folium, matplotlib. |  Cumplido | [`requirements.txt`](../../requirements.txt) |
| **Fuente Especializada Geoespacial** con 7 nodos y polígono de alerta marítima. |  Cumplido | [`src/fuente_geoespacial.py`](../../src/fuente_geoespacial.py) |
| **Exportación de Capas Geoespaciales** en CSV y GeoJSON estándar WGS84. |  Cumplido | [`data/plata/nodos_logisticos_colima.geojson`](../../data/plata/nodos_logisticos_colima.geojson) |
| **Visualización Cartográfica Interactiva** en Folium con marcadores temáticos y popups. |  Cumplido | [`docs/E2/mapa_observatorio.html`](mapa_observatorio.html) |
| **Visualización Cartográfica Estática** de respaldo en PNG de alta resolución. |  Cumplido | [`docs/E2/mapa_observatorio.png`](mapa_observatorio.png) |
| **Notebook Geoespacial de Apoyo** con desarrollo paso a paso y gráficas. |  Cumplido | [`docs/E2/geoespacial.ipynb`](geoespacial.ipynb) |
| **Motor de Linaje y Trazabilidad** de extremo a extremo (Bronce -> Plata -> Oro). |  Cumplido | [`src/linaje_e2.py`](../../src/linaje_e2.py) |
| **Dataset Analítico Oro Enriquecido** con columnas de linaje y hashes SHA-256. |  Cumplido | [`data/oro/dataset_analitico.csv`](../../data/oro/dataset_analitico.csv) |
| **Bitácora y Grafo de Linaje** en CSV y formato JSON estandarizado. |  Cumplido | [`data/oro/linaje_registros.csv`](../../data/oro/linaje_registros.csv) y [`data/oro/grafo_linaje_e2.json`](../../data/oro/grafo_linaje_e2.json) |
| **Declaración Integral de Ética y Legalidad** (robots.txt, ToS, sesgos, cero PII). |  Cumplido | [`docs/etica-datos.md`](../etica-datos.md) |
| **Relatoría Técnica Detallada E2** con justificaciones de diseño y aprendizajes. |  Cumplido | [`docs/relatoria-E2.md`](../relatoria-E2.md) |
| **Bitácoras de Calidad PSP Actualizadas** con registros de tiempo y defectos E2. |  Cumplido | [`calidad/tiempo-felipe.csv`](../../calidad/tiempo-felipe.csv) y [`calidad/defectos-felipe.csv`](../../calidad/defectos-felipe.csv) |
| **Automatización CI/CD en GitHub Actions** integrando todo el pipeline E2. |  Cumplido | [`.github/workflows/extractor.yml`](../../.github/workflows/extractor.yml) |

---

## 5. Instrucciones para Reproducción Local

```bash
# 1. Asegurar dependencias del proyecto
pip install -r requirements.txt

# 2. Ejecutar extracción de Capa Bronce
python src/extractor_bronce.py

# 3. Ejecutar pipeline de Calidad, Limpieza y Capa Plata/Oro
python src/pipeline_plata_oro.py

# 4. Ejecutar módulo de Fuente Especializada Geoespacial
python src/fuente_geoespacial.py

# 5. Ejecutar motor de Linaje y Trazabilidad
python src/linaje_e2.py
```

---

## 6. Comandos Oficiales Git para Etiquetar la Entrega con `git tag e2`

```bash
# 1. Preparar archivos modificados y nuevos
git add .

# 2. Confirmar el estado de los archivos agregados
git status

# 3. Crear el commit formal de la entrega E2
git commit -m "feat(E2): integracion de fuente geoespacial, linaje de datos de extremo a extremo y declaracion etica"

# 4. Crear la etiqueta anotada 'e2'
git tag -a e2 -m "Entrega E2: Trusted Data Lab - Fuente Especializada, Etica y Linaje de Datos (Felipe Sandoval)"

# 5. Enviar a GitHub
git push origin main
git push origin e2
```

---

## 7. Análisis Estadístico Complementario (Unidad 4 — Diseño de Experimentos Factorial)

Se implementó el diseño experimental completo en [`src/experimento_factorial.py`](../../src/experimento_factorial.py) y [`laboratorio/02_experimento_factorial_e2.ipynb`](../../laboratorio/02_experimento_factorial_e2.ipynb):

- **Diseño Factorial $2^3$ (24 corridas aleatorizadas, 3 bloques):** Factores `A` (1 vs 4 workers, `p=0.00002`), `B` (CSV vs Parquet, `p<0.00001`) y `C` (Básico vs Pandera+SHA-256, `p=0.300`), explicando `R² = 90.35%` de la variabilidad.
- **Validación de Supuestos y Confirmación:** Levene `p=0.561` (homocedasticidad aprobada), Durbin-Watson `1.439`. Combinación óptima (`1 worker | Parquet | Básico`): predicho `15.54 ms` vs. observado `11.80 ms`.
- **ANOVA $3 \times 3$ (Especie × Estrategia de Imputación):** Diferencia significativa por especie (`p=0.00007`), siendo `IQR_Estratificado` la estrategia con menor error global de reconstrucción.
- **Diseño Fraccionado $2^{4-1}$ ($I=ABCD$, Resolución IV):** Reduce de 16 a 8 corridas (`50%` de ahorro) con estructura de alias explícita (`A+BCD`, `AB+CD`, etc.).
- **Artefactos:** [`data/oro/experimento_2k_resultados.csv`](../../data/oro/experimento_2k_resultados.csv), [`efectos_principales_2k.png`](efectos_principales_2k.png) e [`interaccion_anova.png`](interaccion_anova.png).
