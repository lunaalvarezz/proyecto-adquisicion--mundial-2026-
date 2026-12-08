# BLOQUE 2 ANALISIS 2
# ejec:  python -m streamlit run analisis_2.py

import pandas as pd
import plotly.express as px
import streamlit as st

# DATOS DEL BLOQUE 1
jugadores = pd.read_excel("jugadoresWC2026.xlsx")

st.title("Mundial 2026 - Análisis 2")
st.write("Rendimiento de jugadores clave")
st.write("El valor de mercado está expresado en millones.")


# 1. GRAFICO DE DISPERSION
st.header("1. Valor de mercado y calificación media")

# El enunciado pide jugadores que hayan disputado al menos 180 minutos.
seleccion = st.selectbox("Filtrar por selección", ["Todas"] + sorted(jugadores["seleccion_nacional"].unique()))
partidos = st.selectbox("Filtrar por partidos jugados", ["Todos"] + sorted(jugadores["partidos_jugados"].unique()))
posicion = st.selectbox("Filtrar por posición", ["Todas"] + sorted(jugadores["posicion"].unique()))

filtrados = jugadores[jugadores["minutos_jugados"] >= 180].copy() #jugadores almenos 180 min

if seleccion != "Todas":
    filtrados = filtrados[filtrados["seleccion_nacional"] == seleccion]
if partidos != "Todos":
    filtrados = filtrados[filtrados["partidos_jugados"] == partidos]
if posicion != "Todas":
    filtrados = filtrados[filtrados["posicion"] == posicion]

if len(filtrados) > 0:
    fig1 = px.scatter(
        filtrados,
        x="valor_mercado",
        y="calificacion_media",
        color="posicion",
        hover_name="nombre_jugador",
        hover_data=["seleccion_nacional", "partidos_jugados"],
        labels={"valor_mercado": "Valor de mercado (M€)",
                "calificacion_media": "Calificación media",
                "posicion": "Posición"}
    )
    st.plotly_chart(fig1)

    # Correlación entre el valor de mercado y la calificación;
    correlacion = filtrados["valor_mercado"].corr(filtrados["calificacion_media"])
    if pd.notna(correlacion): #comprueba que la corr sea un número válido
        st.write("Correlación entre ambas variables:", round(correlacion, 2))
    else:
        st.write("No se puede calcular la correlación con estos filtros.")
else:
    st.write("No hay jugadores para esos filtros.")

st.write("El gráfico permite ver si los jugadores más valorados han obtenido mejores calificaciones durante el Mundial.")


# 2. TOP 15 DE JUGADORES SEGUN SU RENDIMIENTO
st.header("2. Top 15 de jugadores")

# Clasificamos el valor de mercado entre todos los jugadores del excel
jugadores["ranking_mercado"] = jugadores["valor_mercado"].rank(ascending=False, method="min").astype(int) #rank: asigna pos. a cada jugador, method: si dos jug empatan, ambos tienen el mismo puesto

# No se puede dividir entre 0 así q usamos solo jugadores con minutos jugados
activos = jugadores[jugadores["minutos_jugados"] > 0].copy()
minutos = activos["minutos_jugados"]

# Metricas por minuto 
activos["goles_min"] = activos["goles"] / minutos
activos["goles_asistencias_min"] = (activos["goles"] + activos["asistencias"]) / minutos
activos["asistencias_min"] = activos["asistencias"] / minutos
activos["goles_concedidos_min"] = activos["goles_concedidos"] / minutos
activos["amarillas_min"] = activos["tarjetas_amarillas"] / minutos
activos["rojas_min"] = activos["tarjetas_rojas"] / minutos

# Indice propuesto: premiamos goles y asistencias y penalizamos goles encajados y tarjetas. Multiplicamos x90 para que se lea mejor (equiv a 90 min de juego)
# Goles concedidos solo se registra en porteros: los demás no reciben penalización
activos["indice_agregado"] = 90 * (
    2 * activos["goles_min"]
    + activos["goles_asistencias_min"]
    + activos["asistencias_min"]
    - activos["goles_concedidos_min"].fillna(0) #sustituimos nulos por cero
    - 0.5 * activos["amarillas_min"]
    - 2 * activos["rojas_min"]
)

columna = "indice_agregado"

# Aplicamos un mínimo de 180 minutos para evitar resultados poco representativos.
top15 = activos[activos["minutos_jugados"] >= 180].sort_values(columna, ascending=False).head(15).copy()

# Mostramos el puesto de mercado junto al nombre del jugador.
top15["jugador_ranking"] = (top15["nombre_jugador"] + " (mercado: "
                            + top15["ranking_mercado"].astype(str) + "º)")

fig2 = px.bar(
    top15,
    x=columna,
    y="jugador_ranking",
    orientation="h",
    hover_data=["seleccion_nacional", "valor_mercado", "minutos_jugados"],
    labels={columna: "Índice agregado", "jugador_ranking": "Jugador y puesto en valor de mercado"}
)
fig2.update_layout(yaxis={"categoryorder": "total ascending"}) #esto nos sirve para ordenarlos del primero al último
st.plotly_chart(fig2)

# ¿Coinciden los 15 mejores de rendimiento con los 15 más valiosos?
coinciden = len(top15[top15["ranking_mercado"] <= 15])
st.write("Jugadores del Top 15 de rendimiento que también están en el Top 15 de valor de mercado:", coinciden)
st.write("Para calcular el índice de rendimiento hemos tenido en cuenta los goles y las asistencias, "
         "que suman puntos, y las tarjetas y los goles encajados, que restan. "
         "Hemos dado más importancia a los goles y a las tarjetas rojas. "
         "Este índice es orientativo, ya que no refleja todos los aspectos del juego.")


# 3. GRAFICO DE BURBUJAS
st.header("3. Minutos, calificación y valor de mercado")

seleccion_burbujas = st.selectbox("Selección (burbujas)", ["Todas"] + sorted(jugadores["seleccion_nacional"].unique()))
posicion_burbujas = st.selectbox("Posición (burbujas)", ["Todas"] + sorted(jugadores["posicion"].unique()))

burbujas = activos.copy()

if seleccion_burbujas != "Todas":
    burbujas = burbujas[burbujas["seleccion_nacional"] == seleccion_burbujas]
if posicion_burbujas != "Todas":
    burbujas = burbujas[burbujas["posicion"] == posicion_burbujas]

# Un color para jugadores que marcaron y otro para los que no marcaron.
burbujas["marco_gol"] = "No marcó"
burbujas.loc[burbujas["goles"] > 0, "marco_gol"] = "Marcó gol"

if len(burbujas) > 0:
    fig3 = px.scatter(
        burbujas,
        x="minutos_jugados",
        y="calificacion_media",
        size="valor_mercado",
        color="marco_gol",
        hover_name="nombre_jugador",
        hover_data=["seleccion_nacional", "posicion", "goles"],
        labels={"minutos_jugados": "Minutos jugados",
                "calificacion_media": "Calificación media",
                "marco_gol": "Goles"}
    )
    st.plotly_chart(fig3)
else:
    st.write("No hay jugadores para esos filtros.")

st.write("El tamaño de cada burbuja indica el valor de mercado. Un jugador con valor alto y "
         "calificación baja podría haber rendido por debajo de lo esperado; uno con valor menor y "
         "calificación alta podría haber destacado. Hay que tener en cuenta también su posición y minutos.")
