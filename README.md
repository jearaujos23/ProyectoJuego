# Pac-Man multijugador competitivo

Proyecto integrador de **Lógica de Programación** · UIDE · Fase 4: Desarrollo

- **Docente:** Harry Carpio
- **Paralelo:** C
- **Integrantes:** Joshua Garzón, Eduardo Araujo

## El juego

Pac-Man multijugador competitivo para cinco participantes. En cada una de las **5 rondas** un jugador es **Pac-Man** (en la ronda 1 el jugador 1, en la 2 el jugador 2, y así) y los otros cuatro son **fantasmas**.

- Todos se mueven una casilla por turno por un laberinto de 25 x 21 con paredes.
- Quien pisa una bolita gana **50 puntos**.
- Pac-Man gana los **puntos de captura** (los elige el grupo al empezar) cada vez que alcanza a un fantasma.
- Un fantasma gana **20 puntos por cada 5 segundos** que sigue vivo, y **200 puntos de bono** si sobrevive los 300 segundos de la ronda.
- La ronda termina a los **300 segundos** o cuando Pac-Man captura a los **cuatro** fantasmas.
- Al terminar las 5 rondas gana quien tenga más puntos; si dos o más empatan en el primer lugar, el resultado es un **empate**.

## Estructura del repositorio

```
ProyectoJuego/
├── juego.py         ← menú y partida completa en modo local (solo input y print)
├── game_logic.py    ← toda la lógica del juego, en funciones sin input ni print
├── server.py        ← servidor TCP: usa las funciones de game_logic.py
├── client.py        ← cliente TCP: envía la jugada y muestra el resultado
├── diseno/          ← diagramas .rap de la Fase 2 (DF1, DF2, DF3)
├── LICENSE
└── README.md
```

## Cómo ejecutarlo

Requiere Python 3 (solo se usa la biblioteca estándar; no hay que instalar nada).

### Modo local (una sola computadora)

```
python juego.py
```

1. Elegir `1` en el menú.
2. Escribir `5` como número de jugadores conectados.
3. Elegir los puntos por captura (por ejemplo `100`).
4. Elegir los **segundos por ciclo** (cada vez que juegan los cinco pasa ese tiempo): `300` = partida rápida (1 ciclo por ronda), `60` = media, `30` = ronda larga.
5. En cada turno, el jugador que aparece escribe una dirección: `1` arriba, `2` abajo, `3` izquierda, `4` derecha (también valen `W`, `S`, `A`, `D`). Escribir `salir` cancela la partida y vuelve al menú.

Si el jugador escribe algo inválido o choca con una pared, el programa avisa y **vuelve a pedir la jugada**.

### Modo en red (servidor y cliente)

En una terminal (o en la máquina servidor):

```
python server.py
```

En otra terminal (o en otra máquina de la red LAN):

```
python client.py                  # servidor en la misma máquina
python client.py 192.168.56.10    # servidor en otra máquina
```

El cliente pide su número de jugador (1 a 5) y la dirección de cada jugada. El servidor valida la jugada con `game_logic.py` y devuelve el resultado. El puerto es el `5000` de la arquitectura de la Fase 2 (se puede cambiar: `python server.py 5050` y `python client.py 127.0.0.1 5050`).

## Pruebas rápidas

| Qué probar | Qué se espera |
|---|---|
| En el menú, escribir `5` | «Opcion invalida: use 1 o 2» y vuelve a pedir la opción |
| Jugadores conectados: `4` | «Se necesitan cinco jugadores» y vuelve a preguntar |
| Puntos por captura: `-3` | «Puntos de captura no pueden ser negativos» |
| Turno del Pac-Man (ronda 1): `x` | «Error de formato: direccion invalida» y vuelve a pedir |
| Turno del Pac-Man (ronda 1): `1` | «Movimiento bloqueado: pared» (hay una pared en 12,9) |
| Turno de un fantasma en una esquina, yendo hacia afuera | «Movimiento rechazado: fuera del laberinto» |
| Cualquier dirección válida | «Movimiento aceptado» y, si hay bolita, «Bolita recogida: +50 puntos» |
| Terminar las 5 rondas | «GANADOR: JUGADOR n» o «EMPATE en primer lugar entre los jugadores …» |
| Cliente: jugador `7` | «Error de jugador: ID no conectado» |

