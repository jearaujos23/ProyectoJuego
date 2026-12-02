"""
client.py - Cliente de "Pac-Man multijugador competitivo" (modo en red).

Qué hace (arquitectura de la Fase 2: TCP al servidor 192.168.56.10:5000):
  1. Se conecta al servidor.
  2. Envía la jugada del jugador.
  3. Recibe el resultado.
  4. Muestra el resultado en pantalla.

El formato de la dirección se revisa aquí con game_logic.leer_direccion
(la misma función que usa el servidor); las reglas las revisa el servidor.

Ejecutar con:  python client.py                    (servidor en esta misma máquina)
               python client.py 192.168.56.10      (servidor en la red LAN)
               python client.py 192.168.56.10 5050 (otro puerto)
"""
import socket
import sys

import game_logic as logica

PUERTO = 5000
NOMBRES = {1: "ARRIBA", 2: "ABAJO", 3: "IZQUIERDA", 4: "DERECHA"}


def conectar(ip, puerto):
    """Se conecta al servidor y devuelve el archivo para leer y escribir líneas."""
    conexion = socket.create_connection((ip, puerto), timeout=10)
    return conexion.makefile("rw", encoding="utf-8", newline="\n")


def enviar(archivo, mensaje):
    """Envía una línea al servidor y devuelve la línea de respuesta."""
    archivo.write(mensaje + "\n")
    archivo.flush()
    return archivo.readline().strip()


def pedir_numero_jugador():
    """Pide el número de jugador (1 a 5) hasta que sea válido."""
    while True:
        numero = logica.convertir_entero(input("Tu numero de jugador (1 a 5): "))
        if numero in logica.PARTICIPANTES:
            return numero
        print("Error de jugador: ID no conectado")


def pedir_direccion():
    """Pide la dirección hasta que el formato sea válido. Devuelve 1 a 4, o None si escribe «salir»."""
    while True:
        texto = input("Direccion (1 arriba, 2 abajo, 3 izquierda, 4 derecha, salir): ").strip()
        if texto.lower() == "salir":
            return None
        direccion = logica.leer_direccion(texto)
        if direccion is not None:
            return direccion
        print("Error de formato: direccion invalida")


def main():
    ip = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    puerto = int(sys.argv[2]) if len(sys.argv) > 2 else PUERTO
    archivo = conectar(ip, puerto)
    jugador = pedir_numero_jugador()
    print(enviar(archivo, "CONECTAR|J%d" % jugador))
    direccion = pedir_direccion()
    while direccion is not None:
        print(enviar(archivo, "MOV|J%d|%s" % (jugador, NOMBRES[direccion])))
        direccion = pedir_direccion()
    print(enviar(archivo, "SALIR"))


if __name__ == "__main__":
    main()
