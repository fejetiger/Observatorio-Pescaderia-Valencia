#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
MÓDULO:   Análisis Estadístico Unidad 3 — Series de Tiempo y Pronósticos (E1)
AUTOR:    Felipe Sandoval (Científico de Datos & Lead PSP)
ARCHIVO:  src/modelos_series_tiempo.py
DESCRIPCIÓN:
    Flujo reproducible de series de tiempo para las 3 especies foco
    (Mojarra Fresca Entera, Huachinango del Pacífico, Filete de Pez Vela):
      1. Caracterización histórica y cambios estructurales.
      2. Descomposición aditiva vs. multiplicativa con criterio estadístico.
      3. Pruebas ADF, diferenciación, ACF/PACF y correlación cruzada con clima.
      4. Ajuste de 4 modelos (SES, Holt, Holt-Winters, ARIMA/SARIMA por AIC).
      5. Validación Train/Test (últimas 6 semanas) con MAE, RMSE y MAPE.
      6. Diagnóstico de residuos (Ljung-Box, homocedasticidad) y pronóstico
         a 4 semanas (30 días) con IC al 95% + recomendación de negocio.
=============================================================================
"""

import os
import sys
import json
import warnings
import logging
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import adfuller, acf, pacf, ccf
from statsmodels.tsa.holtwinters import SimpleExpSmoothing, Holt, ExponentialSmoothing
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

warnings.filterwarnings("ignore")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(filename)s:%(lineno)d) - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("SeriesTiempoE1")

BASE_DIR = Path(__file__).resolve().parent.parent
PATH_PLATA = BASE_DIR / "data" / "plata" / "datos_limpios.csv"
PATH_COMPARATIVA = BASE_DIR / "data" / "oro" / "comparativa_modelos_e1.csv"
PATH_PRONOSTICOS = BASE_DIR / "data" / "oro" / "pronosticos_e1.csv"
PATH_DIAGNOSTICO_JSON = BASE_DIR / "data" / "oro" / "diagnostico_series_e1.json"

DIR_DOCS_E1 = BASE_DIR / "docs" / "E1"
PATH_FIG_HIST = DIR_DOCS_E1 / "series_historicas.png"
PATH_FIG_ACF = DIR_DOCS_E1 / "acf_pacf_diagnostico.png"
PATH_FIG_PRON = DIR_DOCS_E1 / "pronosticos_e1.png"

ESPECIES = [
    "Mojarra Fresca Entera",
    "Huachinango del Pacífico",
    "Filete de Pez Vela"
]

COLORES = {
    "Mojarra Fresca Entera": "#007A87",
    "Huachinango del Pacífico": "#C0392B",
    "Filete de Pez Vela": "#1B365D"
}


def calcular_metricas(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calcula MAE, RMSE y MAPE (%) sobre el conjunto de prueba."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    mape = float(np.mean(np.abs((y_true - y_pred) / np.maximum(np.abs(y_true), 1e-6))) * 100.0)
    return {"MAE": round(mae, 3), "RMSE": round(rmse, 3), "MAPE_pct": round(mape, 2)}


def graficar_series_historicas(df: pd.DataFrame) -> None:
    """Genera gráfica comparativa de las 3 series con temporadas críticas sombreadas."""
    DIR_DOCS_E1.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(11, 9), sharex=True)

    for ax, especie in zip(axes, ESPECIES):
        sub = df[df["producto_foco"] == especie].sort_values("periodo_id")
        fechas = pd.to_datetime(sub["fecha_inicio_semana"])
        precios = sub["precio_frecuente_kg"].values

        ax.plot(fechas, precios, marker="o", linewidth=2, markersize=4,
                color=COLORES[especie], label=f"{especie} (MXN/kg)")
        ax.fill_between(fechas, sub["precio_minimo_kg"], sub["precio_maximo_kg"],
                        color=COLORES[especie], alpha=0.12, label="Rango Min-Max semanal")

        # Sombreado temporada de lluvias/huracanes (Sep-Oct)
        mask_hur = sub["temporada"] == "TEMPORADA_HURACANES_LLUVIAS"
        if mask_hur.any():
            f_hur = fechas[mask_hur]
            ax.axvspan(f_hur.min(), f_hur.max(), color="#F59E0B", alpha=0.15,
                       label="Temporada Lluvias/Huracanes (Sep-Oct)")

        # Tendencia lineal
        x_idx = np.arange(len(precios))
        slope, intercept = np.polyfit(x_idx, precios, 1)
        ax.plot(fechas, slope * x_idx + intercept, linestyle="--", color="#475569",
                linewidth=1.2, label=f"Tendencia lineal (m={slope:+.2f}/sem)")

        ax.set_ylabel("Precio (MXN/kg)", fontsize=9, fontweight="bold")
        ax.set_title(f"{especie} — Serie Histórica (36 Semanas)", fontsize=10.5, fontweight="bold", color="#1B365D")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(loc="upper left", fontsize=8, ncol=2)

    axes[-1].set_xlabel("Fecha de Inicio de Semana", fontsize=10, fontweight="bold")
    fig.suptitle("Observatorio Pescadería Valencia — Caracterización de Precios Frescos (E1)",
                 fontsize=13, fontweight="bold", color="#1B365D", y=0.995)
    plt.tight_layout()
    fig.savefig(PATH_FIG_HIST, dpi=220, bbox_inches="tight")
    plt.close("all")
    logger.info(f"Gráfica histórica guardada en: {PATH_FIG_HIST}")


def analizar_descomposicion_y_estacionariedad(sub: pd.DataFrame, especie: str) -> Dict[str, Any]:
    """
    Evalúa descomposición aditiva vs. multiplicativa, prueba ADF, diferenciación d,
    y correlación cruzada con oleaje y precipitación.
    """
    serie = sub["precio_frecuente_kg"].astype(float).reset_index(drop=True)

    # Descomposición (periodo=4 semanas ~ ciclo mensual de quincenas y mareas)
    dec_add = seasonal_decompose(serie, model="additive", period=4, extrapolate_trend="freq")
    dec_mul = seasonal_decompose(serie, model="multiplicative", period=4, extrapolate_trend="freq")

    std_res_add = float(np.std(dec_add.resid))
    # Para comparar multiplicativo en la misma escala de MXN/kg: reconstrucción sin residuo
    recon_mul = dec_mul.trend * dec_mul.seasonal
    rmse_res_mul = float(np.sqrt(np.mean((serie - recon_mul) ** 2)))
    rmse_res_add = float(np.sqrt(np.mean(dec_add.resid ** 2)))
    modelo_decomp = "ADITIVA" if rmse_res_add <= rmse_res_mul else "MULTIPLICATIVA"

    # Prueba ADF en niveles
    adf_res = adfuller(serie, autolag="AIC")
    p_val_nivel = float(adf_res[1])
    d_opt = 0
    p_val_diff = p_val_nivel
    if p_val_nivel > 0.05:
        d_opt = 1
        adf_diff = adfuller(serie.diff().dropna(), autolag="AIC")
        p_val_diff = float(adf_diff[1])

    # Correlación cruzada (lag 0 y lag 1 semana) con oleaje y precipitación
    oleaje = sub["altura_oleaje_m"].astype(float).values
    precip = sub["precipitacion_acumulada_mm"].astype(float).values
    corr_oleaje_lag0 = float(np.corrcoef(serie, oleaje)[0, 1])
    corr_precip_lag0 = float(np.corrcoef(serie, precip)[0, 1])
    corr_oleaje_lag1 = float(np.corrcoef(serie.iloc[1:], oleaje[:-1])[0, 1])

    return {
        "especie": especie,
        "descomposicion_recomendada": modelo_decomp,
        "rmse_residuo_aditivo": round(rmse_res_add, 4),
        "rmse_residuo_multiplicativo": round(rmse_res_mul, 4),
        "adf_stat_nivel": round(float(adf_res[0]), 4),
        "adf_pvalue_nivel": round(p_val_nivel, 4),
        "diferenciacion_d": d_opt,
        "adf_pvalue_post_diff": round(p_val_diff, 4),
        "estacionaria_final": p_val_diff <= 0.05,
        "corr_cruzada_oleaje_lag0": round(corr_oleaje_lag0, 4),
        "corr_cruzada_oleaje_lag1": round(corr_oleaje_lag1, 4),
        "corr_cruzada_precip_lag0": round(corr_precip_lag0, 4)
    }


def graficar_acf_pacf(df: pd.DataFrame) -> None:
    """Genera panel ACF y PACF de las series diferenciadas/en niveles."""
    fig, axes = plt.subplots(3, 2, figsize=(11, 8.5))
    for i, especie in enumerate(ESPECIES):
        sub = df[df["producto_foco"] == especie].sort_values("periodo_id")
        serie = sub["precio_frecuente_kg"].astype(float)
        adf_p = adfuller(serie, autolag="AIC")[1]
        s_eval = serie.diff().dropna() if adf_p > 0.05 else serie
        etiqueta = f"{especie} ({'d=1' if adf_p > 0.05 else 'd=0'})"

        plot_acf(s_eval, lags=12, ax=axes[i, 0], color=COLORES[especie], title=f"ACF — {etiqueta}")
        plot_pacf(s_eval, lags=12, ax=axes[i, 1], color=COLORES[especie], method="ywm", title=f"PACF — {etiqueta}")
        axes[i, 0].grid(True, linestyle=":", alpha=0.5)
        axes[i, 1].grid(True, linestyle=":", alpha=0.5)

    plt.tight_layout()
    fig.savefig(PATH_FIG_ACF, dpi=200, bbox_inches="tight")
    plt.close("all")
    logger.info(f"Gráficas ACF/PACF guardadas en: {PATH_FIG_ACF}")


def seleccionar_mejor_arima(train: np.ndarray, d_init: int) -> Tuple[Tuple[int, int, int], float, Any]:
    """Busca orden (p, d, q) óptimo por mínimo AIC sobre un grid compacto."""
    mejor_aic = np.inf
    mejor_orden = (1, d_init, 1)
    mejor_modelo = None

    for p in range(0, 3):
        for q in range(0, 3):
            try:
                mod = ARIMA(train, order=(p, d_init, q)).fit()
                if mod.aic < mejor_aic:
                    mejor_aic = float(mod.aic)
                    mejor_orden = (p, d_init, q)
                    mejor_modelo = mod
            except Exception:
                continue

    if mejor_modelo is None:
        mejor_modelo = ARIMA(train, order=(1, d_init, 0)).fit()
        mejor_orden = (1, d_init, 0)
        mejor_aic = float(mejor_modelo.aic)

    return mejor_orden, round(mejor_aic, 2), mejor_modelo


def evaluar_modelos_y_pronosticar(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Entrena los 4 modelos por especie (Train=30 sem, Test=6 sem), compara
    MAE/RMSE/MAPE, diagnostica residuos del ganador (Ljung-Box + homocedasticidad)
    y genera pronóstico a 4 semanas (30 días) con IC al 95%.
    """
    comparativas: List[Dict[str, Any]] = []
    pronosticos_futuros: List[Dict[str, Any]] = []
    diagnosticos_especies: Dict[str, Any] = {}

    fig_pron, axes_pron = plt.subplots(3, 1, figsize=(11, 9.5), sharex=False)

    for idx_esp, especie in enumerate(ESPECIES):
        sub = df[df["producto_foco"] == especie].sort_values("periodo_id").reset_index(drop=True)
        diag_base = analizar_descomposicion_y_estacionariedad(sub, especie)
        d_opt = diag_base["diferenciacion_d"]

        serie = sub["precio_frecuente_kg"].astype(float).values
        fechas = pd.to_datetime(sub["fecha_inicio_semana"])
        n_test = 6
        train, test = serie[:-n_test], serie[-n_test:]

        # 1. Suavizamiento Exponencial Simple (SES)
        m_ses = SimpleExpSmoothing(train, initialization_method="estimated").fit()
        pred_ses = m_ses.forecast(n_test)
        met_ses = calcular_metricas(test, pred_ses)

        # 2. Holt (Tendencia Lineal)
        m_holt = Holt(train, initialization_method="estimated").fit()
        pred_holt = m_holt.forecast(n_test)
        met_holt = calcular_metricas(test, pred_holt)

        # 3. Holt-Winters (Estacionalidad periodo=4)
        m_hw = ExponentialSmoothing(
            train, trend="add", seasonal="add", seasonal_periods=4, initialization_method="estimated"
        ).fit()
        pred_hw = m_hw.forecast(n_test)
        met_hw = calcular_metricas(test, pred_hw)

        # 4. ARIMA (selección por AIC)
        orden_arima, aic_arima, m_arima = seleccionar_mejor_arima(train, d_opt)
        pred_arima = m_arima.forecast(steps=n_test)
        met_arima = calcular_metricas(test, pred_arima)

        candidatos = [
            ("SES (Suavizamiento Simple)", met_ses, "N/A"),
            ("Holt (Tendencia Lineal)", met_holt, "N/A"),
            ("Holt-Winters (Estacional P=4)", met_hw, "N/A"),
            (f"ARIMA{orden_arima}", met_arima, aic_arima),
        ]

        # Selección por menor RMSE
        ganador_nombre, ganador_met, _ = min(candidatos, key=lambda x: x[1]["RMSE"])

        for nombre_m, met_m, aic_m in candidatos:
            comparativas.append({
                "especie": especie,
                "modelo": nombre_m,
                "MAE": met_m["MAE"],
                "RMSE": met_m["RMSE"],
                "MAPE_pct": met_m["MAPE_pct"],
                "AIC": aic_m,
                "es_ganador": nombre_m == ganador_nombre
            })

        # Re-ajustar modelo ganador con el 100% de la serie (36 semanas) para pronóstico a 30 días (4 semanas)
        horizonte = 4
        if "SES" in ganador_nombre:
            fit_full = SimpleExpSmoothing(serie, initialization_method="estimated").fit()
            fc_mean = fit_full.forecast(horizonte)
            residuos = fit_full.resid
            sigma = float(np.std(residuos, ddof=1))
            ic_low = fc_mean - 1.96 * sigma * np.sqrt(np.arange(1, horizonte + 1))
            ic_high = fc_mean + 1.96 * sigma * np.sqrt(np.arange(1, horizonte + 1))
        elif "Holt-Winters" in ganador_nombre:
            fit_full = ExponentialSmoothing(
                serie, trend="add", seasonal="add", seasonal_periods=4, initialization_method="estimated"
            ).fit()
            fc_mean = fit_full.forecast(horizonte)
            residuos = fit_full.resid
            sigma = float(np.std(residuos, ddof=1))
            ic_low = fc_mean - 1.96 * sigma * np.sqrt(np.arange(1, horizonte + 1))
            ic_high = fc_mean + 1.96 * sigma * np.sqrt(np.arange(1, horizonte + 1))
        elif "Holt" in ganador_nombre:
            fit_full = Holt(serie, initialization_method="estimated").fit()
            fc_mean = fit_full.forecast(horizonte)
            residuos = fit_full.resid
            sigma = float(np.std(residuos, ddof=1))
            ic_low = fc_mean - 1.96 * sigma * np.sqrt(np.arange(1, horizonte + 1))
            ic_high = fc_mean + 1.96 * sigma * np.sqrt(np.arange(1, horizonte + 1))
        else:
            fit_full = ARIMA(serie, order=orden_arima).fit()
            fc_obj = fit_full.get_forecast(steps=horizonte)
            fc_mean = np.asarray(fc_obj.predicted_mean)
            conf_int = np.asarray(fc_obj.conf_int(alpha=0.05))
            ic_low = conf_int[:, 0]
            ic_high = conf_int[:, 1]
            residuos = np.asarray(fit_full.resid)

        # Diagnóstico de residuos: Ljung-Box (lag=6) y homocedasticidad (Levene primera vs segunda mitad)
        lb_df = acorr_ljungbox(residuos, lags=[6], return_df=True)
        lb_pvalue = float(lb_df["lb_pvalue"].iloc[0])
        mitad = len(residuos) // 2
        _, lev_pvalue = stats.levene(residuos[:mitad], residuos[mitad:])

        ultima_fecha = fechas.iloc[-1]
        fechas_futuras = [ultima_fecha + pd.Timedelta(weeks=k) for k in range(1, horizonte + 1)]

        for k in range(horizonte):
            pronosticos_futuros.append({
                "especie": especie,
                "semana_horizonte": k + 1,
                "fecha_proyectada": fechas_futuras[k].strftime("%Y-%m-%d"),
                "modelo_ganador": ganador_nombre,
                "precio_pronosticado_kg": round(float(fc_mean[k]), 2),
                "ic_95_inferior_kg": round(float(ic_low[k]), 2),
                "ic_95_superior_kg": round(float(ic_high[k]), 2)
            })

        precio_actual = float(serie[-1])
        precio_prom_fut = float(np.mean(fc_mean))
        delta_pct = ((precio_prom_fut - precio_actual) / precio_actual) * 100.0
        recomendacion = (
            f"Para {especie} (modelo {ganador_nombre}, MAPE={ganador_met['MAPE_pct']}%): "
            f"se proyecta un precio promedio a 30 días de ${precio_prom_fut:.2f}/kg "
            f"({delta_pct:+.1f}% vs. última semana ${precio_actual:.2f}/kg). "
            + ("Se recomienda adelantar compra/stock refrigerado antes de un alza."
               if delta_pct > 2.0 else "Mantener compras regulares semanales sin sobreinventario.")
        )

        diag_base.update({
            "modelo_ganador": ganador_nombre,
            "rmse_test": ganador_met["RMSE"],
            "mape_test_pct": ganador_met["MAPE_pct"],
            "ljung_box_pvalue_lag6": round(lb_pvalue, 4),
            "residuos_ruido_blanco": lb_pvalue > 0.05,
            "homocedasticidad_levene_p": round(float(lev_pvalue), 4),
            "residuos_homocedasticos": float(lev_pvalue) > 0.05,
            "recomendacion_negocio": recomendacion
        })
        diagnosticos_especies[especie] = diag_base

        # Graficar en panel de pronósticos
        ax = axes_pron[idx_esp]
        ax.plot(fechas, serie, label="Histórico Real (36 sem)", color=COLORES[especie], linewidth=2)
        ax.plot(fechas_futuras, fc_mean, marker="s", linestyle="--", color="#D97706",
                linewidth=2.2, label=f"Pronóstico 30d ({ganador_nombre})")
        ax.fill_between(fechas_futuras, ic_low, ic_high, color="#F59E0B", alpha=0.22, label="IC 95%")
        ax.axvline(ultima_fecha, color="#64748B", linestyle=":", linewidth=1.2)
        ax.set_title(f"{especie} — Ganador: {ganador_nombre} (RMSE={ganador_met['RMSE']}, MAPE={ganador_met['MAPE_pct']}%)",
                     fontsize=10, fontweight="bold", color="#1B365D")
        ax.set_ylabel("MXN/kg", fontsize=9, fontweight="bold")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(loc="upper left", fontsize=8, ncol=3)

    axes_pron[-1].set_xlabel("Fecha", fontsize=10, fontweight="bold")
    fig_pron.suptitle("Pronóstico a 30 Días (4 Semanas) con Intervalo de Confianza al 95%",
                      fontsize=13, fontweight="bold", color="#1B365D", y=0.995)
    plt.tight_layout()
    fig_pron.savefig(PATH_FIG_PRON, dpi=220, bbox_inches="tight")
    plt.close("all")

    df_comp = pd.DataFrame(comparativas)
    df_pron = pd.DataFrame(pronosticos_futuros)
    return df_comp, df_pron, diagnosticos_especies


