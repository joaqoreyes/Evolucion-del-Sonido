# app.py - La evolución del sonido (versión 3.0.0)
# Taller de Visualización de la Información, UDD
# Datos: Spotify 1921-2020, muestra limpia del Certamen 2
# Para correrla en el computador: streamlit run app.py

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.cluster import KMeans

st.set_page_config(page_title="La evolución del sonido", layout="wide")

# un poco de css para que el fondo tenga un degradé verde arriba, como spotify
st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(180deg, #14402a 0px, #121212 450px); }
    [data-testid="stHeader"] { background: transparent; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- cosas que se repiten en varios gráficos ----------

PERFILES = ["Bailables y alegres", "Energéticas", "Acústicas y tranquilas",
            "Instrumentales", "Habladas"]

# cada perfil tiene siempre el mismo color en todos los gráficos
COLOR_PERFIL = {
    "Bailables y alegres": "#1DB954",
    "Energéticas": "#FF6437",
    "Acústicas y tranquilas": "#4CC3FF",
    "Instrumentales": "#B49BFF",
    "Habladas": "#FFC857",
}

DESCRIPCION = {
    "Bailables y alegres": "Muy bailables, enérgicas y positivas. Es el grupo más grande y de los más recientes.",
    "Energéticas": "Las más fuertes y rápidas, con la energía más alta. Tienen más grabaciones en vivo.",
    "Acústicas y tranquilas": "Mucha acústica, poca energía y un ánimo más bien bajo.",
    "Instrumentales": "Casi sin voz, suaves y muy acústicas. Son las más antiguas y de las menos populares.",
    "Habladas": "Mucho texto hablado: audiolibros, radioteatros y discursos.",
}

# las 9 variables que usamos para armar los perfiles (igual que en el Certamen 2)
VARS_SONORAS = ["danceability", "energy", "loudness", "speechiness", "acousticness",
                "instrumentalness", "liveness", "valence", "tempo"]

# nombres bonitos con unidad para ejes y tooltips
ETIQUETAS = {
    "danceability": "Bailabilidad (0-1)",
    "energy": "Energía (0-1)",
    "loudness": "Volumen (dB)",
    "speechiness": "Presencia de habla (0-1)",
    "acousticness": "Acústica (0-1)",
    "instrumentalness": "Instrumentalidad (0-1)",
    "liveness": "En vivo (0-1)",
    "valence": "Positividad (0-1)",
    "tempo": "Tempo (BPM)",
    "popularity": "Popularidad (0-100)",
    "anio": "Año de lanzamiento",
}

# escala de colores continua (azul -> verde -> amarillo) para el año y la popularidad
ESCALA = ["#4CC3FF", "#1DB954", "#FFC857"]


def estilo(fig, titulo, alto=420):
    """Le da a todos los gráficos la misma pinta oscura y transparente."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E8E8E8", size=13),
        title=dict(text=titulo, x=0, font=dict(size=17)),
        margin=dict(t=60, b=40, l=50, r=20),
        height=alto,
        legend=dict(orientation="h", y=-0.2),
        hoverlabel=dict(bgcolor="#1E1E1E", font_color="#FFFFFF"),
    )
    fig.update_xaxes(gridcolor="#2c2c2c", zeroline=False)
    fig.update_yaxes(gridcolor="#2c2c2c", zeroline=False)
    return fig


# ---------- datos ----------

# st.cache_data hace que esto se ejecute una sola vez. Sin esto, cada vez que
# alguien mueve un filtro se volvería a leer el csv y a correr el kmeans.
@st.cache_data
def cargar_datos():
    ruta = Path(__file__).parent / "data" / "canciones_limpias.csv"
    df = pd.read_csv(ruta)
    df["artista_principal"] = df["artista_principal"].fillna("Sin dato")
    df["explicito"] = df["explicit"].map({0: "No", 1: "Sí"})
    df["decada_txt"] = df["decada"].astype(str) + "s"

    # perfiles con kmeans (k = 5, lo elegimos en el Certamen 2 con el método del codo):
    # primero estandarizamos para que el tempo no pese más que las variables de 0 a 1
    X = df[VARS_SONORAS]
    X = (X - X.mean()) / X.std()
    df["cluster"] = KMeans(n_clusters=5, random_state=2025).fit_predict(X)

    # kmeans numera los grupos al azar, así que les ponemos nombre mirando sus promedios
    medias = df.groupby("cluster")[VARS_SONORAS].mean()
    nombres = {}
    nombres[medias["speechiness"].idxmax()] = "Habladas"
    resto = medias.drop(index=list(nombres))
    nombres[resto["instrumentalness"].idxmax()] = "Instrumentales"
    resto = medias.drop(index=list(nombres))
    nombres[resto["energy"].idxmax()] = "Energéticas"
    resto = medias.drop(index=list(nombres))
    nombres[resto["danceability"].idxmax()] = "Bailables y alegres"
    resto = medias.drop(index=list(nombres))
    nombres[resto.index[0]] = "Acústicas y tranquilas"
    df["perfil"] = df["cluster"].map(nombres)
    return df


df = cargar_datos()

# ---------- filtros globales (panel lateral) ----------

with st.sidebar:
    st.title("Filtros")
    st.caption("Estos filtros cambian todo el dashboard.")

    anio_min, anio_max = st.slider(
        "Año de lanzamiento",
        min_value=int(df["anio"].min()),
        max_value=int(df["anio"].max()),
        value=(int(df["anio"].min()), int(df["anio"].max())),
    )
    perfiles_sel = st.multiselect("Perfil de canción", PERFILES, default=PERFILES)
    explicito = st.radio("Contenido explícito", ["Todos", "Sí", "No"])

    st.divider()
    st.caption(f"Trabajamos con una muestra de {len(df):,} canciones.".replace(",", "."))

# aplicamos los filtros: mask dice qué canciones se quedan y dff son esas canciones
mask = df["anio"].between(anio_min, anio_max) & df["perfil"].isin(perfiles_sel)
if explicito != "Todos":
    mask &= df["explicito"] == explicito
dff = df[mask]

# ---------- encabezado ----------

st.title("La evolución del sonido")
st.markdown(
    "**Pregunta que responde este dashboard:** ¿cómo cambió el sonido de la música en "
    "Spotify entre 1921 y 2020, y qué perfiles de canciones se forman según sus "
    "características sonoras?"
)

# si los filtros no dejan ninguna canción avisamos y paramos, porque sin datos
# los promedios y los gráficos darían error
if dff.empty:
    st.warning("Con esos filtros no queda ninguna canción. Prueba ampliando el panel lateral.")
    st.stop()

st.caption(f"Mostrando {len(dff):,} de {len(df):,} canciones.".replace(",", "."))

# ---------- KPIs (el delta compara con el total sin filtros) ----------

k1, k2, k3, k4 = st.columns(4)
k1.metric("Canciones", f"{len(dff):,}".replace(",", "."),
          delta=f"{len(dff) / len(df) * 100:.0f}% de la muestra", delta_color="off", border=True)
k2.metric("Energía promedio", f"{dff['energy'].mean():.2f}",
          delta=f"{dff['energy'].mean() - df['energy'].mean():+.2f} vs total", border=True)
k3.metric("Popularidad promedio", f"{dff['popularity'].mean():.1f}",
          delta=f"{dff['popularity'].mean() - df['popularity'].mean():+.1f} vs total", border=True)
k4.metric("Duración promedio", f"{dff['duracion_min'].mean():.1f} min",
          delta=f"{dff['duracion_min'].mean() - df['duracion_min'].mean():+.1f} min vs total", border=True)

# ---------- pestañas ----------

tab1, tab2, tab3 = st.tabs(["Evolución en el tiempo", "Perfiles de canciones", "Explorar más a fondo"])

# --- pestaña 1: una variable y el paso del tiempo ---
with tab1:
    col1, col2 = st.columns(2)

    with col1:
        # este selectbox es un control local: solo cambia este gráfico
        var_hist = st.selectbox("Variable a mirar", VARS_SONORAS, index=1, key="var_hist",
                                format_func=lambda v: ETIQUETAS[v])
        fig = px.histogram(dff, x=var_hist, nbins=30, color_discrete_sequence=["#1DB954"],
                           labels={var_hist: ETIQUETAS[var_hist]})
        fig.update_traces(hovertemplate="Valor: %{x}<br>Canciones: %{y}<extra></extra>")
        fig.update_layout(yaxis_title="Cantidad de canciones", bargap=0.05)
        st.plotly_chart(estilo(fig, f"¿Cómo se distribuye {ETIQUETAS[var_hist].lower()}?"), width="stretch")

    with col2:
        var_tiempo = st.selectbox("Variable a seguir en el tiempo", VARS_SONORAS + ["popularity"],
                                  index=1, key="var_tiempo", format_func=lambda v: ETIQUETAS[v])
        por_anio = (dff.groupby("anio")
                       .agg(promedio=(var_tiempo, "mean"), canciones=("id", "count"))
                       .reset_index())
        fig = px.line(por_anio, x="anio", y="promedio", markers=True,
                      color_discrete_sequence=["#1DB954"],
                      hover_data={"canciones": True, "promedio": ":.2f"},
                      labels={"anio": "Año de lanzamiento", "promedio": ETIQUETAS[var_tiempo],
                              "canciones": "Canciones ese año"})
        st.plotly_chart(estilo(fig, f"{ETIQUETAS[var_tiempo]}: promedio por año"), width="stretch")
        st.caption("Ojo: los primeros años tienen muy pocas canciones en la muestra (se ve en el tooltip).")

# --- pestaña 2: los perfiles que armó el kmeans ---
with tab2:
    st.markdown("Agrupamos las canciones con **K-Means (k = 5)** usando 9 variables sonoras "
                "estandarizadas. Elegimos k = 5 con el método del codo y porque con menos grupos "
                "se mezclaban las canciones habladas e instrumentales con las demás.")

    col3, col4 = st.columns([3, 2])

    with col3:
        c1, c2 = st.columns(2)
        eje_x = c1.selectbox("Eje X", VARS_SONORAS, index=4, key="eje_x", format_func=lambda v: ETIQUETAS[v])
        eje_y = c2.selectbox("Eje Y", VARS_SONORAS, index=1, key="eje_y", format_func=lambda v: ETIQUETAS[v])
        # graficamos solo 6.000 canciones al azar para que no se ponga lento
        graf = dff.sample(min(len(dff), 6000), random_state=42)
        fig = px.scatter(graf, x=eje_x, y=eje_y, color="perfil", opacity=0.65,
                         color_discrete_map=COLOR_PERFIL, category_orders={"perfil": PERFILES},
                         hover_name="name",
                         hover_data={"artista_principal": True, "anio": True, "popularity": True, "perfil": False},
                         labels={eje_x: ETIQUETAS[eje_x], eje_y: ETIQUETAS[eje_y], "perfil": "Perfil",
                                 "artista_principal": "Artista", "anio": "Año", "popularity": "Popularidad"})
        st.plotly_chart(estilo(fig, "Cada punto es una canción, pintada según su perfil", 460), width="stretch")
        st.caption(f"Se muestran {len(graf):,} canciones al azar (random_state=42).".replace(",", "."))

    with col4:
        # para el radar pasamos cada variable a una escala de 0 a 1 (min-max)
        esc = (df[VARS_SONORAS] - df[VARS_SONORAS].min()) / (df[VARS_SONORAS].max() - df[VARS_SONORAS].min())
        esc["perfil"] = df["perfil"]
        radar = (esc[esc.index.isin(dff.index)]
                 .groupby("perfil")[VARS_SONORAS].mean()
                 .reset_index()
                 .melt(id_vars="perfil", var_name="variable", value_name="promedio"))
        radar["variable"] = radar["variable"].map(lambda v: ETIQUETAS[v].split(" (")[0])
        fig = px.line_polar(radar, r="promedio", theta="variable", color="perfil", line_close=True,
                            color_discrete_map=COLOR_PERFIL, category_orders={"perfil": PERFILES},
                            hover_data={"promedio": ":.2f"},
                            labels={"promedio": "Promedio (0-1)", "perfil": "Perfil", "variable": "Variable"})
        fig.update_polars(bgcolor="rgba(0,0,0,0)",
                          radialaxis=dict(gridcolor="#3a3a3a", showticklabels=False),
                          angularaxis=dict(gridcolor="#3a3a3a"))
        st.plotly_chart(estilo(fig, "Cómo suena cada perfil (promedios de 0 a 1)", 460), width="stretch")

    st.subheader("Tabla de perfiles")
    tabla = (dff.groupby("perfil")
                .agg(canciones=("id", "count"),
                     popularidad=("popularity", "mean"),
                     energia=("energy", "mean"),
                     bailabilidad=("danceability", "mean"),
                     acustica=("acousticness", "mean"),
                     explicitas=("explicit", "mean"))
                .round(2).reset_index())
    tabla["% del total"] = (tabla["canciones"] / len(dff) * 100).round(1)
    tabla["explicitas"] = (tabla["explicitas"] * 100).round(1)
    # década donde más canciones tiene cada perfil
    decada_top = dff.groupby("perfil")["decada_txt"].agg(lambda s: s.mode().iloc[0])
    tabla["década dominante"] = tabla["perfil"].map(decada_top)
    tabla["cómo suena"] = tabla["perfil"].map(DESCRIPCION)
    tabla = tabla.rename(columns={"perfil": "Perfil", "canciones": "Canciones", "popularidad": "Popularidad",
                                  "energia": "Energía", "bailabilidad": "Bailabilidad",
                                  "acustica": "Acústica", "explicitas": "% explícitas"})
    st.dataframe(tabla, width="stretch", hide_index=True)

    st.subheader("Mira un perfil en detalle")
    perfil_det = st.selectbox("Elige un perfil", [p for p in PERFILES if p in tabla["Perfil"].values],
                              key="perfil_det")
    sub = dff[dff["perfil"] == perfil_det]
    d1, d2, d3 = st.columns(3)
    d1.metric("Canciones del perfil", f"{len(sub):,}".replace(",", "."), border=True)
    d2.metric("Año promedio", f"{sub['anio'].mean():.0f}", border=True)
    d3.metric("Popularidad promedio", f"{sub['popularity'].mean():.1f}", border=True)
    st.caption(DESCRIPCION[perfil_det])
    top = (sub.nlargest(10, "popularity")[["name", "artista_principal", "anio", "popularity"]]
              .rename(columns={"name": "Canción", "artista_principal": "Artista",
                               "anio": "Año", "popularity": "Popularidad"}))
    st.markdown("**Las 10 más populares de este perfil**")
    st.dataframe(top, width="stretch", hide_index=True)

# --- pestaña 3: coordenadas paralelas y sunburst ---
with tab3:
    st.subheader("Muchas variables a la vez")
    st.markdown("Cada línea es una canción y cada columna una variable. Si arrastras sobre una "
                "columna puedes seleccionar un rango y ver qué canciones pasan por ahí.")
    dims = ["danceability", "energy", "loudness", "acousticness", "valence", "tempo"]
    muestra_par = dff.sample(min(len(dff), 1500), random_state=42)
    fig = px.parallel_coordinates(muestra_par, dimensions=dims, color="anio",
                                  color_continuous_scale=ESCALA,
                                  labels={**{d: ETIQUETAS[d] for d in dims}, "anio": "Año"})
    fig.update_layout(margin=dict(t=90, b=40, l=70, r=50))
    st.plotly_chart(estilo(fig, "Canciones según varias variables, coloreadas por año", 460), width="stretch")
    st.caption(f"Dibujamos {len(muestra_par):,} canciones al azar para que se entienda.".replace(",", "."))

    st.subheader("Qué perfil domina en cada década")
    color_sb = st.selectbox("Colorear según", ["popularity", "energy", "danceability", "valence"],
                            key="color_sb", format_func=lambda v: ETIQUETAS[v])
    agg = (dff.groupby(["decada_txt", "perfil"])
              .agg(canciones=("id", "count"), popularity=("popularity", "mean"),
                   energy=("energy", "mean"), danceability=("danceability", "mean"),
                   valence=("valence", "mean"))
              .reset_index())
    # path define los niveles (década -> perfil) y values el tamaño de cada trozo
    fig = px.sunburst(agg, path=["decada_txt", "perfil"], values="canciones",
                      color=color_sb, color_continuous_scale=ESCALA,
                      hover_data={"popularity": ":.1f", "energy": ":.2f", "danceability": ":.2f"},
                      labels={"canciones": "Canciones", "popularity": "Popularidad",
                              "energy": "Energía", "danceability": "Bailabilidad",
                              "valence": "Positividad", "decada_txt": "Década", "perfil": "Perfil"})
    fig.update_layout(coloraxis_colorbar=dict(title=ETIQUETAS[color_sb]))
    st.plotly_chart(estilo(fig, "Década y perfil (el tamaño es la cantidad de canciones)", 560), width="stretch")

# ---------- hallazgos ----------

st.divider()
st.subheader("Qué encontramos")
h1, h2, h3 = st.columns(3)
with h1.container(border=True):
    st.markdown("**La música se volvió más fuerte y enérgica**")
    st.write("La acústica baja de ~0,9 a ~0,3 y la energía sube de ~0,3 a ~0,65, "
             "con un quiebre cerca de 1960.")
with h2.container(border=True):
    st.markdown("**Los perfiles cambiaron de peso**")
    st.write("Las canciones bailables pasan de ~10 % a ~53 % del catálogo, mientras las "
             "acústicas y tranquilas bajan a ~12 %.")
with h3.container(border=True):
    st.markdown("**Hay que leerlo con cuidado**")
    st.write("Las décadas antiguas tienen pocos registros, 2021 está incompleto y un 4,6 % "
             "son canciones habladas. Las explícitas pasan de 0,3 % a casi 24 %.")
st.caption("Cifras del análisis del Certamen 2 con el dataset completo; en el dashboard "
           "salen de una muestra y pueden variar un poco.")

# ---------- tabla de datos ----------

with st.expander("Ver los datos filtrados"):
    columnas = ["name", "artista_principal", "anio", "perfil", "popularity",
                "energy", "danceability", "acousticness", "valence", "tempo"]
    st.dataframe(dff[columnas].head(1000), width="stretch", hide_index=True)
    st.caption("Se muestran las primeras 1.000 filas.")

st.caption("Versión 3.0.0 · Datos: Spotify Dataset 1921-2020 (Kaggle), muestra de 40.000 canciones.")
