# -*- coding: utf-8 -*-
"""Modo historia, H4f: la Perrera Real (datos; servidor en server_perrera.py, cliente en client_perrera.py).

La historia
-----------
La Perrera Real es un pabellón de caza que el Rey levantó en el Bosque Umbrío hace mil años, cuando aún había reyes que
cazaban. Ahora solo queda un perro: Lisandro, el Lobo de la Corona, encadenado a un poste en el fondo del foso. Lo cuida
la Guardia Gris; el montero mayor, Ilario, guarda la llave del foso y lleva el libro de lo que come el perro. Lady
Corvina, desde el Castillo Gris, escogía qué niños de la Cosecha bajaban aquí en el carro. Nico y Liebre iban a ser los
siguientes.

Lisandro es el hijo pequeño de Manolo (HISTORIA.md, 2.3): el Rey lo encadenó, le metió un gran Resquicio en el pecho y lo
hizo su perro de caza. Ya no recuerda que fue humano. Cuando cae, su Resquicio no se queda en el suelo: busca tu mano. No
te pudre: te da tu primer Don divino (dones.py). El protagonista todavía no sabe por qué.

El sitio (52×46; la puerta, al este, da a un sendero que sale al camino del Castillo Gris a las Ruinas)
--------
- El patio: el carro de la Cosecha (una jaula de barrotes sobre ruedas), la hoguera de los perreros, barriles y paja.
- La casa del montero, al noreste: su cama, su hogar, el armero de lanzas de caza y, en la mesa, el libro de la Perrera.
- Las perreras, al sur: un pasillo y jaulas de perro, demasiado pequeñas para perros.
- El foso, al oeste: un círculo hundido rodeado de muro, cerrado con un rastrillo ('R'). Se abre con la llave del montero
  (cuando cae Ilario). Dentro, el poste de la cadena: la arena de Lisandro (jefes.ARENAS['foso']).
"""
import math
from pueblos import Canvas

# puertas que se abren (marca del plano)
DOORS = {'foso': 'R'}

# la guarnición: marca → clase de enemigo
GARRISON = {'1': 'gris_soldado', '2': 'sabueso_rey', '3': 'gris_ballestero', '4': 'gris_montero'}

FOSO_C = (15, 17)       # centro del foso en el plano (el poste de la cadena)


def _plan():
    c = Canvas(52, 46)
    c.house(1, 1, 50, 44)
    for (x0, y0) in ((0, 0), (46, 0), (0, 40), (46, 40)):        # torretas de las esquinas
        c.fill(x0, y0, x0 + 4, y0 + 4, '#')
    c.put(50, 25, '.')
    c.put(50, 26, '.')
    # el foso: suelo hundido en círculo, muro alrededor y el rastrillo al este
    fx, fy = FOSO_C
    for y in range(2, 32):
        for x in range(2, 30):
            d = math.hypot(x - fx, y - fy)
            if d <= 11.2:
                c.put(x, y, '.')
            elif d <= 12.6:
                c.put(x, y, '#')
    for y in (16, 17, 18):
        for x in range(25, 30):
            if c.get(x, y) == '#':
                c.put(x, y, 'R')
    c.put(fx, fy, 'P')                                   # el poste de la cadena
    for (x, y) in ((10, 12), (19, 21), (8, 20), (21, 11), (13, 25), (17, 8), (6, 15), (24, 22)):
        c.put(x, y, 'b')
    # la casa del montero
    c.house(31, 3, 47, 14, doors=[(39, 14)])
    c.put(33, 5, 'E')
    c.put(45, 5, 'H')
    c.put(37, 8, 't')
    c.put(41, 8, 'L')                                    # el libro de la Perrera
    c.put(46, 10, '&')
    c.put(32, 12, 'k')
    c.put(33, 12, 'u')
    c.put(39, 11, '4')                                   # Ilario, el montero
    # las perreras: pasillo y jaulas
    c.house(4, 32, 47, 43, doors=[(40, 32)])
    for x in range(5, 47):
        c.put(x, 36, 'V')
    for x in (9, 14, 19, 24, 29, 34, 39):
        for y in range(37, 43):
            c.put(x, y, '#')
    c.put(16, 36, 'Z')                                   # la jaula del zapato
    for (x, y) in ((6, 39), (11, 41), (16, 40), (21, 38), (27, 41), (31, 39), (36, 40), (43, 38)):
        c.put(x, y, 'b')
    for (x, y) in ((7, 41), (12, 38), (22, 41), (32, 41), (37, 38), (44, 41)):
        c.put(x, y, 'h')
    c.put(12, 34, '1')
    c.put(30, 34, '2')
    c.put(18, 33, '2')
    # el patio
    c.put(44, 21, 'c')                                   # el carro de la Cosecha
    c.put(37, 25, 'F')
    c.put(35, 23, '1')
    c.put(39, 27, '2')
    c.put(43, 28, '2')
    c.put(45, 17, '3')
    for (x, y) in ((48, 18), (48, 19), (33, 29), (34, 29)):
        c.put(x, y, 'u')
    for (x, y) in ((47, 29), (46, 30), (32, 17)):
        c.put(x, y, 'h')
    for (x, y) in ((49, 22), (49, 29), (31, 20)):
        c.put(x, y, 'l')
    return [''.join(r) for r in c.g]


PLAN = _plan()
CENTER = (len(PLAN[0]) // 2, len(PLAN) // 2)


def find(ch):
    return [(x, y) for y, row in enumerate(PLAN) for x, c in enumerate(row) if c == ch]


def off(ch, i=0):
    x, y = find(ch)[i]
    return x - CENTER[0], y - CENTER[1]


LOOK = {
    'carro': ('voz', 'El carro de la Cosecha: una jaula de barrotes sobre ruedas. Por dentro, los barrotes tienen marcas de '
                     'dientes pequeños. Aquí iban a traer a Nico y a Liebre.'),
    'libro': ('voz', 'El libro de la Perrera. La última página: «Cosecha de Espigal: ninguno (la aldea, arrasada). Diezmo de '
                     'Brezal: dos, pendientes (Nico, nueve años; Liebre, ocho)». Las páginas van hacia atrás. Cosecha tras '
                     'Cosecha. Mil años de páginas, con la misma letra.'),
    'jaula': ('voz', 'Una jaula de perro, demasiado pequeña para un perro. En el rincón hay un zapato de niño, de cuero, con '
                     'la suela gastada.'),
    'foso': ('voz', 'Un rastrillo de hierro cierra el foso. Al otro lado, en la oscuridad, algo grande respira y arrastra una '
                    'cadena. El montero tendrá la llave.'),
}


# ------------------------------------------------------------ en el mundo
def origin():
    import mundo
    pl = mundo.PLACE_BY_KEY['perrera']
    return pl['x'] - len(PLAN[0]) // 2, pl['y'] - len(PLAN) // 2


def tiles(ch):
    sx, sy = origin()
    return [(sx + x, sy + y) for (x, y) in find(ch)]


def px(ch):
    from data import TILE
    return [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in tiles(ch)]


def cells(opened):
    """La capa 'perrera' de BigMap.over: las puertas abiertas quedan como suelo limpio."""
    from data import T_FLOOR
    return {t: (T_FLOOR, 0) for d in opened if d in DOORS for t in tiles(DOORS[d])}


def garrison():
    out = []
    for ch in sorted(GARRISON):
        for (x, y) in px(ch):
            out.append((GARRISON[ch], x, y))
    return out


def foso_tile():
    sx, sy = origin()
    return sx + FOSO_C[0], sy + FOSO_C[1]
