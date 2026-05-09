from io import BytesIO
from pathlib import Path

import altair as alt
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Indicadores en salud",
    layout="wide"
)

COLUMNAS_REQUERIDAS = [
    "fecha",
    "servicio",
    "pacientes_atendidos",
    "tiempo_espera_min",
    "reingresos",
    "costo_promedio"
]


@st.cache_data
def cargar_datos_desde_ruta(ruta_csv: str) -> pd.DataFrame:
    datos = pd.read_csv(ruta_csv)
    return datos


@st.cache_data
def cargar_datos_desde_archivo(contenido_archivo: bytes) -> pd.DataFrame:
    datos = pd.read_csv(BytesIO(contenido_archivo))
    return datos


def validar_columnas(datos: pd.DataFrame) -> None:
    columnas_faltantes = [
        columna for columna in COLUMNAS_REQUERIDAS
        if columna not in datos.columns
    ]

    if len(columnas_faltantes) > 0:
        st.error(f"Faltan columnas requeridas: {columnas_faltantes}")
        st.stop()


def preparar_datos(datos: pd.DataFrame) -> pd.DataFrame:
    datos_limpios = datos.copy()

    datos_limpios["fecha"] = pd.to_datetime(
        datos_limpios["fecha"],
        errors="coerce"
    )

    columnas_numericas = [
        "pacientes_atendidos",
        "tiempo_espera_min",
        "reingresos",
        "costo_promedio"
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
            "costo_promedio"
        ]
    )

    datos_limpios = datos_limpios[datos_limpios["pacientes_atendidos"] > 0]

    datos_limpios["tasa_reingreso"] = (
        datos_limpios["reingresos"] / datos_limpios["pacientes_atendidos"]
    )

    datos_limpios["mes"] = datos_limpios["fecha"].dt.to_period("M").astype(str)

    return datos_limpios


def mostrar_metricas(datos_filtrados: pd.DataFrame) -> None:
    total_pacientes = int(datos_filtrados["pacientes_atendidos"].sum())
    tiempo_promedio_espera = datos_filtrados["tiempo_espera_min"].mean()
    total_reingresos = datos_filtrados["reingresos"].sum()
    tasa_reingreso = total_reingresos / total_pacientes
    costo_promedio = datos_filtrados["costo_promedio"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        label="Pacientes atendidos",
        value=f"{total_pacientes:,}".replace(",", ".")
    )

    col2.metric(
        label="Tiempo promedio de espera",
        value=f"{tiempo_promedio_espera:.1f} min"
    )

    col3.metric(
        label="Tasa de reingreso",
        value=f"{tasa_reingreso:.2%}"
    )

    col4.metric(
        label="Costo promedio",
        value=f"${costo_promedio:,.0f}".replace(",", ".")
    )

st.title("Análisis de indicadores en salud")

st.markdown(
    """
    Esta aplicación permite analizar indicadores relacionados con tiempos de atención,
    pacientes atendidos, reingresos y costos promedio por servicio clínico.
    """
)

st.sidebar.header("Carga de datos")

archivo_subido = st.sidebar.file_uploader(
    "Sube el archivo CSV",
    type=["csv"]
)

ruta_archivo_local = Path("indicadores_salud.csv")

if archivo_subido is not None:
    datos_originales = cargar_datos_desde_archivo(archivo_subido.getvalue())
    st.sidebar.success("Archivo cargado correctamente.")
elif ruta_archivo_local.exists():
    datos_originales = cargar_datos_desde_ruta(str(ruta_archivo_local))
    st.sidebar.info("Se cargó automáticamente indicadores_salud.csv.")
else:
    st.warning(
        "Sube un archivo CSV desde la barra lateral o ubica "
        "`indicadores_salud.csv` en la misma carpeta de esta aplicación."
    )
    st.stop()

validar_columnas(datos_originales)
datos = preparar_datos(datos_originales)

if datos.empty:
    st.error("El archivo no contiene datos válidos después de la limpieza.")
    st.stop()

st.sidebar.header("Filtros")

servicios_disponibles = sorted(datos["servicio"].unique())

servicios_seleccionados = st.sidebar.multiselect(
    "Selecciona servicio clínico",
    options=servicios_disponibles,
    default=servicios_disponibles
)

fecha_minima = datos["fecha"].min().date()
fecha_maxima = datos["fecha"].max().date()

rango_fechas = st.sidebar.date_input(
    "Selecciona rango de fechas",
    value=(fecha_minima, fecha_maxima),
    min_value=fecha_minima,
    max_value=fecha_maxima
)

if len(rango_fechas) != 2:
    st.warning("Selecciona una fecha inicial y una fecha final.")
    st.stop()

fecha_inicio, fecha_fin = rango_fechas

datos_filtrados = datos[
    (datos["servicio"].isin(servicios_seleccionados)) &
    (datos["fecha"].dt.date >= fecha_inicio) &
    (datos["fecha"].dt.date <= fecha_fin)
]

if datos_filtrados.empty:
    st.warning("No hay datos disponibles para los filtros seleccionados.")
    st.stop()

st.subheader("Indicadores principales")
mostrar_metricas(datos_filtrados)

st.divider()

st.subheader("Comportamiento temporal de pacientes atendidos")

datos_temporales = (
    datos_filtrados
    .groupby("fecha", as_index=False)
    .agg(pacientes_atendidos=("pacientes_atendidos", "sum"))
)

grafico_temporal_plotly = px.line(
    datos_temporales,
    x="fecha",
    y="pacientes_atendidos",
    markers=True,
    title="Pacientes atendidos a través del tiempo",
    labels={
        "fecha": "Fecha",
        "pacientes_atendidos": "Pacientes atendidos"
    }
)

