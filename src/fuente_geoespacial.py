#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
ENTREGA:  [E2] Trusted Data Lab: Fuente Especializada, Ética y Linaje de Datos
AUTOR:    Felipe Sandoval (Data Engineering Lead)
ARCHIVO:  src/fuente_geoespacial.py
DESCRIPCIÓN:
    Módulo de integración geoespacial para la cadena de suministro pesquera
    y gastronómica del corredor Colima - Manzanillo - Zapopan.
    Estructura capas vectoriales con GeoPandas (puntos de desembarque,
    centros acuícolas, nodos mayoristas y rutas críticas de abasto),
    calcula distancias geodésicas y genera visualizaciones cartográficas
    interactivas (Folium HTML) y estáticas (Matplotlib PNG).
=============================================================================
"""

import os
import sys
import json
import math
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any, Tuple

import pandas as pd
import numpy as np
import geopandas as gpd
from shapely.geometry import Point, LineString, Polygon
import folium
from folium import plugins
import matplotlib
matplotlib.use("Agg")  # Backend no interactivo para entornos de ejecución y CI/CD
import matplotlib.pyplot as plt

# Configuración de Logging Estructurado
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(filename)s:%(lineno)d) - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("FuenteGeoespacialValencia")

# Rutas del Data Lake y Documentación
BASE_DIR = Path(__file__).resolve().parent.parent
DIR_PLATA = BASE_DIR / "data" / "plata"
DIR_DOCS_E2 = BASE_DIR / "docs" / "E2"

PATH_GEOJSON_OUTPUT = DIR_PLATA / "nodos_logisticos_colima.geojson"
PATH_CSV_OUTPUT = DIR_PLATA / "nodos_logisticos_colima.csv"
PATH_MAPA_HTML = DIR_DOCS_E2 / "mapa_observatorio.html"
PATH_MAPA_PNG = DIR_DOCS_E2 / "mapa_observatorio.png"

# Coordenada del Cliente (Pescadería Valencia - Matriz Colima)
LAT_VALENCIA = 19.2433
LON_VALENCIA = -103.7250


def formula_haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcula la distancia ortodrómica en kilómetros entre dos coordenadas geográficas."""
    radio_tierra_km = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2.0) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(radio_tierra_km * c, 2)


def haversine_vectorizado(lats: np.ndarray, lons: np.ndarray, lat_ref: float, lon_ref: float) -> np.ndarray:
    """Calcula vectorialmente las distancias ortodrómicas en km usando NumPy (Optimización E3)."""
    radio_tierra_km = 6371.0
    lat1_rad = np.radians(lats)
    lon1_rad = np.radians(lons)
    lat2_rad = np.radians(lat_ref)
    lon2_rad = np.radians(lon_ref)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_rad) * np.cos(lat2_rad) * (np.sin(dlon / 2.0) ** 2)
    c = 2.0 * np.arcsin(np.sqrt(a))
    return np.round(radio_tierra_km * c, 2)


