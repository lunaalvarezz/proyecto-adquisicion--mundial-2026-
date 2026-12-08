# BLOQUE 2 

import pandas as pd
import plotly.express as px
import streamlit as st

#excel del bloque 1
partidos = pd.read_excel("partidosWC26.xlsx")
eventos = pd.read_excel("eventosWC26.xlsx")

# Unificamos los nombres de los eventos para los gráficos, que tengan las mismas columnas
eventos["tipo_evento"] = eventos["tipo_evento"].replace({
    "Goal": "Gol",
    "Assist": "Asistencia",
    "Yellow Card": "Tarjeta amarilla",
    "Red Card": "Tarjeta roja",
    "VAR Review": "Revisión VAR",
    "Review VAR": "Revisión VAR",
    "Penalty Shootout Goal": "Penalti marcado (tanda)",
    "Penalty Shootout Miss": "Penalti fallado (tanda)"
})

partidos["ronda"] = partidos["ronda"].str.strip()

# Añadimos a cada evento la ronda y si el partido tuvo prórroga
datos = pd.merge(eventos, partidos[["index_partido", "ronda", "prorroga"]],
                 on="index_partido")

st.title("Mundial 2026 - Análisis 1")
st.write("Ventanas de partidos")



# GRÁFICO DE BARRAS: EVENTOS DE UN PARTIDO

st.header("1. Eventos de un partido")


# Seleccionamos el partido
numero = st.selectbox("Elige un partido", partidos["index_partido"])

# Filtramos los eventos del partido seleccionado
eventos_partido = eventos[eventos["index_partido"] == numero].copy()

# Cada fila corresponde a un evento
eventos_partido["cantidad"] = 1

if len(eventos_partido) > 0:
    fig1 = px.bar(
        eventos_partido,
        x="minuto_evento",
        y="cantidad",
        color="tipo_evento",
        hover_name="nombre_jugador",
        hover_data=["seleccion_evento", "minuto_evento"],
        labels={"minuto_evento": "Minuto",
                "cantidad": "Número de eventos",
                "tipo_evento": "Tipo de evento"}
    )
    #ahora para verlo en la web;
    st.plotly_chart(fig1, use_container_width=True) #use container para q el gráfico ocupe todo el ancho disponible
    st.write("Este gráfico muestra los eventos ocurridos durante el partido seleccionado, indicando el minuto en el que sucedieron y diferenciándolos por tipo de evento mediante colores. Al pasar el cursor sobre las barras, se puede consultar el jugador asociado a cada evento.")
else:
    st.write("Este partido no tiene eventos registrados.")


# 3. MAPA DE CALOR

st.header("2. Mapa de calor")

ronda_elegida = st.selectbox("Filtrar por ronda", ["Todas"] + sorted(partidos["ronda"].unique()))
tipo_elegido = st.selectbox("Filtrar por evento", ["Todos"] + sorted(eventos["tipo_evento"].unique()))

filtrados = datos.copy()
if ronda_elegida != "Todas":
    filtrados = filtrados[filtrados["ronda"] == ronda_elegida]
if tipo_elegido != "Todos":
    filtrados = filtrados[filtrados["tipo_evento"] == tipo_elegido]

