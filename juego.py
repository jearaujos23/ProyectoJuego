"""
juego.py - Punto de entrada: menú y partida completa en modo local.

Este archivo solo maneja el menú y la interacción con los jugadores
(input y print). Todas las reglas están en game_logic.py.

  DF1: menú «1 Jugar / 2 Salir», jugadores conectados, rondas y resultado final.

Ejecutar con:  python juego.py
En cada turno se escribe una dirección: 1 arriba, 2 abajo, 3 izquierda, 4 derecha
(también valen W, S, A, D). Escribir «salir» vuelve al menú.
"""
import game_logic as logica


# ----------------------------------------------------------------------
# Pedir datos al usuario (cada función repite hasta recibir un valor válido)
# ----------------------------------------------------------------------
def pedir_jugadores_conectados():
    """DF1: pide cuántos jugadores hay; hasta que escriban 5 no empieza la partida."""
    conectados = 0
    while conectados != len(logica.PARTICIPANTES):
        conectados = logica.convertir_entero(
            input("Numero de jugadores conectados (escribir 5): "))
        if conectados == len(logica.PARTICIPANTES):
            print("Cinco jugadores listos")
        else:
            print("Se necesitan cinco jugadores")
    return conectados


def pedir_valor_captura():
    """DF1: pide los puntos por capturar un fantasma; no pueden ser negativos."""
    while True:
        valor = logica.convertir_entero(input("Puntos por capturar un fantasma (0 o mas): "))
        if valor is not None and valor >= 0:
            return valor
        print("Puntos de captura no pueden ser negativos")


def pedir_segundos_por_ciclo():
    """Pide cuántos segundos pasan tras cada ciclo de turnos (de 5 a 300)."""
    print("Cada ronda dura 300 s. Cada vez que juegan los cinco, pasa un tiempo:")
    print("  30 = ronda larga (10 ciclos)   60 = media (5 ciclos)   300 = partida rapida (1 ciclo)")
    while True:
        segundos = logica.convertir_entero(input("Segundos por ciclo (5 a 300): "))
        if segundos is not None and 5 <= segundos <= logica.TIEMPO_RONDA:
            return segundos
        print("Tiempo invalido: repita")


def pedir_jugada(estado, jugador):
    """DF2: pide la dirección hasta que sea válida y la aplica.
    Devuelve False si el jugador escribe «salir», True en cualquier otro caso."""
    rol = logica.nombre_rol(estado, jugador)
    while True:
        print()
        print(logica.tablero_en_texto(estado))
        print("Jugador %d (%s). Puntos: %d. Tiempo restante: %d s."
              % (jugador, rol, estado["puntos"][jugador], estado["restante"]))
        texto = input("Direccion (1 arriba, 2 abajo, 3 izquierda, 4 derecha): ").strip()
        if texto.lower() == "salir":
            return False
        aceptado, mensajes = logica.jugar_turno(estado, jugador, texto)
        for mensaje in mensajes:
            print(mensaje)
        if aceptado:
            return True


# ----------------------------------------------------------------------
# Mostrar información
# ----------------------------------------------------------------------
def mostrar_inicio_ronda(estado):
    """DF1: anuncia la ronda y quién es el Pac-Man."""
    print()
    print("RONDA", estado["ronda"])
    print("Pac-Man: jugador", estado["rol_pacman"])


def mostrar_fin_ronda(estado, resultado, ganados):
    """DF3: explica por qué terminó la ronda y muestra los puntos."""
    if resultado == "fin_captura":
        print("FIN DE RONDA: 4 fantasmas capturados")
    else:
        print("FIN DE RONDA: 300 segundos")
    for jugador, puntos in ganados.items():
        if puntos > 0:
            print("Fantasma %d gana %d puntos por sobrevivir" % (jugador, puntos))
    print("Puntuacion acumulada:")
    for jugador in logica.PARTICIPANTES:
        print("  Jugador %d: %d" % (jugador, estado["puntos"][jugador]))


def mostrar_ganador(puntos):
    """DF3: muestra el ganador o el empate en primer lugar."""
    mayor, ganadores = logica.determinar_ganador(puntos)
    print()
    print("CINCO RONDAS TERMINADAS")
    if logica.hay_empate(ganadores):
        lista = ", ".join(str(jugador) for jugador in ganadores)
        print("EMPATE en primer lugar entre los jugadores %s con %d puntos" % (lista, mayor))
    else:
        print("GANADOR: JUGADOR %d con %d puntos" % (ganadores[0], mayor))


# ----------------------------------------------------------------------
# Partida
# ----------------------------------------------------------------------
def jugar_ronda(estado):
    """DF1: repite ciclos de turnos hasta que la ronda termine.
    Devuelve False si algún jugador escribió «salir»."""
    mostrar_inicio_ronda(estado)
    while logica.estado_de_ronda(estado) == "continua":
        for jugador in logica.jugadores_en_juego(estado):
            if jugador not in logica.jugadores_en_juego(estado):
                continue                      # lo capturaron durante este ciclo
            if not pedir_jugada(estado, jugador):
                return False
            if logica.estado_de_ronda(estado) == "fin_captura":
                break
        logica.avanzar_tiempo(estado)
    return True


def jugar_partida():
    """DF1: prepara la partida y juega las cinco rondas. Al final muestra el ganador."""
    pedir_jugadores_conectados()
    valor_captura = pedir_valor_captura()
    segundos = pedir_segundos_por_ciclo()
    estado = logica.crear_partida(valor_captura, segundos)
    while True:
        if not jugar_ronda(estado):
            print("Partida cancelada")
            return
        resultado = logica.estado_de_ronda(estado)
        ganados = logica.cerrar_ronda(estado)
        mostrar_fin_ronda(estado, resultado, ganados)
        if not logica.hay_otra_ronda(estado):
            break
        logica.pasar_a_siguiente_ronda(estado)
    mostrar_ganador(estado["puntos"])


def main():
    """DF1: menú que se repite hasta elegir «Salir»."""
    print("DF1 - PAC-MAN MULTIJUGADOR COMPETITIVO")
    print("Simulacion local; TCP y reloj real se documentan aparte")
    opcion = ""
    while opcion != "2":
        print("Menu 1 Jugar / 2 Salir")
        opcion = input("Elige una opcion: ").strip()
        if opcion == "1":
            jugar_partida()
            print("Regreso al menu")
        elif opcion == "2":
            print("Salir")
        else:
            print("Opcion invalida: use 1 o 2")


if __name__ == "__main__":
    main()
