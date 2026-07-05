import pandas as pd
import streamlit as st
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import io

# ==========================================
# CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="Dashboard de Sismos",
    page_icon="🌎",
    layout="wide"
)

st.title("🌎 Dashboard de Sismos - USGS")

# ==========================================
# CARGA DE DATOS
# ==========================================

df_original = pd.read_csv("all_month.csv")

# ==========================================
# TRADUCIR NOMBRES DE COLUMNAS
# ==========================================

df_original.rename(columns={
    "time":"Fecha",
    "latitude":"Latitud",
    "longitude":"Longitud",
    "depth":"Profundidad",
    "mag":"Magnitud",
    "magType":"Tipo_Magnitud",
    "nst":"Numero_Estaciones",
    "gap":"Brecha",
    "dmin":"Distancia_Minima",
    "rms":"RMS",
    "net":"Red",
    "id":"ID",
    "updated":"Actualizado",
    "place":"Ubicacion",
    "type":"Tipo_Evento",
    "horizontalError":"Error_Horizontal",
    "depthError":"Error_Profundidad",
    "magError":"Error_Magnitud",
    "magNst":"Estaciones_Magnitud",
    "status":"Estado",
    "locationSource":"Fuente_Ubicacion",
    "magSource":"Fuente_Magnitud",
    "felt":"Reportes",
    "cdi":"Intensidad_CDI",
    "mmi":"Intensidad_MMI",
    "alert":"Alerta",
    "sig":"Significancia",
    "tz":"Zona_Horaria",
    "url":"Enlace",
    "detail":"Detalle",
    "title":"Titulo"
}, inplace=True)

# ==========================================
# TRADUCCIÓN DE VALORES
# ==========================================

if "Estado" in df_original.columns:

    df_original["Estado"] = df_original["Estado"].replace({
        "reviewed":"Revisado",
        "automatic":"Automático"
    })

if "Tipo_Evento" in df_original.columns:

    df_original["Tipo_Evento"] = df_original["Tipo_Evento"].replace({

        "earthquake":"Terremoto",
        "quarry blast":"Explosión en cantera",
        "ice quake":"Sismo glaciar",
        "explosion":"Explosión",
        "other event":"Otro evento",
        "mine collapse":"Colapso de mina",
        "rock burst":"Estallido de roca"
    })

if "Alerta" in df_original.columns:

    df_original["Alerta"] = df_original["Alerta"].replace({

        "green":"Verde",
        "yellow":"Amarilla",
        "orange":"Naranja",
        "red":"Roja"
    })

# ==========================================
# SESSION STATE
# ==========================================

if "df" not in st.session_state:
    st.session_state.df = df_original.copy()

df = st.session_state.df

# ==========================================
# MENÚ
# ==========================================

menu = st.sidebar.selectbox(

    "📌 Menú de Navegación",

    [

        "📂 Exploración de Datos",
        "🧹 Limpieza de Datos",
        "🔄 Transformación de Datos",
        "📊 Visualización",
        "📦 Dataset Final",
        "⬇️ Exportar Datos"

    ]

)

st.sidebar.markdown("---")

if st.sidebar.button("♻️ Reiniciar Dataset"):

    st.session_state.df = df_original.copy()
    st.rerun()

# ==========================================
# EXPLORACIÓN
# ==========================================