## Funciones y diagramas de la Fase 2

### game_logic.py (sin `input` ni `print`)

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `convertir_entero` | game_logic.py | texto | número entero o `None` | DF1 y DF3 (entradas numéricas) |
| `leer_direccion` | game_logic.py | texto | dirección 1 a 4 o `None` | DF2 (validar formato) |
| `dentro_del_laberinto` | game_logic.py | x, y | `True` o `False` | DF2 (fuera del laberinto) |
| `es_pared` | game_logic.py | x, y | `True` o `False` | DF2 (pared) |
| `casillas_libres` | game_logic.py | nada | lista de casillas sin pared | DF1 (bolitas) |
| `calcular_destino` | game_logic.py | x, y, dirección | casilla destino (nx, ny) | DF2 (nx, ny) |
| `crear_partida` | game_logic.py | valor de captura, segundos por ciclo | diccionario `estado` | DF1 (puntos y ronda en 0/1) |
| `preparar_ronda` | game_logic.py | estado, ronda | nada (actualiza el estado) | DF1 y DF3 (rol_pacman = ronda) |
| `jugadores_en_juego` | game_logic.py | estado | lista de jugadores que pueden mover | DF1 (vivo1 a vivo5) |
| `nombre_rol` | game_logic.py | estado, jugador | «Pac-Man» o «Fantasma» | DF1 |
| `validar_movimiento` | game_logic.py | estado, jugador, dirección | (aceptado, mensaje) | DF2 |
| `aplicar_movimiento` | game_logic.py | estado, jugador, dirección | nada (mueve al jugador) | DF2 (x ← nx, y ← ny) |
| `recoger_bolita` | game_logic.py | estado, jugador | puntos ganados (0 o 50) | DF1 (bolitas) |
| `resolver_capturas` | game_logic.py | estado | lista de fantasmas capturados | DF1 (captura) |
| `jugar_turno` | game_logic.py | estado, jugador, texto de dirección | (aceptado, lista de mensajes) | DF2 y DF1 (un turno completo) |
| `avanzar_tiempo` | game_logic.py | estado | nada (resta tiempo y suma segundos vivos) | DF1 (restante, s1 a s5) |
| `estado_de_ronda` | game_logic.py | estado | «continua», «fin_captura» o «fin_tiempo» | DF3 |
| `puntos_por_supervivencia` | game_logic.py | segundos | puntos del fantasma | DF1 (20 por 5 s y bono de 200) |
| `cerrar_ronda` | game_logic.py | estado | diccionario de puntos ganados por fantasma | DF1 |
| `hay_otra_ronda` | game_logic.py | estado | `True` o `False` | DF3 (ronda < 5) |
| `pasar_a_siguiente_ronda` | game_logic.py | estado | nada (rota el Pac-Man) | DF3 |
| `determinar_ganador` | game_logic.py | diccionario de puntos | (mayor puntaje, lista de ganadores) | DF3 |
| `hay_empate` | game_logic.py | lista de ganadores | `True` o `False` | DF3 (empate en primer lugar) |
| `tablero_en_texto` | game_logic.py | estado | texto del laberinto | (presentación) |

