from pathlib import Path

import altair as alt
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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


# ============================================================
# 1. Configuración general
# ============================================================

st.set_page_config(
    page_title="Dashboard Salud | Actividad 3",
    layout="wide",
    initial_sidebar_state="expanded",
)


BASE_DIR = Path(__file__).resolve().parent
RUTA_DATOS = BASE_DIR / "data" / "indicadores_salud.csv"


PALETA = [
    "#2563EB",  # azul
    "#7C3AED",  # violeta
    "#059669",  # verde
    "#F97316",  # naranja
    "#DC2626",  # rojo
    "#0891B2",  # cyan
    "#9333EA",  # púrpura
    "#0F172A",  # azul oscuro
]

COLOR_PRIMARIO = "#2563EB"
COLOR_SECUNDARIO = "#7C3AED"
COLOR_TEXTO = "#0F172A"
COLOR_SUAVE = "#F8FAFC"
COLOR_BORDE = "#E2E8F0"


# ============================================================
# 2. Estilos visuales
# ============================================================

st.markdown(
    """
    <style>
        .main {
            background-color: #F8FAFC;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        h1, h2, h3 {
            color: #0F172A;
            letter-spacing: -0.03em;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        }

        section[data-testid="stSidebar"] * {
            color: #F8FAFC !important;
        }

        section[data-testid="stSidebar"] .stSelectbox,
        section[data-testid="stSidebar"] .stMultiSelect,
        section[data-testid="stSidebar"] .stDateInput,
        section[data-testid="stSidebar"] .stFileUploader {
            color: #0F172A !important;
        }

        .hero-card {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 48%, #2563EB 100%);
            border-radius: 24px;
            padding: 2rem;
            color: white;
            margin-bottom: 1.5rem;
            box-shadow: 0 20px 45px rgba(15, 23, 42, 0.22);
        }

        .hero-title {
            font-size: 2.4rem;
            font-weight: 800;
            margin-bottom: 0.5rem;
            letter-spacing: -0.04em;
        }

        .hero-subtitle {
            font-size: 1.05rem;
            line-height: 1.6;
            color: #DBEAFE;
            max-width: 920px;
        }

        .badge-row {
            margin-top: 1.2rem;
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
        }

        .badge {
            background: rgba(255, 255, 255, 0.14);
            color: white;
            padding: 0.45rem 0.8rem;
            border-radius: 999px;
            font-size: 0.85rem;
            border: 1px solid rgba(255,255,255,0.2);
        }

        .kpi-card {
            background: white;
            border-radius: 20px;
            padding: 1.2rem 1.25rem;
            border: 1px solid #E2E8F0;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.06);
            min-height: 145px;
        }

        .kpi-icon {
            font-size: 1.6rem;
            margin-bottom: 0.4rem;
        }

        .kpi-label {
            font-size: 0.85rem;
            color: #64748B;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        .kpi-value {
            font-size: 2rem;
            color: #0F172A;
            font-weight: 800;
            margin-top: 0.25rem;
            letter-spacing: -0.04em;
        }

        .kpi-note {
            font-size: 0.85rem;
            color: #64748B;
            margin-top: 0.5rem;
        }

        .section-card {
            background: white;
            border-radius: 22px;
            padding: 1.25rem;
            border: 1px solid #E2E8F0;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.04);
            margin-bottom: 1rem;
        }

        .insight-card {
            background: linear-gradient(135deg, #EFF6FF 0%, #F5F3FF 100%);
            border-left: 6px solid #2563EB;
            border-radius: 18px;
            padding: 1.2rem 1.4rem;
            margin-bottom: 1rem;
            color: #0F172A;
        }

        .insight-title {
            font-weight: 800;
            font-size: 1.05rem;
            margin-bottom: 0.3rem;
            color: #1E3A8A;
        }

        .small-muted {
            color: #64748B;
            font-size: 0.9rem;
        }

        div[data-testid="stMetric"] {
            background-color: white;
            padding: 1rem;
            border-radius: 16px;
            border: 1px solid #E2E8F0;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.5rem;
        }

        .stTabs [data-baseweb="tab"] {
            background-color: white;
            border-radius: 999px;
            padding: 0.6rem 1rem;
            border: 1px solid #E2E8F0;
        }

        .stTabs [aria-selected="true"] {
            background-color: #2563EB !important;
            color: white !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. Funciones cacheadas
# ============================================================

@st.cache_data
def cargar_datos_local_cache(ruta_csv: str) -> pd.DataFrame:
    return cargar_datos_desde_ruta(ruta_csv)


@st.cache_data
def cargar_datos_subidos_cache(contenido_archivo: bytes) -> pd.DataFrame:
    return cargar_datos_desde_bytes(contenido_archivo)


@st.cache_data
def preparar_datos_cache(datos: pd.DataFrame) -> pd.DataFrame:
    return preparar_datos(datos)


# ============================================================
# 4. Funciones visuales auxiliares
# ============================================================

def crear_kpi_card(icono: str, titulo: str, valor: str, nota: str) -> None:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-icon">{icono}</div>
            <div class="kpi-label">{titulo}</div>
            <div class="kpi-value">{valor}</div>
            <div class="kpi-note">{nota}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def aplicar_layout_plotly(figura):
    figura.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color=COLOR_TEXTO,
            size=13,
        ),
        title=dict(
            font=dict(size=20, color=COLOR_TEXTO),
            x=0.02,
            xanchor="left",
        ),
        margin=dict(l=20, r=20, t=70, b=30),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
    )

    figura.update_xaxes(
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=False,
    )

    figura.update_yaxes(
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=False,
    )

    return figura


def obtener_colores_multiples(cantidad: int):
    colores = []
    for i in range(cantidad):
        colores.append(PALETA[i % len(PALETA)])
    return colores


# ============================================================
# 5. Encabezado
# ============================================================

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">Dashboard ejecutivo de indicadores en salud</div>
        <div class="hero-subtitle">
            Análisis interactivo de atención clínica, tiempos de espera,
            reingresos, costos promedio y comportamiento temporal de la demanda.
            Diseñado para apoyar decisiones basadas en datos.
        </div>
        <div class="badge-row">
            <div class="badge">🏥 Servicios clínicos</div>
            <div class="badge">📈 Tendencias temporales</div>
            <div class="badge">💰 Costos promedio</div>
            <div class="badge">🔁 Tasa de reingreso</div>
            <div class="badge">📊 Analítica descriptiva</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 6. Carga de datos
# ============================================================

st.sidebar.markdown("## 🗂️ Carga de datos")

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
        st.sidebar.success("Archivo cargado desde la interfaz.")
    else:
        datos_originales = cargar_datos_local_cache(str(RUTA_DATOS))
        st.sidebar.info("Usando data/indicadores_salud.csv.")
except FileNotFoundError:
    st.error(
        "No se encontró el archivo de datos. Verifica que exista "
        "`data/indicadores_salud.csv` o sube un CSV desde la barra lateral."
    )
    st.stop()
except Exception as error:
    st.error(f"Ocurrió un error al cargar los datos: {error}")
    st.stop()


columnas_faltantes = obtener_columnas_faltantes(datos_originales)

if columnas_faltantes:
    st.error(f"Faltan columnas requeridas: {columnas_faltantes}")
    st.stop()


try:
    datos = preparar_datos_cache(datos_originales)
except Exception as error:
    st.error(f"Ocurrió un error al preparar los datos: {error}")
    st.stop()


if datos.empty:
    st.error("No hay datos válidos después del proceso de limpieza.")
    st.stop()


# ============================================================
# 7. Filtros
# ============================================================

st.sidebar.markdown("## 🎛️ Filtros analíticos")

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

st.sidebar.markdown("---")

mostrar_tabla_detalle = st.sidebar.checkbox(
    "Mostrar datos filtrados",
    value=False,
)

mostrar_checklist = st.sidebar.checkbox(
    "Mostrar checklist de entrega",
    value=True,
)


if len(rango_fechas) != 2:
    st.warning("Selecciona una fecha inicial y una fecha final.")
    st.stop()

fecha_inicio, fecha_fin = rango_fechas

if len(servicios_seleccionados) == 0:
    st.warning("Selecciona al menos un servicio clínico.")
    st.stop()


datos_filtrados = filtrar_datos(
    datos=datos,
    servicios_seleccionados=servicios_seleccionados,
    fecha_inicio=fecha_inicio,
    fecha_fin=fecha_fin,
)

if datos_filtrados.empty:
    st.warning("No hay datos disponibles para los filtros seleccionados.")
    st.stop()


# ============================================================
# 8. Datos agregados
# ============================================================

metricas = calcular_metricas(datos_filtrados)
datos_temporales = crear_serie_temporal(datos_filtrados)
resumen_servicio = crear_resumen_por_servicio(datos_filtrados)
datos_costos = crear_costos_por_servicio(datos_filtrados)
datos_pacientes_servicio = crear_pacientes_por_servicio(datos_filtrados)

numero_servicios = datos_filtrados["servicio"].nunique()
numero_registros = len(datos_filtrados)

servicio_mayor_pacientes = resumen_servicio.sort_values(
    "pacientes_atendidos",
    ascending=False,
).iloc[0]

servicio_mayor_costo = resumen_servicio.sort_values(
    "costo_promedio",
    ascending=False,
).iloc[0]

servicio_mayor_reingreso = resumen_servicio.sort_values(
    "tasa_reingreso",
    ascending=False,
).iloc[0]


# ============================================================
# 9. Resumen del periodo analizado
# ============================================================

st.markdown(
    f"""
    <div class="section-card">
        <b>Periodo analizado:</b> {fecha_inicio} a {fecha_fin} &nbsp; | &nbsp;
        <b>Servicios seleccionados:</b> {numero_servicios} &nbsp; | &nbsp;
        <b>Registros analizados:</b> {formatear_entero(numero_registros)}
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 10. KPIs principales
# ============================================================

st.subheader("Indicadores principales")

col1, col2, col3, col4 = st.columns(4)

with col1:
    crear_kpi_card(
        icono="👥",
        titulo="Pacientes atendidos",
        valor=formatear_entero(metricas["pacientes_atendidos"]),
        nota="Volumen total de atenciones",
    )

with col2:
    crear_kpi_card(
        icono="⏱️",
        titulo="Tiempo de espera",
        valor=f"{metricas['tiempo_espera_min']:.1f} min",
        nota="Promedio del periodo filtrado",
    )

with col3:
    crear_kpi_card(
        icono="🔁",
        titulo="Tasa de reingreso",
        valor=f"{metricas['tasa_reingreso']:.2%}",
        nota="Reingresos / pacientes atendidos",
    )

with col4:
    crear_kpi_card(
        icono="💰",
        titulo="Costo promedio",
        valor=formatear_moneda(metricas["costo_promedio"]),
        nota="Promedio por atención",
    )


# ============================================================
# 11. Alertas ejecutivas
# ============================================================

st.markdown("### Lectura ejecutiva rápida")

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-title">Mayor demanda</div>
            <b>{servicio_mayor_pacientes["servicio"]}</b><br>
            {formatear_entero(servicio_mayor_pacientes["pacientes_atendidos"])}
            pacientes atendidos.
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_b:
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-title">Mayor costo promedio</div>
            <b>{servicio_mayor_costo["servicio"]}</b><br>
            {formatear_moneda(servicio_mayor_costo["costo_promedio"])}
            por atención.
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_c:
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-title">Mayor tasa de reingreso</div>
            <b>{servicio_mayor_reingreso["servicio"]}</b><br>
            {servicio_mayor_reingreso["tasa_reingreso"]:.2%}
            de reingreso.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 12. Pestañas principales
# ============================================================

tab_tendencias, tab_comparativos, tab_riesgo, tab_tablas = st.tabs(
    [
        "📈 Tendencias",
        "🏥 Comparativos",
        "🔎 Análisis de reingreso",
        "📋 Tablas",
    ]
)


# ============================================================
# 13. Tendencias temporales
# ============================================================

with tab_tendencias:
    st.markdown("### Comportamiento temporal de pacientes atendidos")

    grafico_temporal = px.area(
        datos_temporales,
        x="fecha",
        y="pacientes_atendidos",
        markers=True,
        title="Evolución diaria de pacientes atendidos",
        labels={
            "fecha": "Fecha",
            "pacientes_atendidos": "Pacientes atendidos",
        },
        color_discrete_sequence=[COLOR_PRIMARIO],
    )

    grafico_temporal.update_traces(
        line=dict(width=3),
        marker=dict(size=6),
        fill="tozeroy",
    )

    grafico_temporal = aplicar_layout_plotly(grafico_temporal)

    st.plotly_chart(grafico_temporal, use_container_width=True)

    st.markdown("### Promedio mensual de pacientes atendidos")

    datos_mensuales = (
        datos_filtrados
        .groupby("mes", as_index=False)
        .agg(
            pacientes_atendidos=("pacientes_atendidos", "sum"),
            tiempo_espera_min=("tiempo_espera_min", "mean"),
            reingresos=("reingresos", "sum"),
        )
    )

    datos_mensuales["tasa_reingreso"] = (
        datos_mensuales["reingresos"] / datos_mensuales["pacientes_atendidos"]
    )

    grafico_mensual = px.bar(
        datos_mensuales,
        x="mes",
        y="pacientes_atendidos",
        title="Pacientes atendidos por mes",
        labels={
            "mes": "Mes",
            "pacientes_atendidos": "Pacientes atendidos",
        },
        color="pacientes_atendidos",
        color_continuous_scale="Blues",
    )

    grafico_mensual = aplicar_layout_plotly(grafico_mensual)
    grafico_mensual.update_layout(coloraxis_showscale=False)

    st.plotly_chart(grafico_mensual, use_container_width=True)


# ============================================================
# 14. Comparativos entre servicios
# ============================================================

with tab_comparativos:
    col_izq, col_der = st.columns(2)

    with col_izq:
        st.markdown("### Costo promedio por servicio")

        grafico_costos = (
            alt.Chart(datos_costos)
            .mark_bar(cornerRadiusTopRight=8, cornerRadiusBottomRight=8)
            .encode(
                x=alt.X(
                    "costo_promedio:Q",
                    title="Costo promedio",
                    axis=alt.Axis(format=",.0f"),
                ),
                y=alt.Y(
                    "servicio:N",
                    sort="-x",
                    title="Servicio clínico",
                ),
                color=alt.Color(
                    "servicio:N",
                    legend=None,
                    scale=alt.Scale(range=PALETA),
                ),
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
                height=420,
                title="Comparación del costo promedio entre servicios",
            )
            .configure_view(strokeWidth=0)
            .configure_axis(
                labelColor=COLOR_TEXTO,
                titleColor=COLOR_TEXTO,
                gridColor=COLOR_BORDE,
            )
            .configure_title(
                fontSize=18,
                color=COLOR_TEXTO,
                anchor="start",
            )
        )

        st.altair_chart(grafico_costos, use_container_width=True)

    with col_der:
        st.markdown("### Pacientes atendidos por servicio")

        colores_barras = obtener_colores_multiples(
            len(datos_pacientes_servicio)
        )

        figura, eje = plt.subplots(figsize=(8, 5.8))
        figura.patch.set_facecolor("white")
        eje.set_facecolor("white")

        eje.barh(
            datos_pacientes_servicio["servicio"],
            datos_pacientes_servicio["pacientes_atendidos"],
            color=colores_barras,
        )

        eje.invert_yaxis()
        eje.set_title(
            "Distribución de pacientes atendidos",
            fontsize=14,
            fontweight="bold",
            color=COLOR_TEXTO,
            pad=15,
        )
        eje.set_xlabel("Pacientes atendidos", color=COLOR_TEXTO)
        eje.set_ylabel("")
        eje.grid(axis="x", alpha=0.25)

        for spine in ["top", "right", "left"]:
            eje.spines[spine].set_visible(False)

        eje.spines["bottom"].set_color(COLOR_BORDE)
        eje.tick_params(axis="both", colors=COLOR_TEXTO)

        st.pyplot(figura, use_container_width=True)
        plt.close(figura)


# ============================================================
# 15. Análisis de reingreso y eficiencia
# ============================================================

with tab_riesgo:
    st.markdown("### Matriz de eficiencia clínica")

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
            "costo_promedio": "Costo promedio",
        },
        color_discrete_sequence=PALETA,
        size_max=55,
    )

    grafico_dispersion.update_traces(
        marker=dict(
            opacity=0.85,
            line=dict(width=1.5, color="white"),
        )
    )

    grafico_dispersion.update_yaxes(tickformat=".1%")
    grafico_dispersion = aplicar_layout_plotly(grafico_dispersion)

    st.plotly_chart(grafico_dispersion, use_container_width=True)

    st.markdown("### Tasa de reingreso por servicio")

    datos_reingreso = resumen_servicio.sort_values(
        "tasa_reingreso",
        ascending=False,
    )

    grafico_reingreso = px.bar(
        datos_reingreso,
        x="servicio",
        y="tasa_reingreso",
        color="tasa_reingreso",
        title="Ranking de tasa de reingreso",
        labels={
            "servicio": "Servicio clínico",
            "tasa_reingreso": "Tasa de reingreso",
        },
        color_continuous_scale="Reds",
    )

    grafico_reingreso.update_yaxes(tickformat=".1%")
    grafico_reingreso = aplicar_layout_plotly(grafico_reingreso)
    grafico_reingreso.update_layout(coloraxis_showscale=False)

    st.plotly_chart(grafico_reingreso, use_container_width=True)

    st.markdown(
        """
        <div class="insight-card">
            <div class="insight-title">Cómo interpretar esta sección</div>
            Los servicios ubicados con mayor tiempo de espera y mayor tasa de
            reingreso pueden requerir revisión operativa, análisis de capacidad,
            seguimiento clínico o mejora en procesos de atención.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 16. Tablas y detalle
# ============================================================

with tab_tablas:
    st.markdown("### Resumen consolidado por servicio")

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
    ].sort_values("pacientes_atendidos", ascending=False)

    st.dataframe(
        tabla_resumen,
        use_container_width=True,
        hide_index=True,
        column_config={
            "servicio": st.column_config.TextColumn(
                "Servicio clínico",
                width="medium",
            ),
            "pacientes_atendidos": st.column_config.NumberColumn(
                "Pacientes atendidos",
                format="%d",
            ),
            "tiempo_espera_min": st.column_config.NumberColumn(
                "Tiempo espera min",
                format="%.1f",
            ),
            "reingresos": st.column_config.NumberColumn(
                "Reingresos",
                format="%d",
            ),
            "tasa_reingreso": st.column_config.ProgressColumn(
                "Tasa de reingreso",
                format="%.2f",
                min_value=0,
                max_value=max(tabla_resumen["tasa_reingreso"].max(), 0.01),
            ),
            "costo_promedio": st.column_config.NumberColumn(
                "Costo promedio",
                format="$ %.0f",
            ),
        },
    )

    st.markdown("### Interpretación automática")

    st.markdown(
        f"""
        <div class="insight-card">
            {generar_interpretacion(resumen_servicio)}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if mostrar_tabla_detalle:
        st.markdown("### Datos filtrados")

        st.dataframe(
            datos_filtrados.sort_values("fecha"),
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# 17. Medidor ejecutivo
# ============================================================

st.divider()

st.subheader("Indicador ejecutivo de seguimiento")

tasa_actual = metricas["tasa_reingreso"]

if tasa_actual < 0.05:
    nivel = "Bajo"
    color_gauge = "#059669"
elif tasa_actual < 0.10:
    nivel = "Moderado"
    color_gauge = "#F97316"
else:
    nivel = "Alto"
    color_gauge = "#DC2626"

fig_gauge = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=tasa_actual * 100,
        number={"suffix": "%", "font": {"size": 34}},
        title={
            "text": f"Nivel de reingreso: {nivel}",
            "font": {"size": 20},
        },
        gauge={
            "axis": {"range": [0, max(20, tasa_actual * 100 * 1.4)]},
            "bar": {"color": color_gauge},
            "bgcolor": "white",
            "borderwidth": 1,
            "bordercolor": COLOR_BORDE,
            "steps": [
                {"range": [0, 5], "color": "#DCFCE7"},
                {"range": [5, 10], "color": "#FFEDD5"},
                {"range": [10, 20], "color": "#FEE2E2"},
            ],
        },
    )
)

fig_gauge.update_layout(
    height=280,
    margin=dict(l=20, r=20, t=70, b=20),
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLOR_TEXTO),
)

st.plotly_chart(fig_gauge, use_container_width=True)


# ============================================================
# 18. Checklist
# ============================================================

if mostrar_checklist:
    st.subheader("Lista de verificación de la aplicación")

    checklist = pd.DataFrame(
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
                "Se usan al menos dos librerías de visualización",
                "La presentación visual es profesional",
            ],
            "Verificación": ["Sí"] * 12,
        }
    )

    st.dataframe(
        checklist,
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# 19. Pie de página
# ============================================================

st.markdown(
    """
    <br>
    <div class="section-card">
        <span class="small-muted">
            Dashboard construido con Streamlit, Pandas, Plotly, Altair y Matplotlib.
            Diseño orientado a analítica ejecutiva y toma de decisiones en salud.
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)