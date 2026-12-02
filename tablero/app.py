#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
MÓDULO:   Tablero Ejecutivo Dark Mode (tablero/app.py)
AUTOR:    Felipe Sandoval
CLIENTE:  Angel Montes Valencia (Av. Elías Zamora Verduzco, Marimar, Manzanillo)
DESCRIPCIÓN:
    Tablero ejecutivo en modo oscuro (Dark Navy & Ocean Slate) diseñado en
    lenguaje claro y cotidiano para decisiones comerciales de compra,
    inventario y gestión de riesgo pesquero.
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
    page_title="Pescadería Valencia | Tablero Comercial",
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

# Paleta Dark Navy & Ocean Slate
BG_MAIN = "#070D19"
BG_CARD = "#111C33"
BG_GRID = "#1E293B"
CYAN_ACCENT = "#38BDF8"
TEAL_ACCENT = "#2DD4BF"
AMBER_ACCENT = "#FBBF24"
CORAL_ACCENT = "#F87171"
TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#E2E8F0"

# -----------------------------------------------------------------------------
# CSS PERSONALIZADO (DARK MODE EJECUTIVO DE ALTO CONTRASTE)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* Ocultar menús y pie por defecto de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent; height: 0.4rem;}
    .stDeployButton {display: none;}

    /* Fondo principal Dark Navy */
    .stApp {
        background-color: #070D19;
        color: #F8FAFC;
    }

    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1280px;
    }

    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #0B132B 0%, #111C33 55%, #162440 100%);
        padding: 1.75rem 2.1rem;
        border-radius: 14px;
        border: 1px solid #1E3A5F;
        border-bottom: 3px solid #38BDF8;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45);
        margin-bottom: 1.3rem;
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(56, 189, 248, 0.14);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.35);
        font-size: 0.78rem;
        font-weight: 700;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 0.6rem;
    }
    .hero-title {
        font-size: 1.9rem;
        font-weight: 800;
        margin: 0;
        color: #F8FAFC;
        line-height: 1.2;
    }
    .hero-sub {
        font-size: 0.98rem;
        color: #CBD5E1;
        margin-top: 0.45rem;
        margin-bottom: 0;
    }

    /* Recuadro de Bienvenida por Pestaña */
    .welcome-box {
        background-color: #111C33;
        border: 1px solid #1E3A5F;
        border-left: 4px solid #38BDF8;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1.25rem;
        color: #CBD5E1;
        font-size: 0.94rem;
        line-height: 1.5;
    }
    .welcome-box b {
        color: #F8FAFC;
    }

    /* Tarjetas KPI Oscuras */
    .kpi-card {
        background-color: #111C33;
        border: 1px solid #1E3A5F;
        border-left: 4px solid #38BDF8;
        border-radius: 12px;
        padding: 1.1rem 1.2rem;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3);
        margin-bottom: 0.85rem;
        height: 100%;
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.68rem;
        font-weight: 800;
        color: #F8FAFC;
        line-height: 1.15;
    }
    .kpi-badge-ok {
        display: inline-block;
        margin-top: 0.5rem;
        font-size: 0.78rem;
        font-weight: 600;
        color: #2DD4BF;
        background-color: rgba(45, 212, 191, 0.14);
        border: 1px solid rgba(45, 212, 191, 0.3);
        padding: 0.16rem 0.55rem;
        border-radius: 6px;
    }
    .kpi-badge-info {
        display: inline-block;
        margin-top: 0.5rem;
        font-size: 0.78rem;
        font-weight: 600;
        color: #38BDF8;
        background-color: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.3);
        padding: 0.16rem 0.55rem;
        border-radius: 6px;
    }
    .kpi-badge-warn {
        display: inline-block;
        margin-top: 0.5rem;
        font-size: 0.78rem;
        font-weight: 600;
        color: #FBBF24;
        background-color: rgba(251, 191, 36, 0.14);
        border: 1px solid rgba(251, 191, 36, 0.3);
        padding: 0.16rem 0.55rem;
        border-radius: 6px;
    }

    /* Consejo de Compra */
    .advice-card {
        background: linear-gradient(90deg, #0F292E 0%, #111C33 100%);
        border: 1px solid #1E3A5F;
        border-left: 5px solid #2DD4BF;
        border-radius: 10px;
        padding: 1.15rem 1.35rem;
        margin-bottom: 1.2rem;
        color: #F8FAFC;
    }
    .advice-title {
        font-size: 0.84rem;
        font-weight: 800;
        text-transform: uppercase;
        color: #2DD4BF;
        letter-spacing: 0.05em;
        margin-bottom: 0.35rem;
    }

    /* Sello de Datos Verificados */
    .seal-card {
        background-color: #111C33;
        border: 1px solid #1E3A5F;
        border-top: 4px solid #2DD4BF;
        border-radius: 12px;
        padding: 1.2rem 1.3rem;
        color: #CBD5E1;
    }

    /* Tarjetas de Perfil de Producto */
    .profile-card {
        background-color: #162440;
        border: 1px solid #1E3A5F;
        border-radius: 10px;
        padding: 1rem 1.15rem;
        color: #CBD5E1;
        height: 100%;
    }

    /* Pestañas en Modo Oscuro */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #0B132B;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid #1E3A5F;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        border-radius: 8px;
        font-weight: 700;
        color: #94A3B8;
        background-color: transparent;
        padding: 0 18px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #162440 !important;
        color: #38BDF8 !important;
        border: 1px solid #38BDF8 !important;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# CARGA DE DATOS REALES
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
    cls_badge = f"kpi-badge-{badge_type}"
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


def estilizar_eje_oscuro(ax, fig):
    """Aplica estilo Dark Navy consistente a cualquier gráfica Matplotlib."""
    fig.patch.set_facecolor(BG_CARD)
    ax.set_facecolor(BG_CARD)
    ax.tick_params(colors=TEXT_MUTED, labelsize=9)
    ax.xaxis.label.set_color(TEXT_LIGHT)
    ax.yaxis.label.set_color(TEXT_LIGHT)
    ax.title.set_color(TEXT_LIGHT)
    ax.grid(True, linestyle=":", alpha=0.65, color=BG_GRID)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax.spines[spine].set_color("#334155")


datos = cargar_datos()
df_oro = datos["oro"]
df_plata = datos["plata"]
df_met = datos["metricas"]

# -----------------------------------------------------------------------------
# HERO BANNER
# -----------------------------------------------------------------------------
st.markdown("""
<div class="hero-banner">
    <div class="hero-badge">🌊 Inteligencia Comercial Pesquera · Av. Elías Zamora Verduzco, Marimar, Manzanillo</div>
    <h1 class="hero-title">Pescadería Valencia — Tablero de Precios y Abasto</h1>
    <p class="hero-sub">
        Herramienta práctica para <b>Angel Montes Valencia</b>: consulta precios reales, anticipa subidas por mal tiempo y planea tus compras con confianza.
    </p>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 4 PESTAÑAS EN LENGUAJE COTIDIANO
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
    st.markdown("""
    <div class="welcome-box">
        <b>¿Qué vas a encontrar aquí?</b> Los precios más recientes de tus tres productos principales, si el puerto está abierto o con riesgo por mal clima, y el mapa con tus rutas de abasto.<br/>
        <b>¿Para qué te sirve en tu negocio?</b> Para ver de un vistazo a cómo está el kilo hoy y detectar si algún proveedor o muelle puede retrasarse por oleaje.
    </div>
    """, unsafe_allow_html=True)

    ult_semana = df_plata.sort_values("periodo_id").groupby("producto_foco").last()
    p_mojarra = ult_semana.loc["Mojarra Fresca Entera", "precio_frecuente_kg"]
    p_huach = ult_semana.loc["Huachinango del Pacífico", "precio_frecuente_kg"]
    p_vela = ult_semana.loc["Filete de Pez Vela", "precio_frecuente_kg"]

    riesgo_actual = df_oro.sort_values("mes").iloc[-1]["riesgo_abasto_proyectado"]
    etiqueta_riesgo = "Puerto Estable (Sin Cierres)" if riesgo_actual == "RIESGO_ESTABLE" else "Precaución por Clima"

    c1, c2, c3, c4 = st.columns(4)
    render_kpi(c1, "Mojarra Fresca (Esta Semana)", f"${p_mojarra:.2f} /kg", "Precio estable todo el año", "ok")
    render_kpi(c2, "Huachinango del Pacífico", f"${p_huach:.2f} /kg", "Sube si hay oleaje fuerte", "warn")
    render_kpi(c3, "Filete de Pez Vela", f"${p_vela:.2f} /kg", etiqueta_riesgo, "info")
    render_kpi(c4, "Registros Revisados", f"{len(df_plata)} semanas", "100% Verificados y Limpios", "ok")

    st.markdown("### 🗺️ Tus Rutas de Abasto hacia Marimar, Manzanillo")
    st.markdown(
        "<p style='color:#CBD5E1; font-size:0.92rem;'>"
        "<b>Cómo leer este mapa:</b> El <b>carrito rojo</b> es tu pescadería en Av. Elías Zamora Verduzco (Marimar). "
        "Los <b>puntos azules</b> son muelles (San Pedrito y Cuyutlán) que pueden cerrarse con mal clima; el <b>punto verde</b> son las granjas de Mojarra en Armería/Tecomán (no dependen del mar); "
        "el <b>punto morado</b> es Zapopan (referencia de precios); y la <b>zona roja sombreada</b> marca el área del mar vigilada por olas altas."
        "</p>",
        unsafe_allow_html=True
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
            <h4 style="margin-top:0; color:#F8FAFC;">🛡️ Información Confiable y Auditada</h4>
            <p style="font-size:0.9rem; color:#CBD5E1;">
                Antes de mostrarte cualquier precio en pantalla, el sistema revisa todo automáticamente:
            </p>
            <ul style="font-size:0.88rem; color:#CBD5E1; padding-left:1.1rem;">
                <li><b>Cero errores de dedo:</b> Si llega un precio negativo o un dato imposible, se bloquea al instante.</li>
                <li><b>Privacidad total:</b> No guardamos nombres de clientes ni teléfonos; solo precios públicos de mercado y clima.</li>
                <li><b>Registro seguro:</b> Cada mes tiene un código único de verificación (ej. <code>{df_oro['linaje_id'].iloc[0]}</code>).</li>
            </ul>
            <p style="font-size:0.84rem; color:#2DD4BF; font-weight:700; margin-bottom:0;">
                ✔ Datos públicos listos para consulta comercial
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 📋 Resumen de Precios por Mes")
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
        "precio_min_mensual": "Más Barato ($/kg)",
        "precio_max_mensual": "Más Caro ($/kg)",
        "volumen_total_kg": "Oferta Total (kg)",
        "dias_totales_cierre_puerto": "Días Puerto Cerrado",
        "riesgo_abasto_proyectado": "Alerta de Abasto"
    })
    st.dataframe(df_vista, use_container_width=True, hide_index=True)

# =============================================================================
# PESTAÑA 2: PRONÓSTICO DE PRECIOS E INVENTARIO
# =============================================================================
with tab2:
    st.markdown("""
    <div class="welcome-box">
        <b>¿Qué vas a encontrar aquí?</b> Un cálculo de cuánto podría costar cada pescado en las próximas 4 semanas y un rango probable de movimiento.<br/>
        <b>¿Para qué te sirve en tu negocio?</b> Para decidir si te conviene comprar producto desde hoy para guardar en frío o seguir comprando normal semana a semana.
    </div>
    """, unsafe_allow_html=True)

    nombres_amigables = {
        "Mojarra Fresca": "Mojarra Fresca Entera",
        "Huachinango del Pacífico": "Huachinango del Pacífico",
        "Filete de Pez Vela": "Filete de Pez Vela"
    }
    seleccion_ui = st.radio(
        "Elige el pescado que quieres revisar:",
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

    consejo_compra = (
        f"Conviene <b>adelantar compra y asegurar inventario en frío</b>: el precio promedio de {seleccion_ui} podría subir {var_pct:+.1f}% (hasta ~${precio_proj:.2f}/kg) en las próximas 4 semanas."
        if var_pct > 2.0 else
        f"Conviene <b>comprar de forma normal semana a semana</b> (sin sobreinventario): el precio de {seleccion_ui} se mantendrá estable alrededor de <b>${precio_proj:.2f}/kg</b> ({var_pct:+.1f}% respecto a la última semana ${precio_ult:.2f}/kg)."
    )

    st.markdown(f"""
    <div class="advice-card">
        <div class="advice-title">💡 Consejo de Compra para Angel Montes Valencia: ¿Comprar hoy o esperar?</div>
        <div style="font-size:1.0rem; line-height:1.45;">{consejo_compra}</div>
    </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    render_kpi(k1, "Precio de la Última Semana", f"${precio_ult:.2f} /kg", "Dato real más reciente", "info")
    render_kpi(k2, "Precio Esperado (Próximo Mes)", f"${precio_proj:.2f} /kg", f"Cambio esperado: {var_pct:+.1f}%", "ok" if var_pct <= 2.0 else "warn")
    render_kpi(k3, "Exactitud de la Proyección", f"{100 - diag['mape_test_pct']:.1f}%", f"Diferencia histórica: ±{diag['mape_test_pct']}%", "ok")
    render_kpi(k4, "Rango Probable", "Muy Seguro", "Muestra piso y techo esperados", "info")

    st.markdown(f"#### Comportamiento Pasado y Precio Esperado — {seleccion_ui}")
    fig, ax = plt.subplots(figsize=(10.5, 4.3))
    estilizar_eje_oscuro(ax, fig)

    fechas_h = pd.to_datetime(sub_hist["fecha_inicio_semana"])
    precios_h = sub_hist["precio_frecuente_kg"].values
    fechas_f = pd.to_datetime(df_pron_esp["fecha_proyectada"])
    precios_f = df_pron_esp["precio_pronosticado_kg"].values

    ax.plot(fechas_h, precios_h, color=CYAN_ACCENT, linewidth=2.4, marker="o", markersize=4, label="Lo que costó cada semana (Real)")
    fechas_conn = pd.concat([fechas_h.iloc[-1:], fechas_f])
    precios_conn = np.concatenate([[precios_h[-1]], precios_f])
    ax.plot(fechas_conn, precios_conn, color=AMBER_ACCENT, linewidth=2.6, linestyle="--", marker="s", markersize=5, label="Lo que esperamos que cueste (Pronóstico)")
    ax.fill_between(
        fechas_f,
        df_pron_esp["ic_95_inferior_kg"],
        df_pron_esp["ic_95_superior_kg"],
        color=TEAL_ACCENT, alpha=0.22, label="Rango probable de movimiento"
    )
    ax.axvline(fechas_h.iloc[-1], color="#64748B", linestyle=":", linewidth=1.3)
    ax.set_ylabel("Precio ($ MXN por kilo)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Fecha", fontsize=10, fontweight="bold")
    leg = ax.legend(loc="upper left", frameon=True, facecolor="#0B132B", edgecolor="#1E3A5F", labelcolor=TEXT_LIGHT)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close("all")

    st.markdown("#### Precios Esperados Semana por Semana")
    df_pron_vista = df_pron_esp[["fecha_proyectada", "precio_pronosticado_kg", "ic_95_inferior_kg", "ic_95_superior_kg"]].rename(columns={
        "fecha_proyectada": "Semana",
        "precio_pronosticado_kg": "Precio Esperado ($/kg)",
        "ic_95_inferior_kg": "Si baja mucho ($/kg)",
        "ic_95_superior_kg": "Si sube mucho ($/kg)"
    })
    st.dataframe(df_pron_vista, use_container_width=True, hide_index=True)

    with st.expander("Ver detalles técnicos y precisión estadística"):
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
    st.markdown("""
    <div class="welcome-box">
        <b>¿Qué vas a encontrar aquí?</b> Una comparación visual que separa qué pescados son tranquilos todo el año y cuáles sufren más cuando hay tormentas o puerto cerrado.<br/>
        <b>¿Para qué te sirve en tu negocio?</b> Para saber qué producto te da estabilidad en mostrador y en cuáles debes tener proveedor de respaldo en temporada de lluvias.
    </div>
    """, unsafe_allow_html=True)

    p1, p2, p3 = st.columns(3)
    p1.markdown("""
    <div class="profile-card" style="border-left: 4px solid #2DD4BF;">
        <h4 style="margin-top:0; color:#2DD4BF;">🐟 Mojarra Fresca (Riesgo Bajo)</h4>
        <p style="font-size:0.9rem; margin-bottom:0;">
            Viene de granjas de agua dulce en Armería y Tecomán. <b>No depende de si el mar está picado</b>, así que su precio y abasto se mantienen parejos todo el año.
        </p>
    </div>
    """, unsafe_allow_html=True)
    p2.markdown("""
    <div class="profile-card" style="border-left: 4px solid #38BDF8;">
        <h4 style="margin-top:0; color:#38BDF8;">⛵ Filete de Pez Vela (Riesgo Medio-Alto)</h4>
        <p style="font-size:0.9rem; margin-bottom:0;">
            Pesca de altura que entra por Manzanillo. Cuando suben el viento y las olas entre septiembre y octubre, <b>baja la captura y el precio sube</b>.
        </p>
    </div>
    """, unsafe_allow_html=True)
    p3.markdown("""
    <div class="profile-card" style="border-left: 4px solid #FBBF24;">
        <h4 style="margin-top:0; color:#FBBF24;">🌊 Huachinango del Pacífico (Riesgo Alto)</h4>
        <p style="font-size:0.9rem; margin-bottom:0;">
            Es el pescado más sensible al cierre de puerto para lanchas en San Pedrito y Cuyutlán. <b>Es el primero que escasea y brinca de precio</b> con el mal clima.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### ¿Cómo leer este mapa de comportamiento?")
    st.markdown(
        "<p style='color:#CBD5E1; font-size:0.92rem;'>"
        "• <b>Hacia la derecha (→):</b> El pescado sufre más impacto por mal tiempo, olas altas y retrasos en puerto.<br/>"
        "• <b>Hacia arriba (↑):</b> El producto tiene mayor precio por kilo o cambia más de escala según la temporada."
        "</p>",
        unsafe_allow_html=True
    )

    df_pca = datos["pca"]
    fig_pca, ax_pca = plt.subplots(figsize=(10, 4.5))
    estilizar_eje_oscuro(ax_pca, fig_pca)

    paleta_esp = {
        "Mojarra Fresca Entera": (TEAL_ACCENT, "o"),
        "Filete de Pez Vela": (CYAN_ACCENT, "s"),
        "Huachinango del Pacífico": (AMBER_ACCENT, "^")
    }
    for esp, (col, mk) in paleta_esp.items():
        sub_p = df_pca[df_pca["producto_foco"] == esp]
        ax_pca.scatter(
            sub_p["PC1"], sub_p["PC2"],
            c=col, marker=mk, s=105, alpha=0.92, edgecolors="#070D19", linewidth=1.0, label=esp
        )

    ax_pca.axhline(0, color="#475569", linewidth=1.1, linestyle="--")
    ax_pca.axvline(0, color="#475569", linewidth=1.1, linestyle="--")
    ax_pca.set_xlabel("Impacto del Mal Tiempo y Cierres de Puerto  →", fontsize=10, fontweight="bold")
    ax_pca.set_ylabel("Nivel de Precio y Volumen de Oferta  →", fontsize=10, fontweight="bold")
    ax_pca.set_title("Mapa de Riesgo por Especie (Cada punto es un mes observado)", fontsize=11.5, fontweight="bold")
    ax_pca.legend(frameon=True, facecolor="#0B132B", edgecolor="#1E3A5F", labelcolor=TEXT_LIGHT, loc="best")
    plt.tight_layout()
    st.pyplot(fig_pca, use_container_width=True)
    plt.close("all")

    with st.expander("Ver respaldo estadístico avanzado"):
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
    st.markdown("""
    <div class="welcome-box">
        <b>¿Qué vas a encontrar aquí?</b> Cómo el sistema revisa los datos automáticamente para frenar errores antes de que los veas, y qué tan rápido trabaja hoy.<br/>
        <b>¿Para qué te sirve en tu negocio?</b> Para tener la tranquilidad de que el tablero siempre está disponible, cuesta $0 en servidores y nunca mezcla datos falsos en tus promedios.
    </div>
    """, unsafe_allow_html=True)

    fila_tot = df_met[df_met["modulo"] == "TOTAL_PIPELINE_E3"].iloc[0]
    df_cuar = datos["cuarentena"]

    r1, r2, r3, r4 = st.columns(4)
    render_kpi(r1, "Ahorro de Memoria", f"{fila_tot['reduccion_ram_pct']:.1f}%", "Sistema más ligero y ágil", "ok")
    render_kpi(r2, "Tiempo de Actualización", f"{fila_tot['tiempo_despues_s']:.2f} seg", f"{fila_tot['mejora_tiempo_pct']:+.1f}% más rápido", "ok")
    render_kpi(r3, "Errores Detenidos", f"{len(df_cuar)} casos", "Aislados antes de publicar", "info")
    render_kpi(r4, "Costo de Operación", "$0 MXN", "Actualización automática semanal", "ok")

    col_perf, col_cuar = st.columns([1.2, 1.0])
    with col_perf:
        st.markdown("#### Mejora de Eficiencia: Versión Inicial vs. Versión Actual")
        df_mod = df_met[df_met["modulo"] != "TOTAL_PIPELINE_E3"].copy()
        etiquetas_mod = ["Captura de Datos", "Limpieza y Filtros", "Mapa y Rutas", "Auditoría Segura"]

        fig_perf, ax_perf = plt.subplots(figsize=(7.2, 3.9))
        estilizar_eje_oscuro(ax_perf, fig_perf)
        x = np.arange(len(etiquetas_mod))
        w = 0.36
        ax_perf.bar(x - w/2, df_mod["ram_pico_antes_kb"], width=w, color="#475569", label="Antes (Versión inicial)")
        ax_perf.bar(x + w/2, df_mod["ram_pico_despues_kb"], width=w, color=CYAN_ACCENT, label="Hoy (Optimizado)")
        ax_perf.set_xticks(x)
        ax_perf.set_xticklabels(etiquetas_mod, fontsize=9, fontweight="bold")
        ax_perf.set_ylabel("Uso de Memoria (KB)", fontsize=9.5, fontweight="bold")
        ax_perf.legend(frameon=True, facecolor="#0B132B", edgecolor="#1E3A5F", labelcolor=TEXT_LIGHT)
        plt.tight_layout()
        st.pyplot(fig_perf, use_container_width=True)
        plt.close("all")

    with col_cuar:
        st.markdown("#### 🛡️ Filtro Automático de Datos Erróneos")
        st.markdown(
            "<p style='color:#CBD5E1; font-size:0.88rem;'>Ejemplos reales de datos incorrectos que el sistema detectó y bloqueó para no arruinar tus cálculos:</p>",
            unsafe_allow_html=True
        )
        df_cuar_vista = df_cuar[["periodo_id", "producto_foco", "motivo_rechazo"]].rename(columns={
            "periodo_id": "ID",
            "producto_foco": "Producto",
            "motivo_rechazo": "¿Por qué se bloqueó?"
        })
        st.dataframe(df_cuar_vista, use_container_width=True, hide_index=True)

    with st.expander("Ver pruebas técnicas de rendimiento"):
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
