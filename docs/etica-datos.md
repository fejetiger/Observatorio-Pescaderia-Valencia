# Declaración de Ética, Legalidad y Gobernanza de Datos
## Observatorio de Precios y Disponibilidad para Pescadería Valencia

| Metadato | Detalle |
| :--- | :--- |
| **Proyecto** | Observatorio de Precios y Disponibilidad de Productos del Mar |
| **Documento** | Marco Ético, Cumplimiento Legal y Declaración de Privacidad |
| **Entrega** | [E2] Trusted Data Lab: Fuente Especializada, Ética y Linaje de Datos |
| **Responsable de Cumplimiento** | Felipe Sandoval (Data Engineering Lead) |
| **Organización Receptora** | Pescadería Valencia (Colima y Manzanillo, México) |
| **Fecha de Aprobación** | Noviembre 2026 |
| **Versión** | 2.0.0 |

---

## 1. Principios Rectores del Trusted Data Lab

El Observatorio de Precios y Disponibilidad de Pescadería Valencia opera bajo el estándar **Trusted Data Lab**, rigiéndose por cinco pilares fundamentales de ética de datos:
1. **Transparencia Activa:** Toda inferencia analítica debe ser trazable hasta fuentes públicas verificables y reproducibles mediante linaje criptográfico.
2. **Legalidad y Buena Fe:** Consulta estricta dentro de los límites autorizados por Términos de Servicio (ToS) y políticas de robots de los servidores gubernamentales y meteorológicos.
3. **No Maleficencia en Infraestructura:** Respeto riguroso a la estabilidad de los portales consultados mediante ventanas de cortesía (*politeness windows*) y contención del tráfico mediante almacenamiento en capas crudas inmutables.
4. **Justicia y Mitigación de Sesgos:** Protección deliberada de las fluctuaciones naturales del mercado artesanal y ribereño frente a filtros estadísticos ciegos que pudieran distorsionar la realidad socioeconómica local.
5. **Privacidad por Diseño (Privacy by Design):** Cero recolección, inferencia ni exposición de Datos Personales Identificables (PII) de pescadores, cooperativistas, choferes o clientes minoristas.

---

## 2. Marco Legal y Términos de Servicio por Fuente

```
+---------------------------------------------------------------------------------------------------+
| FUENTE DE DATOS             | MARCO JURÍDICO / LICENCIA       | TIPO DE DATO Y ALCANCE            |
+-----------------------------+---------------------------------+-----------------------------------+
| SNIIM                       | Ley General de Transparencia    | Precios mayoristas históricos     |
| (Secretaría de Economía)    | (LGTAIP) / Libre Uso MX         | agregados por central de abasto   |
+-----------------------------+---------------------------------+-----------------------------------+
| Open-Meteo & Weather APIs   | Creative Commons Attribution    | Variables hidrometeorológicas     |
|                             | 4.0 International (CC BY 4.0)   | marinas en cuadrante Manzanillo   |
+-----------------------------+---------------------------------+-----------------------------------+
| INEGI & OpenStreetMap       | Open Database License (ODbL) /  | Nodos logísticos, litorales y     |
|                             | Marco Geoestadístico Nacional   | corredores carreteros Col-Jal     |
+-----------------------------+---------------------------------+-----------------------------------+
```

