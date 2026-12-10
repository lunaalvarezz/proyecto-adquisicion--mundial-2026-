import pandas as pd
import requests
import plotly.express as px
import streamlit as st
import time
import os

from getpass import getpass

#PARA EJECUTAR_ python -m streamlit run bloque_4.py

# cargamos los datos del bloque 1

partidos = pd.read_excel("partidosWC26.xlsx")


# config de la API

# si ya hemos descargado los datos de la API (csv) no hace falta el token ni volver a llamar
hay_cache = os.path.exists("jugadores_api.csv") and os.path.exists("jugadores_ligas.csv")

token = ""
if not hay_cache:
    token = getpass("token de la api;") #este es mi api token, uso getpass para no dejarlo en el codigo. Lo pide en terminal y por seguridad no muestra nada

url = "https://api.football-data.org/v4/"

headers = {"X-Auth-Token": token}

# Obtener las selecciones del Mundial 2026
print("--- EJERCICIO 3: Fechas de nacimiento ---")
if hay_cache:
    jugadores_api = pd.read_csv("jugadores_api.csv")
else:
    r = requests.get(
        url + "competitions/WC/teams",
        headers=headers,
        params={"season": 2026}
    )

    r.raise_for_status()

    datos = r.json()

    # aptd 3;  Fechas de nacimiento

    lista_jugadores = []

    for equipo in datos["teams"]:
        for jugador in equipo["squad"]:
            lista_jugadores.append({
                "id_jugador": jugador["id"],
                "nombre_jugador": jugador["name"],
                "seleccion_nacional": equipo["name"],
                "fecha_nacimiento": jugador["dateOfBirth"]
            })

    jugadores_api = pd.DataFrame(lista_jugadores)
    jugadores_api.to_csv("jugadores_api.csv", index=False) # lo guardamos para no repetir la llamada

#GRÁFICO FECHAS NACIMIENTO;


jugadores_api["fecha_nacimiento"] = pd.to_datetime(
    jugadores_api["fecha_nacimiento"], errors="coerce"
)

# Extraemos el mes de nacimiento y contamos jugadores
jugadores_api["mes_nacimiento"] = jugadores_api["fecha_nacimiento"].dt.month
nacimientos = jugadores_api.groupby("mes_nacimiento").size()
# DF
nacimientos = nacimientos.reset_index(name="numero_jugadores")

fig = px.bar(
    nacimientos,
    x="mes_nacimiento",
    y="numero_jugadores",
    title="Distribución de nacimientos de los jugadores del Mundial 2026",
    labels={
        "mes_nacimiento": "Mes de nacimiento",
        "numero_jugadores": "Número de jugadores"
    }
)

