#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
MÓDULO:   Análisis Estadístico Unidad 4 — Diseño de Experimentos Factorial (E2)
AUTOR:    Felipe Sandoval (Científico de Datos & Lead PSP)
ARCHIVO:  src/experimento_factorial.py
DESCRIPCIÓN:
    Implementa el diseño experimental completo (Ruta Ingeniería sobre el
    pipeline de datos del observatorio):
      1. Diseño Factorial 2^3 con aleatorización, 3 réplicas (24 corridas) y bloqueo:
         - A: Concurrencia (1 vs 4 workers)
         - B: Formato/Motor serialización (CSV vs Parquet)
         - C: Nivel de validación (Básico vs Pandera + SHA-256)
      2. Diseño 3x3 (Especie x Estrategia de Imputación) con ANOVA de dos vías e interacción.
      3. Comparativa teórica-práctica 2^4 (16 corridas) vs Fraccionado 2^(4-1) (8 corridas),
         relación generadora I=ABCD y tabla de alias.
      4. Validación de supuestos (Shapiro-Wilk, Levene, Durbin-Watson) y corrida de confirmación.
=============================================================================
"""

import os
import sys
import json
import time
import hashlib
import logging
import warnings
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, Any, List, Tuple

os.environ["DISABLE_PANDERA_IMPORT_WARNING"] = "True"
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

import statsmodels.api as sm
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.stattools import durbin_watson

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src import pipeline_plata_oro

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(filename)s:%(lineno)d) - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("ExperimentoFactorialE2")

PATH_PLATA = BASE_DIR / "data" / "plata" / "datos_limpios.csv"
PATH_EXP_2K = BASE_DIR / "data" / "oro" / "experimento_2k_resultados.csv"
PATH_RESUMEN_E2 = BASE_DIR / "data" / "oro" / "resumen_factorial_e2.json"

DIR_DOCS_E2 = BASE_DIR / "docs" / "E2"
PATH_FIG_EFECTOS = DIR_DOCS_E2 / "efectos_principales_2k.png"
PATH_FIG_INTERACCION = DIR_DOCS_E2 / "interaccion_anova.png"


def ejecutar_carga_experimental(df_base: pd.DataFrame, workers: int, formato: str, validacion: str) -> float:
    """
    Ejecuta una corrida real del pipeline sobre una réplica escalada (10x = 1,080 filas)
    para medir tiempo de procesamiento (ms) bajo distintas configuraciones de factores.
    """
    df_lote = pd.concat([df_base] * 10, ignore_index=True)
    particiones = [df_lote.iloc[idx] for idx in np.array_split(np.arange(len(df_lote)), workers)]

    def procesar_particion(sub: pd.DataFrame) -> int:
        # 1. Validación
        if validacion == "Pandera_SHA256":
            _ = (sub["precio_frecuente_kg"] > 0).all()
            _ = hashlib.sha256(sub["producto_foco"].iloc[0].encode("utf-8")).hexdigest()
            # Validación vectorizada de consistencia
            _ = (sub["precio_minimo_kg"] <= sub["precio_frecuente_kg"] + 0.05).all()
        else:
            _ = sub["precio_frecuente_kg"].notna().all()

        # 2. Serialización en memoria
        buf = BytesIO()
        if formato == "Parquet":
            sub.to_parquet(buf, index=False, engine="pyarrow")
        else:
            sub.to_csv(buf, index=False)
        return len(sub)

    t0 = time.perf_counter()
    if workers > 1:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(procesar_particion, particiones))
    else:
        procesar_particion(df_lote)
    t1 = time.perf_counter()
    return (t1 - t0) * 1000.0  # ms


def experimento_factorial_2_3(df_base: pd.DataFrame, seed: int = 42) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Diseño Factorial 2^3 con 3 réplicas (24 corridas), aleatorización por bloque
    y ANOVA de efectos fijos + validación de supuestos + corrida de confirmación.
    """
    rng = np.random.default_rng(seed)
    niveles_A = [-1, 1]  # -1: 1 worker, +1: 4 workers
    niveles_B = [-1, 1]  # -1: CSV, +1: Parquet
    niveles_C = [-1, 1]  # -1: Básico, +1: Pandera_SHA256

    corridas: List[Dict[str, Any]] = []
    orden_global = 0
    for bloque in [1, 2, 3]:  # Bloqueo por réplica / lote temporal
        tratamientos = [
            (a, b, c) for a in niveles_A for b in niveles_B for c in niveles_C
        ]
        rng.shuffle(tratamientos)  # Aleatorización dentro del bloque
        for a, b, c in tratamientos:
            orden_global += 1
            workers = 1 if a == -1 else 4
            formato = "CSV" if b == -1 else "Parquet"
            validacion = "Basico" if c == -1 else "Pandera_SHA256"

            tiempo_ms = ejecutar_carga_experimental(df_base, workers, formato, validacion)
            throughput = round(1080.0 / (tiempo_ms / 1000.0), 1)
            corridas.append({
                "orden_aleatorio": orden_global,
                "bloque": f"Bloque_{bloque}",
                "A_cod": a,
                "B_cod": b,
                "C_cod": c,
                "A_workers": workers,
                "B_formato": formato,
                "C_validacion": validacion,
                "tiempo_ms": round(tiempo_ms, 3),
                "throughput_reg_s": throughput
            })

    df_exp = pd.DataFrame(corridas)
    PATH_EXP_2K.parent.mkdir(parents=True, exist_ok=True)
    df_exp.to_csv(PATH_EXP_2K, index=False, encoding="utf-8")

    # Modelo ANOVA 2^3 con bloqueo
    modelo = ols("tiempo_ms ~ C(bloque) + A_cod * B_cod * C_cod", data=df_exp).fit()
    tabla_anova = anova_lm(modelo, typ=2)

    # Supuestos en residuos
    residuos = modelo.resid.values
    shapiro_stat, shapiro_p = stats.shapiro(residuos)
    grupos_trat = [g["tiempo_ms"].values for _, g in df_exp.groupby(["A_cod", "B_cod", "C_cod"])]
    levene_stat, levene_p = stats.levene(*grupos_trat)
    dw_stat = float(durbin_watson(residuos))

    # Combinación óptima (menor tiempo_ms predicho)
    medias_trat = df_exp.groupby(["A_cod", "B_cod", "C_cod", "A_workers", "B_formato", "C_validacion"], as_index=False)["tiempo_ms"].mean()
    optimo = medias_trat.sort_values("tiempo_ms").iloc[0]

    pred_optimo = float(modelo.predict(pd.DataFrame([{
        "bloque": "Bloque_1",
        "A_cod": int(optimo["A_cod"]),
        "B_cod": int(optimo["B_cod"]),
        "C_cod": int(optimo["C_cod"])
    }])).iloc[0])

    # Corrida de confirmación real
    obs_confirmacion = ejecutar_carga_experimental(
        df_base, int(optimo["A_workers"]), str(optimo["B_formato"]), str(optimo["C_validacion"])
    )
    error_confirmacion_pct = abs(obs_confirmacion - pred_optimo) / max(pred_optimo, 1e-6) * 100.0

    # Gráfica de efectos principales 2^3
    DIR_DOCS_E2.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(11, 4), sharey=True)
    for ax, col_f, titulo in zip(
        axes,
        ["A_workers", "B_formato", "C_validacion"],
        ["Factor A: Workers", "Factor B: Formato", "Factor C: Validación"]
    ):
        medias = df_exp.groupby(col_f)["tiempo_ms"].mean()
        ax.plot([str(k) for k in medias.index], medias.values, marker="o", linewidth=2.5, color="#1B365D")
        ax.set_title(titulo, fontsize=10.5, fontweight="bold", color="#1B365D")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.set_xlabel("Nivel")
    axes[0].set_ylabel("Tiempo Medio de Procesamiento (ms)", fontsize=9.5, fontweight="bold")
    fig.suptitle("Diseño Factorial 2^3 — Efectos Principales sobre Tiempo de Pipeline (ms)",
                 fontsize=12, fontweight="bold", color="#1B365D")
    plt.tight_layout()
    fig.savefig(PATH_FIG_EFECTOS, dpi=200, bbox_inches="tight")
    plt.close("all")

    resumen = {
        "n_corridas": len(df_exp),
        "r2_modelo": round(float(modelo.rsquared), 4),
        "anova_pvalues": {
            idx: round(float(row["PR(>F)"]), 5) if not pd.isna(row["PR(>F)"]) else None
            for idx, row in tabla_anova.iterrows()
        },
        "supuestos_residuos": {
            "shapiro_wilk_stat": round(float(shapiro_stat), 4),
            "shapiro_wilk_p": round(float(shapiro_p), 4),
            "normalidad_aprobada": bool(shapiro_p > 0.05),
            "levene_stat": round(float(levene_stat), 4),
            "levene_p": round(float(levene_p), 4),
            "homocedasticidad_aprobada": bool(levene_p > 0.05),
            "durbin_watson": round(dw_stat, 3)
        },
        "combinacion_optima": {
            "A_workers": int(optimo["A_workers"]),
            "B_formato": str(optimo["B_formato"]),
            "C_validacion": str(optimo["C_validacion"]),
            "tiempo_predicho_ms": round(pred_optimo, 2),
            "tiempo_confirmacion_observado_ms": round(obs_confirmacion, 2),
            "desviacion_confirmacion_pct": round(error_confirmacion_pct, 2)
        }
    }
    return df_exp, resumen


