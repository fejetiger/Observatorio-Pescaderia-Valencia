# Relatoría Técnica de Ingeniería de Datos — Hito [E2]
## Observatorio de Precios y Disponibilidad para Pescadería Valencia
### Fuente Especializada, Gobernanza Ética y Linaje Criptográfico de Datos

| Metadato | Detalle |
| :--- | :--- |
| **Documento** | Relatoría Técnica y Metodológica — Entrega E2 |
| **Ingeniero Autor** | Felipe Sandoval |
| **Rol** | Lead Data Engineer / Trusted Data Lab Architect |
| **Cliente Operativo** | Pescadería Valencia (Colima y Manzanillo, México) |
| **Fecha de Emisión** | 23 de noviembre de 2026 |
| **Versión** | 2.0.0 |

---

## 1. Resumen de la Etapa y Objetivos Cumplidos

La etapa **[E2]** representa el tránsito desde un pipeline analítico cerrado hacia un ecosistema de datos contextualizado, auditable y éticamente defendible. Los objetivos técnicos alcanzados en este hito comprenden:

1. **Integración Geoespacial Especializada:** Modelado explícito de los 7 nodos críticos de la cadena de valor pesquera y comercial de Pescadería Valencia, vinculando coordenadas geográficas reales, distancias de transporte y zonas de riesgo marítimo.
2. **Infraestructura de Trazabilidad y Linaje:** Implementación de un motor de procedencia que garantiza que cada métrica analítica de la Capa Oro sea rastreable hasta su bloque de datos crudos de origen en la Capa Bronce mediante hashes criptográficos SHA-256 y surrogate keys.
3. **Formalización Ética y Cumplimiento Normativo:** Publicación del marco de gobernanza en `docs/etica-datos.md`, auditando directivas de `robots.txt`, respeto a ToS y mitigación de sesgos algorítmicos.

---

## 2. Hallazgos y Decisiones de Diseño en el Componente Geoespacial

### 2.1 La Dimensión Espacial del Riesgo Pesquero
Durante las entrevistas iniciales de la entrega E0, Don Aurelio Valencia señaló que *"el huachinango depende de si las pangas pudieron salir en Manzanillo o Pascuales, pero la mojarra llega en camioneta desde granjas o desde Zapopan"*. 

La ingeniería de datos tradujo este conocimiento empírico en una estructura vectorial formal:

```
Nodos Estratégicos Mapeados:
========================================================================================
ID      Nodo                                 Tipo                  Dist. Matriz   Riesgo
----------------------------------------------------------------------------------------
NOD-01  Pescadería Valencia (Matriz)         Consumo / Venta       0.0 km         BAJO
NOD-02  Muelle San Pedrito (Manzanillo)      Desembarque Marino    69.6 km        ALTO
NOD-03  Laguna de Cuyutlán (Armería)         Desembarque Estuario  56.3 km        MEDIO
NOD-04  Boca de Pascuales (Tecomán)          Desembarque Marino    50.8 km        MUY_ALTO
NOD-05  Granjas Acuícolas Jalisco/Colima     Acuicultura           24.3 km        BAJO
NOD-06  Mercado del Mar de Zapopan           Mayorista Central     168.4 km       BAJO
NOD-07  Bodega Enlace Manzanillo             Recepción / Frec.     67.5 km        MEDIO
========================================================================================
```

### 2.2 Decisiones de Arquitectura Geoespacial
1. **Sistema de Coordenadas de Referencia (CRS):** Se adoptó `EPSG:4326` (WGS84 lat/lon en grados decimales) como estándar de intercambio universal para GeoJSON y Folium, garantizando compatibilidad web nativa.
2. **Cálculo Geodésico Robusto (Fórmula de Haversine):** Para evitar distorsiones por proyección euclidiana plana en latitudes tropicales (~19°N), las distancias entre nodos se calcularon con la fórmula del semiverseno (radio terrestre medio de 6,371 km).
3. **Modelado del Polígono de Alerta Costera:** Se vectorizó el cuadrante litoral Manzanillo - Cuyutlán (`18.75°N a 19.15°N, -104.55°W a -104.10°W`), representando el polígono marítimo donde la Secretaría de Marina (SEMAR) y Capitanía de Puerto restringen la navegación menor por oleaje severo (> 2.5 m) o mar de fondo.
4. **Independencia de Drivers GDAL C++:** Para prevenir fallas de compilación en runners de CI/CD (GitHub Actions o entornos serverless), la serialización a GeoJSON se implementó vía serializador nativo JSON de GeoPandas (`gdf.to_json()`), eliminando dependencias binarias forzadas como `fiona` o drivers C.

