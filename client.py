# client.py - Cliente TCP del modo en red (envía la jugada y muestra el resultado)

import socket
import sys

import game_logic as logica

PUERTO = 5000
NOMBRES = {1: "ARRIBA", 2: "ABAJO", 3: "IZQUIERDA", 4: "DERECHA"}


def conectar(ip, puerto):
    conexion = socket.create_connection((ip, puerto), timeout=10)
    return conexion.makefile("rw", encoding="utf-8", newline="\n")


def enviar(archivo, mensaje):
    archivo.write(mensaje + "\n")
    archivo.flush()
    return archivo.readline().strip()


def pedir_numero_jugador():
    while True:
        numero = logica.convertir_entero(input("Tu numero de jugador (1 a 5): "))
        if numero in logica.PARTICIPANTES:
            return numero
        print("Error de jugador: ID no conectado")


def pedir_direccion():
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