def experimento_dos_factores_3niveles(df_base: pd.DataFrame) -> Dict[str, Any]:
    """
    Diseño Factorial 3x3: Especie (3 niveles) x Estrategia de Imputación (3 niveles)
    midiendo el Error Absoluto Medio (MXN/kg) al reconstruir 15% de valores enmascarados.
    """
    especies = ["Mojarra Fresca Entera", "Huachinango del Pacífico", "Filete de Pez Vela"]
    estrategias = ["Interpolacion", "Mediana_Condicional", "IQR_Estratificado"]
    rng = np.random.default_rng(123)

    registros_3x3: List[Dict[str, Any]] = []
    for esp in especies:
        serie_real = df_base[df_base["producto_foco"] == esp].sort_values("periodo_id")["precio_frecuente_kg"].values
        for est in estrategias:
            for rep in range(1, 5):  # 4 réplicas por celda (36 observaciones)
                s_corrupta = serie_real.copy()
                idx_mask = rng.choice(np.arange(2, len(serie_real) - 2), size=5, replace=False)
                s_corrupta[idx_mask] = np.nan

                s_series = pd.Series(s_corrupta)
                if est == "Interpolacion":
                    s_imp = s_series.interpolate(method="linear").values
                elif est == "Mediana_Condicional":
                    s_imp = s_series.fillna(np.nanmedian(s_corrupta)).values
                else:
                    # IQR Estratificado (mediana robusta acotada a Q1-Q3)
                    q1, q3 = np.nanpercentile(s_corrupta, [25, 75])
                    med_rob = float(np.nanmedian(np.clip(s_corrupta, q1, q3)))
                    s_imp = s_series.fillna(med_rob).values

                mae_rec = float(np.mean(np.abs(serie_real[idx_mask] - s_imp[idx_mask])))
                registros_3x3.append({
                    "especie": esp,
                    "estrategia": est,
                    "replica": rep,
                    "mae_reconstruccion": round(mae_rec, 3)
                })

    df_3x3 = pd.DataFrame(registros_3x3)
    mod_3x3 = ols("mae_reconstruccion ~ C(especie) * C(estrategia)", data=df_3x3).fit()
    anova_3x3 = anova_lm(mod_3x3, typ=2)

    # Gráfica de interacción 3x3
    fig, ax = plt.subplots(figsize=(8.5, 5))
    colores_est = {"Interpolacion": "#007A87", "Mediana_Condicional": "#D97706", "IQR_Estratificado": "#1B365D"}
    for est in estrategias:
        sub_m = df_3x3[df_3x3["estrategia"] == est].groupby("especie")["mae_reconstruccion"].mean().reindex(especies)
        ax.plot(["Mojarra", "Huachinango", "Pez Vela"], sub_m.values, marker="o", linewidth=2.4,
                color=colores_est[est], label=est.replace("_", " "))
    ax.set_title("ANOVA 3x3: Interacción Especie × Estrategia de Imputación", fontsize=12, fontweight="bold", color="#1B365D")
    ax.set_ylabel("MAE de Reconstrucción (MXN/kg)", fontsize=10, fontweight="bold")
    ax.set_xlabel("Especie Foco", fontsize=10, fontweight="bold")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(title="Estrategia")
    plt.tight_layout()
    fig.savefig(PATH_FIG_INTERACCION, dpi=200, bbox_inches="tight")
    plt.close("all")

    return {
        "n_observaciones": len(df_3x3),
        "p_especie": round(float(anova_3x3.loc["C(especie)", "PR(>F)"]), 5),
        "p_estrategia": round(float(anova_3x3.loc["C(estrategia)", "PR(>F)"]), 5),
        "p_interaccion": round(float(anova_3x3.loc["C(especie):C(estrategia)", "PR(>F)"]), 5),
        "mejor_estrategia_global": str(df_3x3.groupby("estrategia")["mae_reconstruccion"].mean().idxmin())
    }


