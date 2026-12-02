#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
MÓDULO:   Tablero Ejecutivo Interactivo (tablero/app.py)
AUTOR:    Felipe Sandoval
DESCRIPCIÓN:
    Interfaz ejecutiva en estética Marítima / Azul Marino orientada a decisiones
    comerciales para Don Aurelio Valencia y compradores de productos del mar.
=============================================================================
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st
import streamlit.components.v1 as components

# -----------------------------------------------------------------------------
# CONFIGURACIÓN DE PÁGINA
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Observatorio Pescadería Valencia | Inteligencia Comercial",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DIR_ORO = BASE_DIR / "data" / "oro"
DIR_PLATA = BASE_DIR / "data" / "plata"
DIR_CUARENTENA = BASE_DIR / "data" / "cuarentena"
DIR_PUB = BASE_DIR / "data" / "publicado"
DIR_DOCS = BASE_DIR / "docs"

# Paleta Marítima / Azul Marino Ejecutivo
NAVY_DARK = "#0A192F"
NAVY_MID = "#112240"
NAVY_BORDER = "#0F294A"
OCEAN_BLUE = "#2563EB"
CYAN_ACCENT = "#0891B2"
TEAL_OK = "#0D9488"
AMBER_WARN = "#D97706"
CORAL_RISK = "#DC2626"

