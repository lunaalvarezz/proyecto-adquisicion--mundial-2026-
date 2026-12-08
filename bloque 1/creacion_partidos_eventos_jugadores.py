import pandas as pd 
from sklearn.linear_model import LinearRegression
import re 
#LUNA ÁLVAREZ Y LUCIA CIVIDANES 

#PASO 1: IMPORTAMOS TODOS LOS VSC Y HACEMOS UNA EXPLORACION INICIAL DE ELLOS

df_worldcup_venues= pd.read_csv("worldcup_venues.csv", sep =";")
df_tournament_stages= pd.read_csv("tournament_stages.csv", sep =",")
df_matches_mundial2026= pd.read_csv("matches_mundial2026.csv", sep =";")
#df_matches_mundial202= pd.read_csv("matches_mundial202.csv", sep =";")
df_2026player_stats= pd.read_csv("2026player_stats.csv", sep =";")
df_2026squads_and_players= pd.read_csv("2026squads_and_players.csv", sep =";")
df_index_referees= pd.read_csv("index_referees.csv", sep =";")
df_2026nationalteams= pd.read_csv("2026nationalteams.csv", sep =",")
df_2026match_register= pd.read_csv("2026match_register.csv", sep =";")
df_2026match_lineups= pd.read_csv("2026match_lineups.csv", sep =";")
df_2001eurocopa_fem_stats= pd.read_csv("2001eurocopa_fem_stats.csv", sep =",")

"""creamos una estructura que nos permita explorar todos los datasets a al avez """

datasets = {
    "worldcup_venues": df_worldcup_venues,
    "tournament_stages": df_tournament_stages,
    "matches_mundial2026": df_matches_mundial2026,
    #"matches_mundial202": df_matches_mundial202,
    "player_stats": df_2026player_stats,
    "squads_and_players": df_2026squads_and_players,
    "index_referees": df_index_referees,
    "nationalteams": df_2026nationalteams,
    "match_register": df_2026match_register,
    "match_lineups": df_2026match_lineups,
    "eurocopa_fem_stats": df_2001eurocopa_fem_stats
}
def informacion_datasets():
    for nombre, df in datasets.items():
        print("*****************************************************")
        print(nombre)
        print("*****************************************************")
        print(df.shape)
        print(df.columns)
        print(df.dtypes)
        print(df.head())
        df.info()
        print(df.isnull().sum())
        print(df.describe())

#con esta informacion ya sabemos que 
#PARTIDOS -> matched_mundial2026, venues, tournament_stages, nationalteams, referees 
#JUGADORRES -> player_stats, squads and players , 2026 national teams 
#EVENTOS -> 2026match_register, 2026squads and players /nationateams


def crear_df_jugadores(): 
        #lo unimos por player id porque son la columna que tienen en comun 
    jugadores= pd.merge(
        df_2026squads_and_players,
        df_2026player_stats,
        on="player_id",
        how="left"
    )

    jugadores = pd.merge(
        jugadores,
        df_2026nationalteams[["team_id", "team_name"]],
        left_on="team_id_x",
        right_on="team_id",
        how="left"
    )

    jugadores = jugadores[
        [
            "player_name_x",
            "team_name",
            "club_team",
            "position_x",
            "market_value_eur",
            "caps",
            "matches_played",
            "minutes_played",
            "goals",
            "assists",
            "shots",
            "yellow_cards",
            "red_cards",
            "saves",
            "goals_conceded",
            "average_rating"
        ]
    ]

    jugadores = jugadores.rename(columns={
        "player_name_x": "nombre_jugador",
        "team_name": "seleccion_nacional",
        "club_team": "club_jugador",
        "caps": "partidos_seleccion",
        "position_x": "posicion",
        "market_value_eur": "valor_mercado",
        "matches_played": "partidos_jugados",
        "minutes_played": "minutos_jugados",
        "goals": "goles",
        "assists": "asistencias",
        "shots": "tiros",
        "yellow_cards": "tarjetas_amarillas",
        "red_cards": "tarjetas_rojas",
        "saves": "paradas",
        "goals_conceded": "goles_concedidos",
        "average_rating": "calificacion_media"
        })

    return jugadores

