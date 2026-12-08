# BLOQUE 2 ANALISIS 1
#python -m streamlit run todos_analisis.py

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



# BLOQUE 2 ANALISIS 2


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



# BLOQUE 2 - ANÁLISIS 3: IMPACTO ARBITRAL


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
ronda_elegida_3 = st.selectbox("Filtrar por ronda", ["Todas"] + sorted(datos["ronda"].unique()), key = "ronda_3")
selecciones = datos["seleccion_local"].tolist() + datos["seleccion_visitante"].tolist()
selecciones = sorted(set(selecciones))
seleccion_elegida_3 = st.selectbox("Filtrar por selección", ["Todas"] + selecciones,key = "seleccion_3" )

# No asignamos un nombre inventado al partido que no tiene árbitro registrado.
filtrados = datos.dropna(subset=["arbitro_partido"]).copy() #Elimina los partidos que no tienen un árbitro identificado

if ronda_elegida_3 != "Todas":
    filtrados = filtrados[filtrados["ronda"] == ronda_elegida_3]

if seleccion_elegida_3 != "Todas":
    filtrados = filtrados[(filtrados["seleccion_local"] == seleccion_elegida_3) |
                          (filtrados["seleccion_visitante"] == seleccion_elegida_3)]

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
