# Nocturna — diario de desarrollo

Este archivo dice **por dónde vamos**. Cualquier conversación (con Claude o sin él) que toque el juego
debe leerlo primero y actualizarlo al terminar cada paso. Lo más reciente va arriba en "Estado actual".

## Estado actual

- **Fase en curso:** A (mazmorras únicas + arenas únicas de jefes finales + mapa más grande).
- **Último paso terminado:** ver el registro de abajo.
- **Siguiente paso:** el primero sin marcar de la lista de la fase A.

## Decisiones del usuario

- Modo historia futuro: estilo Elden Ring "normal" (un mundo y una trama). Las historias de cada personaje
  son un extra: completarlas da bonificadores o habilidades nuevas a ese personaje.
- Gráficos: seguir dibujando por código (sin sprites ni imágenes).
- Orden de trabajo:
  - **A)** mazmorras únicas (una arena + un jefe propio por cada arma única, estilo Placidusax),
    arenas únicas para cada jefe final, mapa más grande.
  - **B)** gráficos, animaciones más trabajadas, escenarios animados.
  - **C)** menús.
  - **D)** mecánicas y contenido (eventos, regiones, modificadores, bestiario, retos diarios...).
  - Después: hablar del modo historia.

## Fase A — lista de tareas

- [x] Arreglar cierre al usar habilidades (eventos `ucast`/`form`/`song` sin coordenadas en `snapshot`).
- [x] Registro de errores en `~/.local/share/nocturna/errores.log` (`main.log_error`, `server.srv_log_error`).
- [x] `mazmorras.py`: datos de los 8 jefes de mazmorra (`DBOSSES`), ataques propios (`DB_SPECIAL`) y arenas (`DUNGEON_ARENAS`).
- [ ] Generar cada mazmorra como una arena única (en `worldgen.py`), sin pasillos.
- [ ] Servidor: jefe de mazmorra dormido → cinemática → fase 2 con cambio de escenario → suelta el arma única.
- [ ] Ataques propios de los 8 jefes de mazmorra (servidor).
- [ ] Dibujo de los 8 jefes y sus cinemáticas (cliente).
- [ ] Fondos animados de cada arena de mazmorra (cliente).
- [ ] Arenas únicas de los 4 jefes finales (suelo, decoración, fondo animado, cambio en fase 2).
- [ ] Mapa más grande.
- [ ] Pruebas automáticas sin errores + capturas revisadas.

## Cómo probar

- Arrancar: `./jugar.sh` (crea `.venv` con `/usr/bin/python3` la primera vez).
- Pruebas sin ventana: `SDL_VIDEODRIVER=dummy` y `HOME` apuntando a una carpeta temporal para no tocar
  el guardado real (`~/.local/share/nocturna/progreso.json`).

## Registro

- **2026-12-03** — Arreglado el cierre con habilidades (Q/R/C). Añadido registro de errores. Creado `mazmorras.py`.
  Proyecto pasado del disco de clase (Mint) a este Arch; `.venv` recreado con Python 3.14 + pygame-ce 2.5.8.