def limpiar_df_jugadores(jugadores):
    print("informacion inicial")
    print(jugadores.info())

    print("valores n ulos")
    print(jugadores.isnull().sum())

    print("duplicados completos")
    print(jugadores.duplicated().sum())

    print("tipos de datos")
    print(jugadores.dtypes)

    #ANALISIS DE DUPLICADOS 

    duplicados = jugadores[jugadores.duplicated(keep= False)]
    print(duplicados)

    print("nombres de jugadores repetidos")
    print( jugadores["nombre_jugador"].value_counts().loc[lambda x: x>1])

    #si existen duplicados completos (todas las filas) si que los podemos eliminar 
    num_duplicados= jugadores.duplicated().sum()

    if num_duplicados >0: 
        jugadores = jugadores.drop_duplicates()

    #CORRECCION DE LOS TIPOS DE DATOS -> distinguimos strings y ints 

    columnas_str = [
        "nombre_jugador",
        "seleccion_nacional",
        "club_jugador",
        "posicion"
    ]
    #los pasamos a str porque ahora son de tipo object 
    for columna in columnas_str:
        jugadores[columna] = jugadores[columna].astype("string")

    columnas_int = [
        "partidos_seleccion",
        "valor_mercado",
        "partidos_jugados",
        "minutos_jugados",
        "goles",
        "asistencias",
        "tiros",
        "tarjetas_amarillas",
        "tarjetas_rojas",
        "paradas",
        "goles_concedidos",
        "calificacion_media"
    ]

    
    for columna in columnas_int:
        jugadores[columna] = pd.to_numeric(
            jugadores[columna],
            errors="coerce"
        )


    #VALORES ANOMALOS 

    #empezamos por aquellas variables que sabemos que nunca pueden ser negativas

    columnas_no_negativas = [
        "partidos_seleccion",
        "valor_mercado",
        "partidos_jugados",
        "minutos_jugados",
        "goles",
        "asistencias",
        "tiros",
        "tarjetas_amarillas",
        "tarjetas_rojas",
        "paradas",
        "goles_concedidos"
    ]

    for columna in columnas_no_negativas:

        anomalos = jugadores[jugadores[columna] < 0]

        print(f"valores negativos en {columna}:")
        print(anomalos[["nombre_jugador", columna]])

    #sabemos que la media tiene que estar entre el 0 y el 10
    anomalos_rating = jugadores[
        (jugadores["calificacion_media"] < 0) |
        (jugadores["calificacion_media"] > 10)
    ]

    print("valores anómalos en calificacion_media:")
    print(
        anomalos_rating[
            ["nombre_jugador", "calificacion_media"]
        ]
    )

    #con estos valores anomalos, tanto las variables negativas como aquellas medias que nos salen fuera del rango 0-10 las pasamos a NAN 
    #la idea es no borrar als filas solo porque no tengan una columna con un dato valido, apra eso luego esta la imputacion 
    for columna in columnas_no_negativas:

        jugadores.loc[
            jugadores[columna] < 0,
            columna
        ] = pd.NA

    jugadores.loc[
        (jugadores["calificacion_media"] < 0) |
        (jugadores["calificacion_media"] > 10),
        "calificacion_media"
    ] = pd.NA

    print(" NULOS DESPUÉS DEL TRATAMIENTO DE ANOMALOS")
    print(jugadores.isnull().sum())

    print("TIPOS DESPUÉS DE LA LIMPIEZA")
    print(jugadores.dtypes)


    return jugadores 

