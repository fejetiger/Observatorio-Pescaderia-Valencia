# Guion de Pitch (7 Minutos) y Material Demo Day — Entrega E4

- **Proyecto:** Observatorio de Precios y Disponibilidad — Pescadería Valencia
- **Presentador:** Felipe Sandoval
- **Fecha de Presentación:** Miércoles 2 de diciembre de 2026
- **Duración Exacta:** 7 minutos (Pitch + Demo en Vivo)

---

## 1. Guion Cronometrado Minuto a Minuto (0:00 a 7:00)

### [0:00 – 1:00] Gancho y Contexto del Cliente (Pescadería Valencia)
> **Diapositiva 1 — Portada y Problema Real**
- **Texto clave:** *"Imaginen administrar una pescadería en Colima o Manzanillo. En septiembre y octubre llegan los huracanes, Capitanía cierra el puerto de San Pedrito y el huachinango desaparece o se dispara de precio de un día para otro. Luego, en Semana Santa, la demanda explota. Angel Montes Valencia, dueño de Pescadería Valencia, compraba a ciegas entre la volatilidad del mercado y el clima."*
- **Transición:** *"Para resolver esto diseñamos un Observatorio de Precios y Disponibilidad bajo arquitectura Medallion, respondiendo tres preguntas que todo cliente se hace antes de confiar en los datos."*

### [1:00 – 2:15] Pregunta 1: ¿De dónde salen los datos?
> **Diapositiva 2 — Fuentes Abiertas y Red Geoespacial**
- **Texto clave:** *"Nuestros datos combinan tres fuentes verificables: primero, cotizaciones semanales mayoristas del **SNIIM** (Secretaría de Economía); segundo, variables climáticas y de oleaje del litoral de Manzanillo vía **Open-Meteo API**; y tercero, una capa geoespacial propia con **5 nodos logísticos reales** centrados en Pescadería Valencia (Av. Elías Zamora Verduzco, Marimar, Manzanillo), muelles de San Pedrito y Cuyutlán, granjas de Armería/Tecomán y el Mercado del Mar de Zapopan, respetando al 100% los términos de servicio y con **Cero PII**."*

### [2:15 – 3:30] Pregunta 2: ¿Cómo sabemos que es cierto?
> **Diapositiva 3 — Puerta de Calidad Pandera y Estadística Contextual**
- **Texto clave:** *"No confiamos ciegamente en los datos crudos. Todo registro pasa por una Puerta de Calidad estricta con **Pandera**. Si llega un precio negativo, una especie no autorizada o un viento imposible de 480 km/h, no se borra en silencio: se aísla en **Cuarentena** con su motivo exacto. Y para no destruir los picos reales de Semana Santa ni de huracanes, usamos **IQR estratificado por especie y temporada**."*

### [3:30 – 5:15] Pregunta 3 + DEMO EN VIVO: ¿Por qué confiar en el sistema?
> **Terminal en Vivo (`python src/demo_en_vivo.py`)**
- **Acción:** Ejecutar `python src/demo_en_vivo.py` en la terminal (dura < 5 segundos).
- **Narración en tiempo real:**
  1. *"Aquí vemos entrar un lote nuevo con datos válidos y un registro corrupto inyectado."*
  2. *"La Puerta de Calidad vectorizada rechaza el corrupto hacia Cuarentena y aprueba los válidos."*
  3. *"El motor de linaje genera su identificador único y huella **SHA-256** auditable hasta Capa Bronce."*
  4. *"Y gracias a la optimización E3, redujimos el uso pico de memoria RAM en **65.34%** y aceleramos el motor de linaje en **24.29%**, corriendo todo en GitHub Actions con **$0 MXN** de costo en servidores."*

### [5:15 – 6:15] Modelo de Negocio y Publicación Abierta
> **Diapositiva 4 — Impacto Económico y CC BY 4.0**
- **Texto clave:** *"El dataset analítico curado ya está publicado bajo licencia abierta **CC BY 4.0** con su Datasheet estándar. Comercialmente, este observatorio es replicable para pescaderías, restaurantes costeros y cooperativas mediante una suscripción ligera de alertas de precio y cierres de puerto, operando con costo de infraestructura cero."*

### [6:15 – 7:00] Cierre y Aprendizaje Clave
> **Diapositiva 5 — Cierre y Preguntas**
- **Texto clave:** *"De E0 a E4 aprendimos que en ingeniería de datos la confianza no se promete: se demuestra con pruebas automatizadas, cuarentena transparente y trazabilidad criptográfica. Muchas gracias, quedo atento a sus preguntas."*

---

## 2. Banco de 10 Preguntas Cruzadas Difíciles del Jurado (y Respuestas Exactas)

1. **P (Ingeniería de Datos):** *¿Por qué usaron arquitectura Medallion en archivos CSV/GeoJSON locales en lugar de Spark o PostgreSQL?*
   - **R:** Por principio de proporcionalidad y costo `$0 MXN`. El volumen semanal (`108` filas base, `27` agregadas en Oro) se procesa en `~2 segundos` y `< 1 MB` de RAM en Python/Pandas vectorizado dentro de GitHub Actions, evitando sobrecosto operativo innecesario.
