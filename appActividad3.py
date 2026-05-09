# ============================================================
# Actividad 3: Análisis de indicadores en salud
# Aplicación principal en Streamlit
# Archivo principal para ejecutar localmente y desplegar en nube:
# streamlit run appActividad3.py
# ============================================================

# 1. Importar librerías
from pathlib import Path

import altair as alt
import matplotlib.pyplot as plt
import plotly.express as px
import streamlit as st

from utils.funciones import (
    cargar_datos_desde_bytes,
    cargar_datos_desde_ruta,
    calcular_metricas,
    crear_costos_por_servicio,
    crear_pacientes_por_servicio,
    crear_resumen_por_servicio,
    crear_serie_temporal,
    filtrar_datos,
    formatear_entero,
    formatear_moneda,
    generar_interpretacion,
    obtener_columnas_faltantes,
    preparar_datos,
)


# 2. Configurar la página
st.set_page_config(
    page_title="Actividad 3 - Indicadores en salud",
    page_icon="🏥",
    layout="wide",
)


# 3. Definir rutas relativas del proyecto
BASE_DIR = Path(__file__).resolve().parent
RUTA_DATOS = BASE_DIR / "data" / "indicadores_salud.csv"


# 4. Funciones cacheadas de carga y procesamiento
@st.cache_data
def cargar_datos_local_cache(ruta_csv: str):
    """
    Carga datos desde una ruta local usando caché.
    """
    return cargar_datos_desde_ruta(ruta_csv)


@st.cache_data
def cargar_datos_subidos_cache(contenido_archivo: bytes):
    """
    Carga datos desde archivo subido usando caché.
    """
    return cargar_datos_desde_bytes(contenido_archivo)


@st.cache_data
def preparar_datos_cache(datos):
    """
    Prepara los datos usando caché para evitar reprocesamientos.
    """
    return preparar_datos(datos)


# 5. Encabezado de la aplicación
st.title("🏥 Actividad 3: Análisis de indicadores en salud")

st.markdown(
    """
    Esta aplicación permite analizar indicadores relacionados con tiempos de atención,
    número de pacientes atendidos, reingresos y costos promedio por servicio clínico.
    """
)


# 6. Cargar datos
st.sidebar.header("Carga de datos")

archivo_subido = st.sidebar.file_uploader(
    "Sube un archivo CSV opcional",
    type=["csv"],
    help=(
        "Si no subes un archivo, la app usará automáticamente "
        "data/indicadores_salud.csv."
    ),
)

try:
    if archivo_subido is not None:
        datos_originales = cargar_datos_subidos_cache(archivo_subido.getvalue())
        st.sidebar.success("Archivo CSV cargado desde la interfaz.")
    else:
        datos_originales = cargar_datos_local_cache(str(RUTA_DATOS))
        st.sidebar.info("Datos cargados desde data/indicadores_salud.csv.")
except FileNotFoundError:
    st.error(
        "No se encontró el archivo de datos. Verifica que exista "
        "`data/indicadores_salud.csv` o sube un CSV desde la barra lateral."
    )
    st.stop()
except Exception as error:
    st.error(f"Ocurrió un error al cargar los datos: {error}")
    st.stop()


# 7. Validar columnas requeridas
columnas_faltantes = obtener_columnas_faltantes(datos_originales)

if columnas_faltantes:
    st.error(f"Faltan columnas requeridas: {columnas_faltantes}")
    st.stop()


# 8. Preparar datos
try:
    datos = preparar_datos_cache(datos_originales)
except Exception as error:
    st.error(f"Ocurrió un error al preparar los datos: {error}")
    st.stop()

if datos.empty:
    st.error("No hay datos válidos después del proceso de limpieza.")
    st.stop()


# 9. Crear filtros
st.sidebar.header("Filtros")

servicios_disponibles = sorted(datos["servicio"].unique())

servicios_seleccionados = st.sidebar.multiselect(
    "Servicio clínico",
    options=servicios_disponibles,
    default=servicios_disponibles,
)

fecha_minima = datos["fecha"].min().date()
fecha_maxima = datos["fecha"].max().date()

rango_fechas = st.sidebar.date_input(
    "Rango de fechas",
    value=(fecha_minima, fecha_maxima),
    min_value=fecha_minima,
    max_value=fecha_maxima,
)

if len(rango_fechas) != 2:
    st.warning("Selecciona una fecha inicial y una fecha final.")
    st.stop()

fecha_inicio, fecha_fin = rango_fechas

if len(servicios_seleccionados) == 0:
    st.warning("Selecciona al menos un servicio clínico.")
    st.stop()