# -----------------------------------------------------------------------------
# CSS PERSONALIZADO (ESTÉTICA EJECUTIVA AZUL MARINO)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* Ocultar elementos por defecto de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent; height: 0.5rem;}
    .stDeployButton {display: none;}

    /* Fondo principal */
    .stApp {
        background-color: #F4F7FB;
        color: #0F172A;
    }

    /* Contenedor principal */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1280px;
    }

    /* Hero Banner Azul Marino Profundo */
    .hero-banner {
        background: linear-gradient(135deg, #0A192F 0%, #112240 60%, #1E3A5F 100%);
        padding: 1.8rem 2.2rem;
        border-radius: 14px;
        color: #FFFFFF;
        box-shadow: 0 10px 25px rgba(10, 25, 47, 0.18);
        margin-bottom: 1.4rem;
        border-bottom: 4px solid #0D9488;
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(13, 148, 136, 0.22);
        color: #5EEAD4;
        border: 1px solid rgba(94, 234, 212, 0.4);
        font-size: 0.78rem;
        font-weight: 700;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 0.65rem;
    }
    .hero-title {
        font-size: 1.95rem;
        font-weight: 800;
        margin: 0;
        line-height: 1.2;
        color: #FFFFFF;
    }
    .hero-sub {
        font-size: 1.0rem;
        color: #CBD5E1;
        margin-top: 0.45rem;
        margin-bottom: 0;
    }

    /* Subtítulos explicativos */
    .tab-subtitle {
        background-color: #FFFFFF;
        border-left: 4px solid #0284C7;
        padding: 0.85rem 1.15rem;
        border-radius: 8px;
        color: #334155;
        font-size: 0.96rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 2px 8px rgba(15, 41, 74, 0.05);
    }

    /* Tarjetas KPI */
    .kpi-card {
        background-color: #FFFFFF;
        border-left: 4px solid #0F294A;
        border-radius: 10px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 4px 14px rgba(15, 41, 74, 0.06);
        margin-bottom: 0.8rem;
        height: 100%;
    }
    .kpi-label {
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.7rem;
        font-weight: 800;
        color: #0A192F;
        line-height: 1.15;
    }
    .kpi-delta-ok {
        display: inline-block;
        margin-top: 0.45rem;
        font-size: 0.8rem;
        font-weight: 600;
        color: #0D9488;
        background-color: #CCFBF1;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
    }
    .kpi-delta-info {
        display: inline-block;
        margin-top: 0.45rem;
        font-size: 0.8rem;
        font-weight: 600;
        color: #0284C7;
        background-color: #E0F2FE;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
    }
    .kpi-delta-warn {
        display: inline-block;
        margin-top: 0.45rem;
        font-size: 0.8rem;
        font-weight: 600;
        color: #B45309;
        background-color: #FEF3C7;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
    }

    /* Tarjeta de Recomendación Comercial */
    .advice-card {
        background: linear-gradient(90deg, #ECFDF5 0%, #F0FDFA 100%);
        border: 1px solid #99F6E4;
        border-left: 5px solid #0D9488;
        border-radius: 10px;
        padding: 1.15rem 1.35rem;
        margin-bottom: 1.2rem;
        color: #0F172A;
    }
    .advice-title {
        font-size: 0.85rem;
        font-weight: 800;
        text-transform: uppercase;
        color: #0F766E;
        letter-spacing: 0.04em;
        margin-bottom: 0.3rem;
    }

    /* Sello de Datos Verificados */
    .seal-card {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 4px solid #0D9488;
        border-radius: 10px;
        padding: 1.15rem 1.3rem;
        box-shadow: 0 4px 12px rgba(15, 41, 74, 0.05);
    }

    /* Estilo de pestañas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #E2E8F0;
        padding: 6px;
        border-radius: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        border-radius: 8px;
        font-weight: 700;
        color: #334155;
        background-color: transparent;
        padding: 0 18px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0A192F !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 6px rgba(10, 25, 47, 0.2);
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# CARGA DE DATOS REALES (INTACTA DESDE data/oro/ Y data/publicado/)
# -----------------------------------------------------------------------------
@st.cache_data
def cargar_datos():
    df_oro = pd.read_csv(DIR_PUB / "observatorio_pescaderia_valencia_oro.csv")
    df_plata = pd.read_csv(DIR_PLATA / "datos_limpios.csv")
    df_cuarentena = pd.read_csv(DIR_CUARENTENA / "registros_invalidos.csv")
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
        "cuarentena": df_cuarentena,
        "metricas": df_metricas,
        "comp_e1": df_comp_e1,
        "pron_e1": df_pron_e1,
        "exp_2k": df_exp_2k,
        "pca": df_pca,
        "diag_e1": diag_e1,
        "res_e2": res_e2,
        "res_e3": res_e3,
    }


def render_kpi(col, label: str, value: str, badge_text: str, badge_type: str = "ok"):
    cls_badge = f"kpi-delta-{badge_type}"
    col.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <span class="{cls_badge}">{badge_text}</span>
        </div>
        """,
        unsafe_allow_html=True
    )


datos = cargar_datos()
df_oro = datos["oro"]
df_plata = datos["plata"]
df_met = datos["metricas"]

# -----------------------------------------------------------------------------
# ENCABEZADO HERO BANNER
# -----------------------------------------------------------------------------
st.markdown("""
<div class="hero-banner">
    <div class="hero-badge">🌊 Inteligencia Comercial Pesquera · Av. Elías Zamora Verduzco (Marimar), Manzanillo</div>
    <h1 class="hero-title">Observatorio de Precios y Abasto — Pescadería Valencia</h1>
    <p class="hero-sub">
        Monitoreo estratégico de precios frescos, alertas climáticas portuarias y rutas de abasto para Pescadería Valencia (Marimar, Manzanillo, Colima).
    </p>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# PESTAÑAS DE NEGOCIO (4 PESTAÑAS INTUITIVAS)
# -----------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "🌊 Panorama del Mercado y Rutas",
    "📈 Pronóstico de Precios e Inventario",
    "🗺️ Mapa de Riesgo por Producto",
    "⚡ Rendimiento y Confiabilidad del Sistema"
])

# =============================================================================
# PESTAÑA 1: PANORAMA DEL MERCADO Y RUTAS
# =============================================================================
with tab1:
    st.markdown(
        '<div class="tab-subtitle"><b>¿Qué muestra esta sección?</b> Monitoreo en tiempo real de precios actuales en Pescadería Valencia (Marimar, Manzanillo), estado de rutas desde muelles de Manzanillo, granjas de Armería/Tecomán y referencia mayorista en Zapopan.</div>',
        unsafe_allow_html=True
    )

    # Precios promedio actuales (última semana registrada por especie)
    ult_semana = df_plata.sort_values("periodo_id").groupby("producto_foco").last()
    p_mojarra = ult_semana.loc["Mojarra Fresca Entera", "precio_frecuente_kg"]
    p_huach = ult_semana.loc["Huachinango del Pacífico", "precio_frecuente_kg"]
    p_vela = ult_semana.loc["Filete de Pez Vela", "precio_frecuente_kg"]

    riesgo_actual = df_oro.sort_values("mes").iloc[-1]["riesgo_abasto_proyectado"]
    etiqueta_riesgo = "Estable (Sin Cierres)" if riesgo_actual == "RIESGO_ESTABLE" else "Precaución Climática"

    c1, c2, c3, c4 = st.columns(4)
    render_kpi(c1, "Mojarra Fresca (Última Sem.)", f"${p_mojarra:.2f} /kg", "Abasto acuícola estable", "ok")
    render_kpi(c2, "Huachinango del Pacífico", f"${p_huach:.2f} /kg", "Sensible a oleaje en costa", "warn")
    render_kpi(c3, "Filete de Pez Vela", f"${p_vela:.2f} /kg", f"Puerto: {etiqueta_riesgo}", "info")
    render_kpi(c4, "Registros Verificados", f"{len(df_plata)} sem. / {len(df_oro)} mes.", "100% Auditados · Cero PII", "ok")

    st.markdown("### 🗺️ Red Real de Abasto hacia Matriz Marimar (Manzanillo – Armería/Tecomán – Zapopan)")
    st.caption(
        "Guía rápida: El marcador rojo señala el único punto de venta real (Pescadería Valencia en Av. Elías Zamora Verduzco, Marimar, Manzanillo); "
        "los marcadores costeros muestran muelles de Manzanillo/Cuyutlán y granjas de Armería/Tecomán; el área sombreada indica vigilancia por mar de fondo y ciclones."
    )

    col_mapa, col_sello = st.columns([2.2, 1.0])
    with col_mapa:
        ruta_html = DIR_DOCS / "E2" / "mapa_observatorio.html"
        if ruta_html.exists():
            with open(ruta_html, encoding="utf-8") as f:
                components.html(f.read(), height=430, scrolling=True)
        else:
            st.image(str(DIR_DOCS / "E2" / "mapa_observatorio.png"))

    with col_sello:
        st.markdown(f"""
        <div class="seal-card">
            <h4 style="margin-top:0; color:#0A192F;">🛡️ Datos Verificados y Auditados</h4>
            <p style="font-size:0.9rem; color:#334155;">
                Cada cifra presentada en este tablero supera tres controles automáticos antes de publicarse:
            </p>
            <ul style="font-size:0.88rem; color:#334155; padding-left:1.1rem;">
                <li><b>Filtros de Sanidad:</b> Se bloquean precios negativos, especies ajenas o lecturas climáticas imposibles.</li>
                <li><b>Cero Datos Personales:</b> Información 100% pública de mercado (SNIIM) y clima (Open-Meteo).</li>
                <li><b>Huella Digital Única:</b> Cada resumen mensual conserva su código de auditoría (ej. <code>{df_oro['linaje_id'].iloc[0]}</code>).</li>
            </ul>
            <p style="font-size:0.82rem; color:#0D9488; font-weight:700; margin-bottom:0;">
                ✔ Publicado bajo licencia abierta CC BY 4.0
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 📋 Resumen Mensual de Precios y Riesgo Climático")
    st.caption("Tabla ejecutiva consolidada por mes y producto para consulta rápida de compras.")
    cols_vista = [
        "mes", "producto_foco", "temporada_dominante", "precio_promedio_kg",
        "precio_min_mensual", "precio_max_mensual", "volumen_total_kg",
        "dias_totales_cierre_puerto", "riesgo_abasto_proyectado"
    ]
    df_vista = df_oro[cols_vista].rename(columns={
        "mes": "Mes",
        "producto_foco": "Producto",
        "temporada_dominante": "Temporada",
        "precio_promedio_kg": "Precio Prom. ($/kg)",
        "precio_min_mensual": "Mínimo ($/kg)",
        "precio_max_mensual": "Máximo ($/kg)",
        "volumen_total_kg": "Volumen (kg)",
        "dias_totales_cierre_puerto": "Días Puerto Cerrado",
        "riesgo_abasto_proyectado": "Nivel de Riesgo"
    })
    st.dataframe(df_vista, use_container_width=True, hide_index=True)

# =============================================================================
# PESTAÑA 2: PRONÓSTICO DE PRECIOS E INVENTARIO
# =============================================================================
with tab2:
    st.markdown(
        '<div class="tab-subtitle"><b>¿Qué muestra esta sección?</b> Proyección de precios para las próximas semanas con 95% de confianza para decidir cuándo adelantar compras o proteger margen.</div>',
        unsafe_allow_html=True
    )

    nombres_amigables = {
        "Mojarra Fresca": "Mojarra Fresca Entera",
        "Huachinango del Pacífico": "Huachinango del Pacífico",
        "Filete de Pez Vela": "Filete de Pez Vela"
    }
    seleccion_ui = st.radio(
        "Selecciona el producto a consultar:",
        list(nombres_amigables.keys()),
        horizontal=True
    )
    esp_sel = nombres_amigables[seleccion_ui]

    diag = datos["diag_e1"][esp_sel]
    sub_hist = df_plata[df_plata["producto_foco"] == esp_sel].sort_values("periodo_id")
    df_pron_esp = datos["pron_e1"][datos["pron_e1"]["especie"] == esp_sel].sort_values("semana_horizonte")
    df_comp_esp = datos["comp_e1"][datos["comp_e1"]["especie"] == esp_sel]

    precio_ult = float(sub_hist["precio_frecuente_kg"].iloc[-1])
    precio_proj = float(df_pron_esp["precio_pronosticado_kg"].mean())
    var_pct = ((precio_proj - precio_ult) / precio_ult) * 100.0

    # Tarjeta destacada con Recomendación Comercial
    st.markdown(f"""
    <div class="advice-card">
        <div class="advice-title">💡 Recomendación Comercial para Don Aurelio Valencia</div>
        <div style="font-size:1.0rem; font-weight:500;">{diag['recomendacion_negocio']}</div>
    </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    render_kpi(k1, "Último Precio Registrado", f"${precio_ult:.2f} /kg", "Cierre semanal más reciente", "info")
    render_kpi(k2, "Promedio Proyectado (30 Días)", f"${precio_proj:.2f} /kg", f"Variación esperada: {var_pct:+.1f}%", "ok" if var_pct <= 2.0 else "warn")
    render_kpi(k3, "Precisión Histórica", f"{100 - diag['mape_test_pct']:.1f}%", f"Margen de error: ±{diag['mape_test_pct']}%", "ok")
    render_kpi(k4, "Banda de Confianza", "95%", "Rango esperado en mercado", "info")

    # Gráfica limpia Matplotlib (Paleta Azul Marino / Océano / Turquesa)
    st.markdown(f"#### Evolución Histórica y Proyección a 4 Semanas — {seleccion_ui}")
    fig, ax = plt.subplots(figsize=(10.5, 4.3), facecolor="white")
    ax.set_facecolor("white")

    fechas_h = pd.to_datetime(sub_hist["fecha_inicio_semana"])
    precios_h = sub_hist["precio_frecuente_kg"].values
    fechas_f = pd.to_datetime(df_pron_esp["fecha_proyectada"])
    precios_f = df_pron_esp["precio_pronosticado_kg"].values

    ax.plot(fechas_h, precios_h, color=NAVY_DARK, linewidth=2.3, marker="o", markersize=4, label="Precio Histórico Real")
    # Conectar último punto real con primer pronóstico
    fechas_conn = pd.concat([fechas_h.iloc[-1:], fechas_f])
    precios_conn = np.concatenate([[precios_h[-1]], precios_f])
    ax.plot(fechas_conn, precios_conn, color=CYAN_ACCENT, linewidth=2.5, linestyle="--", marker="s", markersize=5, label="Pronóstico a 30 días")
    ax.fill_between(
        fechas_f,
        df_pron_esp["ic_95_inferior_kg"],
        df_pron_esp["ic_95_superior_kg"],
        color=CYAN_ACCENT, alpha=0.18, label="Banda de Confianza 95%"
    )
    ax.axvline(fechas_h.iloc[-1], color="#94A3B8", linestyle=":", linewidth=1.2)
    ax.set_ylabel("Precio ($ MXN / kg)", fontsize=10, fontweight="bold", color=NAVY_DARK)
    ax.set_xlabel("Fecha", fontsize=10, fontweight="bold", color=NAVY_DARK)
    ax.grid(True, linestyle=":", alpha=0.45, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#E2E8F0")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close("all")

    st.markdown("#### Detalle Semanal Proyectado")
    df_pron_vista = df_pron_esp[["fecha_proyectada", "precio_pronosticado_kg", "ic_95_inferior_kg", "ic_95_superior_kg"]].rename(columns={
        "fecha_proyectada": "Semana Proyectada",
        "precio_pronosticado_kg": "Precio Esperado ($/kg)",
        "ic_95_inferior_kg": "Mínimo Esperado 95% ($/kg)",
        "ic_95_superior_kg": "Máximo Esperado 95% ($/kg)"
    })
    st.dataframe(df_pron_vista, use_container_width=True, hide_index=True)

    with st.expander("Ver detalle técnico y precisión de modelos"):
        st.markdown(
            f"**Modelo seleccionado automáticamente:** `{diag['modelo_ganador']}` | "
            f"**Descomposición:** `{diag['descomposicion_recomendada']}` | "
            f"**Prueba Ljung-Box (ruido blanco):** `p = {diag['ljung_box_pvalue_lag6']}` | "
            f"**Homocedasticidad Levene:** `p = {diag['homocedasticidad_levene_p']}`"
        )
        st.dataframe(df_comp_esp, use_container_width=True, hide_index=True)

# =============================================================================
# PESTAÑA 3: MAPA DE RIESGO POR PRODUCTO
# =============================================================================
with tab3:
    st.markdown(
        '<div class="tab-subtitle"><b>¿Qué muestra esta sección?</b> Comparación integral de qué especies son estables y cuáles sufren mayor impacto por clima marítimo, flete y volatilidad.</div>',
        unsafe_allow_html=True
    )

    p1, p2, p3 = st.columns(3)
    render_kpi(p1, "Mojarra Fresca Entera", "Riesgo Bajo", "Cultivo acuícola · Precio estable todo el año", "ok")
    render_kpi(p2, "Filete de Pez Vela", "Riesgo Medio-Alto", "Pesca de altura · Sensible a oleaje en sep-oct", "warn")
    render_kpi(p3, "Huachinango del Pacífico", "Riesgo Alto", "Pesca ribereña · Mayor volatilidad y cierres", "warn")

    st.markdown("#### Mapa de Posicionamiento Comercial y Exposición al Clima")
    st.caption(
        "Lectura rápida: Hacia la derecha aumenta el estrés por mal clima y cierres de puerto; hacia arriba aumenta la diferenciación por precio y escala de volumen."
    )

    df_pca = datos["pca"]
    fig_pca, ax_pca = plt.subplots(figsize=(10, 4.6), facecolor="white")
    ax_pca.set_facecolor("white")

    paleta_esp = {
        "Mojarra Fresca Entera": (TEAL_OK, "o"),
        "Filete de Pez Vela": (OCEAN_BLUE, "s"),
        "Huachinango del Pacífico": (NAVY_DARK, "^")
    }
    for esp, (col, mk) in paleta_esp.items():
        sub_p = df_pca[df_pca["producto_foco"] == esp]
        ax_pca.scatter(
            sub_p["PC1"], sub_p["PC2"],
            c=col, marker=mk, s=95, alpha=0.88, edgecolors="white", linewidth=1.0, label=esp
        )

    ax_pca.axhline(0, color="#CBD5E1", linewidth=1.1, linestyle="--")
    ax_pca.axvline(0, color="#CBD5E1", linewidth=1.1, linestyle="--")
    ax_pca.set_xlabel("Estrés Climático, Oleaje y Riesgo de Desabasto  →", fontsize=10, fontweight="bold", color=NAVY_DARK)
    ax_pca.set_ylabel("Segmento de Precio y Escala de Volumen  →", fontsize=10, fontweight="bold", color=NAVY_DARK)
    ax_pca.set_title("Perfiles Mensuales por Producto (Separación Clara de Comportamiento)", fontsize=11.5, fontweight="bold", color=NAVY_DARK)
    ax_pca.grid(True, linestyle=":", alpha=0.45, color="#CBD5E1")
    ax_pca.spines["top"].set_visible(False)
    ax_pca.spines["right"].set_visible(False)
    ax_pca.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", loc="best")
    plt.tight_layout()
    st.pyplot(fig_pca, use_container_width=True)
    plt.close("all")

    with st.expander("Ver respaldo estadístico multivariado (PCA y MANOVA)"):
        res_e3 = datos["res_e3"]
        man = res_e3["manova"]["estadisticos_multivariados"]
        norm = res_e3["normalidad_multivariada"]
        st.markdown(
            f"- **Varianza explicada acumulada (PC1 + PC2):** `{res_e3['pca']['varianza_acumulada_pct'][1]}%`\n"
            f"- **Prueba MANOVA (comparación simultánea de las 3 especies):** "
            f"`Lambda de Wilks = {man['Wilks\' lambda']['valor']}` (`F = {man['Wilks\' lambda']['F']}`, `p = {man['Wilks\' lambda']['p_value']}`), "
            f"`Traza de Pillai = {man['Pillai\'s trace']['valor']}`, `Hotelling-Lawley = {man['Hotelling-Lawley trace']['valor']}`, `Raíz de Roy = {man['Roy\'s greatest root']['valor']}`\n"
            f"- **Normalidad Multivariada (Henze-Zirkler) y Outliers Mahalanobis²:** `{norm['outliers_multivariados_count']}` outliers sobre umbral `{norm['umbral_mahalanobis_975']}`.\n"
            f"- **Justificación:** {res_e3['manova']['justificacion_vs_anovas_univariados']}"
        )
        st.dataframe(df_pca, use_container_width=True, hide_index=True)

# =============================================================================
# PESTAÑA 4: RENDIMIENTO Y CONFIABILIDAD DEL SISTEMA
# =============================================================================
with tab4:
    st.markdown(
        '<div class="tab-subtitle"><b>¿Qué muestra esta sección?</b> Cómo garantizamos que la plataforma procese información rápido, sin errores y esté disponible cuando el negocio la necesita.</div>',
        unsafe_allow_html=True
    )

    fila_tot = df_met[df_met["modulo"] == "TOTAL_PIPELINE_E3"].iloc[0]
    df_cuar = datos["cuarentena"]

    r1, r2, r3, r4 = st.columns(4)
    render_kpi(r1, "Ahorro de Memoria RAM", f"{fila_tot['reduccion_ram_pct']:.1f}%", f"{fila_tot['ram_pico_despues_kb']:.0f} KB pico actual", "ok")
    render_kpi(r2, "Velocidad Total del Flujo", f"{fila_tot['tiempo_despues_s']:.2f} seg", f"{fila_tot['mejora_tiempo_pct']:+.1f}% más rápido", "ok")
    render_kpi(r3, "Datos Erróneos Bloqueados", f"{len(df_cuar)} casos", "0 fallos en tablero público", "info")
    render_kpi(r4, "Costo de Servidores", "$0 MXN", "Operación automática semanal", "ok")

    col_perf, col_cuar = st.columns([1.25, 1.0])
    with col_perf:
        st.markdown("#### Comparativa de Consumo de Memoria (Antes vs. Optimizado)")
        df_mod = df_met[df_met["modulo"] != "TOTAL_PIPELINE_E3"].copy()
        etiquetas_mod = ["Captura Inicial", "Limpieza y Calidad", "Mapa y Rutas", "Auditoría SHA-256"]

        fig_perf, ax_perf = plt.subplots(figsize=(7.2, 3.9), facecolor="white")
        ax_perf.set_facecolor("white")
        x = np.arange(len(etiquetas_mod))
        w = 0.36
        ax_perf.bar(x - w/2, df_mod["ram_pico_antes_kb"], width=w, color="#94A3B8", label="Versión Inicial (KB)")
        ax_perf.bar(x + w/2, df_mod["ram_pico_despues_kb"], width=w, color=NAVY_DARK, label="Versión Optimizada (KB)")
        ax_perf.set_xticks(x)
        ax_perf.set_xticklabels(etiquetas_mod, fontsize=9, fontweight="bold", color=NAVY_DARK)
        ax_perf.set_ylabel("Memoria Pico (KB)", fontsize=9.5, fontweight="bold", color=NAVY_DARK)
        ax_perf.grid(True, axis="y", linestyle=":", alpha=0.5, color="#CBD5E1")
        ax_perf.spines["top"].set_visible(False)
        ax_perf.spines["right"].set_visible(False)
        ax_perf.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0")
        plt.tight_layout()
        st.pyplot(fig_perf, use_container_width=True)
        plt.close("all")

    with col_cuar:
        st.markdown("#### 🛡️ Cuarentena Automática de Datos Erróneos")
        st.caption("Ejemplos reales de registros defectuosos detenidos antes de afectar los promedios o pronósticos:")
        df_cuar_vista = df_cuar[["periodo_id", "producto_foco", "motivo_rechazo"]].rename(columns={
            "periodo_id": "ID",
            "producto_foco": "Producto",
            "motivo_rechazo": "Motivo de Bloqueo Automático"
        })
        st.dataframe(df_cuar_vista, use_container_width=True, hide_index=True)

    with st.expander("Ver diseño experimental y métricas técnicas"):
        res_e2 = datos["res_e2"]
        opt = res_e2["experimento_2_3"]["combinacion_optima"]
        sup = res_e2["experimento_2_3"]["supuestos_residuos"]
        st.markdown(
            f"- **Experimento Factorial 2³ (24 corridas aleatorizadas, R² = {res_e2['experimento_2_3']['r2_modelo']}):** "
            f"Configuración óptima = `{opt['A_workers']} worker | {opt['B_formato']} | {opt['C_validacion']}` "
            f"(Tiempo predicho `{opt['tiempo_predicho_ms']} ms` vs. observado `{opt['tiempo_confirmacion_observado_ms']} ms`).\n"
            f"- **Supuestos:** Levene `p = {sup['levene_p']}` (homocedasticidad aprobada), Durbin-Watson `{sup['durbin_watson']}`.\n"
            f"- **Diseño Fraccionado 2^(4-1) (I=ABCD):** Redujo corridas experimentales de 16 a 8 (`{res_e2['diseno_fraccionado_2_4_1']['ahorro_corridas_pct']}%` de ahorro)."
        )
        st.dataframe(df_met, use_container_width=True, hide_index=True)
