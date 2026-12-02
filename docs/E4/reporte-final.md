# Reporte Técnico Ejecutivo Final: Observatorio de Precios y Disponibilidad para la Pescadería Valencia

- **Proyecto:** Observatorio de Precios y Disponibilidad — Pescadería Valencia (*Trusted Data Lab*)
- **Entrega:** `[E4]` Demo Day, Pitch y Reporte Final (Tag Git: `e4`)
- **Autor / Lead Data Engineer & PSP:** Felipe Sandoval
- **Cliente / Dominio:** Pescadería Valencia (Colima y Manzanillo, Colima, México)
- **Fecha:** 1 de diciembre de 2026
- **Licencia del Dataset Publicado:** Creative Commons Attribution 4.0 International (**CC BY 4.0**)

---

## 1. Resumen Ejecutivo y Las 3 Preguntas del Cliente

**Pescadería Valencia** enfrenta dos riesgos críticos en su operación diaria en Colima y Manzanillo: la **inestabilidad de abasto** de especies frescas clave (**Mojarra Fresca Entera**, **Huachinango del Pacífico** y **Filete de Pez Vela**) durante la temporada de lluvias y huracanes (septiembre–octubre), y la **volatilidad imprevista de precios** frente a picos de demanda en Cuaresma/Semana Santa (febrero–abril).

Para transformar esta incertidumbre en decisiones basadas en evidencia, se construyó un observatorio de datos reproducible bajo arquitectura **Medallion** (`Bronce -> Cuarentena/Plata -> Oro -> Geoespacial -> Linaje -> Publicado`), optimizado cuantitativamente y respaldado por trazabilidad criptográfica. A continuación se responden las **tres preguntas fundamentales del cliente** con evidencia verificable del repositorio:

### (a) ¿De dónde salen los datos?
Los datos provienen de tres fuentes públicas y geoespaciales verificables, documentadas en `data/bronce/metadatos_extraccion.json` y `docs/etica-datos.md`:
1. **Precios Mayoristas (SNIIM — Secretaría de Economía):** Cotizaciones semanales de referencia para el corredor Occidente (Mercado del Mar Zapopan / puntos regionales), capturadas respetando políticas de cortesía (`Crawl-delay: 5s` y `User-Agent` explícito).
2. **Variables Hidrometeorológicas y Oceanográficas (Open-Meteo Historical & Marine API):** Precipitación acumulada (mm), velocidad y ráfagas máximas de viento (km/h) y altura de oleaje (m) geolocalizadas en el litoral de Manzanillo (`19.0522° N, -104.3158° W`), bajo licencia abierta CC BY 4.0.
3. **Red Logística Geoespacial (SEMAR / Capitanía de Puerto / INEGI):** Catálogo vectorial WGS84 (`EPSG:4326`) de **5 nodos logísticos reales** centrados en **Pescadería Valencia (Matriz Marimar, Av. Elías Zamora Verduzco, Manzanillo, Colima)**, conectando Muelle San Pedrito, Cooperativa Cuyutlán, Granjas Acuícolas de Armería/Tecomán y Mercado del Mar de Zapopan en `data/plata/nodos_logisticos_colima.geojson`.

### (b) ¿Cómo sabemos que es cierto?
La veracidad de cada cifra publicada se garantiza mediante tres barreras técnicas automatizadas:
1. **Puerta de Calidad Formal con Pandera (`src/pipeline_plata_oro.py`):** Valida tipos de datos, especies permitidas, precios estrictamente positivos (`> 0`), consistencia lógica (`min <= frecuente <= max` con tolerancia flotante de `0.05`) y límites físicos meteorológicos (`viento 0–250 km/h`, `oleaje 0–15 m`). Todo registro corrupto es aislado en `data/cuarentena/registros_invalidos.csv` con su `motivo_rechazo` explícito (tasa de aislamiento controlada de `2.70%` sobre los 111 registros evaluados, 3 casos de control rechazados y 108 aprobados).
2. **Preservación Estadística de Señales Reales:** Mediante **IQR estratificado por `(producto_foco, temporada)`**, el sistema distingue entre errores de captura (winsorizados fuera de `3.0 * IQR`) y picos legítimos de mercado (Cuaresma y cierres de puerto en septiembre–octubre).
3. **Trazabilidad Criptográfica Extremo a Extremo (`src/linaje_e2.py`):** Cada una de las 27 filas de Capa Oro posee un identificador `linaje_id` y un hash `SHA-256` (`hash_origen_chunk`) vinculable al bloque exacto en Capa Bronce (`data/oro/linaje_registros.csv` y `data/oro/grafo_linaje_e2.json` bajo estándar W3C PROV).