if menu == "📂 Exploración de Datos":

    st.header("📂 Exploración de Datos")

    col1,col2,col3,col4 = st.columns(4)

    col1.metric("Registros",df.shape[0])
    col2.metric("Columnas",df.shape[1])
    col3.metric("Valores Nulos",int(df.isnull().sum().sum()))
    col4.metric("Duplicados",int(df.duplicated().sum()))

    st.subheader("Vista General")

    st.dataframe(df,use_container_width=True)

    st.subheader("Primeros Registros")

    st.dataframe(df.head())

    st.subheader("Últimos Registros")

    st.dataframe(df.tail())

    st.subheader("Información del Dataset")

    buffer=io.StringIO()

    df.info(buf=buffer)

    st.text(buffer.getvalue())

    st.subheader("Estadísticas Descriptivas")

    st.dataframe(df.describe())

    st.subheader("Tipos de Datos")

    st.dataframe(df.dtypes.astype(str).rename("Tipo"))

    st.subheader("Valores Nulos")

    st.dataframe(df.isnull().sum().rename("Cantidad"))

    st.subheader("Registros Duplicados")

    st.write(df.duplicated().sum())

    if "Tipo_Evento" in df.columns:

        st.subheader("Tipos de Eventos")

        st.write(sorted(df["Tipo_Evento"].dropna().unique()))

    if "Estado" in df.columns:

        st.subheader("Estados")

        st.write(df["Estado"].value_counts())

    if "Alerta" in df.columns:

        st.subheader("Tipos de Alerta")

        st.write(df["Alerta"].value_counts(dropna=False))
# ==========================================
# 🧹 LIMPIEZA DE DATOS
# ==========================================

elif menu == "🧹 Limpieza de Datos":

    st.header("🧹 Limpieza de Datos")

    st.caption(
        "En esta sección se preparan los datos para el análisis, "
        "corrigiendo formatos, eliminando duplicados y tratando valores nulos."
    )

    # ==========================================
    # 1. Limpiar espacios
    # ==========================================

    st.subheader("1️⃣ Limpiar espacios en columnas de texto")

    columnas_texto = [
        "Ubicacion",
        "Tipo_Evento",
        "Estado",
        "Titulo",
        "Fuente_Ubicacion",
        "Fuente_Magnitud"
    ]

    for col in columnas_texto:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
                .str.replace(r"\s+", " ", regex=True)
            )

    st.success("Espacios eliminados correctamente.")

    st.dataframe(df.head())


    # ==========================================
    # 2. Convertir Fecha
    # ==========================================

    st.subheader("2️⃣ Convertir Fecha")

    if "Fecha" in df.columns:

        df["Fecha"] = pd.to_datetime(
            df["Fecha"],
            errors="coerce"
        )

        st.write("Fechas inválidas:")

        st.write(df["Fecha"].isna().sum())

        st.dataframe(df[["Fecha"]].head())


    # ==========================================
    # 3. Eliminar duplicados
    # ==========================================

    st.subheader("3️⃣ Eliminar registros duplicados")

    antes = df.shape[0]

    df = df.drop_duplicates()

    despues = df.shape[0]

    st.write(f"Antes: {antes}")

    st.write(f"Después: {despues}")

    st.write(f"Eliminados: {antes-despues}")


    # ==========================================
    # 4. Valores nulos
    # ==========================================

    st.subheader("4️⃣ Tratamiento de valores nulos")

    st.write(df.isnull().sum())

    columnas_numericas = [

        "Magnitud",
        "Profundidad",
        "Brecha",
        "RMS",
        "Numero_Estaciones",
        "Significancia"

    ]

    for col in columnas_numericas:

        if col in df.columns:

            df[col].fillna(df[col].median(), inplace=True)

    columnas_texto = [

        "Ubicacion",
        "Estado",
        "Tipo_Evento"

    ]

    for col in columnas_texto:

        if col in df.columns:

            df[col].fillna("No disponible", inplace=True)

    st.success("Valores nulos tratados.")


    # ==========================================
    # 5. Validar Magnitud
    # ==========================================

    st.subheader("5️⃣ Validar Magnitud")

    if "Magnitud" in df.columns:

        registros_invalidos = df[df["Magnitud"] < 0]

        st.write(

            "Magnitudes negativas encontradas:",

            registros_invalidos.shape[0]

        )

        df = df[df["Magnitud"] >= 0]


    # ==========================================
    # 6. Validar Profundidad
    # ==========================================

    st.subheader("6️⃣ Validar Profundidad")

    if "Profundidad" in df.columns:

        profundidad_invalida = df[df["Profundidad"] < 0]

        st.write(

            "Profundidades negativas:",

            profundidad_invalida.shape[0]

        )

        df = df[df["Profundidad"] >= 0]


    # ==========================================
    # 7. Eliminar columnas vacías
    # ==========================================

    st.subheader("7️⃣ Eliminar columnas completamente vacías")

    columnas_antes = df.shape[1]

    df = df.dropna(axis=1, how="all")

    columnas_despues = df.shape[1]

    st.write(

        f"Columnas eliminadas: {columnas_antes-columnas_despues}"

    )


    # ==========================================
    # 8. Revisar Outliers
    # ==========================================

    st.subheader("8️⃣ Resumen de Magnitud")

    if "Magnitud" in df.columns:

        st.dataframe(df["Magnitud"].describe())


    # ==========================================
    # 9. Guardar cambios
    # ==========================================

    st.session_state.df = df

    st.success("Proceso de limpieza finalizado.")

    st.subheader("Vista previa del Dataset limpio")

    st.dataframe(df, use_container_width=True)