def main():
    logger.info("=== INICIANDO ANÁLISIS ESTADÍSTICO U3: SERIES DE TIEMPO (E1) ===")
    df = pd.read_csv(PATH_PLATA)

    graficar_series_historicas(df)
    graficar_acf_pacf(df)
    df_comp, df_pron, diagnosticos = evaluar_modelos_y_pronosticar(df)

    PATH_COMPARATIVA.parent.mkdir(parents=True, exist_ok=True)
    df_comp.to_csv(PATH_COMPARATIVA, index=False, encoding="utf-8")
    df_pron.to_csv(PATH_PRONOSTICOS, index=False, encoding="utf-8")

    with open(PATH_DIAGNOSTICO_JSON, "w", encoding="utf-8") as f:
        json.dump(diagnosticos, f, indent=4, ensure_ascii=False)

    logger.info(f"Comparativa de modelos guardada en: {PATH_COMPARATIVA}")
    logger.info(f"Pronósticos E1 guardados en: {PATH_PRONOSTICOS}")
    logger.info(f"Diagnóstico estadístico JSON guardado en: {PATH_DIAGNOSTICO_JSON}")

    print("\n=== RESUMEN COMPARATIVO DE MODELOS E1 (TEST = 6 SEMANAS) ===")
    print(df_comp.to_string(index=False))
    print("\n=== PRONÓSTICO 30 DÍAS (IC 95%) ===")
    print(df_pron.to_string(index=False))


if __name__ == "__main__":
    main()
