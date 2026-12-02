# Ficha Técnica del Dataset (*Datasheet for Datasets*)

> **Estándar de Referencia:** Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Iii, H. D., & Crawford, K. (2021). *Datasheets for Datasets*. Communications of the ACM, 64(12), 86–92.

- **Nombre del Dataset:** Observatorio de Precios y Disponibilidad para la Pescadería Valencia — Capa Oro Analítica (`observatorio_pescaderia_valencia_oro.csv`)
- **Versión:** `1.0.0` (Entrega E3)
- **Fecha de Publicación:** 30 de noviembre de 2026
- **Autor / Curador:** Felipe Sandoval (Lead Data Engineer & PSP)
- **Licencia:** Creative Commons Attribution 4.0 International (**CC BY 4.0**) — Ver [LICENSE](../../data/publicado/LICENSE)

---

## 1. Motivación (Motivation)

### 1.1 ¿Para qué propósito fue creado este dataset?
Este dataset fue creado dentro de la iniciativa **Trusted Data Lab** para resolver una problemática operativa y financiera real en **Pescadería Valencia** (ubicada en Colima y Manzanillo, Colima, México): la alta volatilidad imprevista en los precios de adquisición de pescados frescos de mayor rotación (**Mojarra**, **Huachinango** y **Filete de Pez Vela**) y las disrupciones intermitentes en el abastecimiento ocasionadas por cierres de puerto durante la temporada de lluvias/huracanes (septiembre–octubre) frente a los picos de demanda en Cuaresma/Semana Santa (febrero–abril).

El conjunto de datos curado permite:
1. **Pronóstico de Precios (E1):** Modelar tendencias y variaciones esperadas a mediano plazo (30 días).
2. **Evaluación de Impacto Climático (E2):** Cuantificar la relación entre alertas meteorológicas, velocidad del viento, oleaje, días de puerto cerrado y escasez regional.
3. **Comparación Estacional Multivariada (E3):** Contrastar la estabilidad de oferta y precios entre temporada regular, temporada alta (Cuaresma) y temporada crítica de ciclones.

### 1.2 ¿Quién creó el dataset y en nombre de qué entidad?
El dataset fue diseñado, recolectado, validado, optimizado y curado por **Felipe Sandoval** en el marco del proyecto académico-aplicado *Trusted Data Lab*, con patrocinio conceptual y validación de dominio del propietario de **Pescadería Valencia** (Angel Montes Valencia).

---

## 2. Composición (Composition)

### 2.1 ¿Qué representan las instancias?
Cada fila del dataset publicado (`observatorio_pescaderia_valencia_oro.csv`) representa un **resumen analítico mensual agregado por especie** (granularidad `(mes, producto_foco)`), integrando indicadores de precios mayoristas, volumen disponible, condiciones hidrometeorológicas acumuladas, índices compuestos de riesgo de desabasto y metadatos criptográficos de linaje.

- **Total de registros:** 27 filas agregadas (9 meses observados × 3 especies foco), derivadas de 108 registros semanales aprobados en Capa Plata (36 periodos semanales históricos validados).
- **Especies foco cubiertas:**
  1. `Mojarra Fresca Entera` (*Oreochromis niloticus*, cultivo/estuarina)
  2. `Huachinango del Pacífico` (*Lutjanus peru*, pesca ribereña y mediana altura)
  3. `Filete de Pez Vela` (*Istiophorus platypterus*, pesca oceánica/costera)

