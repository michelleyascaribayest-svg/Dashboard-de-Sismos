import pandas as pd
import streamlit as st
import numpy as np
import plotly.express as px
import io

# =========================================================
# ⚙️ CONFIGURACIÓN
# =========================================================
st.set_page_config(page_title="Dashboard de Sismos", layout="wide")
st.title("🌍 Dashboard de Sismos - USGS")

# =========================================================
# 📥 CARGA DE DATOS
# =========================================================
@st.cache_data
def cargar_datos():
    url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_month.csv"
    return pd.read_csv(url)

df_original = cargar_datos()

# =========================================================
# 🏷 RENOMBRAR COLUMNAS A ESPAÑOL
# =========================================================
df_original = df_original.rename(columns={
    "time": "Fecha",
    "latitude": "Latitud",
    "longitude": "Longitud",
    "depth": "Profundidad",
    "mag": "Magnitud",
    "magType": "Tipo_Magnitud",
    "place": "Lugar",
    "status": "Estado"
})

# =========================================================
# 🔢 CONVERTIR TIPOS
# =========================================================
df_original["Magnitud"] = pd.to_numeric(df_original["Magnitud"], errors="coerce")
df_original["Latitud"] = pd.to_numeric(df_original["Latitud"], errors="coerce")
df_original["Longitud"] = pd.to_numeric(df_original["Longitud"], errors="coerce")
df_original["Profundidad"] = pd.to_numeric(df_original["Profundidad"], errors="coerce")

# =========================================================
# 💾 SESSION STATE
# =========================================================
if "df" not in st.session_state:
    st.session_state.df = df_original.copy()

df = st.session_state.df

# =========================================================
# 📌 MENÚ
# =========================================================
menu = st.sidebar.selectbox(
    "📌 Menú",
    [
        "📂 Exploración",
        "🧹 Limpieza",
        "🔄 Transformación",
        "📊 Visualización",
        "📦 Dataset Final",
        "⬇️ Exportar"
    ]
)

st.sidebar.button("♻️ Reiniciar", on_click=lambda: st.session_state.update(df=df_original.copy()))

# =========================================================
# 📂 EXPLORACIÓN
# =========================================================
if menu == "📂 Exploración":

    st.header("Exploración de Datos")

    st.metric("Filas", df.shape[0])
    st.metric("Columnas", df.shape[1])

    st.dataframe(df.head())

    st.subheader("Valores nulos")
    st.write(df.isnull().sum())

    st.subheader("Estadísticas")
    st.dataframe(df.describe())

# =========================================================
# 🧹 LIMPIEZA
# =========================================================
elif menu == "🧹 Limpieza":

    st.header("Limpieza de Datos")

    df = df.drop_duplicates()

    df = df.dropna(subset=["Magnitud", "Latitud", "Longitud"])

    df = df[df["Magnitud"] > 0]

    st.success("Datos limpiados correctamente")

    st.dataframe(df.head())

    st.session_state.df = df

# =========================================================
# 🔄 TRANSFORMACIÓN
# =========================================================
elif menu == "🔄 Transformación":

    st.header("Transformación de Datos")

    df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")

    df["Año"] = df["Fecha"].dt.year
    df["Mes"] = df["Fecha"].dt.month

    df["Magnitud_log"] = np.log1p(df["Magnitud"])

    df["Categoria_Magnitud"] = pd.cut(
        df["Magnitud"],
        bins=[0, 2, 4, 6, 10],
        labels=["Leve", "Moderado", "Fuerte", "Muy Fuerte"]
    )

    st.dataframe(df.head())

    st.session_state.df = df

# =========================================================
# 📊 VISUALIZACIÓN (SOLO PLOTLY)
# =========================================================
elif menu == "📊 Visualización":

    st.header("📊 Visualización Interactiva")

    opcion = st.selectbox(
        "Seleccione gráfico",
        [
            "📈 Histograma",
            "📊 Tipo de Magnitud",
            "📍 Top Lugares",
            "📅 Sismos por Día",
            "🌍 Mapa Mundial",
            "🔵 Magnitud vs Profundidad",
            "📦 Boxplot"
        ]
    )

    # -------------------------
    # HISTOGRAMA
    # -------------------------
    if opcion == "📈 Histograma":

        fig = px.histogram(df, x="Magnitud", nbins=30, title="Distribución de Magnitudes")
        st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # TIPO MAGNITUD
    # -------------------------
    elif opcion == "📊 Tipo de Magnitud":

        datos = df["Tipo_Magnitud"].value_counts().reset_index()
        datos.columns = ["Tipo", "Cantidad"]

        fig = px.bar(datos, x="Tipo", y="Cantidad", color="Cantidad", text="Cantidad")
        st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # TOP LUGARES
    # -------------------------
    elif opcion == "📍 Top Lugares":

        datos = df["Lugar"].value_counts().head(10).reset_index()
        datos.columns = ["Lugar", "Cantidad"]

        fig = px.bar(datos, x="Cantidad", y="Lugar", orientation="h")
        st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # SISMOS POR DÍA
    # -------------------------
    elif opcion == "📅 Sismos por Día":

        temp = df.copy()
        temp["Fecha"] = pd.to_datetime(temp["Fecha"], errors="coerce")

        datos = temp.groupby(temp["Fecha"].dt.date).size().reset_index(name="Cantidad")

        fig = px.line(datos, x="Fecha", y="Cantidad", markers=True)
        st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # MAPA MUNDIAL
    # -------------------------
    elif opcion == "🌍 Mapa Mundial":

        mapa = df.dropna(subset=["Latitud", "Longitud", "Magnitud"])
        mapa["Tamaño"] = mapa["Magnitud"].abs() + 1

        fig = px.scatter_geo(
            mapa,
            lat="Latitud",
            lon="Longitud",
            color="Magnitud",
            size="Tamaño",
            hover_name="Lugar",
            projection="natural earth",
            title="Mapa Mundial de Sismos"
        )

        st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # DISPERSIÓN
    # -------------------------
    elif opcion == "🔵 Magnitud vs Profundidad":

        fig = px.scatter(
            df,
            x="Profundidad",
            y="Magnitud",
            color="Tipo_Magnitud",
            hover_name="Lugar"
        )

        st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # BOXPLOT
    # -------------------------
    elif opcion == "📦 Boxplot":

        fig = px.box(df, y="Magnitud", points="outliers")
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# 📦 DATASET FINAL
# =========================================================
elif menu == "📦 Dataset Final":

    st.header("Dataset Final")

    st.dataframe(df)

# =========================================================
# ⬇️ EXPORTAR
# =========================================================
elif menu == "⬇️ Exportar":

    st.header("Exportar Datos")

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Descargar CSV",
        data=csv,
        file_name="sismos_procesados.csv",
        mime="text/csv"
    )