# ==========================================
# 🔄 TRANSFORMACIÓN DE DATOS
# ==========================================

elif menu == "🔄 Transformación de Datos":

    st.header("🔄 Transformación de Datos")

    st.caption(
        "En esta sección se generan nuevas variables derivadas que "
        "facilitan el análisis de los sismos."
    )

    # ==========================================
    # Verificar formato de fecha
    # ==========================================

    if "Fecha" in df.columns:

        df["Fecha"] = pd.to_datetime(
            df["Fecha"],
            errors="coerce"
        )

    # ==========================================
    # Descomposición de la fecha
    # ==========================================

    st.subheader("📅 Componentes de la Fecha")

    df["Año"] = df["Fecha"].dt.year
    df["Mes"] = df["Fecha"].dt.month
    df["Día"] = df["Fecha"].dt.day
    df["Hora"] = df["Fecha"].dt.hour
    df["Minuto"] = df["Fecha"].dt.minute
    df["Día_Semana"] = df["Fecha"].dt.day_name()

    dias = {
        "Monday":"Lunes",
        "Tuesday":"Martes",
        "Wednesday":"Miércoles",
        "Thursday":"Jueves",
        "Friday":"Viernes",
        "Saturday":"Sábado",
        "Sunday":"Domingo"
    }

    df["Día_Semana"] = df["Día_Semana"].replace(dias)

    st.dataframe(
        df[
            [
                "Fecha",
                "Año",
                "Mes",
                "Día",
                "Hora",
                "Día_Semana"
            ]
        ].head()
    )

    # ==========================================
    # Normalización Min-Max
    # ==========================================

    st.subheader("📈 Normalización de la Magnitud")

    if "Magnitud" in df.columns:

        df["Magnitud_Normalizada"] = (

            (df["Magnitud"] - df["Magnitud"].min())

            /

            (df["Magnitud"].max() - df["Magnitud"].min())

        )

        st.dataframe(
            df[
                [
                    "Magnitud",
                    "Magnitud_Normalizada"
                ]
            ].head()
        )

    # ==========================================
    # Z-Score
    # ==========================================

    st.subheader("📊 Z-Score de la Magnitud")

    if "Magnitud" in df.columns:

        df["Magnitud_Z"] = (

            df["Magnitud"] - df["Magnitud"].mean()

        ) / df["Magnitud"].std()

        st.dataframe(
            df[
                [
                    "Magnitud",
                    "Magnitud_Z"
                ]
            ].head()
        )

    # ==========================================
    # Transformación Logarítmica
    # ==========================================

    st.subheader("📉 Transformación Logarítmica")

    if "Magnitud" in df.columns:

        df["Magnitud_Log"] = np.log1p(df["Magnitud"])

        st.dataframe(
            df[
                [
                    "Magnitud",
                    "Magnitud_Log"
                ]
            ].head()
        )

    # ==========================================
    # Clasificación de Magnitud
    # ==========================================

    st.subheader("🌎 Clasificación del Sismo")

    df["Categoría_Magnitud"] = pd.cut(

        df["Magnitud"],

        bins=[0,2,4,6,8,10],

        labels=[
            "Micro",
            "Leve",
            "Moderado",
            "Fuerte",
            "Extremo"
        ]

    )

    st.dataframe(
        df[
            [
                "Magnitud",
                "Categoría_Magnitud"
            ]
        ].head()
    )

    # ==========================================
    # Clasificación del Riesgo
    # ==========================================

    st.subheader("🚨 Nivel de Riesgo")

    condiciones = [

        df["Magnitud"] < 3,

        (df["Magnitud"] >= 3) & (df["Magnitud"] < 5),

        (df["Magnitud"] >= 5) & (df["Magnitud"] < 7),

        df["Magnitud"] >= 7

    ]

    categorias = [

        "Bajo",

        "Moderado",

        "Alto",

        "Muy Alto"

    ]

    df["Nivel_Riesgo"] = np.select(

        condiciones,

        categorias,

        default="Sin Clasificar"

    )

    st.dataframe(

        df[
            [
                "Magnitud",
                "Nivel_Riesgo"
            ]
        ].head()

    )

    # ==========================================
    # Clasificación de Profundidad
    # ==========================================

    st.subheader("🌋 Tipo de Profundidad")

    df["Tipo_Profundidad"] = pd.cut(

        df["Profundidad"],

        bins=[0,70,300,1000],

        labels=[

            "Superficial",

            "Intermedio",

            "Profundo"

        ]

    )

    st.dataframe(

        df[
            [

                "Profundidad",

                "Tipo_Profundidad"

            ]

        ].head()

    )

    # ==========================================
    # Guardar Cambios
    # ==========================================

    st.session_state.df = df

    st.success("Transformación completada correctamente.")

    st.subheader("Vista previa del Dataset Transformado")

    st.dataframe(

        df,

        use_container_width=True

    )