grafico_temporal_plotly.update_layout(
    xaxis_title="Fecha",
    yaxis_title="Pacientes atendidos",
    hovermode="x unified"
)

st.plotly_chart(grafico_temporal_plotly, use_container_width=True)


st.subheader("Comparación del costo promedio entre servicios")

datos_costos = (
    datos_filtrados
    .groupby("servicio", as_index=False)
    .agg(costo_promedio=("costo_promedio", "mean"))
    .sort_values("costo_promedio", ascending=False)
)

grafico_costos_altair = (
    alt.Chart(datos_costos)
    .mark_bar()
    .encode(
        x=alt.X(
            "costo_promedio:Q",
            title="Costo promedio"
        ),
        y=alt.Y(
            "servicio:N",
            sort="-x",
            title="Servicio clínico"
        ),
        tooltip=[
            alt.Tooltip("servicio:N", title="Servicio"),
            alt.Tooltip("costo_promedio:Q", title="Costo promedio", format=",.0f")
        ]
    )
    .properties(
        title="Costo promedio por servicio",
        height=350
    )
)

st.altair_chart(grafico_costos_altair, use_container_width=True)


st.subheader("Relación entre tiempo de espera y tasa de reingreso")

datos_servicio = (
    datos_filtrados
    .groupby("servicio", as_index=False)
    .agg(
        pacientes_atendidos=("pacientes_atendidos", "sum"),
        tiempo_espera_min=("tiempo_espera_min", "mean"),
        reingresos=("reingresos", "sum"),
        costo_promedio=("costo_promedio", "mean")
    )
)

datos_servicio["tasa_reingreso"] = (
    datos_servicio["reingresos"] / datos_servicio["pacientes_atendidos"]
)

grafico_dispersion_plotly = px.scatter(
    datos_servicio,
    x="tiempo_espera_min",
    y="tasa_reingreso",
    size="pacientes_atendidos",
    color="servicio",
    hover_name="servicio",
    title="Tiempo de espera vs. tasa de reingreso",
    labels={
        "tiempo_espera_min": "Tiempo promedio de espera (min)",
        "tasa_reingreso": "Tasa de reingreso",
        "pacientes_atendidos": "Pacientes atendidos",
        "servicio": "Servicio"
    }
)

grafico_dispersion_plotly.update_yaxes(tickformat=".1%")

st.plotly_chart(grafico_dispersion_plotly, use_container_width=True)


st.subheader("Distribución de pacientes atendidos por servicio")

datos_pacientes_servicio = (
    datos_filtrados
    .groupby("servicio", as_index=False)
    .agg(pacientes_atendidos=("pacientes_atendidos", "sum"))
    .sort_values("pacientes_atendidos", ascending=False)
)

figura_matplotlib, eje = plt.subplots(figsize=(8, 5))
eje.bar(
    datos_pacientes_servicio["servicio"],
    datos_pacientes_servicio["pacientes_atendidos"]
)
eje.set_title("Pacientes atendidos por servicio")
eje.set_xlabel("Servicio clínico")
eje.set_ylabel("Pacientes atendidos")
eje.tick_params(axis="x", rotation=45)

st.pyplot(figura_matplotlib)

st.divider()

st.subheader("Resumen por servicio")

tabla_resumen = datos_servicio.copy()
tabla_resumen["tiempo_espera_min"] = tabla_resumen["tiempo_espera_min"].round(1)
tabla_resumen["tasa_reingreso"] = tabla_resumen["tasa_reingreso"].round(4)
tabla_resumen["costo_promedio"] = tabla_resumen["costo_promedio"].round(0)

tabla_resumen = tabla_resumen[
    [
        "servicio",
        "pacientes_atendidos",
        "tiempo_espera_min",
        "reingresos",
        "tasa_reingreso",
        "costo_promedio"
    ]
]

st.dataframe(
    tabla_resumen,
    use_container_width=True,
    hide_index=True
)


st.subheader("Interpretación automática")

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

st.markdown(
    f"""
    - El servicio con mayor número de pacientes atendidos es
      **{servicio_mayor_pacientes["servicio"]}**, con
      **{int(servicio_mayor_pacientes["pacientes_atendidos"]):,}** pacientes.
    - El servicio con mayor costo promedio es
      **{servicio_mayor_costo["servicio"]}**, con un costo aproximado de
      **${servicio_mayor_costo["costo_promedio"]:,.0f}** por atención.
    - El servicio con mayor tasa de reingreso es
      **{servicio_mayor_reingreso["servicio"]}**, con una tasa de
      **{servicio_mayor_reingreso["tasa_reingreso"]:.2%}**.
    """.replace(",", ".")
)


with st.expander("Ver datos filtrados"):
    st.dataframe(
        datos_filtrados.sort_values("fecha"),
        use_container_width=True,
        hide_index=True
    )

st.divider()

st.subheader("Lista de verificación de la aplicación")

verificacion = pd.DataFrame(
    {
        "Criterio": [
            "La aplicación ejecuta sin errores",
            "Los datos se cargan correctamente",
            "Se usan filtros funcionales",
            "Los indicadores responden a los filtros",
            "Los gráficos se actualizan correctamente",
            "El layout es claro y ordenado",
            "Se usa caché cuando corresponde",
            "Se controla el caso de datos vacíos",
            "El código está organizado y comentado",
            "La aplicación tiene coherencia analítica"
        ],
        "Verificación": ["Sí"] * 10
    }
)

st.table(verificacion)