### juego.py, server.py y client.py

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `pedir_jugadores_conectados` | juego.py | nada | 5 | DF1 (conectados = 5) |
| `pedir_valor_captura` | juego.py | nada | puntos por captura | DF1 (valor_captura ≥ 0) |
| `pedir_segundos_por_ciclo` | juego.py | nada | segundos (5 a 300) | DF1 (segundos transcurridos) |
| `pedir_jugada` | juego.py | estado, jugador | `True`, o `False` si escribe «salir» | DF2 (repetir hasta jugada válida) |
| `mostrar_inicio_ronda`, `mostrar_fin_ronda`, `mostrar_ganador` | juego.py | estado o puntos | nada (imprime) | DF1 y DF3 (mensajes) |
| `jugar_ronda` | juego.py | estado | `True`, o `False` si cancelan | DF1 (loop de la ronda) |
| `jugar_partida` | juego.py | nada | nada | DF1 (partida completa) |
| `main` | juego.py | nada | nada | DF1 (menú 1 Jugar / 2 Salir) |
| `crear_socket_servidor` | server.py | puerto | socket en escucha | Arquitectura (TCP, puerto 5000) |
| `procesar_mensaje` | server.py | estado, texto del cliente | texto de respuesta | Arquitectura (mensajes CONECTAR y MOV) |
| `respuesta_conexion`, `respuesta_movimiento` | server.py | estado, jugador (y dirección) | texto de respuesta | Arquitectura; usa `jugar_turno` (DF2) |
| `atender_cliente` | server.py | conexión, estado | nada | Arquitectura (recibir y enviar) |
| `conectar`, `enviar` | client.py | ip y puerto / archivo y mensaje | archivo / respuesta | Arquitectura (conectar y enviar) |
| `pedir_numero_jugador`, `pedir_direccion` | client.py | nada | jugador / dirección | DF2 (formato) |

## Cambios desde la Fase 3

- `game_logic.py` pasó de dos funciones de prueba (DF2 y DF3 con `input`) a **24 funciones sin `input` ni `print`**. El estado de la partida está en un diccionario y el laberinto en una lista de textos.
- `juego.py` ya tiene la **partida completa**: 5 rondas, rotación del Pac-Man, bolitas, capturas, puntos por supervivencia, ganador y empate. Solo maneja el menú y la interacción.
- `server.py` y `client.py` dejaron de ser comentarios: ahora usan sockets TCP. El servidor procesa cada jugada con `game_logic.jugar_turno`, sin repetir la lógica.
- Se añadió el laberinto de 25 x 21 con paredes (la pared de prueba 12,9 de DF2 está incluida).

## Decisiones al pasar los diagramas a un juego jugable

- **Turnos:** los diagramas simulaban el tiempo con «segundos transcurridos». En el juego, cada vez que juegan todos los participantes pasa un tiempo (**segundos por ciclo**). Con 30 segundos una ronda dura 10 ciclos; con 300, un ciclo.
- **Capturas:** solo el Pac-Man captura. Un fantasma capturado deja de jugar el resto de la ronda y no suma más segundos de supervivencia.
- **Bolitas:** las pueden recoger el Pac-Man y los fantasmas vivos (DF1 les permite sumar puntos por bolitas).
- **Modo en red:** el servidor atiende a un cliente a la vez y procesa sus jugadas; el ciclo completo de cinco jugadores en red queda para las siguientes fases.

## Video de avance

[Pegar aquí el enlace del video]

## Licencia

Este proyecto se publica bajo la licencia **MIT** (archivo `LICENSE`).

## Créditos y declaración de autoría

- **Autoría:** el diseño del juego, los requisitos y los diagramas RAPTOR de las Fases 1 y 2 son del equipo.
- **Código de terceros:** ninguno. Solo se usa la biblioteca estándar de Python (`socket`, `sys`).
- **Recursos visuales:** ninguno; el tablero se dibuja con texto.
- **Herramientas de IA:** se usó **Claude (Anthropic)** para traducir los diagramas DF1, DF2 y DF3 a funciones de Python, escribir `server.py`, `client.py` y este README, y proponer el laberinto de 25 x 21. El equipo revisó el código contra los diagramas de la Fase 2 y lo probó con las pruebas rápidas de este README.
