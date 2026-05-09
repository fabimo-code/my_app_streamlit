# Actividad 3: Análisis de indicadores en salud

Aplicación desarrollada en **Streamlit** para analizar indicadores de salud relacionados con:

- Pacientes atendidos.
- Tiempo promedio de espera.
- Reingresos.
- Tasa de reingreso.
- Costo promedio por atención.
- Comparación entre servicios clínicos.
- Evolución temporal de pacientes atendidos.

La aplicación está organizada siguiendo buenas prácticas de despliegue en Streamlit: uso de rutas relativas, archivo principal claro, separación de funciones, archivo `requirements.txt` y documentación para ejecución local o publicación en Streamlit Community Cloud.

---

## Estructura del proyecto

```text
actividad3_salud_streamlit/
│
├── appActividad3.py
├── requirements.txt
├── README.rd
├── README.md
│
├── data/
│   └── indicadores_salud.csv
│
└── utils/
    ├── __init__.py
    └── funciones.py
```

---

## Descripción de archivos

### `appActividad3.py`

Es el archivo principal de la aplicación. Contiene:

1. Importación de librerías.
2. Configuración de la página Streamlit.
3. Carga de datos.
4. Validación de columnas.
5. Filtros por servicio clínico y rango de fechas.
6. Cálculo de indicadores.
7. Visualizaciones con Plotly, Altair y Matplotlib.
8. Tablas de resumen.
9. Interpretación automática.
10. Lista de verificación.

Este es el archivo que debe seleccionarse como archivo principal al desplegar en Streamlit Community Cloud.

---

### `data/indicadores_salud.csv`

Contiene la base de datos usada por la aplicación.

Columnas requeridas:

| Columna | Descripción |
|---|---|
| `fecha` | Fecha de atención |
| `servicio` | Servicio clínico |
| `pacientes_atendidos` | Número de pacientes atendidos |
| `tiempo_espera_min` | Tiempo promedio de espera en minutos |
| `reingresos` | Número de pacientes que reingresan |
| `costo_promedio` | Costo promedio por atención |

---

### `utils/funciones.py`

Contiene funciones reutilizables para:

- Cargar datos desde ruta local.
- Cargar datos desde archivo subido.
- Validar columnas requeridas.
- Preparar y limpiar datos.
- Filtrar por servicio y fecha.
- Calcular métricas.
- Crear tablas agregadas.
- Formatear números.
- Generar interpretación automática.

Separar estas funciones permite que el código principal sea más claro y fácil de mantener.

---

### `requirements.txt`

Lista las librerías necesarias para ejecutar la aplicación:

```text
streamlit
pandas
plotly
altair
matplotlib
```

---

## Ejecución local

### 1. Abrir terminal en la carpeta del proyecto

Ubícate dentro de la carpeta:

```bash
cd actividad3_salud_streamlit
```

---

### 2. Crear un entorno virtual

En Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

En macOS o Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

---

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

### 4. Ejecutar la aplicación

```bash
streamlit run appActividad3.py
```

Luego Streamlit abrirá la aplicación en el navegador.

---

## Despliegue en Streamlit Community Cloud

### 1. Crear repositorio en GitHub

Crea un repositorio nuevo y sube la carpeta completa del proyecto.

La estructura debe conservarse así:

```text
appActividad3.py
requirements.txt
data/indicadores_salud.csv
utils/funciones.py
README.rd
README.md
```

---

### 2. Entrar a Streamlit Community Cloud

Ingresa a Streamlit Community Cloud y selecciona la opción para crear una nueva aplicación.

---

### 3. Conectar con GitHub

Selecciona:

- Repositorio: el repositorio donde subiste el proyecto.
- Rama: `main` o la rama que estés usando.
- Archivo principal: `appActividad3.py`.

---

### 4. Desplegar

Haz clic en la opción de despliegue. Streamlit instalará automáticamente las librerías definidas en `requirements.txt` y ejecutará la aplicación.

---

## Importancia de usar rutas relativas

La aplicación usa esta ruta relativa:

```python
data/indicadores_salud.csv
```

Esto permite que funcione tanto localmente como en Streamlit Community Cloud.

No se recomienda usar rutas absolutas como:

```python
C:/Users/usuario/Desktop/indicadores_salud.csv
```

Ese tipo de ruta solo funciona en un computador específico y puede fallar al desplegar.

---

## Indicador principal

La tasa de reingreso se calcula como:

```text
Tasa de reingreso = reingresos / pacientes_atendidos
```

En la aplicación se calcula automáticamente después de limpiar los datos.

---

## Librerías de visualización utilizadas

La aplicación usa tres librerías de visualización:

- **Plotly**: gráfico temporal y gráfico de dispersión.
- **Altair**: comparación del costo promedio entre servicios.
- **Matplotlib**: distribución de pacientes atendidos por servicio.

Esto cumple con el requisito de usar al menos dos librerías de visualización.

---

## Checklist de entrega

| Criterio | Estado |
|---|---|
| La aplicación ejecuta sin errores | Sí |
| Los datos se cargan correctamente | Sí |
| Se usan filtros funcionales | Sí |
| Los indicadores responden a los filtros | Sí |
| Los gráficos se actualizan correctamente | Sí |
| El layout es claro y ordenado | Sí |
| Se usa caché cuando corresponde | Sí |
| Se controla el caso de datos vacíos | Sí |
| El código está organizado y comentado | Sí |
| La aplicación tiene coherencia analítica | Sí |

---

## Recomendaciones finales

- No cambiar los nombres de las columnas del CSV.
- No eliminar la carpeta `data`.
- No eliminar la carpeta `utils`.
- Mantener `appActividad3.py` como archivo principal.
- Verificar que `requirements.txt` esté en la raíz del proyecto.
- Para despliegue en Streamlit Community Cloud, seleccionar `appActividad3.py` como archivo principal.