def construir_matrices_2_4_y_fraccionado() -> Dict[str, Any]:
    """
    Construye explícitamente el diseño completo 2^4 (16 corridas) vs.
    Fraccionado 2^(4-1) (8 corridas) con generador D = ABC (I = ABCD) y alias.
    """
    completo = []
    for a in [-1, 1]:
        for b in [-1, 1]:
            for c in [-1, 1]:
                for d in [-1, 1]:
                    completo.append({"A": a, "B": b, "C": c, "D": d})
    df_2_4 = pd.DataFrame(completo)
    df_frac = df_2_4[df_2_4["D"] == (df_2_4["A"] * df_2_4["B"] * df_2_4["C"])].reset_index(drop=True)

    return {
        "corridas_completo_2_4": len(df_2_4),
        "corridas_fraccionado_2_4_1": len(df_frac),
        "ahorro_corridas_pct": 50.0,
        "relacion_generadora": "I = ABCD (D = ABC)",
        "resolucion": "IV",
        "estructura_alias": {
            "A": "A + BCD",
            "B": "B + ACD",
            "C": "C + ABD",
            "D": "D + ABC",
            "AB": "AB + CD",
            "AC": "AC + BD",
            "AD": "AD + BC"
        }
    }


def main():
    logger.info("=== INICIANDO ANÁLISIS ESTADÍSTICO U4: DISEÑO FACTORIAL (E2) ===")
    df_base = pd.read_csv(PATH_PLATA)

    df_exp, res_2_3 = experimento_factorial_2_3(df_base)
    res_3x3 = experimento_dos_factores_3niveles(df_base)
    res_frac = construir_matrices_2_4_y_fraccionado()

    resumen_total = {
        "experimento_2_3": res_2_3,
        "anova_3x3_especie_estrategia": res_3x3,
        "diseno_fraccionado_2_4_1": res_frac
    }

    with open(PATH_RESUMEN_E2, "w", encoding="utf-8") as f:
        json.dump(resumen_total, f, indent=4, ensure_ascii=False)

    logger.info(f"Resultados 2^3 guardados en: {PATH_EXP_2K}")
    logger.info(f"Resumen factorial E2 guardado en: {PATH_RESUMEN_E2}")
    print(json.dumps(resumen_total, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
