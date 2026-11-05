# BLOQUE 2 - ANÁLISIS 3: IMPACTO ARBITRAL
# ejec:  python -m streamlit run analisis_3.py


import pandas as pd
import plotly.express as px
import streamlit as st

# Leemos los Excel del Bloque 1
partidos = pd.read_excel("partidosWC26.xlsx")
eventos = pd.read_excel("eventosWC26.xlsx")

# Quitamos los espacios que puedan aparecer en los nombres de las rondas.
partidos["ronda"] = partidos["ronda"].str.strip()

st.title("Mundial 2026 - Análisis 3")
st.write("Impacto arbitral")

# Preparamos los datos que vamos a utilizar en ambos gráficos
# # Una tarjeta amarilla o roja cuenta como una tarjeta.
eventos["tarjeta"] = eventos["tipo_evento"].isin(["Yellow Card", "Red Card"]).astype(int)

# Índice de intervención arbitral, según los puntos del enunciado.
eventos["puntos"] = 0.0
eventos.loc[eventos["tipo_evento"] == "Yellow Card", "puntos"] = 1
eventos.loc[eventos["tipo_evento"] == "Red Card", "puntos"] = 3
eventos.loc[eventos["tipo_evento"].isin(["VAR Review", "Review VAR"]), "puntos"] = 1 #hay registros con ambas denominaciones, var review y review var
eventos.loc[eventos["tipo_evento"] == "Goal", "puntos"] = 0.2

# Sumamos las tarjetas y los puntos de cada partido.
resumen = eventos.groupby("index_partido")[["tarjeta", "puntos"]].sum().reset_index()
datos = partidos.merge(resumen, on="index_partido", how="left") #queremos conservar todos los partidos, incluso si alguno no tuviera eventos registrados.

# Si un partido no tiene eventos de los tipos indicados, se considera 0.
datos["tarjeta"] = datos["tarjeta"].fillna(0).astype(int)
datos["puntos"] = datos["puntos"].fillna(0).round(2)


# 1. DIAGRAMA DE CAJA
st.header("1. Tarjetas por partido según la ronda")

orden_rondas = ["Group Stage", "Round of 32", "Round of 16",
                "Quarter-finals", "Semi-finals", "Third-place match", "Final"]

fig1 = px.box(
    datos,
    x="ronda",
    y="tarjeta",
    points="all", #puntos individuales de cada partido
    hover_data=["index_partido", "seleccion_local", "seleccion_visitante"],
    category_orders={"ronda": orden_rondas},
    labels={"ronda": "Ronda", "tarjeta": "Tarjetas por partido"}
)
st.plotly_chart(fig1)

st.write("Cada punto representa un partido, pasando el ratón se ve qué selecciones jugaron.")

# La media ayuda a comparar rondas con diferente número de partidos.
media_tarjetas = datos.groupby("ronda")["tarjeta"].mean().round(2)
st.write("Media de tarjetas por partido en cada ronda:")
st.write(media_tarjetas)


# 2. ÍNDICE DE INTERVENCIÓN ARBITRAL
st.header("2. Índice de intervención arbitral")

#filtros
ronda_elegida = st.selectbox("Filtrar por ronda", ["Todas"] + sorted(datos["ronda"].unique()))
selecciones = datos["seleccion_local"].tolist() + datos["seleccion_visitante"].tolist()
selecciones = sorted(set(selecciones))
seleccion_elegida = st.selectbox("Filtrar por selección", ["Todas"] + selecciones)

# No asignamos un nombre inventado al partido que no tiene árbitro registrado.
filtrados = datos.dropna(subset=["arbitro_partido"]).copy() #Elimina los partidos que no tienen un árbitro identificado

if ronda_elegida != "Todas":
    filtrados = filtrados[filtrados["ronda"] == ronda_elegida]

if seleccion_elegida != "Todas":
    filtrados = filtrados[(filtrados["seleccion_local"] == seleccion_elegida) |
                          (filtrados["seleccion_visitante"] == seleccion_elegida)]

if len(filtrados) > 0:
    # Media del índice de los partidos arbitrados por cada árbitro
    medias = filtrados.groupby("arbitro_partido")["puntos"].mean().reset_index()

    # Puntos: un punto por partido y otro para la media del árbitro.
    fig2 = px.scatter(
        filtrados,
        x="puntos",
        y="arbitro_partido",
        hover_data=["index_partido", "ronda", "seleccion_local", "seleccion_visitante"],
        labels={"puntos": "Índice de intervención", "arbitro_partido": "Árbitro"}
    )
    fig2.add_scatter(
        x=medias["puntos"],
        y=medias["arbitro_partido"],
        mode="markers",
        name="Media",
        marker={"color": "red", "size": 10}
    )
    
    st.plotly_chart(fig2)

    # Árbitros con el menor y mayor índice medio en los partidos seleccionados.
    ranking = filtrados.groupby("arbitro_partido")["puntos"].mean()
    st.write("Menor índice medio:", ranking.idxmin(), "-", round(ranking.min(), 2))
    st.write("Mayor índice medio:", ranking.idxmax(), "-", round(ranking.max(), 2))
else:
    st.write("No hay partidos con árbitro registrado para esos filtros.")

st.write("Este índice sirve para comparar la intervención de los árbitros en los partidos. "
         "Para calcularlo hemos tenido en cuenta las tarjetas, los goles y las revisiones VAR. "
         "Un índice más alto indica que se han registrado más de estos eventos, "
         "pero no significa necesariamente que el árbitro haya sido más estricto.")