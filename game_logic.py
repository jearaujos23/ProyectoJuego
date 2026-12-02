# game_logic.py - Toda la lógica del juego, en funciones sin input ni print

# ----------------------------------------------------------------------
# Constantes del juego (valores de los diagramas de la Fase 2)
# ----------------------------------------------------------------------
PARTICIPANTES = (1, 2, 3, 4, 5)   # DF1: cinco participantes
TOTAL_RONDAS = 5                  # DF1 y DF3: cinco rondas, un Pac-Man distinto en cada una
TIEMPO_RONDA = 300                # DF1 y DF3: segundos que dura una ronda
FANTASMAS_POR_RONDA = 4           # DF1: la ronda termina si se capturan los cuatro
PUNTOS_BOLITA = 50                # DF1: cada bolita vale 50 puntos
PUNTOS_BLOQUE = 20                # DF1: un fantasma gana 20 puntos por cada bloque de 5 s vivo
SEGUNDOS_BLOQUE = 5               # DF1: duración de un bloque de supervivencia
BONO_SOBREVIVIR = 200             # DF1: bono si el fantasma sobrevive los 300 s completos

ANCHO = 25                        # DF2: laberinto de 25 columnas
ALTO = 21                         # DF2: y 21 filas
INICIO_PACMAN = (12, 10)          # DF2: casilla inicial (centro del laberinto)
INICIOS_FANTASMAS = ((1, 1), (25, 1), (1, 21), (25, 21))   # las cuatro esquinas

# Direcciones de DF2: 1 arriba, 2 abajo, 3 izquierda, 4 derecha -> (cambio en x, cambio en y)
DIRECCIONES = {1: (0, -1), 2: (0, 1), 3: (-1, 0), 4: (1, 0)}

# Formas de escribir una dirección (formato válido)
NOMBRES_DIRECCION = {
    "1": 1, "w": 1, "arriba": 1,
    "2": 2, "s": 2, "abajo": 2,
    "3": 3, "a": 3, "izquierda": 3,
    "4": 4, "d": 4, "derecha": 4,
}

# Laberinto: una fila de texto por cada fila (y = 1..21); '#' es pared.
# La pared de prueba de DF2 (12,9) es parte de este laberinto.
LABERINTO = [
    "                         ",
    "                         ",
    "  #####  #######  #####  ",
    "                         ",
    "                         ",
    "    #####       #####    ",
    "                         ",
    "  #                   #  ",
    "  #   #  #####    #   #  ",
    "  #   #           #   #  ",
    "  #   #  #####    #   #  ",
    "  #   #           #   #  ",
    "  #   #           #   #  ",
    "  #                   #  ",
    "                         ",
    "    #####       #####    ",
    "                         ",
    "                         ",
    "  #####  #######  #####  ",
    "                         ",
    "                         ",
]


# ----------------------------------------------------------------------
# Conversión de texto (la usan juego.py y client.py antes de validar)
# ----------------------------------------------------------------------
def convertir_entero(texto):
    texto = str(texto).strip()
    if texto.lstrip("-").isdigit():
        return int(texto)
    return None


def leer_direccion(texto):
    return NOMBRES_DIRECCION.get(str(texto).strip().lower())


# ----------------------------------------------------------------------
# Laberinto (DF2)
# ----------------------------------------------------------------------
def dentro_del_laberinto(x, y):
    return 1 <= x <= ANCHO and 1 <= y <= ALTO


def es_pared(x, y):
    return LABERINTO[y - 1][x - 1] == "#"


def casillas_libres():
    return [(x, y) for y in range(1, ALTO + 1) for x in range(1, ANCHO + 1)
            if not es_pared(x, y)]


def calcular_destino(x, y, direccion):
    dx, dy = DIRECCIONES[direccion]
    return x + dx, y + dy


# ----------------------------------------------------------------------
# Estado de la partida (DF1)
# ----------------------------------------------------------------------
def crear_partida(valor_captura, segundos_por_ciclo):
    estado = {
        "valor_captura": valor_captura,          # DF1: puntos por capturar un fantasma
        "segundos_por_ciclo": segundos_por_ciclo,  # tiempo que pasa tras cada ciclo de turnos
        "puntos": {jugador: 0 for jugador in PARTICIPANTES},
    }
    preparar_ronda(estado, 1)
    return estado


def preparar_ronda(estado, ronda):
    estado["ronda"] = ronda
    estado["rol_pacman"] = ronda
    estado["restante"] = TIEMPO_RONDA
    estado["capturados"] = 0
    estado["posiciones"] = {}
    estado["vivos"] = {}          # solo fantasmas: True mientras no los capturan
    estado["segundos"] = {}       # segundos que cada fantasma lleva vivo
    estado["posiciones"][ronda] = INICIO_PACMAN
    fantasmas = [jugador for jugador in PARTICIPANTES if jugador != ronda]
    for jugador, inicio in zip(fantasmas, INICIOS_FANTASMAS):
        estado["posiciones"][jugador] = inicio
        estado["vivos"][jugador] = True
        estado["segundos"][jugador] = 0
    # Bolitas en todas las casillas libres, menos donde empiezan los personajes
    ocupadas = list(estado["posiciones"].values())
    estado["bolitas"] = {casilla for casilla in casillas_libres() if casilla not in ocupadas}


def jugadores_en_juego(estado):
    jugadores = [estado["rol_pacman"]]
    jugadores += [jugador for jugador, vivo in estado["vivos"].items() if vivo]
    return sorted(jugadores)