def imputar_jugadores(jugadores): 
    # en teoria tenemos dos variables que tenemos que imputar -> valor mercado y calificacion media 

    print("POSICIONES")
    print(jugadores["posicion"].value_counts(dropna=False))

    print("NULOS POR POSICIÓN")

    print(
        jugadores.groupby("posicion")[
            [
                "valor_mercado",
                "goles",
                "asistencias",
                "tiros",
                "tarjetas_amarillas",
                "tarjetas_rojas",
                "paradas",
                "goles_concedidos",
                "calificacion_media"
            ]
        ].apply(lambda x: x.isnull().sum())
    )
    print("TIROS / CALIFICACIÓN")

    print(
        jugadores[
            jugadores["tiros"].isnull() |
            jugadores["calificacion_media"].isnull()
        ][
            [
                "nombre_jugador",
                "posicion",
                "tiros",
                "goles",
                "asistencias",
                "calificacion_media"
            ]
        ].head(30)
    )
    # despues de estos prints podemos comprobar uqe todos lps jugadpres que no son porteros tienen 
    #nulas las columnas de paradas y goles concedidos, mientras que los otros 145 porteros si tienen estos datos 
    

    print("\n========== IMPUTACIÓN DE JUGADORES ==========")

    print("\n--- VALOR DE MERCADO POR SELECCIÓN ---")

    print(
        jugadores.groupby("seleccion_nacional")["valor_mercado"]
        .agg(["count", "mean"])
    )

    print("\n--- JUGADORES CON VALOR DE MERCADO FALTANTE ---")

    print(
        jugadores[jugadores["valor_mercado"].isnull()]
        [["nombre_jugador", "seleccion_nacional", "valor_mercado"]]
    )

    #imputacion de valor de mercado 

    media_valor_seleccion = (
        jugadores
        .groupby("seleccion_nacional")["valor_mercado"]
        .transform("mean")
    ) #calcula una media para cada jugador segun su seleccion 

    jugadores["valor_mercado"] = (
        jugadores["valor_mercado"]
        .fillna(media_valor_seleccion)
    ) #sustituye los valores vacios por la media que hemos calculado 

    print(" comprobamos que quedan cero valores nulos despues de la imputacion: ")
    print(jugadores["valor_mercado"].isnull().sum())

    #imputaciion de calificacion media jugadores campo

    jugadores_campo = jugadores[
        jugadores["posicion"].isin(["DEF", "MID", "FWD"])
    ]

    variables_campo = [
        "goles",
        "asistencias",
        "tarjetas_amarillas",
        "tarjetas_rojas"
    ]

    datos_entrenamiento_campo = jugadores_campo.dropna(
        subset=variables_campo + ["calificacion_media"]
    )

    X_campo = datos_entrenamiento_campo[variables_campo] # variables que utilizamps para predecir

    y_campo = datos_entrenamiento_campo["calificacion_media"] #lo qeu queremos predecri 

    modelo_campo = LinearRegression()

    modelo_campo.fit(X_campo, y_campo)

    jugadores_campo_imputar = jugadores_campo[
        jugadores_campo["calificacion_media"].isna()
    ].dropna(subset=variables_campo) #buscamos solo los jugadores que necesitan imputacion 
    
    print(
        "Jugadores de campo que se pueden imputar:",
        len(jugadores_campo_imputar)
    )

    X_imputar_campo = jugadores_campo_imputar[variables_campo]

    predicciones_campo = modelo_campo.predict(X_imputar_campo)

    jugadores.loc[
        jugadores_campo_imputar.index,
        "calificacion_media"
    ] = predicciones_campo #metemos las imputaciones en jugadores, sustituimos su nan por la predccion que hayamos hecho 

    
    #REGRESIÓN - PORTEROS

    porteros = jugadores[
        jugadores["posicion"] == "GK"
    ]

    variables_porteros = [
        "paradas",
        "goles_concedidos"
    ]

    datos_entrenamiento_porteros = porteros.dropna(
        subset=variables_porteros + ["calificacion_media"]
    )

    print("Porteros disponibles para entrenar:",
        len(datos_entrenamiento_porteros)
    )

    porteros_imputar = porteros[
        porteros["calificacion_media"].isna()
    ].dropna(subset=variables_porteros)

    print(
        "Porteros que se pueden imputar:",
        len(porteros_imputar)
    )

    X_porteros = datos_entrenamiento_porteros[variables_porteros]

    y_porteros = datos_entrenamiento_porteros["calificacion_media"]

    modelo_porteros = LinearRegression()

    modelo_porteros.fit(X_porteros, y_porteros)

    porteros_imputar = porteros[
        porteros["calificacion_media"].isna()
    ].dropna(subset=variables_porteros)

    X_imputar_porteros = porteros_imputar[variables_porteros]

    predicciones_porteros = modelo_porteros.predict(
        X_imputar_porteros
    )

    jugadores.loc[
        porteros_imputar.index,
        "calificacion_media"
    ] = predicciones_porteros

    return jugadores

