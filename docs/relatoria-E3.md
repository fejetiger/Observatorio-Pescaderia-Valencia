# Relatoría Técnica E3: Optimización Medida y Publicación del Dataset

- **Proyecto:** Observatorio de Precios y Disponibilidad — Pescadería Valencia
- **Entrega:** `[E3]` Capa Oro, Optimización y Dataset Publicado
- **Autor:** Felipe Sandoval (Lead Data Engineer & PSP)
- **Fecha:** 30 de noviembre de 2026

---

## 1. Diagnóstico Inicial y Cuellos de Botella (Antes)

Al perfilar el pipeline construido entre `E0` y `E2` con `time.perf_counter()` y `tracemalloc`, se identificaron tres cuellos de botella estructurales:

1. **Iteración fila por fila en Puerta de Calidad (`src/pipeline_plata_oro.py`):** La función `ejecutar_puerta_calidad()` utilizaba `df.iterrows()`, instanciando objetos `pd.Series` completos en cada fila para evaluar reglas simples de negocio. Asimismo, `preprocesamiento_estadistico_plata()` y `construir_capa_oro()` dependían de `.apply(..., axis=1)` para discretizar `nivel_escasez` y `riesgo_abasto_proyectado`.
2. **Escaneos cuadráticos repetidos en Linaje (`src/linaje_e2.py`):** Durante la construcción de la trazabilidad hacia Capa Oro, el ciclo principal filtraba repetidamente `df_bronce[(mes == ...) & (producto_foco == ...)]` y `df_plata[...]` en cada iteración, generando complejidad $O(N \times M)$ y asignaciones temporales en memoria.
3. **Sobreasignación de tipos numéricos (`float64` / `int64`) y buffers gráficos:** Todas las métricas continuas de Capa Plata se mantenían en doble precisión de 64 bits sin necesidad analítica, elevando el pico de memoria a `2,445.61 KB`.

---

## 2. Estrategia y Optimizaciones Aplicadas (Después)

Se aplicaron mejoras directas sin romper la compatibilidad con los contratos de datos de `E0`–`E2`:

1. **Vectorización de Reglas en Puerta de Calidad y Discretizaciones (`src/pipeline_plata_oro.py`):**
   - Se reemplazó `df.iterrows()` por máscaras booleanas compuestas en Pandas/NumPy (`cond_prod | cond_precios | cond_meteo | cond_alerta`), reservando el formateo descriptivo de `motivo_rechazo` exclusivamente para los registros que fallan el contrato (3 filas de control en Cuarentena).
   - Se sustituyó `.apply(axis=1)` por `np.select()` y `.map()` vectorizados.
   - Se aplicó *downcasting* selectivo a `np.float32` y `np.int16` en Capa Plata.
2. **Búsqueda $O(1)$ sin Duplicación de Memoria en Linaje (`src/linaje_e2.py`):**
   - Se descartó crear diccionarios con copias de sub-DataFrames (lo cual incrementaba la RAM) y se utilizó `groupby(["mes", "producto_foco"], sort=False).indices` combinado con `iloc` e `itertuples()`. Esto aceleró la ejecución en **+24.29%** (`0.8502s -> 0.6437s`) reduciendo además la RAM pico en **-3.56%**.
3. **Vectorización Geodésica y Limpieza de Buffers (`src/fuente_geoespacial.py`):**
   - Se implementó `haversine_vectorizado()` sobre arreglos NumPy para escalabilidad en catálogos futuros y se agregó `plt.close("all")` tras exportar `mapa_observatorio.png`.
   - *Observación honesta de ingeniería:* En el catálogo actual de apenas 5 nodos (`N = 5`), la vectorización con NumPy introduce un ligero *overhead* de inicialización (`0.0681s -> 0.0902s` en 500 repeticiones), pero garantiza escalamiento sublineal si la red supera los 1,000 nodos logísticos.

---

## 3. Resultados Cuantitativos Consolidados (Antes vs. Después)

El benchmark automatizado en `src/benchmark_e3.py` (`data/oro/metricas_optimizacion_e3.csv`) arrojó las siguientes mejoras medidas con `time.perf_counter()` y `tracemalloc`:

| Módulo | Tiempo Antes (s) | Tiempo Después (s) | Mejora Tiempo (%) | RAM Pico Antes (KB) | RAM Pico Después (KB) | Reducción RAM (%) | Fallos (Antes -> Después) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `src/extractor_bronce.py` | 0.0804 | 0.0691 | +14.05% | 650.01 | 406.35 | -37.49% | 0 -> 0 |
| `src/pipeline_plata_oro.py` | 1.2099 | 1.2079 | +0.17% | 2445.61 | 847.53 | **-65.34%** | 3 -> 0 *(100% enrutados)* |
| `src/fuente_geoespacial.py` | 0.0681 | 0.0902 | -32.45% *(overhead NumPy N=5)* | 5.77 | 15.52 | -168.98% | 0 -> 0 |
| `src/linaje_e2.py` | 0.8502 | 0.6437 | **+24.29%** | 322.75 | 311.25 | -3.56% | 0 -> 0 |
| **TOTAL PIPELINE E3** | **2.2086** | **2.0109** | **+8.95%** | **2445.61** | **847.53** | **-65.34%** | **3 -> 0** |

Adicionalmente, en el experimento factorial $2^3$ (`data/oro/experimento_2k_resultados.csv`, `R² = 90.35%`) se comparó la serialización **CSV vs. Parquet**, demostrando que **Parquet** reduce significativamente el tiempo de escritura/lectura (`p < 0.00001`), logrando una corrida de confirmación óptima de **`11.80 ms`** (`0` errores y `0` nulos remanentes en Capa Oro).

---

## 4. Publicación Abierta y Lecciones Aprendidas (PSP)

- Se curó y publicó `data/publicado/observatorio_pescaderia_valencia_oro.csv` bajo licencia **CC BY 4.0** (`data/publicado/LICENSE`) y documentación estándar en `docs/E3/datasheet.md` (Gebru et al.).
- **Lección PSP:** Medir en igualdad de condiciones (*apples-to-apples*) y con `tracemalloc` reveló que pre-almacenar copias de DataFrames en diccionarios empeoraba el uso de RAM (`+261%`), lo cual motivó cambiar a `groupby().indices` antes de cerrar la entrega.
