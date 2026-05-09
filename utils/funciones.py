"""
Funciones auxiliares para la Actividad 3:
Análisis de indicadores en salud.

Este archivo separa la carga, validación, limpieza, filtrado
y cálculo de indicadores para mantener appActividad3.py claro.
"""

from io import BytesIO
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import pandas as pd


COLUMNAS_REQUERIDAS = [
    "fecha",
    "servicio",
    "pacientes_atendidos",
    "tiempo_espera_min",
    "reingresos",
    "costo_promedio",
]


def cargar_datos_desde_ruta(ruta_csv: str) -> pd.DataFrame:
    """
    Carga un archivo CSV desde una ruta local.

    Parámetros
    ----------
    ruta_csv:
        Ruta relativa o absoluta del archivo CSV.

    Retorna
    -------
    pd.DataFrame
        Base de datos cargada.
    """
    ruta = Path(ruta_csv)

    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {ruta_csv}")

    return pd.read_csv(ruta)


def cargar_datos_desde_bytes(contenido_archivo: bytes) -> pd.DataFrame:
    """
    Carga un archivo CSV subido desde Streamlit.

    Parámetros
    ----------
    contenido_archivo:
        Contenido binario del archivo CSV.

    Retorna
    -------
    pd.DataFrame
        Base de datos cargada.
    """
    return pd.read_csv(BytesIO(contenido_archivo))


def obtener_columnas_faltantes(datos: pd.DataFrame) -> List[str]:
    """
    Identifica columnas requeridas que no están en la base de datos.
    """
    return [
        columna
        for columna in COLUMNAS_REQUERIDAS
        if columna not in datos.columns
    ]