# ==========================================
# 📊 VISUALIZACIÓN
# ==========================================

elif menu == "📊 Visualización":

    st.header("📊 Visualización de Datos")

    # ==========================================
    # PREPARACIÓN DE DATOS
    # ==========================================

    df = st.session_state.df.copy()

    # Convertir fecha
    df["Fecha"] = pd.to_datetime(
        df["Fecha"],
        errors="coerce",
        utc=True
    )

    # Convertir columnas numéricas
    columnas_numericas = [
        "Magnitud",
        "Profundidad",
        "Latitud",
        "Longitud"
    ]

    for col in columnas_numericas:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Eliminar registros inválidos
    df = df.dropna(
        subset=[
            "Fecha",
            "Magnitud",
            "Profundidad",
            "Latitud",
            "Longitud"
        ]
    )

    # Crear tamaño positivo para los gráficos
    df["Tamaño"] = df["Magnitud"].abs() + 2

    # ==========================================
    # KPIs
    # ==========================================

    st.subheader("Indicadores Generales")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "🌎 Total Sismos",
        len(df)
    )

    col2.metric(
        "📈 Magnitud Máxima",
        round(df["Magnitud"].max(), 2)
    )

    col3.metric(
        "📉 Magnitud Mínima",
        round(df["Magnitud"].min(), 2)
    )

    col4.metric(
        "📊 Magnitud Promedio",
        round(df["Magnitud"].mean(), 2)
    )

    col5.metric(
        "🌋 Profundidad Promedio",
        round(df["Profundidad"].mean(), 2)
    )

    st.divider()

    # ==========================================
    # GRÁFICO 1
    # MAPA MUNDIAL
    # ==========================================

    st.subheader("🌍 Distribución Mundial de los Sismos")

    fig = px.scatter_geo(

        df,

        lat="Latitud",

        lon="Longitud",

        color="Magnitud",

        size="Tamaño",

        hover_name="Ubicacion",

        hover_data={
            "Magnitud": True,
            "Profundidad": True,
            "Tipo_Evento": True,
            "Estado": True,
            "Latitud": False,
            "Longitud": False,
            "Tamaño": False
        },

        projection="natural earth",

        title="Distribución Geográfica de los Sismos"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================================
    # GRÁFICO 2
    # EVOLUCIÓN TEMPORAL
    # ==========================================

    st.subheader("📈 Evolución Temporal")

    evolucion = (

        df.groupby(
            df["Fecha"].dt.date
        )

        .size()

        .reset_index(
            name="Cantidad"
        )

    )

    fig = px.line(

        evolucion,

        x="Fecha",

        y="Cantidad",

        markers=True,

        title="Cantidad de Sismos por Fecha"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================================
    # GRÁFICO 3
    # DISTRIBUCIÓN DE MAGNITUDES
    # ==========================================

    st.subheader("📊 Distribución de Magnitudes")

    fig = px.histogram(

        df,

        x="Magnitud",

        color="Tipo_Magnitud",

        nbins=30,

        marginal="box",

        title="Distribución de la Magnitud"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    # ==========================================
    # GRÁFICO 4
    # MAGNITUD VS PROFUNDIDAD
    # ==========================================

    st.subheader("🌋 Relación entre Magnitud y Profundidad")

    fig = px.scatter(

        df,

        x="Profundidad",

        y="Magnitud",

        color="Tipo_Evento",

        size="Tamaño",

        hover_name="Ubicacion",

        hover_data={
            "Estado": True,
            "Tipo_Magnitud": True,
            "Tamaño": False
        },

        title="Relación entre la Magnitud y la Profundidad"

    )

    fig.update_layout(
        xaxis_title="Profundidad (km)",
        yaxis_title="Magnitud"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================================
    # GRÁFICO 5
    # TIPOS DE EVENTOS
    # ==========================================

    st.subheader("🌎 Distribución por Tipo de Evento")

    eventos = (
        df["Tipo_Evento"]
        .value_counts()
        .reset_index()
    )

    eventos.columns = [
        "Tipo_Evento",
        "Cantidad"
    ]

    fig = px.bar(

        eventos,

        x="Tipo_Evento",

        y="Cantidad",

        color="Cantidad",

        text_auto=True,

        title="Cantidad de Eventos Registrados"

    )

    fig.update_layout(
        xaxis_title="Tipo de Evento",
        yaxis_title="Cantidad"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================================
    # GRÁFICO 6
    # TOP 10 UBICACIONES
    # ==========================================

    st.subheader("📍 Top 10 Ubicaciones con Mayor Actividad Sísmica")

    top = (
        df["Ubicacion"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    top.columns = [
        "Ubicacion",
        "Cantidad"
    ]

    fig = px.bar(

        top,

        x="Cantidad",

        y="Ubicacion",

        orientation="h",

        color="Cantidad",

        text_auto=True,

        title="Top 10 Ubicaciones"

    )

    fig.update_layout(

        xaxis_title="Número de Sismos",

        yaxis_title="Ubicación"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =========================================================
# 📦 DATASET FINAL
# =========================================================
elif menu == "📦 Dataset Final":

    st.header("📦 Dataset Final Procesado")

    st.caption(
        "Este es el conjunto de datos de sismos después de aplicar las "
        "etapas de exploración, limpieza y transformación."
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    st.subheader("📊 Estadísticas Finales")

    st.dataframe(
        df.describe(include="all"),
        use_container_width=True
    )

# =========================================================
# ⬇️ EXPORTAR DATOS
# =========================================================
elif menu == "⬇️ Exportar Datos":

    st.header("⬇️ Descarga del Dataset Procesado")

    st.caption(
        "Descargue el conjunto de datos de sismos en formato CSV para su "
        "uso en otros análisis."
    )

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        label="⬇️ Descargar CSV",

        data=csv,

        file_name="dataset_sismos_procesado.csv",

        mime="text/csv"

    )

    st.subheader("Vista Previa del Dataset")

    st.dataframe(
        df.head(20),
        use_container_width=True
    )