def construir_catalogo_nodos_logisticos() -> List[Dict[str, Any]]:
    """
    Construye el inventario geoespacial especializado de la cadena de valor
    pesquera y comercial para la costa y valles del estado de Colima y su enlace
    hacia los centros mayoristas de Jalisco.
    """
    nodos = [
        {
            "nodo_id": "NOD-01",
            "nombre": "Pescadería Valencia (Matriz)",
            "tipo_nodo": "CENTRO_CONSUMO_VENTA",
            "categoria": "Comercio Minorista / Almacén Frío",
            "municipio": "Colima",
            "estado": "Colima",
            "latitud": 19.2433,
            "longitud": -103.7250,
            "especie_primaria": "Mojarra / Huachinango / Vela",
            "capacidad_frio_ton": 8.5,
            "vulnerabilidad_climatica": "BAJA",
            "descripcion": "Centro de distribución, venta directa al mostrador y abastecimiento de restaurantes locales."
        },
        {
            "nodo_id": "NOD-02",
            "nombre": "Muelle de San Pedrito (Puerto Manzanillo)",
            "tipo_nodo": "DESEMBARQUE_PESQUERO",
            "categoria": "Pesca Ribereña y Mediana Altura",
            "municipio": "Manzanillo",
            "estado": "Colima",
            "latitud": 19.0522,
            "longitud": -104.3158,
            "especie_primaria": "Huachinango del Pacífico / Pez Vela",
            "capacidad_frio_ton": 15.0,
            "vulnerabilidad_climatica": "ALTA",
            "descripcion": "Principal punto de desembarque de cooperativas pesqueras ribereñas. Sujeto a cierres de capitanía."
        },
        {
            "nodo_id": "NOD-03",
            "nombre": "Laguna de Cuyutlán (Cooperativas de Escama)",
            "tipo_nodo": "DESEMBARQUE_PESQUERO",
            "categoria": "Pesca Estuarina y Ribereña",
            "municipio": "Armería",
            "estado": "Colima",
            "latitud": 18.9667,
            "longitud": -104.1667,
            "especie_primaria": "Mojarra / Lisa / Robalo",
            "capacidad_frio_ton": 4.0,
            "vulnerabilidad_climatica": "MEDIA",
            "descripcion": "Cooperativas artesanales de laguna costera con capturas de agua salobre y estuario."
        },
        {
            "nodo_id": "NOD-04",
            "nombre": "Boca de Pascuales (Zona Costera Tecomán)",
            "tipo_nodo": "DESEMBARQUE_PESQUERO",
            "categoria": "Pesca Ribereña en Mar Abierto",
            "municipio": "Tecomán",
            "estado": "Colima",
            "latitud": 18.8475,
            "longitud": -103.9583,
            "especie_primaria": "Huachinango / Cazón / Pargo",
            "capacidad_frio_ton": 3.5,
            "vulnerabilidad_climatica": "MUY_ALTA",
            "descripcion": "Litoral con rompiente de alta energía y fuerte afectación recurrente por fenómenos de mar de fondo."
        },
        {
            "nodo_id": "NOD-05",
            "nombre": "Granjas Acuícolas Cuenca Jalisco/Colima",
            "tipo_nodo": "PRODUCCION_ACUICOLA",
            "categoria": "Acuicultura de Agua Dulce",
            "municipio": "Tuxpan / Cuauhtémoc",
            "estado": "Jalisco / Colima",
            "latitud": 19.4500,
            "longitud": -103.8000,
            "especie_primaria": "Mojarra Tilapia Fresca",
            "capacidad_frio_ton": 25.0,
            "vulnerabilidad_climatica": "BAJA",
            "descripcion": "Complejo de estanques y granjas de cultivo con producción intensiva continua y precios estables."
        },
        {
            "nodo_id": "NOD-06",
            "nombre": "Mercado del Mar de Zapopan",
            "tipo_nodo": "MAYORISTA_REDISTRIBUCION",
            "categoria": "Central Mayorista de Mariscos",
            "municipio": "Zapopan",
            "estado": "Jalisco",
            "latitud": 20.7233,
            "longitud": -103.3850,
            "especie_primaria": "Mojarra / Salmón / Mariscos Nacionales",
            "capacidad_frio_ton": 180.0,
            "vulnerabilidad_climatica": "BAJA",
            "descripcion": "Principal nodo mayorista y centro de referencia de cotizaciones SNIIM en el occidente mexicano."
        },
        {
            "nodo_id": "NOD-07",
            "nombre": "Sucursal Enlace Manzanillo (Pescadería Valencia)",
            "tipo_nodo": "CENTRO_CONSUMO_VENTA",
            "categoria": "Bodega de Enlace y Pre-congelado",
            "municipio": "Manzanillo",
            "estado": "Colima",
            "latitud": 19.0700,
            "longitud": -104.3100,
            "especie_primaria": "Huachinango / Vela / Filetes",
            "capacidad_frio_ton": 6.0,
            "vulnerabilidad_climatica": "MEDIA",
            "descripcion": "Instalación de recepción primaria, eviscerado, empaque con hielo y embarque hacia Colima."
        }
    ]

    # Cálculo vectorizado de métricas geodésicas hacia la matriz de Pescadería Valencia (Optimización E3)
    lats = np.array([n["latitud"] for n in nodos], dtype=np.float64)
    lons = np.array([n["longitud"] for n in nodos], dtype=np.float64)
    distancias = haversine_vectorizado(lats, lons, LAT_VALENCIA, LON_VALENCIA)

    for idx, n in enumerate(nodos):
        dist_km = float(distancias[idx])
        n["distancia_km_valencia"] = dist_km
        factor_velocidad = 45.0 if "Zapopan" in n["nombre"] or "Manzanillo" in n["nombre"] else 55.0
        n["tiempo_traslado_horas"] = round(dist_km / factor_velocidad, 2)
        n["riesgo_merma_cadena_frio"] = "ALTO" if dist_km > 100 else ("MEDIO" if dist_km > 50 else "BAJO")

    return nodos