def nombre_rol(estado, jugador):
    return "Pac-Man" if jugador == estado["rol_pacman"] else "Fantasma"


# ----------------------------------------------------------------------
# Validación de la jugada (DF2)
# ----------------------------------------------------------------------
def validar_movimiento(estado, jugador, direccion):
    if jugador not in jugadores_en_juego(estado):
        return False, "Error de jugador: ID no conectado"
    if direccion not in DIRECCIONES:
        return False, "Error de formato: direccion invalida"
    x, y = estado["posiciones"][jugador]
    nx, ny = calcular_destino(x, y, direccion)
    if not dentro_del_laberinto(nx, ny):
        return False, "Movimiento rechazado: fuera del laberinto"
    if es_pared(nx, ny):
        return False, "Movimiento bloqueado: pared"
    return True, "Movimiento aceptado"


# ----------------------------------------------------------------------
# Efectos de un movimiento aceptado (DF1)
# ----------------------------------------------------------------------
def aplicar_movimiento(estado, jugador, direccion):
    x, y = estado["posiciones"][jugador]
    estado["posiciones"][jugador] = calcular_destino(x, y, direccion)


def recoger_bolita(estado, jugador):
    casilla = estado["posiciones"][jugador]
    if casilla in estado["bolitas"]:
        estado["bolitas"].remove(casilla)
        estado["puntos"][jugador] += PUNTOS_BOLITA
        return PUNTOS_BOLITA
    return 0


def resolver_capturas(estado):
    pacman = estado["rol_pacman"]
    capturados = [jugador for jugador, vivo in estado["vivos"].items()
                  if vivo and estado["posiciones"][jugador] == estado["posiciones"][pacman]]
    for jugador in capturados:
        estado["vivos"][jugador] = False
        estado["capturados"] += 1
        estado["puntos"][pacman] += estado["valor_captura"]
    return capturados


def jugar_turno(estado, jugador, texto_direccion):
    direccion = leer_direccion(texto_direccion)
    aceptado, mensaje = validar_movimiento(estado, jugador, direccion)
    if not aceptado:
        return False, [mensaje]
    mensajes = [mensaje]
    aplicar_movimiento(estado, jugador, direccion)
    if recoger_bolita(estado, jugador):
        mensajes.append("Bolita recogida: +%d puntos" % PUNTOS_BOLITA)
    for fantasma in resolver_capturas(estado):
        mensajes.append("Fantasma %d capturado: +%d puntos para el Pac-Man"
                        % (fantasma, estado["valor_captura"]))
    return True, mensajes


# ----------------------------------------------------------------------
# Tiempo y fin de la ronda (DF1 y DF3)
# ----------------------------------------------------------------------
def avanzar_tiempo(estado):
    segundos = min(estado["segundos_por_ciclo"], estado["restante"])
    estado["restante"] -= segundos
    for jugador, vivo in estado["vivos"].items():
        if vivo:
            estado["segundos"][jugador] += segundos


def estado_de_ronda(estado):
    if estado["capturados"] == FANTASMAS_POR_RONDA:
        return "fin_captura"
    if estado["restante"] <= 0:
        return "fin_tiempo"
    return "continua"


def puntos_por_supervivencia(segundos):
    puntos = (segundos // SEGUNDOS_BLOQUE) * PUNTOS_BLOQUE
    if segundos == TIEMPO_RONDA:
        puntos += BONO_SOBREVIVIR
    return puntos


def cerrar_ronda(estado):
    ganados = {}
    for jugador, segundos in estado["segundos"].items():
        ganados[jugador] = puntos_por_supervivencia(segundos)
        estado["puntos"][jugador] += ganados[jugador]
    return ganados


def hay_otra_ronda(estado):
    return estado["ronda"] < TOTAL_RONDAS


def pasar_a_siguiente_ronda(estado):
    preparar_ronda(estado, estado["ronda"] + 1)


# ----------------------------------------------------------------------
# Ganador y empate (DF3)
# ----------------------------------------------------------------------
def determinar_ganador(puntos):
    mayor = max(puntos.values())
    ganadores = [jugador for jugador in sorted(puntos) if puntos[jugador] == mayor]
    return mayor, ganadores


def hay_empate(ganadores):
    return len(ganadores) > 1


# ----------------------------------------------------------------------
# Presentación del tablero (devuelve texto; quien llama decide si lo muestra)
# ----------------------------------------------------------------------
def tablero_en_texto(estado):
    marcas = {}
    for jugador, casilla in estado["posiciones"].items():
        if jugador == estado["rol_pacman"]:
            marcas[casilla] = "P"
        elif estado["vivos"][jugador] and casilla not in marcas:
            marcas[casilla] = str(jugador)
    marcas[estado["posiciones"][estado["rol_pacman"]]] = "P"
    filas = []
    for y in range(1, ALTO + 1):
        fila = ""
        for x in range(1, ANCHO + 1):
            if (x, y) in marcas:
                fila += marcas[(x, y)]
            elif es_pared(x, y):
                fila += "#"
            elif (x, y) in estado["bolitas"]:
                fila += "."
            else:
                fila += " "
        filas.append("%2d %s" % (y, " ".join(fila)))
    regla = "   " + " ".join(str(x % 10) for x in range(1, ANCHO + 1))
    return "\n".join([regla] + filas)