def preparar_datos(datos: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia y transforma los datos para el análisis.

    Procesos realizados:
    - Convierte fecha a formato datetime.
    - Convierte variables numéricas.
    - Elimina registros con datos críticos faltantes.
    - Evita divisiones por cero.
    - Calcula la tasa de reingreso.
    - Crea una columna de mes para posibles análisis agregados.
    """
    datos_limpios = datos.copy()

    datos_limpios["fecha"] = pd.to_datetime(
        datos_limpios["fecha"],
        errors="coerce"
    )

    columnas_numericas = [
        "pacientes_atendidos",
        "tiempo_espera_min",
        "reingresos",
        "costo_promedio",
    ]

    for columna in columnas_numericas:
        datos_limpios[columna] = pd.to_numeric(
            datos_limpios[columna],
            errors="coerce"
        )

    datos_limpios = datos_limpios.dropna(
        subset=[
            "fecha",
            "servicio",
            "pacientes_atendidos",
            "tiempo_espera_min",
            "reingresos",
            "costo_promedio",
        ]
    )

    datos_limpios = datos_limpios[
        datos_limpios["pacientes_atendidos"] > 0
    ].copy()

    datos_limpios["servicio"] = datos_limpios["servicio"].astype(str)

    datos_limpios["tasa_reingreso"] = (
        datos_limpios["reingresos"] / datos_limpios["pacientes_atendidos"]
    )

    datos_limpios["mes"] = (
        datos_limpios["fecha"].dt.to_period("M").astype(str)
    )

    return datos_limpios


def filtrar_datos(
    datos: pd.DataFrame,
    servicios_seleccionados: Iterable[str],
    fecha_inicio,
    fecha_fin,
) -> pd.DataFrame:
    """
    Filtra la base de datos por servicio clínico y rango de fechas.
    """
    servicios_seleccionados = list(servicios_seleccionados)

    datos_filtrados = datos[
        (datos["servicio"].isin(servicios_seleccionados))
        & (datos["fecha"].dt.date >= fecha_inicio)
        & (datos["fecha"].dt.date <= fecha_fin)
    ].copy()

    return datos_filtrados


def calcular_metricas(datos_filtrados: pd.DataFrame) -> Dict[str, float]:
    """
    Calcula los indicadores principales de la actividad.
    """
    total_pacientes = int(datos_filtrados["pacientes_atendidos"].sum())
    total_reingresos = float(datos_filtrados["reingresos"].sum())

    if total_pacientes > 0:
        tasa_reingreso = total_reingresos / total_pacientes
    else:
        tasa_reingreso = 0.0

    metricas = {
        "pacientes_atendidos": total_pacientes,
        "tiempo_espera_min": float(datos_filtrados["tiempo_espera_min"].mean()),
        "tasa_reingreso": float(tasa_reingreso),
        "costo_promedio": float(datos_filtrados["costo_promedio"].mean()),
        "reingresos": total_reingresos,
    }

    return metricas


def crear_serie_temporal(datos_filtrados: pd.DataFrame) -> pd.DataFrame:
    """
    Agrupa los pacientes atendidos por fecha.
    """
    return (
        datos_filtrados
        .groupby("fecha", as_index=False)
        .agg(pacientes_atendidos=("pacientes_atendidos", "sum"))
        .sort_values("fecha")
    )


def crear_resumen_por_servicio(datos_filtrados: pd.DataFrame) -> pd.DataFrame:
    """
    Crea una tabla resumen por servicio clínico.
    """
    resumen = (
        datos_filtrados
        .groupby("servicio", as_index=False)
        .agg(
            pacientes_atendidos=("pacientes_atendidos", "sum"),
            tiempo_espera_min=("tiempo_espera_min", "mean"),
            reingresos=("reingresos", "sum"),
            costo_promedio=("costo_promedio", "mean"),
        )
    )

    resumen["tasa_reingreso"] = (
        resumen["reingresos"] / resumen["pacientes_atendidos"]
    )

    return resumen


def crear_costos_por_servicio(datos_filtrados: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula el costo promedio por servicio.
    """
    return (
        datos_filtrados
        .groupby("servicio", as_index=False)
        .agg(costo_promedio=("costo_promedio", "mean"))
        .sort_values("costo_promedio", ascending=False)
    )


def crear_pacientes_por_servicio(datos_filtrados: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula el total de pacientes atendidos por servicio.
    """
    return (
        datos_filtrados
        .groupby("servicio", as_index=False)
        .agg(pacientes_atendidos=("pacientes_atendidos", "sum"))
        .sort_values("pacientes_atendidos", ascending=False)
    )


def formatear_entero(valor: float) -> str:
    """
    Formatea números enteros con separador de miles en estilo español.
    """
    return f"{int(valor):,}".replace(",", ".")


def formatear_moneda(valor: float) -> str:
    """
    Formatea valores monetarios con separador de miles.
    """
    return f"${valor:,.0f}".replace(",", ".")


def generar_interpretacion(tabla_resumen: pd.DataFrame) -> str:
    """
    Genera una interpretación automática a partir del resumen por servicio.
    """
    servicio_mayor_pacientes = tabla_resumen.sort_values(
        "pacientes_atendidos",
        ascending=False
    ).iloc[0]

    servicio_mayor_costo = tabla_resumen.sort_values(
        "costo_promedio",
        ascending=False
    ).iloc[0]

    servicio_mayor_reingreso = tabla_resumen.sort_values(
        "tasa_reingreso",
        ascending=False
    ).iloc[0]

    interpretacion = f"""
- El servicio con mayor número de pacientes atendidos es
  **{servicio_mayor_pacientes["servicio"]}**, con
  **{formatear_entero(servicio_mayor_pacientes["pacientes_atendidos"])}**
  pacientes.
- El servicio con mayor costo promedio es
  **{servicio_mayor_costo["servicio"]}**, con un costo aproximado de
  **{formatear_moneda(servicio_mayor_costo["costo_promedio"])}** por atención.
- El servicio con mayor tasa de reingreso es
  **{servicio_mayor_reingreso["servicio"]}**, con una tasa de
  **{servicio_mayor_reingreso["tasa_reingreso"]:.2%}**.
"""

    return interpretacion
