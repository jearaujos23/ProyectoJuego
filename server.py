"""
server.py - Servidor de "Pac-Man multijugador competitivo" (modo en red).

Qué hace (arquitectura de la Fase 2: TCP, IP 192.168.56.10, puerto 5000):
  1. Crea el socket del servidor.
  2. Espera la conexión de un cliente.
  3. Recibe la jugada del cliente.
  4. Procesa el resultado con las MISMAS funciones de game_logic.py.
  5. Envía el resultado al cliente.

Mensajes (una línea de texto cada uno):
  cliente -> servidor   CONECTAR|J2          MOV|J2|ARRIBA        SALIR
  servidor -> cliente   CONECTADO|...        OK|...               ERROR|...

Ejecutar con:  python server.py            (puerto 5000)
               python server.py 5050       (otro puerto)
"""
import socket
import sys

import game_logic as logica

HOST = "0.0.0.0"          # escucha en todas las direcciones de la máquina
PUERTO = 5000             # puerto de la arquitectura de la Fase 2
VALOR_CAPTURA = 100       # puntos por capturar un fantasma en la partida de red
SEGUNDOS_POR_CICLO = 30   # el reloj real de la ronda se documenta aparte


def crear_socket_servidor(puerto):
    """Crea el socket TCP, lo enlaza al puerto y lo deja escuchando."""
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, puerto))
    servidor.listen(1)
    return servidor


def leer_numero_jugador(texto):
    """Convierte «J2» en 2; devuelve None si el texto no tiene ese formato."""
    if texto.upper().startswith("J"):
        return logica.convertir_entero(texto[1:])
    return None


def respuesta_conexion(estado, jugador):
    """Arma la respuesta a CONECTAR con el rol del jugador en la ronda actual."""
    if jugador not in logica.PARTICIPANTES:
        return "ERROR|Error de jugador: ID no conectado"
    return "CONECTADO|J%d|rol=%s|ronda=%d|pacman=J%d" % (
        jugador, logica.nombre_rol(estado, jugador), estado["ronda"], estado["rol_pacman"])


def respuesta_movimiento(estado, jugador, direccion):
    """Procesa una jugada con game_logic.jugar_turno y arma la respuesta."""
    aceptado, mensajes = logica.jugar_turno(estado, jugador, direccion)
    if not aceptado:
        return "ERROR|" + mensajes[0]
    x, y = estado["posiciones"][jugador]
    return "OK|%s|pos=%d,%d|puntos=%d" % (
        "; ".join(mensajes), x, y, estado["puntos"][jugador])


def procesar_mensaje(estado, mensaje):
    """Interpreta una línea del cliente y devuelve la respuesta (texto)."""
    partes = mensaje.strip().split("|")
    if partes[0] == "CONECTAR" and len(partes) == 2:
        return respuesta_conexion(estado, leer_numero_jugador(partes[1]))
    if partes[0] == "MOV" and len(partes) == 3:
        return respuesta_movimiento(estado, leer_numero_jugador(partes[1]), partes[2])
    return "ERROR|Mensaje no reconocido"


def atender_cliente(conexion, estado):
    """Recibe jugadas hasta que el cliente se desconecte o envíe SALIR."""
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