### 2.2 Diccionario de Datos (Columnas y Tipos)

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `mes` | `int` | Número de mes calendario (1–12). |
| `producto_foco` | `str` | Especie pesquera monitoreada en el observatorio. |
| `periodos_observados` | `int` | Cantidad de semanas consolidadas en el mes para esa especie. |
| `temporada_dominante` | `str` | Jerarquía conceptual dominante (`ALTA_CUARESMA`, `BAJA_LLUVIAS`, `REGULAR`). |
| `precio_promedio_kg` | `float` | Precio frecuente promedio mensual en MXN/kg. |
| `precio_volatilidad_std` | `float` | Desviación estándar del precio frecuente en el mes (MXN/kg). |
| `precio_min_mensual` | `float` | Precio mínimo registrado en el mes (MXN/kg). |
| `precio_max_mensual` | `float` | Precio máximo registrado en el mes (MXN/kg). |
| `volumen_total_kg` | `float` | Disponibilidad acumulada estimada en el mes (kg). |
| `precipitacion_acumulada_mensual_mm` | `float` | Lluvia acumulada mensual en la zona costera (mm). |
| `viento_promedio_kmh` | `float` | Velocidad promedio del viento (km/h). |
| `viento_maximo_kmh` | `float` | Ráfaga máxima mensual registrada (km/h). |
| `altura_oleaje_promedio_m` | `float` | Altura promedio del oleaje en litoral de Manzanillo (m). |
| `dias_totales_cierre_puerto` | `int` | Suma de días con cierre operativo de puerto a embarcaciones menores. |
| `alertas_severas_count` | `int` | Conteo de semanas con alerta meteorológica `AMARILLA` o `ROJA`. |
| `semanas_escasez_critica` | `int` | Conteo de semanas clasificadas con `nivel_escasez == CRITICO`. |
| `coeficiente_variacion_precio_pct` | `float` | Volatilidad relativa mensual (`std / mean * 100`, en %). |
| `indice_vulnerabilidad_climatica` | `float` | Índice compuesto de riesgo climático en escala `[0.0, 10.0]`. |
| `riesgo_abasto_proyectado` | `str` | Clasificación operativa (`RIESGO_ESTABLE`, `RIESGO_MODERADO`, `RIESGO_ALTO_DESABASTO`). |
| `version_capa_oro` | `str` | Versión semántica del esquema de Capa Oro (`1.0.0`). |
| `timestamp_oro_utc` | `str` | Marca temporal ISO-8601 UTC de generación del registro Oro. |
| `linaje_id` | `str` | Identificador único universal de procedencia (`LIN-E2-MXX-PPP-HASH`). |
| `hash_origen_chunk` | `str` | Prefijo SHA-256 (16 hex) del bloque de datos crudos en Capa Bronce. |
| `periodos_bronce_fuente` | `str` | Lista de `periodo_id` en Capa Bronce que originaron la fila agregada. |
| `fecha_ingesta_bronce` | `str` | Timestamp UTC de captura original en Capa Bronce. |
| `estado_trazabilidad` | `str` | Estado de auditoría (`VERIFICADO_AUDITABLE`). |
| `version_linaje` | `str` | Versión del motor de trazabilidad (`2.0.0`). |

### 2.3 Integridad, Valores Faltantes y Privacidad (Cero PII)
- **Valores faltantes:** `0` nulos remanentes en todo el dataset publicado (`100%` completo).
- **Privacidad y Cero PII:** El dataset **no contiene** ningún dato personal identificable (PII). No existen nombres de pescadores, teléfonos, RFC, correos, direcciones domiciliarias de clientes ni registros transaccionales individuales. Toda la información corresponde a precios de mercado público y variables ambientales agregadas, en estricto cumplimiento con la LFPDPPP y [docs/etica-datos.md](../etica-datos.md).

---

## 3. Proceso de Recolección (Collection Process)

### 3.1 Fuentes Primarias y Mecanismos de Captura
1. **Precios Mayoristas de Pescados y Mariscos:** Sistema Nacional de Información e Integración de Mercados (**SNIIM** — Secretaría de Economía de México), tomando como referencia cotizaciones semanales del corredor comercial Occidente (Mercado del Mar Zapopan / puntos de referencia regional).
2. **Variables Hidrometeorológicas y Oceanográficas:** **Open-Meteo Historical & Marine Weather API** (datos abiertos bajo licencia CC BY 4.0) geolocalizados sobre el litoral de Manzanillo, Colima (`19.0522° N, -104.3158° W`).
3. **Contexto Geoespacial y Cierres de Puerto:** Inventario vectorial de 5 nodos logísticos reales (Pescadería Valencia Matriz Marimar en Av. Elías Zamora Verduzco, Muelle San Pedrito, Cooperativa Cuyutlán, Granjas Armería/Tecomán y Mercado del Mar Zapopan) con referencia a avisos de Capitanía de Puerto (SEMAR).

