# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e): la Catedral de la Llama Velada (datos; servidor en server_catedral.py, cliente en
client_catedral.py).

La historia
-----------
La Catedral de la Llama Velada está en lo alto del Monte de la Llama, al final de la Necrópolis. Aquí acaba el camino de
las barcas blancas: los niños que cantan bien suben a pie por las Puertas y entran por la puerta grande «a cantarle a la
Santa». La Santa es la Madre Ilse, que cuidaba de los huérfanos: la Iglesia la convirtió en una santa viviente de cera y
velas que nunca se apagan, y ahora «protege» a los niños sellándolos en cera (HISTORIA.md, 2.3). Los santos de cera que
hay en la Catedral son niños. Debajo, en el laboratorio (II-e2), el Hermano Bastian los hace.

El Hermano Bastian, el Inquisidor, guarda la nave: castiga con el mangual y con hogueras, y a quien se cura le marca. Él
tapió a Ezequiel (eco de la Cripta de los Cantores) y cerró la Reja del Coro. Lleva colgada la llave de la sacristía,
por donde se baja al laboratorio.

El plano (80×50; la fachada mira al oeste, a la Necrópolis)
--------
- El atrio, delante de la fachada: la gracia, las estatuas de los santos fundadores y los cirios de los peregrinos.
- La nave: dos filas de columnas, bancos a los lados y braseros. La arena de Bastian (jefes.ARENAS['nave']).
- El crucero (con la nave, la arena: de la puerta grande a la puerta del pasillo del coro). Al norte, la sacristía, cerrada con una reja ('D'): la llave la lleva Bastian. Dentro, el atril con el
  libro de la sacristía y, en el fondo, la escalera que baja al laboratorio (II-e2). Al sur, la puerta del coro, por
  donde llega el Camino del Coro (zonas.LINKS 'coro').
- El presbiterio, al este, tras la reja del presbiterio ('V'): el altar de la Santa entre velas, y alrededor, de pie
  contra las paredes, los santos de cera. Desde la nave se ve, pero la reja no se abre desde aquí (II-e3: se llega
  por debajo, desde el laboratorio).
- Detrás del presbiterio, la puerta de atrás de la Catedral, con un rastrillo ('Q') que solo sube cuando cae la Santa:
  da al Camino de los Peregrinos (atajos.GATES['peregrinos']). Así no se entra al presbiterio rodeando la Catedral.
