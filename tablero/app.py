#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
MÓDULO:   Tablero Público Interactivo en Streamlit (tablero/app.py)
AUTOR:    Felipe Sandoval (Científico de Datos & Lead PSP)
DESCRIPCIÓN:
    Aplicación web interactiva con 4 pestañas:
      1. Panorama y Capa Oro (Ingeniería de Datos + Mapa Geoespacial + Sello TDL)
      2. Pronósticos a Futuro (Series de Tiempo - E1)
      3. Optimización Experimental (Diseño Factorial - E2)
      4. Mapa Multivariado de Perfiles (PCA y MANOVA - E3)
=============================================================================
"""

import json
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Observatorio Pescadería Valencia | Trusted Data Lab",
    page_icon="🐟",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DIR_ORO = BASE_DIR / "data" / "oro"
DIR_PUB = BASE_DIR / "data" / "publicado"
DIR_DOCS = BASE_DIR / "docs"


@st.cache_data
def cargar_datos():
    df_oro = pd.read_csv(DIR_PUB / "observatorio_pescaderia_valencia_oro.csv")
    df_plata = pd.read_csv(BASE_DIR / "data" / "plata" / "datos_limpios.csv")
    df_metricas = pd.read_csv(DIR_ORO / "metricas_optimizacion_e3.csv")
    df_comp_e1 = pd.read_csv(DIR_ORO / "comparativa_modelos_e1.csv")
    df_pron_e1 = pd.read_csv(DIR_ORO / "pronosticos_e1.csv")
    df_exp_2k = pd.read_csv(DIR_ORO / "experimento_2k_resultados.csv")
    df_pca = pd.read_csv(DIR_ORO / "pca_proyecciones_e3.csv")

    with open(DIR_ORO / "diagnostico_series_e1.json", encoding="utf-8") as f:
        diag_e1 = json.load(f)
    with open(DIR_ORO / "resumen_factorial_e2.json", encoding="utf-8") as f:
        res_e2 = json.load(f)
    with open(DIR_ORO / "resumen_multivariado_e3.json", encoding="utf-8") as f:
        res_e3 = json.load(f)

    return {
        "oro": df_oro,
        "plata": df_plata,
        "metricas": df_metricas,
        "comp_e1": df_comp_e1,
        "pron_e1": df_pron_e1,
        "exp_2k": df_exp_2k,
        "pca": df_pca,
        "diag_e1": diag_e1,
        "res_e2": res_e2,
        "res_e3": res_e3,
    }


datos = cargar_datos()

st.title("🐟 Observatorio de Precios y Disponibilidad — Pescadería Valencia")
st.caption(
    "Trusted Data Lab (Colima y Manzanillo, México) | "
    "Arquitectura Medallion + Estadística Aplicada U3–U5 | Licencia Abierta CC BY 4.0"
)

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Panorama y Capa Oro",
    "2. Pronósticos a Futuro (E1)",
    "3. Optimización Experimental (E2)",
    "4. Mapa Multivariado PCA & MANOVA (E3)"
])

# -----------------------------------------------------------------------------
# PESTAÑA 1: PANORAMA Y CAPA ORO
# -----------------------------------------------------------------------------
with tab1:
    st.subheader("Indicadores Clave del Observatorio (Sello Trusted Data Lab)")
    df_oro = datos["oro"]
    df_met = datos["metricas"]
    fila_tot = df_met[df_met["modulo"] == "TOTAL_PIPELINE_E3"].iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Precio Promedio Global", f"${df_oro['precio_promedio_kg'].mean():.2f} MXN/kg")
    c2.metric("Registros Publicados (Oro)", f"{len(df_oro)} mensuales", "0 nulos | 0 PII")
    c3.metric("Reducción RAM (E3)", f"{fila_tot['reduccion_ram_pct']:.2f}%", f"{fila_tot['ram_pico_despues_kb']:.1f} KB pico")
    c4.metric("Linaje Criptográfico", "100% SHA-256", "W3C PROV Verificado")

    st.markdown("### Dataset Publicado Curado (`CC BY 4.0`)")
    st.dataframe(df_oro.head(12), use_container_width=True)

    st.markdown("### Red Logística Geoespacial (Colima – Manzanillo – Zapopan)")
    ruta_html = DIR_DOCS / "E2" / "mapa_observatorio.html"
    if ruta_html.exists():
        with open(ruta_html, encoding="utf-8") as f:
            components.html(f.read(), height=430, scrolling=True)
    else:
        st.image(str(DIR_DOCS / "E2" / "mapa_observatorio.png"))

    st.markdown("### Benchmark Cuantitativo de Optimización E3")
    st.dataframe(df_met, use_container_width=True)

# -----------------------------------------------------------------------------
# PESTAÑA 2: PRONÓSTICOS A FUTURO (SERIES DE TIEMPO - E1)
# -----------------------------------------------------------------------------
with tab2:
    st.subheader("Pronóstico de Precios a 30 Días (Unidad 3 — Series de Tiempo)")
    especies = list(datos["diag_e1"].keys())
    esp_sel = st.selectbox("Selecciona la especie foco:", especies)

    diag = datos["diag_e1"][esp_sel]
    df_comp_esp = datos["comp_e1"][datos["comp_e1"]["especie"] == esp_sel]
    df_pron_esp = datos["pron_e1"][datos["pron_e1"]["especie"] == esp_sel]

    st.success(f"**Recomendación para Don Aurelio Valencia:** {diag['recomendacion_negocio']}")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Modelo Ganador", diag["modelo_ganador"])
    m2.metric("MAPE Test (6 sem)", f"{diag['mape_test_pct']}%")
    m3.metric("Descomposición", diag["descomposicion_recomendada"])
    m4.metric("Ljung-Box p-valor", f"{diag['ljung_box_pvalue_lag6']}", "Ruido blanco OK" if diag["residuos_ruido_blanco"] else "Revisar")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Comparativa de 4 Modelos (Train/Test)")
        st.dataframe(df_comp_esp, use_container_width=True)
    with col_b:
        st.markdown("#### Pronóstico Próximas 4 Semanas (IC 95%)")
        st.dataframe(df_pron_esp, use_container_width=True)

    st.image(str(DIR_DOCS / "E1" / "pronosticos_e1.png"), caption="Pronóstico a 30 días con IC 95%")

# -----------------------------------------------------------------------------
# PESTAÑA 3: OPTIMIZACIÓN EXPERIMENTAL (DISEÑO FACTORIAL - E2)
# -----------------------------------------------------------------------------
with tab3:
    st.subheader("Diseño de Experimentos Factorial 2³ y ANOVA 3×3 (Unidad 4)")
    res_e2 = datos["res_e2"]
    opt = res_e2["experimento_2_3"]["combinacion_optima"]
    sup = res_e2["experimento_2_3"]["supuestos_residuos"]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Combinación Óptima", f"{opt['A_workers']}w | {opt['B_formato']} | {opt['C_validacion']}")
    k2.metric("Tiempo Predicho vs Obs", f"{opt['tiempo_confirmacion_observado_ms']} ms", f"Pred: {opt['tiempo_predicho_ms']} ms")
    k3.metric("Shapiro-Wilk p", f"{sup['shapiro_wilk_p']}", "Normalidad OK" if sup["normalidad_aprobada"] else "No normal")
    k4.metric("Ahorro 2^(4-1)", f"{res_e2['diseno_fraccionado_2_4_1']['ahorro_corridas_pct']}%", "16 -> 8 corridas")

    c_img1, c_img2 = st.columns(2)
    with c_img1:
        st.image(str(DIR_DOCS / "E2" / "efectos_principales_2k.png"), caption="Efectos Principales Diseño 2³")
    with c_img2:
        st.image(str(DIR_DOCS / "E2" / "interaccion_anova.png"), caption="Interacción ANOVA 3×3 (Especie × Estrategia)")

    st.markdown("#### Datos Crudos de las 24 Corridas Aleatorizadas")
    st.dataframe(datos["exp_2k"], use_container_width=True)

# -----------------------------------------------------------------------------
# PESTAÑA 4: MAPA MULTIVARIADO DE PERFILES (PCA Y MANOVA - E3)
# -----------------------------------------------------------------------------
with tab4:
    st.subheader("Análisis Multivariado: PCA y MANOVA (Unidad 5)")
    res_e3 = datos["res_e3"]
    norm = res_e3["normalidad_multivariada"]
    man = res_e3["manova"]["estadisticos_multivariados"]

    p1, p2, p3 = st.columns(3)
    p1.metric("Varianza Acumulada (PC1+PC2)", f"{res_e3['pca']['varianza_acumulada_pct'][1]}%")
    p2.metric("Lambda de Wilks (MANOVA)", f"{man['Wilks\' lambda']['valor']}", f"p = {man['Wilks\' lambda']['p_value']}")
    p3.metric("Outliers Mahalanobis²", f"{norm['outliers_multivariados_count']}", f"Umbral 97.5%: {norm['umbral_mahalanobis_975']}")

    st.info(f"**Interpretación de Negocio:** {res_e3['pca']['nombres_negocio_componentes']['PC1']} | {res_e3['pca']['nombres_negocio_componentes']['PC2']}")
    st.markdown(f"**Ventaja de MANOVA:** {res_e3['manova']['justificacion_vs_anovas_univariados']}")

    c_mv1, c_mv2 = st.columns(2)
    with c_mv1:
        st.image(str(DIR_DOCS / "E3" / "pca_biplot.png"), caption="Scree Plot y Biplot PCA")
    with c_mv2:
        st.image(str(DIR_DOCS / "E3" / "qq_mahalanobis.png"), caption="Q-Q Plot de Distancias de Mahalanobis²")

    st.markdown("#### Proyecciones de Componentes Principales (PC1, PC2, PC3)")
    st.dataframe(datos["pca"], use_container_width=True)