### 3.2 Periodo Temporal y Automatización
- **Cobertura temporal:** Serie calibrada de 36 periodos semanales consecutivos (2025–2026) cubriendo el ciclo completo de lluvias/huracanes y transición hacia temporada regular/Cuaresma.
- **Orquestación:** Pipeline automatizado semanalmente mediante GitHub Actions (`.github/workflows/extractor.yml`) con políticas de *rate-limiting* respetuosas (`Crawl-delay` y sin sobrecarga a portales públicos).

### 3.3 Justificación Técnica por Fuente, Limitaciones y Plan B (Sesiones #54 y #55)

| Fuente Real | ¿Por qué esta fuente y no otra? | Estructura de Datos Entregada | Transformación Mínima Requerida | Limitaciones Reales y Cumplimiento Legal |
| :--- | :--- | :--- | :--- | :--- |
| **1. SNIIM Precios Pesqueros** *(Secretaría de Economía)* | Es la única fuente pública oficial en México con series históricas semanales y diarias de precios mayoristas por especie y central de abasto, evitando encuestas informales no auditables. | Tablas HTML / CSV semiestructuradas (`fecha`, `especie`, `presentación`, `precio_min`, `precio_max`, `precio_frec`). | Homogeneización de fechas a ISO-8601 (`YYYY-MM-DD`), limpieza de cadenas, coerción numérica `float32` y validación lógica `min <= freq <= max` en Pandera. | Latencia de publicación diaria/semanal y posibles cambios en HTML. Cumple `robots.txt` (`Crawl-delay: 5s`, sin acceso a `/cgi-bin/` ni `/tmp/`) y LGTAIP (Libre Uso MX). |
| **2. Open-Meteo Marine & Weather API** | API abierta gratuita sin clave privada que entrega simultáneamente variables atmosféricas y oceanográficas (oleaje, ráfagas y precipitación) geolocalizadas en Manzanillo, superior a APIs puramente terrestres. | JSON estructurado por series horarias/diarias (`time`, `precipitation_sum`, `wind_speed_10m_max`, `wave_height_max`). | Agregación semanal por `periodo_id`, alineación temporal con semanas SNIIM e interpolación lineal (MCAR) si hay huecos de telemetría. | Límite de uso justo **< 10,000 req/día** (el observatorio consume < 5 req/semana, < 0.05%). Licencia **CC BY 4.0**. |
| **3. Red Geoespacial Manzanillo–Armería–Zapopan** | Modela la logística física real hacia **Pescadería Valencia (Av. Elías Zamora Verduzco, Marimar, Manzanillo)**, diferenciando muelles expuestos a cierres de Capitanía (SEMAR) frente a granjas acuícolas continentales. | Catálogo tabular + capa vectorial GeoJSON (`EPSG:4326`, 5 nodos, 4 rutas y 1 polígono marítimo). | Cálculo vectorizado de distancias geodésicas (Haversine NumPy), tiempos de traslado y serialización portátil `gdf.to_json()` sin drivers GDAL C++. | Cobertura acotada al Pacífico Central (5 nodos reales). Cumple **ODbL** (OpenStreetMap) y Marco Geoestadístico INEGI. |

- **Plan B Técnico (Resiliencia Operativa y Demo Day):** Ante cualquier caída de red, latencia de SNIIM o restricción de cuota en Open-Meteo, el pipeline cuenta con **caché local inmutable** en `data/bronce/precios_clima_historico_36p.csv` (36 semanas calibradas, `SHA-256` verificado), permitiendo ejecutar de forma 100% *offline* la Puerta de Calidad Pandera, el motor de linaje y el tablero Streamlit sin interrupción del servicio.

---

## 4. Preprocesamiento, Limpieza y Linaje (Preprocessing / Cleaning)