### (c) ¿Por qué se puede confiar en el sistema?
1. **Cero Valores Nulos y Cero PII:** El dataset publicado (`data/publicado/observatorio_pescaderia_valencia_oro.csv`) tiene `0` valores nulos y `0` datos personales identificables (cumplimiento estricto con la LFPDPPP).
2. **Automatización Auditable (CI/CD):** GitHub Actions (`.github/workflows/extractor.yml`) ejecuta semanalmente el pipeline completo y corre aserciones automáticas antes de persistir cambios.
3. **Eficiencia Medida y Documentación Abierta:** La optimización E3 redujo el pico de memoria RAM en **65.34%** (`2,445.61 KB -> 847.53 KB`) y aceleró la ejecución total en **8.95%**, con publicación bajo licencia **CC BY 4.0** y ficha técnica estándar *Datasheets for Datasets* (`docs/E3/datasheet.md`).

---

## 2. Arquitectura Medallion y Guía de Reproducibilidad / Operación

### 2.1 Diagrama Esquemático del Pipeline
```text
+-----------------------------------------------------------------------+
| 1. CAPA BRONCE (Inmutable / Raw) - src/extractor_bronce.py            |
|    SNIIM + Open-Meteo -> data/bronce/precios_clima_historico_36p.csv  |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
| 2. PUERTA DE CALIDAD PANDERA (Vectorizada) - src/pipeline_plata_oro.py|
|    +-- [RECHAZADOS] -> data/cuarentena/registros_invalidos.csv (3)    |
|    +-- [APROBADOS]  -> 108 registros válidos (0 nulos remanentes)     |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
| 3. CAPA PLATA (Curada / Estadística)                                  |
|    Imputación MCAR/MAR + IQR Estratificado + MinMax/ZScore + dtypes   |
|    -> data/plata/datos_limpios.csv                                    |
+-------------------+-------------------------------+-------------------+
                    |                               |
                    v                               v
+-----------------------------------+   +-------------------------------+
| 4a. CAPA GEOESPACIAL              |   | 4b. CAPA ORO ANALÍTICA        |
|     src/fuente_geoespacial.py     |   |     Agregación Mensual (27)   |
|     7 nodos WGS84 + Folium/PNG    |   |     CV%, Vulnerabilidad, etc. |
+-------------------+---------------+   +---------------+---------------+
                    |                                   |
                    +-----------------+-----------------+
                                      |
                                      v
+-----------------------------------------------------------------------+
| 5. MOTOR DE LINAJE O(1) Y BENCHMARK E3                                |
|    src/linaje_e2.py (SHA-256 W3C PROV) + src/benchmark_e3.py          |
|    -> data/oro/dataset_analitico.csv + metricas_optimizacion_e3.csv   |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
| 6. PUBLICACIÓN ABIERTA (CC BY 4.0)                                    |
|    data/publicado/observatorio_pescaderia_valencia_oro.csv + LICENSE  |
+-----------------------------------------------------------------------+
```

### 2.2 Reproducibilidad y Operación Local / CI/CD
- **Dependencias (`requirements.txt`):** `requests`, `pandas`, `numpy`, `python-dateutil`, `scikit-learn`, `pandera>=0.20`, `jupyter`, `nbformat`, `geopandas`, `shapely`, `folium`, `matplotlib`, `fpdf2`, `reportlab`.
- **Orquestación Autónoma (`.github/workflows/extractor.yml`):** Se ejecuta cada lunes a las `06:00 UTC` (`00:00` hora de Colima) mediante `cron: '0 6 * * 1'` o manualmente vía `workflow_dispatch`, corriendo las 4 etapas, el benchmark E3 y validaciones automáticas en Python. Sin necesidad de secretos o llaves privadas externas.

**Pasos exactos para reproducir desde cero:**
```bash
git clone https://github.com/<usuario>/observatorio-pescaderia-valencia.git
cd observatorio-pescaderia-valencia
pip install -r requirements.txt
python src/extractor_bronce.py
python src/pipeline_plata_oro.py
python src/fuente_geoespacial.py
python src/linaje_e2.py
python src/benchmark_e3.py
python src/demo_en_vivo.py
```

---

## 3. Resultados Consolidados de E0 a E3

### 3.1 Calidad y Limpieza (`E1`)
- **Evaluación total:** `111` registros (`108` históricos de 36 semanas × 3 especies + `3` casos de control anómalos).
- **Cuarentena (`2.70%`):** Aisló `Salmón Atlántico Importado` (especie no autorizada), precios negativos (`-45.0` y `-20.0`) e inconsistencia de precios/viento imposible (`480.0 km/h`).
- **Imputación y Outliers:** Interpolación lineal temporal (**MCAR**) para telemetría climática, mediana condicionada por `(producto, temporada)` (**MAR**) para precios y **IQR estratificado** preservando el alza real de Semana Santa y huracanes. Rango limpio resultante: `$74.38` a `$241.14 MXN/kg` (promedio general `$128.52 MXN/kg`, `0` nulos).