def crear_df_eventos(): 
    """en 2026match_register tenemos 6 columnas, de las cuales necesitamos 4:
        -> event_id - index_evento 
        -> minute - minuto_evento 
        -> match_id - index_partido 
        -> event_type - tipo_evento """

    #creamos el dataset eventos con estas 4 variables
    
    eventos = df_2026match_register[["event_id", "minute", "match_id", "event_type", "player_id", "team_id"]].copy()

    eventos = eventos.rename(columns= {"event_id":"index_evento", "minute": "minuto_evento", "match_id": "index_partido", "event_type": "tipo_evento"})

    #ahora tenemos eventos con solo 4 columnas de las 6 que necesitamos, ahora tenemos que sacar player name de 2026 squads and players
    #para hacer esto necesitamos hacer un merge con nuestro df de evntos actual 
    #para hacer un merge necesitamos la columna comun en los dos dfs en este caso es player id 
    
    eventos = pd.merge(eventos, df_2026squads_and_players[["player_id", "player_name"]], 
                       on = "player_id", 
                       how = "left")

    eventos = eventos.rename(columns={"player_name": "nombre_jugador"})
    eventos = eventos.drop(columns=["player_id"]) #ya no necesitamos esta columna, solo la hemos usado para poder hacer el merge con player name 

    #ahora hacemos lo mismo con team id, lo utilizamos apra conseguuir team name y luego lo borramos 

    eventos= pd.merge(eventos, df_2026nationalteams[["team_id", "team_name"]], 
                      on= "team_id", 
                      how = "left")
    eventos = eventos.rename(columns={
    "team_name": "seleccion_evento"
    })
    eventos = eventos.drop(columns=["team_id"])

    return eventos 

def limpiar_df_eventos(eventos): 
    #comprobamos que vamos a limpiar: 
    """ print(eventos["tipo_evento"].unique())
    print(eventos["seleccion_evento"].unique())
    print(eventos["index_partido"].isnull().sum())
    print(eventos["seleccion_evento"].value_counts())

    print(eventos[eventos["seleccion_evento"].isin([
        "Tibet",
        "Zanzibar",
        "Catalonia",
        "Greenland",
        "Real Madrid",
        "Manchester City",
        "Bayern Munich"
    ])][[
        "index_partido",
        "nombre_jugador",
        "tipo_evento",
        "seleccion_evento"
    ]])"""

    eventos = eventos.dropna(subset=["index_partido","tipo_evento"],how="all")

    """print(eventos["index_partido"].isnull().sum())
    #comprobamos que los nombres de los jugaores esten bien escritos 
    print(eventos["nombre_jugador"].isnull().sum())
    print(eventos["nombre_jugador"].nunique())
    print(eventos["nombre_jugador"].str.strip().nunique())

    #aqui hemos visto qeu habia dos formas escritas para lo mismo asi que las agrupamos 
    eventos["tipo_evento"] = eventos["tipo_evento"].replace({
    "Review VAR": "revisión VAR",
    "VAR Review": "revisión VAR"
    })
    #comprobamos que los nombres de las selecciones esten bien escritos 
    print(eventos["seleccion_evento"].isnull().sum())
    print(eventos["seleccion_evento"].nunique())
    print(eventos["seleccion_evento"].str.strip().nunique())"""


    #duplicados
    eventos = eventos.drop_duplicates()

    #tipo evento 

    """para la columna de minuto evento tenemos que deterctar los valores anomalos: 
    - minuto negativo -> anomalo, se elimina la fila 
    - minuto demasiado alto -> anomalo, se elimina 
    - minuto vacio -> se pone a nan se imputa despues 
    """
    minutos_anomalos = (
    (eventos["minuto_evento"] < 0) |
    (eventos["minuto_evento"] > 120) &
        (~eventos["tipo_evento"].isin([
            "Penalty Shootout Goal",
            "Penalty Shootout Miss"
        ]))
    )
    #eliminamos los mayores de 120 salvo que pertenezcan a una tande¡a de penaltis  

    eventos = eventos[~ minutos_anomalos]

    eventos = eventos.dropna(
    subset=[
        "index_partido",
        "tipo_evento",
        "nombre_jugador",
        "seleccion_evento"
    ],
        how="all"
    ) #eliminamos las filas donde valten los valores en todas esas columnas (no tenemos en cuenta minuto evento proque las nulas las imputamos despues )

    return eventos 
    
