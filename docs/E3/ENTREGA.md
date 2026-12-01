# Entrega E3: Capa Oro, Optimización y Dataset Publicado

- **Proyecto:** Observatorio de Precios y Disponibilidad para la Pescadería Valencia
- **Etapa:** `[E3]` Capa Oro, Optimización Medida y Publicación de Datos Abiertos
- **Autor / Lead PSP:** Felipe Sandoval
- **Tag Git Objetivo:** `e3`
- **Fecha de Cierre:** 30 de noviembre de 2026

---

## 1. Resumen Ejecutivo de la Entrega

En la etapa **E3** se consolidó el ciclo de ingeniería de datos (*Trusted Data Lab*) optimizando cuantitativamente el pipeline Medallion (Bronce -> Cuarentena/Plata -> Oro -> Geoespacial -> Linaje) y publicando el dataset analítico final para terceros bajo una licencia abierta **CC BY 4.0** acompañada de su ficha técnica formal (*Datasheet for Datasets*).

### Artefactos Publicados y Documentación
- **Dataset Final Curado (Cero PII, 0 Nulos, 100% Trazable):** [data/publicado/observatorio_pescaderia_valencia_oro.csv](../../data/publicado/observatorio_pescaderia_valencia_oro.csv)
- **Licencia Abierta Oficial (CC BY 4.0):** [data/publicado/LICENSE](../../data/publicado/LICENSE)
- **Ficha Técnica (*Datasheet for Datasets*, Gebru et al.):** [docs/E3/datasheet.md](datasheet.md)
- **Métricas Cuantitativas del Benchmark:** [data/oro/metricas_optimizacion_e3.csv](../../data/oro/metricas_optimizacion_e3.csv)
- **Relatoría Técnica de Optimización:** [docs/relatoria-E3.md](../relatoria-E3.md)

---

## 2. Tabla Comparativa de Optimización (Antes vs. Después)

Resultados reales medidos en proceso local mediante `src/benchmark_e3.py` usando `time.perf_counter()` y `tracemalloc`:

| Módulo | Tiempo Antes (s) | Tiempo Después (s) | Mejora Tiempo (%) | RAM Pico Antes (KB) | RAM Pico Después (KB) | Reducción RAM (%) | Fallos No Manejados (Antes -> Después) | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `src/extractor_bronce.py` | 0.0804 | 0.0691 | +14.05% | 650.01 | 406.35 | -37.49% | 0 -> 0 | `APROBADO` |
| `src/pipeline_plata_oro.py` | 1.2099 | 1.2079 | +0.17% | 2445.61 | 847.53 | **-65.34%** | 3 -> 0 *(100% enrutados)* | `CUARENTENA_Y_PANDERA_OK` |
| `src/fuente_geoespacial.py` | 0.0681 | 0.0902 | -32.45% *(overhead NumPy en N=7)* | 5.77 | 15.52 | -168.98% | 0 -> 0 | `WGS84_Y_MAPAS_OK` |
| `src/linaje_e2.py` | 0.8502 | 0.6437 | **+24.29%** | 322.75 | 311.25 | -3.56% | 0 -> 0 | `SHA256_100PCT_OK` |
| **TOTAL PIPELINE E3** | **2.2086** | **2.0109** | **+8.95%** | **2445.61** | **847.53** | **-65.34%** | **3 -> 0** | **`PIPELINE_E3_CERTIFICADO`** |

> **Nota de Ingeniería:** El pico global de memoria RAM del pipeline disminuyó un **65.34%** (de `2,445.61 KB` a `847.53 KB`) gracias al *downcasting* a `float32`/`int16` y la eliminación de copias intermedias con `iterrows()`, mientras que el motor de linaje aceleró su ejecución un **24.29%** mediante índices `groupby().indices` en tiempo $O(1)$.

---

## 3. Comandos de Verificación y Auditoría Local

```bash
# 1. Ejecutar el pipeline completo y generar métricas comparativas E3
python src/benchmark_e3.py

# 2. Verificar integridad del dataset publicado (0 nulos, linaje presente)
python -c "
import pandas as pd
df = pd.read_csv('data/publicado/observatorio_pescaderia_valencia_oro.csv')
assert len(df) == 27
assert 'linaje_id' in df.columns
assert df.isna().sum().sum() == 0
print('Dataset publicado verificado:', df.shape)
"
```

---

## 4. Checklist de Cumplimiento E3 y Etiquetado Git

- [x] `src/pipeline_plata_oro.py` vectorizado (sin `iterrows()` ni `apply(axis=1)`) y con *downcasting* de `dtypes`.
- [x] `src/linaje_e2.py` optimizado con índices $O(1)$ (`groupby().indices`) e `itertuples()`.
- [x] `src/fuente_geoespacial.py` actualizado con Haversine vectorizado en NumPy y cierre explícito de figuras Matplotlib.
- [x] `src/benchmark_e3.py` implementado y exportando `data/oro/metricas_optimizacion_e3.csv`.
- [x] Dataset curado publicado en `data/publicado/observatorio_pescaderia_valencia_oro.csv` con `LICENSE` **CC BY 4.0**.
- [x] `docs/E3/datasheet.md` redactado siguiendo las 5 secciones del estándar *Datasheets for Datasets* (Gebru et al.).
- [x] `docs/relatoria-E3.md`, `.github/workflows/extractor.yml`, `README.md` y bitácoras PSP (`calidad/tiempo-felipe.csv`, `calidad/defectos-felipe.csv`) actualizados.

### Comandos para Registrar la Entrega en Git
```bash
git add .
git commit -m "feat(e3): optimización del pipeline, benchmark, datasheet y dataset publicado CC BY 4.0"
git tag -a e3 -m "Entrega E3: Capa Oro, Optimización y Dataset Publicado"
git push origin main --tags
```

---

## 5. Análisis Estadístico Complementario (Unidad 5 — PCA y MANOVA)

Se ejecutó el análisis multivariado sobre 7 variables de Capa Oro en [`src/multivariado_e3.py`](../../src/multivariado_e3.py) y [`laboratorio/03_multivariado_pca_manova_e3.ipynb`](../../laboratorio/03_multivariado_pca_manova_e3.ipynb):

- **Normalidad Multivariada y Outliers:** Prueba de Henze-Zirkler + Q-Q Plot de distancias de Mahalanobis² ([`qq_mahalanobis.png`](qq_mahalanobis.png)).
- **PCA Estandarizado:** Los primeros dos componentes explican el **`88.82%`** de la varianza acumulada (`PC1 = 64.38%`, *Índice de Estrés Climático y Volatilidad de Abasto*; `PC2 = 24.44%`, *Índice de Segmento de Precio vs. Volumen Acuícola*). Ver [`pca_biplot.png`](pca_biplot.png) y [`data/oro/pca_proyecciones_e3.csv`](../../data/oro/pca_proyecciones_e3.csv).
- **MANOVA (Mojarra vs. Huachinango vs. Pez Vela):** Diferencias multivariadas altamente significativas en los 4 estadísticos (`Lambda de Wilks = 0.0075, F = 55.53, p < 0.0001`; `Pillai = 1.606, p < 0.0001`; `Hotelling-Lawley = 50.80, p < 0.0001`; `Roy = 49.13, p < 0.0001`), controlando el error Tipo I familiar frente a múltiples ANOVAs univariados.