# Creamos tramos de 10 minutos: 1-10, 11-20, 21-30, etc.
filtrados["inicio"] = ((filtrados["minuto_evento"] - 1) // 10 * 10 + 1).astype(int)
filtrados["intervalo"] = (filtrados["inicio"].astype(str) + "-"
                         + (filtrados["inicio"] + 9).astype(str))
filtrados.loc[filtrados["minuto_evento"] == 121, "intervalo"] = "Tanda" #identifica x separado los penaltis (despues del min 121)
#ordenamos los intervalos
orden = ["1-10", "11-20", "21-30", "31-40",
         "41-50", "51-60", "61-70", "71-80",
         "81-90", "91-100", "101-110", "111-120",
         "Tanda"]

if len(filtrados) > 0:
    # Plotly cuenta cuántos eventos hay de cada tipo en cada intervalo.
    fig2 = px.density_heatmap(filtrados, x="intervalo", y="tipo_evento",
                              category_orders={"intervalo": orden},
                              color_continuous_scale="YlOrRd", #ponemos una escala de colores para disntinguir mejor (+ eventos en una casilla = color + intenso)
                              labels={"intervalo": "Minutos", "tipo_evento": "Evento"},
                              title="Distribución de eventos durante los partidos")
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.write("No hay eventos para esos filtros.")

# Respuestas a las preguntas del enunciado usando todos los partidos.
# No contamos los penaltis de las tandas como goles durante el juego.
goles = datos[datos["tipo_evento"] == "Gol"].copy()
goles["inicio"] = ((goles["minuto_evento"] - 1) // 10 * 10 + 1).astype(int)
conteo = goles.groupby("inicio").size()
tramo = conteo.idxmax()

primera = datos[(datos["minuto_evento"] >= 1) & (datos["minuto_evento"] <= 45)] #primera mitad del partido
segunda = datos[(datos["minuto_evento"] > 45) & (datos["minuto_evento"] <= 90)] #segunda mitad
extra = datos[(datos["prorroga"] == True) &
              (datos["minuto_evento"] > 90) & (datos["minuto_evento"] <= 120)] #prorroga

st.write("**Conclusiones (todos los partidos):**")
st.write("Tramo con más goles:", str(tramo) + "-" + str(tramo+9),
         "con", conteo.max(), "goles.")
st.write("Eventos en minutos 1-45:", len(primera),
         "| Eventos en minutos 46-90:", len(segunda))
st.write("Eventos entre los minutos 91 y 120 de partidos con prórroga:", len(extra))
st.caption("La comparación entre partes excluye los minutos posteriores al 90. "
           "Los minutos 91-120 en partidos con prórroga pueden incluir descuento; "
           "el Excel no permite distinguirlo con mucha precision.")


# 4. GRÁFICOS CIRCULARES

st.header("3. Eventos a favor y en contra de una selección")

selecciones = partidos["seleccion_local"].tolist() + partidos["seleccion_visitante"].tolist()
selecciones = sorted(set(selecciones))

seleccion = st.selectbox("Elige una selección", selecciones)

# Buscamos todos los partidos que disputó esa selección.
partidos_equipo = partidos[(partidos["seleccion_local"] == seleccion) |
                           (partidos["seleccion_visitante"] == seleccion)]
#nos quedamos con todos los eventos de los partidos que jugó España, incluidos los de sus rivales
eventos_equipo = eventos[eventos["index_partido"].isin(partidos_equipo["index_partido"])] 

propios = eventos_equipo[eventos_equipo["seleccion_evento"] == seleccion]
rivales = eventos_equipo[eventos_equipo["seleccion_evento"] != seleccion]

# Goles, asistencias y penaltis marcados favorecen al equipo que los logra.
positivos = ["Gol", "Asistencia", "Penalti marcado (tanda)"]
# Las tarjetas y los penaltis fallados perjudican al equipo que los recibe.
negativos = ["Tarjeta amarilla", "Tarjeta roja", "Penalti fallado (tanda)"]

favor = pd.concat([propios[propios["tipo_evento"].isin(positivos)], #goles, asist. y penaltis de nuestra selección.
                   rivales[rivales["tipo_evento"].isin(negativos)]]) #tarjetas y penaltis fallados del rival.
contra = pd.concat([propios[propios["tipo_evento"].isin(negativos)],  #ahora lo contrario
                    rivales[rivales["tipo_evento"].isin(positivos)]])

# Groupby para contar cuántos eventos de cada tipo hay.
tabla_favor = favor.groupby("tipo_evento").size().reset_index(name="cantidad")
tabla_contra = contra.groupby("tipo_evento").size().reset_index(name="cantidad")

if len(tabla_favor) > 0:
    fig3a = px.pie(tabla_favor, names="tipo_evento", values="cantidad",
                   title="Eventos a favor - " + seleccion)
    fig3a.update_traces(textinfo="label+value") #sirve para indicar info queremos que paarezca escrita directamente
    st.plotly_chart(fig3a, use_container_width=True)
else:
    st.write("No hay eventos a favor registrados.")

if len(tabla_contra) > 0:
    fig3b = px.pie(tabla_contra, names="tipo_evento", values="cantidad",
                   title="Eventos en contra - " + seleccion)
    fig3b.update_traces(textinfo="label+value")
    st.plotly_chart(fig3b, use_container_width=True)
else:
    st.write("No hay eventos en contra registrados.")

st.caption("Criterio: los goles y asistencias propios son a favor; las tarjetas "
           "propias son en contra, y al revés para el rival. Las revisiones VAR "
           "no se clasifican porque no sabemos a quién favorecieron.")
