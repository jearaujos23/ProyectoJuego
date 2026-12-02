# server.py - Servidor TCP del modo en red (procesa las jugadas con game_logic.py)

import socket
import sys

import game_logic as logica

HOST = "0.0.0.0"          # escucha en todas las direcciones de la máquina
PUERTO = 5000             # puerto de la arquitectura de la Fase 2
VALOR_CAPTURA = 100       # puntos por capturar un fantasma en la partida de red
SEGUNDOS_POR_CICLO = 30   # el reloj real de la ronda se documenta aparte


def crear_socket_servidor(puerto):
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, puerto))
    servidor.listen(1)
    return servidor


def leer_numero_jugador(texto):
    if texto.upper().startswith("J"):
        return logica.convertir_entero(texto[1:])
    return None


def respuesta_conexion(estado, jugador):
    if jugador not in logica.PARTICIPANTES:
        return "ERROR|Error de jugador: ID no conectado"
    return "CONECTADO|J%d|rol=%s|ronda=%d|pacman=J%d" % (
        jugador, logica.nombre_rol(estado, jugador), estado["ronda"], estado["rol_pacman"])


def respuesta_movimiento(estado, jugador, direccion):
    aceptado, mensajes = logica.jugar_turno(estado, jugador, direccion)
    if not aceptado:
        return "ERROR|" + mensajes[0]
    x, y = estado["posiciones"][jugador]
    return "OK|%s|pos=%d,%d|puntos=%d" % (
        "; ".join(mensajes), x, y, estado["puntos"][jugador])


def procesar_mensaje(estado, mensaje):
    partes = mensaje.strip().split("|")
    if partes[0] == "CONECTAR" and len(partes) == 2:
        return respuesta_conexion(estado, leer_numero_jugador(partes[1]))
    if partes[0] == "MOV" and len(partes) == 3:
        return respuesta_movimiento(estado, leer_numero_jugador(partes[1]), partes[2])
    return "ERROR|Mensaje no reconocido"


def atender_cliente(conexion, estado):
    with conexion, conexion.makefile("rw", encoding="utf-8", newline="\n") as archivo:
        for linea in archivo:
            print("Recibido:", linea.strip())
            if linea.strip() == "SALIR":
                archivo.write("ADIOS\n")
                archivo.flush()
                return
            respuesta = procesar_mensaje(estado, linea)
            print("Enviado: ", respuesta)
            archivo.write(respuesta + "\n")
            archivo.flush()


def main():
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else PUERTO
    estado = logica.crear_partida(VALOR_CAPTURA, SEGUNDOS_POR_CICLO)
    servidor = crear_socket_servidor(puerto)
    print("Servidor esperando conexion en el puerto", puerto)
    conexion, direccion = servidor.accept()
    print("Cliente conectado desde", direccion[0])
    atender_cliente(conexion, estado)
    servidor.close()
    print("Servidor cerrado")


if __name__ == "__main__":
    main()