def generar_geodataframe() -> gpd.GeoDataFrame:
    """Convierte los nodos logísticos en un GeoDataFrame con geometría Point en WGS84."""
    nodos = construir_catalogo_nodos_logisticos()
    df = pd.DataFrame(nodos)
    geometria = [Point(xy) for xy in zip(df["longitud"], df["latitud"])]
    gdf = gpd.GeoDataFrame(df, geometry=geometria, crs="EPSG:4326")
    return gdf


def generar_poligono_alerta_maritima() -> gpd.GeoDataFrame:
    """
    Genera un polígono geoespacial delimitando la Zona Marítima de Alerta
    Costera de Manzanillo, propensa a Mar de Fondo y Ciclones Tropicales.
    """
    coordenadas_maritimas = [
        (-104.5500, 18.9500),
        (-104.2000, 18.7500),
        (-104.1000, 18.9000),
        (-104.2800, 19.1500),
        (-104.4800, 19.1200),
        (-104.5500, 18.9500)
    ]
    poligono = Polygon(coordenadas_maritimas)
    gdf_poligono = gpd.GeoDataFrame(
        [{
            "zona_id": "ZONA-ALERTA-01",
            "nombre": "Zona Marítima Litoral Manzanillo - Cuyutlán",
            "tipo_riesgo": "MAR_DE_FONDO_CICLONES",
            "descripcion": "Área de exclusión de pangas y embarcaciones menores durante alertas meteorológicas.",
            "fuente_oficial": "SEMAR / Capitanía de Puerto de Manzanillo"
        }],
        geometry=[poligono],
        crs="EPSG:4326"
    )
    return gdf_poligono


def generar_rutas_logisticas() -> gpd.GeoDataFrame:
    """Genera las líneas de suministro que conectan los nodos con Pescadería Valencia."""
    nodos = construir_catalogo_nodos_logisticos()
    rutas = []
    coord_valencia = (LON_VALENCIA, LAT_VALENCIA)

    for n in nodos:
        if n["nodo_id"] == "NOD-01":
            continue
        linea = LineString([(n["longitud"], n["latitud"]), coord_valencia])
        rutas.append({
            "ruta_id": f"RUTA-{n['nodo_id']}",
            "origen": n["nombre"],
            "destino": "Pescadería Valencia (Matriz)",
            "distancia_km": n["distancia_km_valencia"],
            "tiempo_horas": n["tiempo_traslado_horas"],
            "especie_transportada": n["especie_primaria"],
            "geometry": linea
        })

    gdf_rutas = gpd.GeoDataFrame(rutas, crs="EPSG:4326")
    return gdf_rutas