### 2.1 SNIIM (Sistema Nacional de Información e Integración de Mercados)
- **Marco Jurídico Mexicano:** Conforme a la **Ley General de Transparencia y Acceso a la Información Pública (LGTAIP)** y las disposiciones de la política federal de **Datos Abiertos de México** ([datos.gob.mx](https://datos.gob.mx)), los datos de cotizaciones agropecuarias y pesqueras recabados por la Secretaría de Economía tienen carácter de información pública de libre acceso.
- **Términos de Uso:** Su finalidad legal es reducir las asimetrías de información comercial y promover la libre concurrencia en beneficio de productores, comerciantes y consumidores.
- **Compromiso Ético:** La información recopilada se utiliza exclusivamente para fines de análisis cuantitativo y mitigación de desabasto en el comercio local, garantizando la no tergiversación deliberada de las cotizaciones oficiales.

### 2.2 APIs Meteorológicas (Open-Meteo & OpenWeatherMap)
- **Licenciamiento:** Open-Meteo opera bajo la licencia abierta internacional **Creative Commons Attribution 4.0 (CC BY 4.0)**, permitiendo copiar, redistribuir, transformar y generar obras derivadas para cualquier propósito, incluso comercial, con la debida atribución de autoría.
- **Cuotas de Acceso, Límites y Plan B Técnico:** Se acatan estrictamente las políticas de uso justo (Fair Use Policy):
  - Límite de referencia en Open-Meteo: **< 10,000 peticiones/día** (el observatorio realiza únicamente consultas batch semanales, consumiendo `< 0.05%` de la cuota permitida).
  - **Plan B de Resiliencia:** Si Open-Meteo o SNIIM presentan indisponibilidad temporal, latencia de publicación o límite de peticiones durante la operación o el Demo Day, el extractor activa automáticamente el respaldo en caché local inmutable (`data/bronce/precios_clima_historico_36p.csv`, cobertura histórica de 36 semanas) sin interrumpir la Puerta de Calidad ni el tablero.

### 2.3 Datos Geoespaciales y Cartografía (INEGI & OpenStreetMap)
- **Licencia ODbL:** Las entidades vectoriales y topónimos basados en OpenStreetMap se distribuyen bajo la licencia *Open Data Commons Open Database License* (ODbL).
- **Atribución Cartográfica:** Los mapas generados en `docs/E2/mapa_observatorio.html` y `docs/E2/mapa_observatorio.png` incorporan la atribución explícita: `© OpenStreetMap contributors, © CartoDB, © INEGI`.

---

## 3. Análisis Técnico de `robots.txt` y Protocolo de Scraping Responsable

Se realizó la auditoría técnica del archivo de directivas del portal del SNIIM (`http://www.economia-sniim.gob.mx/robots.txt`):

```http
User-agent: *
Disallow: /cgi-bin/
Disallow: /tmp/
Crawl-delay: 5
```

### 3.1 Mecanismos de Ingeniería Implementados para Cumplimiento:
1. **Respeto a `Crawl-delay: 5`:** El pipeline impone un retardo forzado de 5 a 8 segundos con fluctuación estocástica (*jitter*) entre consultas consecutivas para prevenir ráfagas de solicitudes que comprometan el ancho de banda del servidor institucional.
2. **Identificación Transparente (User-Agent Responsable):** Ninguna petición se enmascara con cabeceras de navegadores comerciales engañosos. Se declara una firma explícita:
   ```http
   User-Agent: ObservatorioPescaderiaValencia/2.0 (+https://github.com/usuario/observatorio-pescaderia-valencia; contacto: felipe.sandoval@alumnos.udg.mx; Academic & Trusted Data Lab Project)
   ```
3. **Inmutabilidad y Caching en Capa Bronce:** Una vez que un registro semanal es persistido en `data/bronce/`, queda indexado con su hash SHA-256. El extractor jamás re-consulta fechas históricas ya almacenadas, reduciendo el tráfico remoto a cero para datos previamente capturados.

---

## 4. Estrategia de Mitigación de Sesgos Algorítmicos y Estadísticos

El análisis de la cadena pesquera en economías emergentes es altamente vulnerable a sesgos sistemáticos. El Observatorio implementa salvaguardas formales contra tres tipos de sesgo:

```mermaid
flowchart TD
    subgraph Sesgos Potenciales de Negocio
        S1["Sesgo de Estacionalidad:<br/>(Penalizar picos de Cuaresma)"]
        S2["Sesgo de Cobertura Regional:<br/>(Sobrerrepresentar Zapopan vs Manzanillo)"]
        S3["Sesgo Geográfico de Captura:<br/>(Ignorar zonas sin estación telemétrica)"]
    end

    subgraph Estrategias de Mitigación E1/E2
        M1["IQR Estratificado por Especie y Temporada<br/>(Preserva picos reales de Semana Santa)"]
        M2["Ponderación Multicriterio y Separación<br/>de Especies Silvestres vs Cultivo"]
        M3["Inclusión de Nodos Costeros Artesanales<br/>(Pascuales, Cuyutlán, Muelle San Pedrito)"]
    end

    S1 --> M1
    S2 --> M2
    S3 --> M3
```

### 4.1 Mitigación del Sesgo de Estacionalidad
- **El Problema:** Modelos de filtrado no supervisados tradicionales considerarían los incrementos de hasta +50% en Cuaresma (Febrero - Abril) como *outliers* anómalos o ruido, suavizándolos o recortándolos.
- **La Mitigación:** Implementación del **IQR Estratificado** en `src/pipeline_plata_oro.py`, donde los umbrales de atipicidad se calculan de manera condicionada al estrato `(producto_foco, temporada)`. Los picos de demanda católica se preservan como variaciones válidas y se etiquetan explícitamente (`es_pico_estacional_real = True`).

### 4.2 Mitigación del Sesgo de Cobertura y Asimetría de Mercado
- **El Problema:** Los precios mayoristas del Mercado del Mar de Zapopan reflejan una economía de gran escala y mayor liquidez que los desembarques artesanales de Manzanillo, lo cual podría inducir a Angel Montes a cotizaciones irreales para el pescador ribereño.
- **La Mitigación:** Diferenciación estricta entre especies de cultivo (Mojarra) dependientes del corredor Zapopan/granjas, y especies marinas silvestres (Huachinango y Pez Vela), cuyo modelo predictivo prioriza las variables locales de Capitanía de Puerto y rompiente de olas en Manzanillo.

### 4.3 Mitigación del Sesgo de Selección Geográfica
- **El Problema:** Centrarse únicamente en el Muelle de San Pedrito ignoraría las capturas alternativas de cooperativas de laguna (Cuyutlán) o costa sur (Boca de Pascuales).
- **La Mitigación:** El módulo `src/fuente_geoespacial.py` incorpora 5 nodos georreferenciados reales de la red de abasto hacia **Pescadería Valencia (Matriz Marimar, Av. Elías Zamora Verduzco, Manzanillo)**, cubriendo Muelle San Pedrito, Cooperativa Cuyutlán, Granjas Acuícolas de Armería/Tecomán y Mercado del Mar de Zapopan.

---

## 5. Salvaguarda de Privacidad y Cero Exposición de Datos Personales (PII)

Conforme a los lineamientos del **INAI** y la **Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP)**:

1. **Anonimización Estricta en Origen:**
   - No se registran nombres de personas físicas, operadores de lanchas, propietarios de camiones ni pescadores individuales.
   - Las unidades de observación son estrictamente agregadas a nivel de cooperativa pesquera, central de abasto o nodo geográfico municipal.
2. **Cero Exposición de Datos Financieros o Comerciales Sensibles:**
   - Los volúmenes y precios registrados provienen de cotizaciones públicas mayoristas de referencia (SNIIM) y no de transacciones bancarias, contratos privados ni facturas fiscales protegidas por secreto tributario.
3. **Seguridad Criptográfica:**
   - La trazabilidad se asegura mediante hashes unívocos SHA-256 de los bloques de datos, impidiendo la manipulación retroactiva sin vulnerar la privacidad de ningún individuo.

---

## 6. Dictamen de Viabilidad y Cumplimiento

El Ingeniero de Datos responsable dictamina que el **Observatorio de Precios y Disponibilidad para Pescadería Valencia**:
-  Cumple al 100% con las disposiciones de Datos Abiertos de México y ToS de APIs.
-  Respeta íntegramente las directivas de cortesía técnica en `robots.txt`.
-  Garantiza la preservación estadística de fenómenos de negocio sin inducir sesgos lesivos para la comunidad pesquera local.
-  Se mantiene 100% libre de Datos Personales Identificables (PII).