def imputar_eventos(eventos): 
    eventos = eventos.sort_values(["index_partido", "index_evento"])

    eventos["minuto_evento"] = eventos.groupby("index_partido")["minuto_evento"].transform(
        lambda x: x.interpolate()
    )
    print(eventos["minuto_evento"].isnull().sum())#despues de hacer la interpolacion comprobamos si nos quedan valores nulos, en este caso vemos que hay uno porque estara en el extremo donde la itnerpolacion no funciona 
    print(eventos[eventos["minuto_evento"].isnull()])
    print(eventos[eventos["index_partido"] == 3])
    #como hemos comproabdo qeu el nulo que falta es porqeu esta en la primera posicion vamos a rrellenarlo con backward filling 
    eventos["minuto_evento"] = eventos.groupby("index_partido")["minuto_evento"].transform(
        lambda x: x.bfill()
    )

    return eventos 

def crear_df_partidos(): 
    partidos = df_matches_mundial2026[["match_id",
        "date",
        "stage_id",
        "venue_id",
        "home_team_id",
        "away_team_id",
        "home_score",
        "away_score",
        "home_penalty_score",
        "away_penalty_score",
        "result_type",
        "referee_id"
    ]].copy()

    partidos = pd.merge(partidos, df_tournament_stages[["stage_id", "stage_name"]], on = "stage_id", how = "left")
    
    partidos = pd.merge(partidos, df_worldcup_venues[["venue_id", "stadium_name", "city", "country"]], on= "venue_id", how= "left" )

    partidos = pd.merge(
    partidos,
    df_2026nationalteams[["team_id", "team_name"]],
    left_on="home_team_id",
    right_on="team_id",
    how="left"
    )
    partidos = partidos.drop(columns=["team_id"])

    equipos_visitantes = df_2026nationalteams[["team_id", "team_name"]].rename(
    columns={"team_name": "seleccion_visitante"}
    )

    partidos = pd.merge(
        partidos,
        equipos_visitantes,
        left_on="away_team_id",
        right_on="team_id",
        how="left"
    )

    partidos = partidos.drop(columns=["team_id"])


    #ahora añadimos la infromacion sobre los arbitros 
    partidos = pd.merge(
    partidos,
    df_index_referees[["referee_id", "name"]],
    on="referee_id",
    how="left"
    )

    # para la prorroga lo qeu vamos a gacer e marcar True solamente cuando result_type sea AET 
    partidos["prorroga"] = partidos["result_type"] == "AET"
    partidos = partidos.drop(columns=["result_type"]) #ya no lo necesitamos, solo era para saber si habia prorroga 



    partidos = partidos.rename(columns={
    "match_id": "index_partido",
    "date": "fecha_partido",
    "stage_name": "ronda",
    "stadium_name": "estadio",
    "city": "ciudad_partido",
    "country": "pais_partido",
    "team_name": "seleccion_local",
    "team_name_visitante": "seleccion_visitante",
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante",
    "name": "arbitro_partido"
    })


    partidos = partidos.set_index("index_partido")

    partidos = partidos.drop(columns=[
    "stage_id",
    "venue_id",
    "home_team_id",
    "away_team_id",
    "referee_id"
    ])
    

    return partidos