def crear_mapa_interactivo_folium(
    gdf_puntos: gpd.GeoDataFrame,
    gdf_poligono: gpd.GeoDataFrame,
    gdf_rutas: gpd.GeoDataFrame
) -> folium.Map:
    """Construye un mapa cartográfico interactivo avanzado en Folium con diseño profesional."""
    logger.info("Construyendo visualización cartográfica interactiva en Folium...")

    # Mapa base OpenStreetMap estándar libre de API keys
    mapa = folium.Map(
        location=[19.1200, -104.0000],
        zoom_start=9,
        tiles="OpenStreetMap",
        control_scale=True
    )

    # 1. Capa de Polígono de Riesgo Marítimo
    def estilo_poligono(feature):
        return {
            "fillColor": "#ff4444",
            "color": "#cc0000",
            "weight": 2,
            "fillOpacity": 0.25,
            "dashArray": "6, 6"
        }

    folium.GeoJson(
        gdf_poligono,
        name="Zona de Alerta Meteorológica y Mar de Fondo (SEMAR)",
        style_function=estilo_poligono,
        tooltip=folium.GeoJsonTooltip(
            fields=["nombre", "tipo_riesgo", "fuente_oficial"],
            aliases=["Zona:", "Tipo de Riesgo:", "Fuente:"]
        )
    ).add_to(mapa)

    # 2. Capa de Rutas Logísticas de Abasto
    colores_rutas = {
        "Huachinango del Pacífico / Pez Vela": "#d95f02",
        "Mojarra Tilapia Fresca": "#1b9e77",
        "Mojarra / Salmón / Mariscos Nacionales": "#7570b3",
        "Huachinango / Cazón / Pargo": "#e7298a",
        "Mojarra / Lisa / Robalo": "#e6ab02",
        "Huachinango / Vela / Filetes": "#a6761d"
    }

    grupo_rutas = folium.FeatureGroup(name="Corredores Logísticos de Abasto")
    for _, r in gdf_rutas.iterrows():
        coords = [(lat, lon) for lon, lat in r["geometry"].coords]
        color_ruta = colores_rutas.get(r["especie_transportada"], "#3388ff")
        folium.PolyLine(
            locations=coords,
            color=color_ruta,
            weight=3,
            opacity=0.75,
            dash_array="5, 10",
            tooltip=f"<b>Ruta:</b> {r['origen']} &rarr; Matriz<br/><b>Distancia:</b> {r['distancia_km']} km ({r['tiempo_horas']} hrs)<br/><b>Carga:</b> {r['especie_transportada']}"
        ).add_to(grupo_rutas)
    grupo_rutas.add_to(mapa)

    # 3. Capa de Nodos Logísticos con Marcadores Temáticos
    grupo_nodos = folium.FeatureGroup(name="Nodos Pesqueros, Acuícolas y Comerciales")
    iconos_por_tipo = {
        "CENTRO_CONSUMO_VENTA": {"color": "red", "icon": "shopping-cart"},
        "DESEMBARQUE_PESQUERO": {"color": "blue", "icon": "anchor"},
        "PRODUCCION_ACUICOLA": {"color": "green", "icon": "tint"},
        "MAYORISTA_REDISTRIBUCION": {"color": "purple", "icon": "industry"}
    }

    for _, p in gdf_puntos.iterrows():
        conf = iconos_por_tipo.get(p["tipo_nodo"], {"color": "gray", "icon": "info-sign"})
        html_popup = f"""
        <div style="font-family: Arial, sans-serif; font-size: 12px; width: 260px;">
            <h4 style="margin: 0 0 6px 0; color: #1a365d; border-bottom: 2px solid #3182ce; padding-bottom: 4px;">
                {p['nombre']}
            </h4>
            <table style="width: 100%; border-collapse: collapse;">
                <tr><td style="font-weight: bold; padding: 2px 0;">Tipo:</td><td>{p['categoria']}</td></tr>
                <tr><td style="font-weight: bold; padding: 2px 0;">Municipio:</td><td>{p['municipio']}, {p['estado']}</td></tr>
                <tr><td style="font-weight: bold; padding: 2px 0;">Especies:</td><td>{p['especie_primaria']}</td></tr>
                <tr><td style="font-weight: bold; padding: 2px 0;">Capacidad Frío:</td><td>{p['capacidad_frio_ton']} ton</td></tr>
                <tr><td style="font-weight: bold; padding: 2px 0;">Distancia Matriz:</td><td><b>{p['distancia_km_valencia']} km</b> ({p['tiempo_traslado_horas']} hrs)</td></tr>
                <tr><td style="font-weight: bold; padding: 2px 0;">Vulnerabilidad:</td><td><span style="color: {'red' if p['vulnerabilidad_climatica'] in ['ALTA', 'MUY_ALTA'] else 'green'}; font-weight: bold;">{p['vulnerabilidad_climatica']}</span></td></tr>
            </table>
            <p style="margin: 6px 0 0 0; font-size: 11px; color: #4a5568; line-height: 1.3;">
                {p['descripcion']}
            </p>
        </div>
        """
        folium.Marker(
            location=[p["latitud"], p["longitud"]],
            popup=folium.Popup(html_popup, max_width=300),
            tooltip=f"{p['nombre']} ({p['categoria']})",
            icon=folium.Icon(color=conf["color"], icon=conf["icon"], prefix="fa")
        ).add_to(grupo_nodos)

    grupo_nodos.add_to(mapa)

    # 4. Control de Capas y MiniMapa
    folium.LayerControl(collapsed=False).add_to(mapa)
    plugins.MiniMap(toggle_display=True, position="bottomright").add_to(mapa)

    return mapa