### 3.2 Enriquecimiento Geoespacial, Ética y Linaje (`E2`)
- **Red Geoespacial:** `5` nodos logísticos reales conectados mediante `4` rutas hacia **Pescadería Valencia (Matriz Marimar, Av. Elías Zamora Verduzco, Manzanillo — `19.1158° N, -104.3312° W`)** y `1` polígono de alerta marítima en Manzanillo–Cuyutlán, exportados en GeoJSON (`EPSG:4326`), mapa interactivo (`docs/E2/mapa_observatorio.html`) y mapa estático (`docs/E2/mapa_observatorio.png`).
- **Ética y Legalidad (`docs/etica-datos.md`):** Cumplimiento de ToS, ODbL (OpenStreetMap), CC BY 4.0 (Open-Meteo), política Cero PII y transparencia metodológica.
- **Linaje SHA-256:** `100%` de cobertura (`27/27` registros Oro trazados hasta sus `periodo_id` de Bronce en `data/oro/linaje_registros.csv` y `data/oro/grafo_linaje_e2.json`).

### 3.3 Optimización Medida y Dataset Publicado (`E3`)
Resultados reales registrados en `data/oro/metricas_optimizacion_e3.csv` (`time.perf_counter()` y `tracemalloc`):

| Módulo | Tiempo Antes (s) | Tiempo Después (s) | Mejora Tiempo (%) | RAM Pico Antes (KB) | RAM Pico Después (KB) | Reducción RAM (%) | Fallos (Antes -> Después) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `src/extractor_bronce.py` | 0.0804 | 0.0691 | +14.05% | 650.01 | 406.35 | -37.49% | 0 -> 0 |
| `src/pipeline_plata_oro.py` | 1.2099 | 1.2079 | +0.17% | 2445.61 | 847.53 | **-65.34%** | 3 -> 0 |
| `src/fuente_geoespacial.py` | 0.0681 | 0.0902 | -32.45% | 5.77 | 15.52 | -168.98% | 0 -> 0 |
| `src/linaje_e2.py` | 0.8502 | 0.6437 | **+24.29%** | 322.75 | 311.25 | -3.56% | 0 -> 0 |
| **TOTAL PIPELINE E3** | **2.2086** | **2.0109** | **+8.95%** | **2445.61** | **847.53** | **-65.34%** | **3 -> 0** |

El dataset curado (`data/publicado/observatorio_pescaderia_valencia_oro.csv`) está publicado bajo licencia **CC BY 4.0** (`data/publicado/LICENSE`) y documentado en `docs/E3/datasheet.md`.

### 3.4 Hallazgos Estadísticos Avanzados (Unidades 3, 4 y 5)
1. **Series de Tiempo y Pronósticos (`laboratorio/01_series_tiempo_e1.ipynb`):** Descomposición multiplicativa óptima en las 3 especies; correlación cruzada precio–oleaje de `r=0.733` en Huachinango y Pez Vela vs. `r=0.508` en Mojarra. En conjunto de prueba (6 semanas), **Holt** ganó en Mojarra (`MAPE=1.50%`) y Huachinango (`MAPE=1.13%`), y **SES** en Pez Vela (`MAPE=3.37%`), todos con residuos ruido blanco (`Ljung-Box p > 0.36`).
2. **Diseño Experimental Factorial (`laboratorio/02_experimento_factorial_e2.ipynb`):** Experimento $2^3$ (24 corridas) demostró significancia de `Parquet` (`p < 0.0001`) y concurrencia (`R² = 90.35%`, Levene `p=0.561`). El ANOVA $3 \times 3$ validó `IQR_Estratificado` como mejor estrategia de imputación, y el fraccionado $2^{4-1}$ ($I=ABCD$) logró un ahorro de **50%** en corridas.
3. **Análisis Multivariado PCA y MANOVA (`laboratorio/03_multivariado_pca_manova_e3.ipynb`):** `PC1 + PC2` explican **`88.82%`** de la varianza total (*Estrés Climático* `64.38%` + *Segmento Precio-Volumen* `24.44%`). El **MANOVA** confirmó perfiles estadísticamente distintos entre las 3 especies (`Lambda de Wilks = 0.0075, F = 55.53, p < 0.0001`), controlando el error Tipo I familiar.
4. **Tablero Interactivo (`tablero/app.py`):** Aplicación Streamlit de 4 pestañas integrando Capa Oro, pronósticos a 30 días, ANOVA factorial y mapa PCA/MANOVA.

---

## 4. Modelo de Negocio y Sostenibilidad