fig.update_xaxes(
    tickmode="array",
    tickvals=list(range(1, 13)),
    ticktext=["Ene", "Feb", "Mar", "Abr", "May", "Jun",
              "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
)

#esto es opcional solo para que se pueda visualizar mejor el gráfico;
fig.update_traces(
    marker_color="#4472C4",
    text=nacimientos["numero_jugadores"],
    textposition="outside"
)

fig.update_layout(
    template="plotly_white",
    yaxis_range=[0, 140]
)

st.plotly_chart(fig)

# Comparamos los nacimientos por semestre
primer_semestre = jugadores_api["mes_nacimiento"].between(1, 6).sum()
segundo_semestre = jugadores_api["mes_nacimiento"].between(7, 12).sum()

total = primer_semestre + segundo_semestre

print("Primer semestre:", primer_semestre)
print("Segundo semestre:", segundo_semestre)

print("Porcentaje primer semestre:", round(primer_semestre / total * 100, 2))
print("Porcentaje segundo semestre:", round(segundo_semestre / total * 100, 2))


#CONCLUSIONES EJERCICIO 3;

    # * Febrero y junio son los meses con más nacimientos, mientras que noviembre es el que menos.
    # * Hay más jugadores nacidos en el primer semestre del año.
    # * Los resultados nos podrian sugerir que nacer a principios de año podría suponer una ventaja deportiva, aunque no permiten demostrarlo.
    


# EJERCICIO 4: Cinco grandes ligas

print("-- EJERCICIO 4: Cinco grandes ligas ---")

ligas = {
    "PL": "Premier League",
    "PD": "La Liga",
    "BL1": "Bundesliga",
    "SA": "Serie A",
    "FL1": "Ligue 1"
}

if hay_cache:
    jugadores_ligas = pd.read_csv("jugadores_ligas.csv")
else:
    lista_ligas = []

    # Recorremos las cinco ligas
    for codigo, nombre_liga in ligas.items():

        r = requests.get(
            url + f"competitions/{codigo}/teams",
            headers=headers,
            params={"season": 2025}
        )

        r.raise_for_status()
        datos_liga = r.json()

        # Recorremos los equipos y sus jugadores
        for equipo in datos_liga["teams"]:
            for jugador in equipo["squad"]:
                lista_ligas.append({
                    "id_jugador": jugador["id"],
                    "nombre_jugador": jugador["name"],
                    "club": equipo["name"],
                    "liga": nombre_liga
                })

        print(nombre_liga, "extraída correctamente")

        time.sleep(7)

    jugadores_ligas = pd.DataFrame(lista_ligas)
    jugadores_ligas.to_csv("jugadores_ligas.csv", index=False) # lo guardamos para no repetir las llamadas

# Comprobamos si hay jugadores duplicados
# Usamos id_jugador en vez de nombre_jugador para identificar de forma única a cada jugador y evitar posibles diferencias en los nombres.
print("IDs duplicados en el Mundial:",
      jugadores_api["id_jugador"].duplicated().sum())

print("IDs duplicados en las ligas:",
      jugadores_ligas["id_jugador"].duplicated().sum())

# si un jugador sale en dos equipos de ligas nos quedamos con uno, si no el merge de abajo da error
jugadores_ligas = jugadores_ligas.drop_duplicates(subset="id_jugador")

# Comprobamos cuántos jugadores del Mundial aparecen en las cinco grandes ligas

en_grandes_ligas = jugadores_api["id_jugador"].isin(
    jugadores_ligas["id_jugador"]
)

print("Jugadores en grandes ligas:", en_grandes_ligas.sum())

print("Jugadores no encontrados en grandes ligas:",
      len(jugadores_api) - en_grandes_ligas.sum())

# añadimos la liga de cada jugador del Mundial
jugadores_mundial = jugadores_api.merge(
    jugadores_ligas[["id_jugador", "liga"]],
    on="id_jugador",
    how="left",
    validate="one_to_one" #para ver si hay duplicados incompatibles con el cruce
)

# Comprobamos la distribución de jugadores por liga
print(jugadores_mundial["liga"].value_counts(dropna=False))
# Clasificamos los jugadores no encontrados
jugadores_mundial["liga"] = jugadores_mundial["liga"].fillna(
    "Otras //no identificadas"
)

# Contamos los jugadores de cada liga
distribucion_ligas = jugadores_mundial["liga"].value_counts()
distribucion_ligas = distribucion_ligas.reset_index(name="numero_jugadores")

# GRÁFICO 1: Distribución de jugadores por liga

fig2 = px.bar(
    distribucion_ligas,
    x="liga",
    y="numero_jugadores",
    title="Representación de las ligas en el Mundial 2026",
    labels={
        "liga": "Liga",
        "numero_jugadores": "Número de jugadores"
    },
    text="numero_jugadores"
)

# Para que quede mas atractivo visualmente;
fig2.update_traces(
    marker_color="#F4A6C1",
    textposition="outside"
)

fig2.update_layout(template="plotly_white")

st.plotly_chart(fig2)

# GRÁFICO 2; distribución de ligas por selección

ligas_seleccion = jugadores_mundial.groupby(
    ["seleccion_nacional", "liga"]
).size().reset_index(name="numero_jugadores")

fig3 = px.bar(
    ligas_seleccion,
    x="seleccion_nacional",
    y="numero_jugadores",
    color="liga", #para la visualización, asignamos un color diferente a cada liga
    title="Distribución de jugadores por liga y selección",
    labels={
        "seleccion_nacional": "Selección nacional",
        "numero_jugadores": "Número de jugadores",
        "liga": "Liga"
    },
    barmode="stack", #así apilamos las barras
    color_discrete_sequence=[ #para elegir la paleta de colores
        "#F4A6C1",
        "#C85A85",
        "#A78BDA",
        "#91B5E5",
        "#8CC9B5",
        "#D3D3D3"
    ]
)

fig3.update_layout(template="plotly_white")

st.plotly_chart(fig3)

# gráfico 3: Comparación entre Mundiales

comparacion = pd.DataFrame({
    "mundial": ["2018", "2022", "2026"],
    "jugadores_totales": [736, 831, len(jugadores_api)],
    "grandes_ligas": [385, 417, en_grandes_ligas.sum()]})

# Calculamos el % de jugadores en grandes ligas
comparacion["porcentaje"] = (
    comparacion["grandes_ligas"] /
    comparacion["jugadores_totales"] * 100
).round(2)

fig4 = px.bar(
    comparacion,
    x="mundial",
    y="porcentaje",
    title="Representación de las cinco grandes ligas por Mundial",
    labels={
        "mundial": "Mundial",
        "porcentaje": "Porcentaje de jugadores (%)"
    },
    text="porcentaje"
)

fig4.update_traces(
    marker_color="#F4A6C1",
    textposition="outside",
    texttemplate="%{text}%"
)

fig4.update_layout(
    template="plotly_white",
    yaxis_range=[0, 60]
)

st.plotly_chart(fig4)

#CONCLUSIONES EJERCICIO 4;

    # * La Premier League es la liga más representada (159 jugadores), seguida de la Bundesliga (102). La Liga, Ligue 1 y Serie A quedan por detrás.
    # * En total 485 de los 1249 jugadores (38,8%) juegan en las cinco grandes ligas.
    # * En 2018 era el 52,3% (385/736) y en 2022 el 50,2% (417/831), así que el porcentaje ha bajado bastante. Una explicación posible es que, al ampliarse a 48 selecciones, entran más selecciones cuyos jugadores juegan en ligas fuera de Europa.
    # * Hay que tener en cuenta que los datos de la API son las plantillas actuales de los clubes, por lo que pueden no coincidir con las de junio-julio.


# EJERCICIO 5: Documentación de OpenStreetMap

# Documentación: https://nominatim.org/release-docs/latest/api/Search/
# Vamos a usar Nominatim para obtener las coordenadas de los estadios. Realizamos peticiones GET con los parámetros q (nombre del estadio),
# format (JSON) y limit (número de resultados). De la respuesta extraemos lat (latitud) y lon (longitud).
# No requiere token y permite como máximo una petición por segundo. Guardamos los resultados para evitar repetir consultas.

url_osm = "https://nominatim.openstreetmap.org/search"

headers_osm = {
    "User-Agent": "ProyectoMundial2026-IMAT-ICAI"
}

# ejercicio 6: Coordenadas geográficas de los estadios
print("--- EJERCICIO 6: Coordenadas de los estadios ---")

estadios = partidos[["estadio", "ciudad_partido", "pais_partido"]]

estadios = estadios.drop_duplicates().reset_index(drop=True)
# Como en nuestro Excel los nombres reales de los estadios aparecen entre parentesis, los limpiamos;

# extraemos el nombre real del estadio
estadios["nombre_busqueda"] = estadios["estadio"].str.extract(r"\((.*?)\)")

# si algun estadio no lleva parentesis nos quedamos con el nombre entero
estadios["nombre_busqueda"] = estadios["nombre_busqueda"].fillna(estadios["estadio"])

# Obtenemos las coordenadas de cada estadio

if os.path.exists("estadiosWC26.xlsx"): # para que no se nos cree más veces despues de ejecutarlo

    estadios = pd.read_excel("estadiosWC26.xlsx")

else:

    latitudes = []
    longitudes = []
    ubicaciones = []

    for i in range(len(estadios)):

        busqueda = estadios.iloc[i]["nombre_busqueda"] + ", " + estadios.iloc[i]["ciudad_partido"]
        r = requests.get(
            url_osm,
            headers=headers_osm,
            params={
                "q": busqueda,
                "format": "json",
                "limit": 1,
                "countrycodes": "us,mx,ca" # sólo eeuu, mex y canada
            },
            timeout=30
        )

        r.raise_for_status()
        datos_osm = r.json()

        if len(datos_osm) > 0:
            latitudes.append(float(datos_osm[0]["lat"]))
            longitudes.append(float(datos_osm[0]["lon"]))
            ubicaciones.append(datos_osm[0]["display_name"])
        else:
            latitudes.append(None)
            longitudes.append(None)
            ubicaciones.append(None)

        time.sleep(1.2) # respeto el limite de peticiones de la API

    estadios["latitud"] = latitudes
    estadios["longitud"] = longitudes
    estadios["ubicacion_api"] = ubicaciones

    # guardamos las coordenadas obtenidas
    estadios.to_excel("estadiosWC26.xlsx", index=False)

print(estadios[["nombre_busqueda", "latitud", "longitud"]].to_string(index=False))
print(estadios[["latitud", "longitud"]].isna().sum())


# EJERCICIO 7: Dashboard

# Añadimos las coordenadas a los partidos
partidos_mapa = partidos.merge(
    estadios[["estadio", "latitud", "longitud"]],
    on="estadio",
    how="left")

# goles totales de cada partido
partidos_mapa["goles_totales"] = (
    partidos_mapa["marcador_local"] +
    partidos_mapa["marcador_visitante"])

# config. del dashboard
st.title("Estadios del Mundial 2026")

rondas = ["Todas"] + list(partidos_mapa["ronda"].unique())
ronda_elegida = st.selectbox("Selecciona una ronda", rondas)

# Filtramos partidos según ronda seleccionada
if ronda_elegida == "Todas":
    partidos_filtrados = partidos_mapa.copy()
else:
    partidos_filtrados = partidos_mapa[
        partidos_mapa["ronda"] == ronda_elegida
    ]

# Calculamos el número de partidos y goles de cada estadio
resumen_estadios = partidos_filtrados.groupby(
    ["estadio", "latitud", "longitud"]).agg(
    numero_partidos=("estadio", "count"),
    numero_goles=("goles_totales", "sum")).reset_index()

# creamos mapa de los estadios con scatter (mapa puntos)
fig5 = px.scatter_map(
    resumen_estadios,
    lat="latitud",
    lon="longitud",
    size="numero_partidos",
    color="numero_goles",
    hover_name="estadio", #al pasar el ratón por encima, veremos el nombre
    color_continuous_scale=["#FFC0CB", "#D63384", "#800040"],
    size_max=35,
    zoom=2.8,
    center={"lat": 38, "lon": -98},
    map_style="carto-positron",
    labels={
        "numero_partidos": "Partidos disputados",
        "numero_goles": "Goles marcados"
    }
)

fig5.update_layout(height=600)

st.plotly_chart(fig5)

# El token solo lo pide la primera vez (se crean los csv); las siguientes ya no hace falta.

#PARA EJECUTAR: python -m streamlit run bloque_4.py