def generar_mapa_estatico_png(
    gdf_puntos: gpd.GeoDataFrame,
    gdf_poligono: gpd.GeoDataFrame,
    gdf_rutas: gpd.GeoDataFrame,
    ruta_salida: Path
) -> None:
    """Genera una cartografía estática de alta calidad en formato PNG con Matplotlib."""
    logger.info(f"Generando mapa estático PNG en {ruta_salida}...")
    fig, ax = plt.subplots(figsize=(12, 10), dpi=300)

    # Configuración de fondo y límites
    ax.set_facecolor("#f0f4f8")
    fig.patch.set_facecolor("#ffffff")

    # Dibujar polígono de alerta marítima
    gdf_poligono.plot(
        ax=ax,
        color="#ffcccc",
        edgecolor="#cc0000",
        linestyle="--",
        linewidth=2,
        alpha=0.6,
        label="Zona Marítima Alerta (Mar de Fondo / Ciclones)"
    )

    # Dibujar rutas logísticas
    gdf_rutas.plot(
        ax=ax,
        color="#4a5568",
        linestyle=":",
        linewidth=1.8,
        alpha=0.8,
        label="Corredores de Suministro Terrestre"
    )

    # Dibujar puntos temáticos
    colores_tipo = {
        "CENTRO_CONSUMO_VENTA": "#e53e3e",
        "DESEMBARQUE_PESQUERO": "#3182ce",
        "PRODUCCION_ACUICOLA": "#38a169",
        "MAYORISTA_REDISTRIBUCION": "#805ad5"
    }

    for tipo, color in colores_tipo.items():
        subset = gdf_puntos[gdf_puntos["tipo_nodo"] == tipo]
        if not subset.empty:
            subset.plot(
                ax=ax,
                color=color,
                markersize=130,
                edgecolor="black",
                linewidth=1.2,
                label=tipo.replace("_", " ").title(),
                zorder=5
            )

    # Etiquetas de nombres
    for _, row in gdf_puntos.iterrows():
        ax.annotate(
            text=f"{row['nombre']}\n({row['distancia_km_valencia']} km)",
            xy=(row["longitud"], row["latitud"]),
            xytext=(6, 6),
            textcoords="offset points",
            fontsize=8,
            fontweight="bold",
            color="#1a202c",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.75),
            zorder=6
        )

    # Estilizado y títulos
    ax.set_title(
        "Observatorio Pescadería Valencia — Cadena de Abasto y Nodos Logísticos\n"
        "Región Colima - Litoral de Manzanillo - Zapopan (Jalisco)",
        fontsize=13,
        fontweight="bold",
        pad=15,
        color="#1a365d"
    )
    ax.set_xlabel("Longitud (°W)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Latitud (°N)", fontsize=10, fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.5, color="#cbd5e0")
    ax.legend(loc="upper left", frameon=True, fontsize=8, framealpha=0.9)

    plt.tight_layout()
    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    plt.close("all")
    logger.info(f"Mapa estático PNG guardado satisfactoriamente ({os.path.getsize(ruta_salida)} bytes)")


def main():
    logger.info("=== INICIANDO INTEGRACIÓN DE FUENTE GEOESPACIAL (E2) ===")
    DIR_PLATA.mkdir(parents=True, exist_ok=True)
    DIR_DOCS_E2.mkdir(parents=True, exist_ok=True)

    # 1. Construir GeoDataFrames
    gdf_puntos = generar_geodataframe()
    gdf_poligono = generar_poligono_alerta_maritima()
    gdf_rutas = generar_rutas_logisticas()

    # 2. Exportar Capas Vectoriales a Capa Plata
    # A) CSV tabular con coordenadas
    df_export = pd.DataFrame(gdf_puntos.drop(columns="geometry"))
    df_export.to_csv(PATH_CSV_OUTPUT, index=False, encoding="utf-8")
    logger.info(f"Nodos logísticos guardados en CSV: {PATH_CSV_OUTPUT}")

    # B) GeoJSON estándar (serializado directamente sin dependencia obligatoria de drivers C/GDAL)
    with open(PATH_GEOJSON_OUTPUT, "w", encoding="utf-8") as f:
        f.write(gdf_puntos.to_json(indent=2))
    logger.info(f"Capa vectorial GeoJSON guardada en: {PATH_GEOJSON_OUTPUT}")

    # 3. Generar Mapa Interactivo Folium (HTML)
    mapa_folium = crear_mapa_interactivo_folium(gdf_puntos, gdf_poligono, gdf_rutas)
    mapa_folium.save(str(PATH_MAPA_HTML))
    logger.info(f"Visualización cartográfica interactiva guardada en: {PATH_MAPA_HTML}")

    # 4. Generar Mapa Estático de Respaldo (PNG)
    generar_mapa_estatico_png(gdf_puntos, gdf_poligono, gdf_rutas, PATH_MAPA_PNG)

    # 5. Resumen de Ejecución
    print(json.dumps({
        "status": "SUCCESS",
        "nodos_totales": len(gdf_puntos),
        "rutas_conectadas": len(gdf_rutas),
        "poligonos_alerta": len(gdf_poligono),
        "archivos_generados": [
            str(PATH_CSV_OUTPUT),
            str(PATH_GEOJSON_OUTPUT),
            str(PATH_MAPA_HTML),
            str(PATH_MAPA_PNG)
        ]
    }, indent=2))
    logger.info("=== INTEGRACIÓN GEOESPACIAL COMPLETADA CON ÉXITO ===")


if __name__ == "__main__":
    main()