### 4.1 Segmento de Clientes (¿Quién pagaría?)
1. **Pescaderías minoristas y bodegas frías regionales** (como Pescadería Valencia en Colima y Manzanillo) que requieren anticipar compras antes de cierres de puerto o Semana Santa.
2. **Restaurantes de mariscos y hoteles costeros** en Manzanillo, Tecomán y Zona Metropolitana de Guadalajara que negocian menús y contratos de suministro mensual.
3. **Cooperativas pesqueras y distribuidores mayoristas del Pacífico Central**, interesados en benchmarking transparente de precios y riesgo climático.

### 4.2 Propuesta de Valor y Monetización
- **Propuesta de Valor:** Reducir mermas por compras de pánico y proteger el margen bruto (`5%–12%` estimado en temporadas críticas) mediante alertas tempranas de desabasto y pronósticos de precios a 30 días.
- **Esquema de Monetización (*Data-as-a-Service*):**
  - *Nivel Abierto (Freemium / CC BY 4.0):* Dataset histórico mensual publicado para academia y transparencia sectorial.
  - *Suscripción Mensual B2B ($499 – $1,499 MXN/mes por sucursal):* Acceso semanal a tablero de alertas de puerto cerrado, índice de vulnerabilidad climática y pronóstico de precio por especie vía WhatsApp/API ligera.

### 4.3 Estructura Realista de Costos Operativos
- **Infraestructura Cloud y Fuentes de Datos:** **`$0 MXN/mes`** aprovechando GitHub Actions (tier gratuito para repositorios públicos/académicos), Open-Meteo (API abierta gratuita sin clave) y SNIIM (datos públicos).
- **Mantenimiento Técnico:** `2–4 horas/mes` de ingeniero de datos para revisión de bitácoras CI/CD, actualización de esquemas Pandera y monitoreo de cambios HTML en portales públicos.

---

## 5. Relatoría Final de Aprendizaje (E0 a E4)

### 5.1 Historia Cronológica del Proyecto
- **E0 (Arranque y Captura):** Entrevista de campo con Angel Montes Valencia, definición de las 3 preguntas analíticas, creación de `src/extractor_bronce.py` (108 registros semanales) y automatización inicial en GitHub Actions.
- **E1 (Capa Plata y Puerta de Calidad):** Implementación de Pandera, aislamiento activo en Cuarentena, imputación MCAR/MAR y diseño de IQR estratificado.
- **E2 (Geoespacial, Ética y Linaje):** Integración de 7 nodos logísticos en GeoPandas/Folium, marco legal/Cero PII (`docs/etica-datos.md`) y linaje criptográfico SHA-256.
- **E3 (Optimización y Publicación):** Perfilado con `tracemalloc` y `perf_counter`, vectorización de reglas, reducción de RAM en `65.34%`, publicación CC BY 4.0 y *Datasheet for Datasets*.
- **E4 (Demo Day y Reporte Final):** Consolidación ejecutiva en PDF, guion cronometrado de 7 minutos, demo en vivo (`src/demo_en_vivo.py`) y cierre PSP.

### 5.2 Decisiones Técnicas y Defectos Críticos Superados (`calidad/defectos-felipe.csv`)
Durante el ciclo PSP se registraron y resolvieron **15+ defectos**, destacando los más críticos:
- **`DEF-01` (Cobertura Estacional):** Se recalibró la fecha de inicio de la serie a junio de 2025 para garantizar cobertura simultánea de lluvias (sep–oct) y Cuaresma (feb–abr).
- **`DEF-05` (Destrucción de Señal por Outliers Globales):** Un filtro Z-Score global recortaba los picos legítimos de Semana Santa (`+50%`); se rediseñó hacia **IQR estratificado por `(producto, temporada)`**.
- **`DEF-07` (Precisión Flotante en Pandera):** Se añadió tolerancia épsilon de `0.05` en `min <= freq <= max` para evitar falsos rechazos por redondeo.
- **`DEF-09` (Dependencias Binarias GDAL):** `geopandas.to_file()` fallaba sin drivers C en el runner; se migró a `gdf.to_json()` nativo.
- **`DEF-13` y `DEF-14` (Cuellos de Botella en CPU/RAM):** Se eliminaron `df.iterrows()` en la Puerta de Calidad y los escaneos $O(N \times M)$ en linaje usando máscaras vectorizadas y `groupby().indices` en $O(1)$.

### 5.3 Lecciones Aprendidas
1. *La calidad no se borra, se segrega:* Enviar registros inválidos a Cuarentena con `motivo_rechazo` da visibilidad real al negocio sin contaminar los modelos.
2. *Medir antes de optimizar:* Usar `tracemalloc` evitó mantener optimizaciones contraproducentes (como copiar sub-DataFrames en diccionarios) y permitió reducir la RAM pico en más de un 65%.
3. *El linaje es la base de la confianza:* Poder rastrear un indicador mensual hasta su bloque SHA-256 original convierte un proyecto técnico en un activo auditable para el cliente final.
