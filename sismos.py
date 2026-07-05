import pandas as pd
import streamlit as st
import numpy as np
import plotly.express as px
import io

# =========================
# CONFIGURACIÓN
# =========================
st.set_page_config(page_title="Dashboard de Sismos", layout="wide")
st.title("🌍 Dashboard de Sismos - all_month")

# =========================
# CARGA DE DATOS
# =========================
df_original = pd.read_csv("all_month.csv")

# =========================
# RENOMBRAR COLUMNAS
# =========================
df_original = df_original.rename(columns={
    "time": "Fecha",
    "latitude": "Latitud",
    "longitude": "Longitud",
    "depth": "Profundidad",
    "mag": "Magnitud",
    "magType": "Tipo_Magnitud",
    "nst": "Estaciones",
    "gap": "Gap",
    "dmin": "Distancia_Minima",
    "rms": "RMS",
    "net": "Red",
    "id": "ID",
    "updated": "Actualizado",
    "place": "Lugar",
    "type": "Tipo_Evento",
    "horizontalError": "Error_Horizontal",
    "depthError": "Error_Profundidad",
    "magError": "Error_Magnitud",
    "magNst": "Num_Estaciones_Magnitud",
    "status": "Estado",
    "locationSource": "Fuente_Ubicacion",
    "magSource": "Fuente_Magnitud"
})

# 🔥 TRADUCCIÓN DE TIPOS DE EVENTO (AQUÍ ESTÁ LO QUE TE FALTABA)
df_original["Tipo_Evento"] = df_original["Tipo_Evento"].replace({
    "earthquake": "terremoto",
    "explosion": "explosión",
    "ice quake": "sismo de hielo",
    "quarry blast": "explosión de cantera"
})

# =========================
# SESSION STATE
# =========================
if "df" not in st.session_state:
    st.session_state.df = df_original.copy()

df = st.session_state.df

# =========================
# MENÚ
# =========================
menu = st.sidebar.selectbox(
    "📌 Menú de Navegación",
    [
        "📂 Exploración de Datos",
        "🧹 Limpieza de Datos",
        "🔄 Transformación de Datos",
        "📊 Visualización",
        "📦 Dataset Final",
        "⬇️ Exportar Datos",
    ],
)

st.sidebar.markdown("---")

if st.sidebar.button("♻️ Reiniciar dataset"):
    st.session_state.df = df_original.copy()
    st.rerun()

# =========================================================
# 📂 EXPLORACIÓN (IGUAL A TU ESTILO)
# =========================================================
if menu == "📂 Exploración de Datos":

    st.header("Exploración de Datos")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Filas", df.shape[0])
    col2.metric("Columnas", df.shape[1])
    col3.metric("Nulos totales", int(df.isnull().sum().sum()))
    col4.metric("Duplicados", int(df.duplicated().sum()))

    st.dataframe(df, use_container_width=True)

    st.subheader("Primeras filas")
    st.dataframe(df.head())

    st.subheader("Últimas filas")
    st.dataframe(df.tail())

    st.subheader("Info del DataFrame")
    buffer = io.StringIO()
    df.info(buf=buffer)
    st.text(buffer.getvalue())

    st.subheader("Estadísticas descriptivas (numéricas)")
    st.dataframe(df.describe())

    st.subheader("Valores nulos por columna")
    st.write(df.isnull().sum())

    st.subheader("Filas duplicadas")
    st.write(f"Total de duplicados: {df.duplicated().sum()}")

    st.subheader("Tipos de datos")
    st.dataframe(df.dtypes.astype(str).rename("tipo"))

    st.subheader("Tipos de eventos")
    st.write(sorted(df["Tipo_Evento"].dropna().unique().tolist()))