Todo registro publicado en la Capa Oro atraviesa una arquitectura **Medallion** auditada y optimizada en la entrega E3:

1. **Armonización y Optimización de Tipos (Capa Bronce -> Entrada):** Estandarización de fechas a formato ISO-8601 (`YYYY-MM-DD`), limpieza de cadenas y *downcasting* numérico (`float32` / `int16`) para eficiencia en memoria.
2. **Puerta de Calidad Vectorizada (Pandera):** Validación estricta de dominio:
   - Especies permitidas (`Mojarra Fresca Entera`, `Huachinango del Pacífico`, `Filete de Pez Vela`).
   - Precios estrictamente positivos (`> 0`) y consistencia lógica (`min <= frecuente <= max` con tolerancia flotante de `0.05`).
   - Rangos físicos meteorológicos válidos (viento `0–250 km/h`, precipitación `>= 0 mm`, oleaje `0–15 m`).
   - Los registros que incumplen el contrato no se eliminan silenciosamente: se aíslan en `data/cuarentena/registros_invalidos.csv` con su `motivo_rechazo` explícito (tasa de aislamiento controlada de `2.70%` sobre los casos de prueba).
3. **Tratamiento Estadístico en Capa Plata:**
   - **Imputación de Faltantes:** Interpolación lineal temporal para pérdidas aleatorias de telemetría (**MCAR**) y mediana móvil condicionada por `(producto_foco, temporada)` para faltantes asociados a cierres de puerto (**MAR**).
   - **Detección de Atípicos (IQR Estratificado):** Se calcula el Rango Intercuartílico por estrato `(producto_foco, temporada)` para **preservar la señal real** de los picos de precio en Semana Santa y los choques climáticos de septiembre–octubre, aplicando winsorización selectiva únicamente sobre ruido extremo fuera de `3.0 * IQR`.
   - **Normalización y Discretización:** Generación de columnas Min-Max `[0, 1]`, Z-Score y jerarquías operativas (`nivel_escasez`, `nivel_precio_relativo`).
4. **Linaje Criptográfico (SHA-256):** Cada fila de Capa Oro posee un `linaje_id` y `hash_origen_chunk` verificable contra `data/oro/linaje_registros.csv` y `data/oro/grafo_linaje_e2.json` (estándar W3C PROV).

---

## 5. Usos Recomendados, Limitaciones y Distribución

### 5.1 Usos Recomendados
- Entrenamiento y validación de modelos predictivos de series de tiempo (ARIMA, Prophet, Regresión) para anticipar fluctuaciones de precios de 15 a 30 días.
- Planeación estratégica de compras, almacenamiento en frío y cobertura de inventarios para pescaderías y restaurantes de la región Colima–Manzanillo.
- Estudios académicos de economía pesquera, resiliencia climática en cadenas de suministro costeras e ingeniería de datos reproducibles (*Trusted Data Lab*).

### 5.2 Usos No Recomendados y Limitaciones
- **No extrapolar geográficamente:** Los patrones de precios y cierres de puerto responden al litoral del Pacífico Central Mexicano (Manzanillo/Colima) y el corredor hacia Zapopan; no deben aplicarse directamente a mercados del Golfo de México o Caribe sin recalibración local.
- **No usar como señal única de trading o crédito financiero en tiempo real:** La granularidad publicada es mensual agregada (`Capa Oro`), por lo que omite fluctuaciones intradía de subasta en muelle.
- **Limitación muestral:** La serie representa 36 semanas consolidadas en 27 observaciones mensuales por especie; modelos complejos de *Deep Learning* requieren mayor profundidad histórica multianual.

### 5.3 Distribución y Licencia
- **Ubicación oficial en el repositorio:** `data/publicado/observatorio_pescaderia_valencia_oro.csv`
- **Términos de uso:** Publicado bajo licencia abierta **CC BY 4.0** (`data/publicado/LICENSE`). Se permite su uso, redistribución y adaptación citando al autor y al proyecto *Trusted Data Lab — Observatorio Pescadería Valencia*.