---

## 3. Arquitectura del Motor de Linaje y Trazabilidad (Data Provenance)

En un **Trusted Data Lab**, la credibilidad de un pronóstico o reporte financiero ante los dueños del negocio depende de poder responder inmediatamente: *¿De dónde salió exactamente este número?*

### 3.1 Esquema de Vinculación Criptográfica (Chunk Hashing)
Dado que la Capa Oro es una vista analítica mensual agregada a partir de observaciones semanales de la Capa Plata y Capa Bronce, el motor `src/linaje_e2.py` construye una relación de procedencia unívoca:

1. **Filtrado del Bloque Fuente:** Para cada registro analítico $(mes, producto)$, se extrae el conjunto exacto de registros en la Capa Bronce que originaron dicha observación.
2. **Cálculo de Checksum SHA-256:** Se genera el hash criptográfico del bloque crudo:
   $$H = \text{SHA256}(\text{CSV\_Chunk}_{\text{Bronce}})$$
3. **Identificador Universal de Linaje (`linaje_id`):**
   $$\text{linaje\_id} = \text{"LIN-E2-M" + } mes + \text{"-" + } \text{producto[:3]} + \text{"-" + } H[:6]$$
   *Ejemplo real generado:* `LIN-E2-M06-MOJ-497230` representa la Mojarra Fresca Entera para el mes de Junio, vinculada a los periodos semanales `[1, 2, 3, 4, 5]` de Capa Bronce.
4. **Enriquecimiento del Dataset Analítico:** Las columnas de trazabilidad (`linaje_id`, `hash_origen_chunk`, `periodos_bronce_fuente`, `fecha_ingesta_bronce`, `estado_trazabilidad`) se incorporan directamente en `data/oro/dataset_analitico.csv`.

---

## 4. Retos Técnicos y Aprendizajes Durante E2

| Reto / Obstáculo | Diagnóstico Técnico | Solución de Ingeniería Aplicada |
| :--- | :--- | :--- |
| **Instalación de GeoPandas en Python 3.14** | En Python 3.14 los wheels binarios pesados de GDAL/pyogrio (24 MB) se descargaban con lentitud o causaban dependencias cruzadas. | Se instalaron las dependencias esenciales de forma desacoplada (`shapely`, `pyproj`, `geopandas --no-deps`) y posteriormente se consolidaron en el entorno. |
| **Exportación a GeoJSON sin Fiona** | El método `gdf.to_file(..., driver="GeoJSON")` arrojaba `ImportError` al buscar engines C de lectura/escritura. | Se adoptó `gdf.to_json(indent=2)` con persistencia directa a archivo de texto, garantizando portabilidad al 100% en cualquier sistema operativo. |
| **Sincronización de Tiempos de Ingesta** | En lotes históricos simulados, las fechas de ingesta diferían en milisegundos entre ejecuciones locales. | Se estandarizó el formato de timestamp a nivel de segundo UTC (`YYYY-MM-DDTHH:MM:SSZ`), asegurando reproducibilidad idempotente. |

---

## 5. Conclusiones y Preparación para el Hito E3

La entrega E2 consolida los cimientos de confianza del Trusted Data Lab:
- Pescadería Valencia cuenta ahora con una visión territorial clara de sus rutas críticas y vulnerabilidades costeras.
- Todo dato consumido por los modelos predictivos cuenta con pasaporte digital criptográfico inviolable.
- El marco de ética y mitigación de sesgos salvaguarda la relevancia práctica del observatorio para la comunidad económica regional.
- El repositorio se encuentra listo para la entrega final **[E3]**, donde se desplegarán los modelos de pronóstico multivariado y tableros interactivos para la toma de decisiones.