# =========================================================
# 🧹 LIMPIEZA (IGUAL A TU ESTRUCTURA)
# =========================================================
elif menu == "🧹 Limpieza de Datos":

    st.header("Limpieza de Datos")

    # limpiar nulos críticos
    df = df.dropna(subset=["Latitud", "Longitud", "Magnitud"])

    # convertir fecha
    df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")

    # eliminar duplicados
    df = df.drop_duplicates()

    # filtrar magnitud válida
    df = df[df["Magnitud"] > 0]

    st.session_state.df = df

    st.success("Limpieza aplicada correctamente")
    st.dataframe(df.head())

# =========================================================
# 🔄 TRANSFORMACIÓN (MISMA IDEA QUE TU CÓDIGO)
# =========================================================
elif menu == "🔄 Transformación de Datos":

    st.header("Transformación de Datos")

    df["anio"] = df["Fecha"].dt.year
    df["mes"] = df["Fecha"].dt.month
    df["dia_semana"] = df["Fecha"].dt.day_name()

    df["Magnitud_norm"] = (
        df["Magnitud"] - df["Magnitud"].min()
    ) / (df["Magnitud"].max() - df["Magnitud"].min())

    df["Profundidad_z"] = (
        df["Profundidad"] - df["Profundidad"].mean()
    ) / df["Profundidad"].std()

    st.session_state.df = df

    st.dataframe(df[["Fecha", "Magnitud", "Profundidad", "Magnitud_norm", "Profundidad_z"]].head())

# =========================================================
# 📊 VISUALIZACIÓN (SOLO PLOTLY)
# =========================================================
elif menu == "📊 Visualización":

    st.header("📊 Visualización de Sismos")

    # =========================
    # HISTOGRAMA MAGNITUD
    # =========================
    st.subheader("Distribución de Magnitud")
    fig1 = px.histogram(df, x="Magnitud", nbins=30)
    st.plotly_chart(fig1, use_container_width=True)

    # =========================
    # BOXPLOT PROFUNDIDAD
    # =========================
    st.subheader("Profundidad de Sismos")
    fig2 = px.box(df, y="Profundidad")
    st.plotly_chart(fig2, use_container_width=True)

    # =========================
    # SCATTER
    # =========================
    st.subheader("Magnitud vs Profundidad")
    fig3 = px.scatter(
        df,
        x="Profundidad",
        y="Magnitud",
        color="Magnitud",
        size=np.clip(df["Magnitud"], 0.1, None),
        hover_data=["Lugar"]
    )
    st.plotly_chart(fig3, use_container_width=True)

    # =========================
    # MAPA MUNDIAL (CORREGIDO)
    # =========================
    st.subheader("🌍 Mapa Mundial de Sismos")

    fig4 = px.scatter_geo(
        df,
        lat="Latitud",
        lon="Longitud",
        color="Magnitud",
        size=np.clip(df["Magnitud"], 0.1, None),
        hover_name="Lugar",
        projection="natural earth"
    )

    st.plotly_chart(fig4, use_container_width=True)

    # =========================
    # TIPOS DE EVENTO
    # =========================
    st.subheader("Tipos de Eventos")

    tipo = df["Tipo_Evento"].value_counts().reset_index()
    tipo.columns = ["Tipo_Evento", "Cantidad"]

    fig5 = px.bar(tipo, x="Tipo_Evento", y="Cantidad")
    st.plotly_chart(fig5, use_container_width=True)

    # =========================
    # SERIES TEMPORAL
    # =========================
    st.subheader("Sismos en el Tiempo")

    tiempo = df.copy()
    tiempo["Fecha"] = pd.to_datetime(tiempo["Fecha"], errors="coerce")

    serie = tiempo.groupby(tiempo["Fecha"].dt.date).size().reset_index(name="Cantidad")

    fig6 = px.line(serie, x="Fecha", y="Cantidad", markers=True)
    st.plotly_chart(fig6, use_container_width=True)

# =========================================================
# 📦 DATASET FINAL
# =========================================================
elif menu == "📦 Dataset Final":

    st.dataframe(df)

# =========================================================
# ⬇️ EXPORTAR
# =========================================================
elif menu == "⬇️ Exportar Datos":

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Descargar CSV",
        data=csv,
        file_name="sismos_procesados.csv",
        mime="text/csv",
    )