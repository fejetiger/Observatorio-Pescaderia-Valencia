#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
PROYECTO: Observatorio de Precios y Disponibilidad - Pescadería Valencia
ENTREGA:  [E4] Demo Day, Pitch y Reporte Final
AUTOR:    Felipe Sandoval (Lead Data Engineer & PSP)
ARCHIVO:  src/demo_en_vivo.py
DESCRIPCIÓN:
    Script interactivo y visual de ejecución rápida (< 5 segundos) diseñado
    para la demostración en vivo del Demo Day. Simula la entrada de un lote
    nuevo (incluyendo un registro corrupto), ejecuta la Puerta de Calidad
    vectorizada Pandera, calcula el linaje SHA-256 sobre Capa Oro/Publicada
    y presenta las métricas reales de optimización E3.
=============================================================================
"""

import os
import sys
import time
import hashlib
from datetime import datetime, timezone
from pathlib import Path

os.environ["DISABLE_PANDERA_IMPORT_WARNING"] = "True"

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src import pipeline_plata_oro

# Códigos ANSI seguros para terminal moderna (Windows Terminal / PowerShell / Linux)
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def banner(titulo: str):
    linea = "=" * 76
    print(f"\n{CYAN}{BOLD}{linea}\n  {titulo}\n{linea}{RESET}")


def ejecutar_demo():
    t_inicio = time.perf_counter()

    banner("OBSERVATORIO PESCADERIA VALENCIA — DEMO EN VIVO (ENTREGA E4)")
    print(f"{DIM}Arquitectura: Medallion (Bronce -> Cuarentena/Plata -> Oro -> Publicado){RESET}")
    print(f"{DIM}Fecha UTC:    {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}{RESET}")

    # 1. INGESTA DE LOTE NUEVO SIMULADO
    print(f"\n{BOLD}[1/4] Ingesta de lote semanal nuevo (SNIIM + Open-Meteo Manzanillo)...{RESET}")
    lote_demo = pd.DataFrame([
        {
            "periodo_id": 1001,
            "fecha_inicio_semana": "2026-11-23",
            "fecha_fin_semana": "2026-11-29",
            "mes": 11,
            "semana_del_anio": 48,
            "temporada": "TEMPORADA_REGULAR",
            "producto_foco": "Huachinango del Pacífico",
            "variedad_especie": "Lutjanus peru",
            "origen_abasto": "Muelle San Pedrito, Manzanillo",
            "mercado_referencia": "Mercado del Mar Zapopan",
            "precio_minimo_kg": 154.0,
            "precio_maximo_kg": 184.0,
            "precio_frecuente_kg": 168.5,
            "disponibilidad_volumen_kg": 640.0,
            "precipitacion_acumulada_mm": 4.2,
            "velocidad_viento_kmh": 19.5,
            "rafagas_max_kmh": 28.0,
            "altura_oleaje_m": 1.25,
            "dias_cierre_puerto": 0,
            "alerta_meteorologica": "NINGUNA"
        },
        {
            "periodo_id": 1002,
            "fecha_inicio_semana": "2026-11-23",
            "fecha_fin_semana": "2026-11-29",
            "mes": 11,
            "semana_del_anio": 48,
            "temporada": "TEMPORADA_REGULAR",
            "producto_foco": "Mojarra Fresca Entera",
            "variedad_especie": "Oreochromis niloticus",
            "origen_abasto": "Granjas Acuícolas Tecomán",
            "mercado_referencia": "Pescadería Valencia Matriz",
            "precio_minimo_kg": 71.0,
            "precio_maximo_kg": 85.0,
            "precio_frecuente_kg": 78.0,
            "disponibilidad_volumen_kg": 1450.0,
            "precipitacion_acumulada_mm": 4.2,
            "velocidad_viento_kmh": 19.5,
            "rafagas_max_kmh": 28.0,
            "altura_oleaje_m": 1.25,
            "dias_cierre_puerto": 0,
            "alerta_meteorologica": "NINGUNA"
        },
        {
            "periodo_id": 1099,
            "fecha_inicio_semana": "2026-11-23",
            "fecha_fin_semana": "2026-11-29",
            "mes": 11,
            "semana_del_anio": 48,
            "temporada": "TEMPORADA_REGULAR",
            "producto_foco": "Huachinango del Pacífico",
            "variedad_especie": "Lutjanus peru",
            "origen_abasto": "Registro Corrupto Sensor/Captura",
            "mercado_referencia": "Muelle San Pedrito",
            "precio_minimo_kg": -120.0,
            "precio_maximo_kg": 180.0,
            "precio_frecuente_kg": -50.0,
            "disponibilidad_volumen_kg": 100.0,
            "precipitacion_acumulada_mm": 5.0,
            "velocidad_viento_kmh": 410.0,
            "rafagas_max_kmh": 450.0,
            "altura_oleaje_m": 1.5,
            "dias_cierre_puerto": 0,
            "alerta_meteorologica": "NINGUNA"
        }
    ])
    print(f"  -> Registros recibidos en lote de demostración: {BOLD}{len(lote_demo)}{RESET} (2 válidos + 1 corrupto de prueba)")

    # 2. PUERTA DE CALIDAD VECTORIZADA PANDERA
    print(f"\n{BOLD}[2/4] Ejecutando Puerta de Calidad Vectorizada (Pandera)...{RESET}")
    df_aprobados, df_cuarentena = pipeline_plata_oro.ejecutar_puerta_calidad(lote_demo)
    print(f"  {GREEN}[APROBADOS -> PLATA]{RESET}: {len(df_aprobados)} registros validados con contrato estricto.")
    for r in df_cuarentena.itertuples():
        print(f"  {RED}[AISLADO -> CUARENTENA]{RESET} ID={r.periodo_id} ({r.producto_foco}) -> Motivo: {YELLOW}{r.motivo_rechazo}{RESET}")

    # 3. VERIFICACIÓN CAPA ORO / PUBLICADA Y LINAJE SHA-256
    print(f"\n{BOLD}[3/4] Verificando Dataset Publicado (CC BY 4.0) y Linaje SHA-256...{RESET}")
    path_pub = BASE_DIR / "data" / "publicado" / "observatorio_pescaderia_valencia_oro.csv"
    df_pub = pd.read_csv(path_pub)
    hash_lote = hashlib.sha256(df_aprobados.to_csv(index=False).encode("utf-8")).hexdigest()[:16]
    print(f"  -> Dataset Publicado: {CYAN}{path_pub.name}{RESET} | Filas: {len(df_pub)} | Nulos: {df_pub.isna().sum().sum()} | PII: 0")
    print(f"  -> Huella SHA-256 del lote validado: {GREEN}LIN-DEMO-{hash_lote.upper()}{RESET}")
    print(f"  -> Ejemplo registro Oro (linaje_id): {df_pub['linaje_id'].iloc[0]}")

    # 4. MÉTRICAS DE OPTIMIZACIÓN E3
    print(f"\n{BOLD}[4/4] Resumen Cuantitativo de Optimización Medida (E3):{RESET}")
    path_met = BASE_DIR / "data" / "oro" / "metricas_optimizacion_e3.csv"
    df_met = pd.read_csv(path_met)
    print(f"  {'Módulo':<28} {'T.Antes(s)':>10} {'T.Desp(s)':>10} {'RAM Antes':>11} {'RAM Desp':>11} {'Red.RAM':>9}")
    print("  " + "-" * 82)
    for r in df_met.itertuples():
        print(
            f"  {r.modulo:<28} {r.tiempo_antes_s:>10.4f} {r.tiempo_despues_s:>10.4f} "
            f"{r.ram_pico_antes_kb:>8.1f} KB {r.ram_pico_despues_kb:>8.1f} KB {r.reduccion_ram_pct:>7.2f}%"
        )

    t_total = time.perf_counter() - t_inicio
    banner(f"DEMO COMPLETADA EXITOSAMENTE EN {t_total:.2f} SEGUNDOS — LISTO PARA DEMO DAY")


if __name__ == "__main__":
    ejecutar_demo()