"""
from pueblos import Canvas

DOORS = {'sacristia': 'D', 'presbiterio': 'V', 'atras': 'Q'}
W, H = 80, 50
NAVE = (20, 12, 41, 38)          # la nave (x0, y0, x1, y1 por dentro)


def _plan():
    c = Canvas(W, H)
    # ---- el atrio, delante de la fachada: losas, estatuas y cirios
    c.fill(0, 14, 18, 36, ',')
    for (x, y) in ((4, 16), (4, 34), (12, 16), (12, 34)):
        c.put(x, y, 'S')                     # los santos fundadores
    for (x, y) in ((16, 20), (16, 30), (8, 18), (8, 32)):
        c.put(x, y, 'l')                     # cirios de los peregrinos
    c.put(6, 25, 'G')                        # la gracia: la Catedral de la Llama Velada
    # ---- la nave
    x0, y0, x1, y1 = NAVE
    c.house(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
    for y in range(23, 28):
        c.put(x0 - 1, y, '.')                # la puerta grande
    for x in range(x0 + 2, x1, 4):
        c.put(x, 17, 'P')
        c.put(x, 33, 'P')                    # las dos filas de columnas
    for x in range(x0 + 1, x1, 2):
        for y in (13, 15, 35, 37):
            if c.get(x, y) == '.':
                c.put(x, y, 'n')             # los bancos, en las naves de los lados
    for (x, y) in ((x0 + 4, 21), (x0 + 4, 29), (x0 + 12, 21), (x0 + 12, 29)):
        c.put(x, y, 'F')                     # braseros
    # ---- el crucero: de norte a sur, con la sacristía al norte y la puerta del coro al sur
    c.house(41, 1, 51, 49)
    for y in range(y0, y1 + 1):
        c.put(41, y, '.')                    # abierto a la nave
    # la sacristía (al norte), cerrada con una reja
    for x in range(42, 51):
        c.put(x, 10, '#')
    for x in (45, 46, 47):
        c.put(x, 10, 'D')
    c.put(43, 3, 'B')
    c.put(44, 3, 'B')
    c.put(46, 6, 'J')                        # el atril con el libro de la sacristía
    c.put(49, 3, 'k')
    c.put(49, 4, 'k')                        # cajas de velas
    c.put(42, 8, 'u')
    # el pasillo del coro (al sur), tras una puerta, y la puerta del coro al final, donde llega el Camino del Coro
    for x in range(42, 51):
        if x not in (45, 46, 47):
            c.put(x, 40, '#')
    for x in (45, 46, 47):
        c.put(x, 49, '.')
    c.put(43, 46, 'l')
    c.put(49, 46, 'l')
    # ---- el presbiterio, tras su reja: el altar de la Santa y los santos de cera
    c.house(51, 11, 71, 39)
    for y in range(14, 37):
        c.put(51, y, 'V')                    # la reja del presbiterio
    c.put(64, 25, 'A')                       # el altar
    for (x, y) in ((60, 21), (60, 29), (66, 20), (66, 30), (68, 25), (57, 25)):
        c.put(x, y, 'l')                     # velas que nunca se apagan
    for x in range(54, 70, 3):
        c.put(x, 12, 'Z')
        c.put(x, 38, 'Z')                    # los santos de cera, de pie contra las paredes
    c.put(70, 16, 'Z')
    c.put(70, 34, 'Z')
    # ---- detrás: la puerta de atrás de la Catedral, al Camino de los Peregrinos
    c.fill(71, 23, 79, 27, '.')
    c.fill(72, 22, 79, 22, '#')
    c.fill(72, 28, 79, 28, '#')
    for y in range(23, 28):
        c.put(71, y, 'Q')                    # el rastrillo de la puerta de atrás (se abre al caer la Santa)
    return [''.join(r) for r in c.g]


PLAN = _plan()
CENTER = (W // 2, H // 2)

# lo que se lee con [E] (marca → texto)
LOOK = {
    'sacristia': ('La reja de la sacristía', 'Una reja con la llama roja de la Iglesia en la cerradura. Detrás, una mesa '
                  'con un libro abierto y, al fondo, una escalera que baja. Sube de ella un olor a cera caliente y a '
                  'otra cosa. La llave la lleva el Hermano Bastian.'),
    'presbiterio': ('La reja del presbiterio', 'Al otro lado, el altar de la Santa entre cientos de velas encendidas. '
                    'Alrededor, de pie contra las paredes, hay santos de cera del tamaño de un niño. Algunos tienen la '
                    'boca abierta, como si cantaran. Esta reja no tiene cerradura por este lado.'),
    'libro': ('El libro de la sacristía', 'Cuentas de cera, con la letra cuidadosa del Hermano Bastian. «Luna nueva: tres '
              'que cantan, del Muelle. Uno no aguantó el baño. Dos, a la Madre.» Y más abajo: «La Madre pide más. Abajo '
              'no cabe nadie más de pie: que Lázaro baje a los viejos al osario». La última hoja dice solo: «Odo lo sabe».'),
    'santo': ('Un santo de cera', 'Del tamaño de un niño, con una vela encendida entre las manos. La cera está fría pero '
              'blanda, y por debajo se ve algo más oscuro, como una sombra. En el pie, con letra de monje: «Tomé, de '
              'los Palafitos. Cantaba en la barca».'),
    'atras': ('El rastrillo de la puerta de atrás', 'Un rastrillo bajado, con la llama roja de la Iglesia. Por aquí '
              'salen los peregrinos hacia el desierto con el oro de la Catedral. No hay palanca por este lado.'),
    'santos': ('Los santos fundadores', 'Estatuas de piedra de los que fundaron la Iglesia de la Llama Velada. Debajo, '
               'grabado: «Manolo murió porque quiso. Nosotros cantamos para que no se le olvide».'),
}


# ------------------------------------------------------------ en el mundo
def find(ch):
    return [(x, y) for y, row in enumerate(PLAN) for x, c in enumerate(row) if c == ch]


def off(ch, i=0):
    x, y = find(ch)[i]
    return x - CENTER[0], y - CENTER[1]


def origin():
    import mundo
    pl = mundo.PLACE_BY_KEY['catedral']
    return pl['x'] - W // 2, pl['y'] - H // 2


def tiles(ch):
    sx, sy = origin()
    return [(sx + x, sy + y) for (x, y) in find(ch)]


def px(ch):
    from data import TILE
    return [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in tiles(ch)]


def cells(opened):
    """La capa 'catedral' de BigMap.over: las rejas abiertas quedan como suelo limpio."""
    from data import T_FLOOR
    return {t: (T_FLOOR, 0) for d in opened if d in DOORS for t in tiles(DOORS[d])}