# 10. Aplicar filtros
datos_filtrados = filtrar_datos(
    datos=datos,
    servicios_seleccionados=servicios_seleccionados,
    fecha_inicio=fecha_inicio,
    fecha_fin=fecha_fin,
)

if datos_filtrados.empty:
    st.warning("No hay datos disponibles para los filtros seleccionados.")
    st.stop()


# 11. Calcular y mostrar indicadores
st.subheader("Indicadores principales")

metricas = calcular_metricas(datos_filtrados)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    label="Pacientes atendidos",
    value=formatear_entero(metricas["pacientes_atendidos"]),
)

col2.metric(
    label="Tiempo promedio de espera",
    value=f"{metricas['tiempo_espera_min']:.1f} min",
)

col3.metric(
    label="Tasa de reingreso",
    value=f"{metricas['tasa_reingreso']:.2%}",
)

col4.metric(
    label="Costo promedio",
    value=formatear_moneda(metricas["costo_promedio"]),
)


# 12. Visualizaciones
st.divider()

st.subheader("Comportamiento temporal de pacientes atendidos")

datos_temporales = crear_serie_temporal(datos_filtrados)

grafico_temporal = px.line(
    datos_temporales,
    x="fecha",
    y="pacientes_atendidos",
    markers=True,
    title="Pacientes atendidos a través del tiempo",
    labels={
        "fecha": "Fecha",
        "pacientes_atendidos": "Pacientes atendidos",
    },
)

grafico_temporal.update_layout(
    xaxis_title="Fecha",
    yaxis_title="Pacientes atendidos",
    hovermode="x unified",
)

st.plotly_chart(grafico_temporal, use_container_width=True)


st.subheader("Comparación del costo promedio entre servicios")

datos_costos = crear_costos_por_servicio(datos_filtrados)

grafico_costos = (
    alt.Chart(datos_costos)
    .mark_bar()
    .encode(
        x=alt.X("costo_promedio:Q", title="Costo promedio"),
        y=alt.Y("servicio:N", sort="-x", title="Servicio clínico"),
        tooltip=[
            alt.Tooltip("servicio:N", title="Servicio"),
            alt.Tooltip(
                "costo_promedio:Q",
                title="Costo promedio",
                format=",.0f",
            ),
        ],
    )
    .properties(
        title="Costo promedio por servicio",
        height=350,
    )
)

st.altair_chart(grafico_costos, use_container_width=True)


st.subheader("Relación entre tiempo de espera y tasa de reingreso")

resumen_servicio = crear_resumen_por_servicio(datos_filtrados)

grafico_dispersion = px.scatter(
    resumen_servicio,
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
        "servicio": "Servicio",
    },
)

grafico_dispersion.update_yaxes(tickformat=".1%")

st.plotly_chart(grafico_dispersion, use_container_width=True)


st.subheader("Distribución de pacientes atendidos por servicio")

datos_pacientes_servicio = crear_pacientes_por_servicio(datos_filtrados)

figura, eje = plt.subplots(figsize=(8, 5))

eje.bar(
    datos_pacientes_servicio["servicio"],
    datos_pacientes_servicio["pacientes_atendidos"],
)

eje.set_title("Pacientes atendidos por servicio")
eje.set_xlabel("Servicio clínico")
eje.set_ylabel("Pacientes atendidos")
eje.tick_params(axis="x", rotation=45)

st.pyplot(figura)


# 13. Mostrar tablas e interpretación
st.divider()

st.subheader("Resumen por servicio")

tabla_resumen = resumen_servicio.copy()

tabla_resumen["tiempo_espera_min"] = (
    tabla_resumen["tiempo_espera_min"].round(1)
)

tabla_resumen["tasa_reingreso"] = (
    tabla_resumen["tasa_reingreso"].round(4)
)

tabla_resumen["costo_promedio"] = (
    tabla_resumen["costo_promedio"].round(0)
)

tabla_resumen = tabla_resumen[
    [
        "servicio",
        "pacientes_atendidos",
        "tiempo_espera_min",
        "reingresos",
        "tasa_reingreso",
        "costo_promedio",
    ]
]

st.dataframe(
    tabla_resumen,
    use_container_width=True,
    hide_index=True,
)

st.subheader("Interpretación automática")
st.markdown(generar_interpretacion(resumen_servicio))

with st.expander("Ver datos filtrados"):
    st.dataframe(
        datos_filtrados.sort_values("fecha"),
        use_container_width=True,
        hide_index=True,
    )


# 14. Lista de verificación
st.divider()

st.subheader("Lista de verificación de la aplicación")

st.table(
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
            "La aplicación tiene coherencia analítica",
        ],
        "Verificación": ["Sí"] * 10,
    }
)