def convertir_fecha(fecha):

    fecha = str(fecha)

    # Formato: 11/06/2026 o 06/12/2026
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", fecha):

        partes = fecha.split("/")

        primero = int(partes[0])
        segundo = int(partes[1])
        año = partes[2]

        # En estos datos, 06 y 07 como primer valor
        # corresponden al mes
        if primero == 6 or primero == 7:
            mes = primero
            dia = segundo

        else:
            dia = primero
            mes = segundo

        return pd.to_datetime(año + "-" + str(mes) + "-" + str(dia))


    # Formato: 14.06.2026
    elif re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", fecha):

        partes = fecha.split(".")

        dia = partes[0]
        mes = partes[1]
        año = partes[2]

        return pd.to_datetime(año + "-" + mes + "-" + dia)


    # Formato: 13-jun-26
    elif re.fullmatch(r"\d{2}-[a-zA-Z]{3}-\d{2}", fecha):

        return pd.to_datetime(fecha, format="%d-%b-%y")


    # Formato: 06-15-2026
    elif re.fullmatch(r"\d{2}-\d{2}-\d{4}", fecha):

        partes = fecha.split("-")

        mes = partes[0]
        dia = partes[1]
        año = partes[2]

        return pd.to_datetime(año + "-" + mes + "-" + dia)


    # Formato: 20260614
    elif re.fullmatch(r"\d{8}", fecha):

        return pd.to_datetime(fecha, format="%Y%m%d")


    # Formato: 2026-06-13T19:00:00Z
    elif re.fullmatch(r"\d{4}-\d{2}-\d{2}T.*Z", fecha):

        return pd.to_datetime(fecha[:10])


    # Formato: 12 June 2026
    elif re.fullmatch(r"\d{1,2} [A-Za-z]+ \d{4}", fecha):

        return pd.to_datetime(fecha)


    # Formato: June 13, 2026
    elif re.fullmatch(r"[A-Za-z]+ \d{1,2}, \d{4}", fecha):

        return pd.to_datetime(fecha)


    # Formato: Jun 14 2026
    elif re.fullmatch(r"[A-Za-z]{3} \d{1,2} \d{4}", fecha):

        return pd.to_datetime(fecha)


    # Formato: 14 de junio de 2026
    elif re.fullmatch(r"\d{1,2} de [A-Za-z]+ de \d{4}", fecha):

        meses = {
            "enero": "01",
            "febrero": "02",
            "marzo": "03",
            "abril": "04",
            "mayo": "05",
            "junio": "06",
            "julio": "07",
            "agosto": "08",
            "septiembre": "09",
            "octubre": "10",
            "noviembre": "11",
            "diciembre": "12"
        }

        partes = fecha.split(" ")

        dia = partes[0]
        mes = meses[partes[2]]
        año = partes[4]

        return pd.to_datetime(año + "-" + mes + "-" + dia)


    # Si no coincide con ningún formato
    return pd.NaT

def limpiar_df_partidos(partidos): 
    partidos = partidos.copy()

    #primero borramos los duplicados 

    duplicados = partidos.duplicated().sum()
    print("Duplicados encontrados:", duplicados)
    partidos = partidos.drop_duplicates()

    #ahora vemos los valores nulos que tenemos 
    print(partidos.isnull().sum()) #vemos que la mayoria son relativos a los penaltis, lo cual tiene sentido
    #ya que en la mayoria de partidos no se llega a penaltis, con lo cual vamos a cambiar esos nulos a cero, porque no indican una falta de infromacion

    partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
    partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)
    print(partidos[partidos["arbitro_partido"].isnull()]) #en cuanto al nulo del arbitro lo dejamos asi ya que solo es 1 

    #limieza de fechas, como tenemos tantas diferentes creamos una funcion aparte para limpiarlas : 
    print(partidos["fecha_partido"].unique()) 
    partidos["fecha_partido"] = partidos["fecha_partido"].apply(convertir_fecha)
    partidos["fecha_partido"] = pd.to_datetime(partidos["fecha_partido"])


    #revisando las columnas de penaltis de locales y visitantes nos hemos dado cuenta de que todos los valores 
    #distintos de cero estan multiplicados por 10, asi que lo que hareos sera dividir ambas columnas entre 10
    partidos["penalty_local"] = partidos["penalty_local"] / 10
    partidos["penalty_visitante"] = partidos["penalty_visitante"] / 10

    #como ya se ha comentado anteriormente, lo unico qeu querda por normalizar es el arbitro que sale como nulo, pero 
    #en los registros originales buscando por su id tampoco esta la informacion asi qeu lo correcto es dejarlo en nan 

    return partidos 

jugadores = crear_df_jugadores()
jugadores = limpiar_df_jugadores(jugadores)
jugadores = imputar_jugadores(jugadores)

eventos = crear_df_eventos()
eventos = limpiar_df_eventos(eventos)
eventos = imputar_eventos(eventos)

partidos = crear_df_partidos()
partidos = limpiar_df_partidos(partidos)

#COMPROBACIONES FINALES 

print("PARTIDOS")
print(partidos.isnull().sum())

print("EVENTOS")
print(eventos.isnull().sum())

print("JUGADORES")
print(jugadores.isnull().sum())

print("Duplicados partidos:", partidos.duplicated().sum())
print("Duplicados eventos:", eventos.duplicated().sum())
print("Duplicados jugadores:", jugadores.duplicated().sum())

print(partidos.shape)
print(eventos.shape)
print(jugadores.shape)

print(jugadores[jugadores.duplicated()])
print(jugadores[jugadores.duplicated()].shape)

partidos.to_excel("partidosWC26.xlsx")
eventos.to_excel("eventosWC26.xlsx", index=False)
jugadores.to_excel("jugadoresWC2026.xlsx", index=False)