2. **P (Calidad de Datos):** *¿Qué pasa si un registro falla la Puerta de Calidad? ¿Por qué no simplemente hacer `dropna()` o corregirlo automáticamente?*
   - **R:** Borrar en silencio oculta fallas de origen y sesga la serie. Nuestra Puerta de Calidad con Pandera segrega los registros inválidos a `data/cuarentena/registros_invalidos.csv` agregando `motivo_rechazo` y `timestamp_cuarentena_utc` para auditoría humana.
3. **P (Estadística):** *Si aplican detección de outliers con IQR, ¿no están eliminando los picos de Semana Santa que justamente quiere predecir el cliente?*
   - **R:** No, porque implementamos **IQR estratificado por `(producto_foco, temporada)`** y winsorizamos únicamente ruido extremo fuera de `3.0 * IQR`, etiquetando explícitamente `es_pico_estacional_real` en Cuaresma y `es_anomalia_climatica` en huracanes.
4. **P (Estadística):** *¿Cómo justifican sus métodos de imputación de valores faltantes?*
   - **R:** Diferenciamos el mecanismo: para pérdidas aleatorias de telemetría climática (**MCAR**) aplicamos interpolación lineal temporal; para ausencias condicionadas por cierre de puerto (**MAR**) usamos mediana condicionada por `(producto_foco, temporada)`. En Capa Oro garantizamos `0` nulos remanentes.
5. **P (Linaje):** *¿Cómo garantizan que un dato en Capa Oro no fue alterado manualmente después de su extracción?*
   - **R:** `src/linaje_e2.py` calcula el hash `SHA-256` del bloque fuente exacto en Capa Bronce (`hash_origen_chunk`) y lo vincula con el `linaje_id` en `data/oro/linaje_registros.csv` y `grafo_linaje_e2.json`. Cualquier alteración en Bronce rompe la coincidencia del hash.
6. **P (Optimización E3):** *En `src/benchmark_e3.py`, ¿por qué `fuente_geoespacial.py` mostró un tiempo ligeramente mayor tras vectorizar Haversine?*
   - **R:** Porque nuestro catálogo actual tiene solo `7` nodos logísticos (`N=7`), donde crear arreglos de NumPy cuesta ~20 ms más que 7 llamadas escalares en Python puro. Documentamos este hallazgo honestamente en `docs/relatoria-E3.md`; la vectorización garantiza escalabilidad si la red crece a miles de nodos.
7. **P (Optimización E3):** *¿Cuál fue la optimización con mayor impacto real y cómo la midieron?*
   - **R:** Medimos en proceso real con `time.perf_counter()` y `tracemalloc`. El mayor impacto fue eliminar `df.iterrows()` y aplicar *downcasting* (`float32`/`int16`), reduciendo el pico global de RAM en **65.34%** (`2,445.61 KB -> 847.53 KB`), y usar `groupby().indices` en linaje, acelerándolo **+24.29%**.
8. **P (Ética y Legalidad):** *¿Qué riesgos legales existen al recolectar precios del SNIIM y cómo los mitigaron?*
   - **R:** Riesgo de saturación de servidor o infracción de términos. En `docs/etica-datos.md` documentamos el respeto a `Crawl-delay: 5s`, identificación mediante `User-Agent`, uso de fuentes públicas sin autenticación privada y política estricta de **Cero PII**.
9. **P (Geoespacial):** *¿Por qué exportaron a GeoJSON con `gdf.to_json()` en lugar de Shapefile o GeoPackage?*
   - **R:** Durante E2 (`DEF-09`) detectamos que `to_file()` fallaba en entornos sin drivers binarios GDAL/pyogrio completos. `gdf.to_json()` serializa `EPSG:4326` de forma nativa, portable y 100% compatible con CI/CD.
10. **P (Negocio):** *Si el dataset está publicado bajo CC BY 4.0, ¿cómo monetizarían el proyecto si cualquiera puede descargarlo?*
    - **R:** La licencia CC BY 4.0 cubre el histórico mensual agregado (transparencia y portafolio). El valor comercial B2B reside en la **frecuencia semanal automatizada**, la integración con el inventario interno de cada pescadería, las alertas tempranas vía WhatsApp y los modelos predictivos a 30 días.

---

## 3. Plan B Obligatorio: Guía para Video Respaldo de 2 Minutos

En caso de falla de red, terminal o proyector durante el Demo Day, graba previamente un video MP4 de máximo 2 minutos siguiendo esta secuencia:
1. **[0:00 – 0:25]** Mostrar `README.md` y la estructura de capas (`data/bronce`, `cuarentena`, `plata`, `oro`, `publicado`).
2. **[0:25 – 1:10]** Ejecutar `python src/demo_en_vivo.py` en pantalla completa mostrando la captura del registro corrupto en Cuarentena, el hash SHA-256 y la tabla de optimización E3.
3. **[1:10 – 1:40]** Abrir `docs/E2/mapa_observatorio.html` en el navegador y hacer zoom sobre Manzanillo y Colima.
4. **[1:40 – 2:00]** Mostrar `docs/reporte-final.pdf` y `data/publicado/LICENSE` (CC BY 4.0).
