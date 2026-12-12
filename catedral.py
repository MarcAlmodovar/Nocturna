# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e): la Catedral de la Llama Velada (datos; servidor en server_catedral.py, cliente en
client_catedral.py). Rehecha el 2026-12-11 como escenario entero (el usuario: «que los castillos sean escenarios enteros,
que sean gigantes»; unos 30 minutos la primera vez). El recorrido y por qué va así, en CATEDRAL.md.

La historia
-----------
La Catedral de la Llama Velada está en lo alto del Monte de la Llama, al final de la Necrópolis. Aquí acaba el camino de
las barcas blancas: los niños que cantan bien suben a pie por las Puertas y entran «a cantarle a la Santa». La Santa es
la Madre Ilse, que cuidaba de los huérfanos: la Iglesia la convirtió en una santa viviente de cera y velas que nunca se
apagan, y ahora «protege» a los niños sellándolos en cera (HISTORIA.md, 2.3). Los santos de cera son niños. Debajo, en
el laboratorio (II-e2), los hacen. El Hermano Bastian, el Inquisidor, guarda la nave.

El plano (240×180; la fachada mira al oeste, a la Necrópolis). Todo el recinto está en alto (altura 1) sobre el monte;
las Galerías Altas y el Coro Alto, más arriba (3). Se recorre así (CATEDRAL.md):
- **La Escalinata** sube del camino al **Atrio** (gracia): los santos fundadores, los cirios de los peregrinos y la
  **Puerta Grande**, atrancada por dentro (se abre desde el Nártex: el atajo de vuelta).
- Al norte del Atrio, **el Cementerio de los Hermanos**, y detrás **el Claustro de los Cantores** (gracia en el jardín):
  el dormitorio de los niños (camas pequeñas con cintas), el aula de canto, el refectorio y la celda del maestro de
  capilla (la del Hermano Odo, que se fue; quedan sus cosas).
- Al este del Claustro, **la Cerería**: calderos de cera, secaderos de velas, tinajas y moldes del tamaño de un niño. La
  guarda el Hermano Fabián, el Cerero Mayor (élite; maestro del Hermano Cirilo).
- Detrás, **el Patio de las Campanas** y **el Campanario**: dos plantas hacia arriba (la sala de las cuerdas y la de
  las campanas). De arriba sale el paso del tejado a **las Galerías Altas**, sobre la nave por el norte.
- Las Galerías llevan al **Coro Alto**, con el órgano, y de allí se baja al **Nártex** (gracia), delante de la nave.
- **La Nave** y el crucero: la arena del Hermano Bastian (jefes.ARENAS['nave']). Al norte del crucero, **la
  sacristía** tras su reja (la llave la lleva Bastian; de ella bajará la escalera al laboratorio, II-e2). Al sur, **el
  pasillo del coro**, que sale por la puerta del coro al Camino del Coro (la Reja del Coro, atajos 'coro').
- Al este, tras su reja, **el presbiterio**: el altar de la Santa y los santos de cera (II-e3). Detrás, el rastrillo
  de la puerta de atrás (sube al caer Ilse) y **el Patio de los Peregrinos**, de donde sale el camino al desierto.
- Fuera del camino, al sur del Atrio: **el Quemadero** (estacas y hogueras) y **la Casa de la Inquisición** (el
  tribunal, las celdas de los herejes y el libro de herejes).
"""
from pueblos import Canvas

W, H = 240, 180
CENTER = (W // 2, H // 2)

# puertas que se abren: clave → marca. La Puerta Grande se abre desde dentro (el Nártex); la sacristía, con la llave de
# Bastian; el presbiterio no se abre desde la nave (II-e3); el rastrillo de atrás, al caer Ilse.
DOORS = {'puerta': 'R', 'sacristia': 'D', 'presbiterio': 'V', 'atras': 'Q'}
# las del laboratorio (II-e2), que se abren desde un lado: clave → (planta, marca, lado desde el que se abren). La
# portezuela de servicio, de la Bajada al rellano de la sacristía (atajo); la reja del Pasadizo de los Viejos, del
# laboratorio al Osario de Lázaro (atajo a la Necrópolis)
FLOOR_DOORS = {'servicio': ('ct_banos', '$', 'sur'), 'osario': ('ct_coro', 'X', 'este')}

# la guarnición: marca → clase de enemigo (data.ENEMIES), y su nivel
GARRISON = {'1': 'llama_hermano', '2': 'llama_penitente', '3': 'llama_ballestero', '4': 'templario', '5': 'inquisidor',
            '6': 'banshee', '7': 'cerero_mayor', '8': 'banera'}
GLEVEL = 5

# las plantas: el Campanario (dos pisos hacia arriba) y el laboratorio de santos (dos hacia abajo, II-e2)
SURFACE = 'catedral'
OSARIO = 'osario_lazaro'              # el sitio de la Necrópolis (sitios.py) al que sale el Pasadizo de los Viejos
FLOOR_DEFS = [
    ('ct_cuerdas', 'Campanario: la sala de las cuerdas', (96, 84, 76), None),
    ('ct_campanas', 'Campanario: las campanas', (110, 104, 120), None),
    ('ct_banos', 'El laboratorio de santos: los Baños de Cera', (124, 98, 76), None),
    ('ct_coro', 'El laboratorio de santos: el Coro de Cera', (112, 96, 88), 'Bajo el Altar de la Santa'),
]
SECTIONS = [SURFACE] + [k for k, _, _, _ in FLOOR_DEFS]
# escaleras: (parte, marca, 'dn'/'up', hacia dónde sales) y cómo se unen
STAIRS = [(SURFACE, '^', 'up', (0, 1)), (SURFACE, '}', 'up', (-1, 0)),
          ('ct_cuerdas', '>', 'dn', (0, -1)), ('ct_cuerdas', '<', 'up', (0, 1)),
          ('ct_campanas', '>', 'dn', (0, -1)), ('ct_campanas', '{', 'dn', (1, 0)),
          (SURFACE, '>', 'dn', (0, 1)), (SURFACE, 'v', 'dn', (0, -1)),
          ('ct_banos', '<', 'up', (0, 1)), ('ct_banos', '>', 'dn', (0, -1)),
          ('ct_coro', '<', 'up', (0, 1)), ('ct_coro', '^', 'up', (-1, 0)), ('ct_coro', '{', 'up', (1, 0)),
          (OSARIO, '>', 'dn', (0, -1))]
LINKS = [((SURFACE, '^'), ('ct_cuerdas', '>')), (('ct_cuerdas', '<'), ('ct_campanas', '>')),
         (('ct_campanas', '{'), (SURFACE, '}')),
         ((SURFACE, '>'), ('ct_banos', '<')), (('ct_banos', '>'), ('ct_coro', '<')),
         (('ct_coro', '^'), (SURFACE, 'v')), (('ct_coro', '{'), (OSARIO, '>'))]

# lo que se mira con [E]: (parte, marca) → clave de LOOK
LOOKS = {(SURFACE, 'J'): 'libro', (SURFACE, 'Z'): 'santo', (SURFACE, 'S'): 'santos', (SURFACE, 'Y'): 'camas', (SURFACE, 'N'): 'celda',
         (SURFACE, 'M'): 'pedidos', (SURFACE, 'L'): 'herejes', (SURFACE, 'z'): 'moldes', (SURFACE, 'O'): 'organo',
         (SURFACE, 'A'): 'altar',
         ('ct_campanas', 'C'): 'campanas',
         ('ct_banos', 'y'): 'nombres', ('ct_banos', 'q'): 'tinas', ('ct_banos', 'j'): 'sangre', ('ct_banos', 'p'): 'lucan',
         ('ct_coro', 'r'): 'tilo', ('ct_coro', 'e'): 'hueco', ('ct_coro', 'i'): 'viejos', ('ct_coro', 'A'): 'coro'}

# zonas del plano (x0, y0, x1, y1, incluidas), para el plano y las pruebas
ATRIO = (15, 62, 44, 118)
NARTEX = (45, 62, 56, 104)
NAVE = (57, 76, 99, 104)
CRUCERO = (100, 44, 114, 176)
PRESB = (114, 70, 142, 110)
CLAUSTRO = (50, 3, 100, 58)
CERERIA = (101, 3, 168, 40)
CAMPANAS = (169, 3, 236, 66)
GALERIA = (57, 68, 99, 75)
SUR = (15, 119, 99, 176)
PEREGRINOS = (143, 70, 236, 110)


def _plan():
    c = Canvas(W, H)
    h = Canvas(W, H, '0')
    # ================= el recinto, en alto, con su muralla; fuera, el monte
    h.fill(14, 2, 237, 177, '1')
    c.fill(14, 2, 237, 177, '.')
    for x in range(14, 238):
        c.put(x, 2, '#')
        c.put(x, 177, '#')
    for y in range(2, 178):
        c.put(14, y, '#')
        c.put(237, y, '#')
    # la Escalinata: del camino (al oeste, abajo) al Atrio
    c.fill(0, 84, 13, 96, ',')
    c.fill(10, 84, 13, 96, '/')
    for y in range(84, 97):
        c.put(14, y, '/')                                       # (el último escalón, en lo alto)
    for y in (84, 96):
        c.put(6, y, 'l')                                        # los cirios de los peregrinos, al pie
    # ================= el Atrio: losas, los santos fundadores y los cirios; al norte y al sur, sus verjas
    x0, y0, x1, y1 = ATRIO
    c.fill(x0, y0, x1, y1, ',')
    for x in range(x0, x1 + 1):
        c.put(x, y0 - 1, '#')
        c.put(x, y1 + 1, '#')
    for x in (28, 29, 30, 31, 32):
        c.put(x, y0 - 1, ',')
        c.put(x, y1 + 1, ',')
    for (x, y) in ((20, 70), (20, 110), (36, 70), (36, 110), (28, 66), (28, 114)):
        c.put(x, y, 'S')
    for (x, y) in ((24, 80), (24, 100), (40, 80), (40, 100), (17, 76), (17, 104)):
        c.put(x, y, 'l')
    c.put(22, 90, 'G')                                          # la gracia: Catedral de la Llama Velada
    # ================= el Nártex, con el Coro Alto encima (al norte) y la Puerta Grande
    x0, y0, x1, y1 = NARTEX
    c.house(x0, y0, x1, y1)
    for y in range(86, 95):
        c.put(x0, y, 'R')                                       # la Puerta Grande, atrancada por dentro
    h.fill(x0, y0, x1, 71, '3')                                 # el Coro Alto (con sus muros)
    h.fill(48, 72, 53, 73, '2')
    c.fill(48, 72, 53, 75, '/')                                 # la escalera del coro (3 → 2 → 1)
    c.put(50, 64, 'O')                                          # el órgano
    c.put(51, 64, 'O')
    for x in (47, 54):
        c.put(x, 66, 'l')
    for x in range(47, 55, 2):
        c.put(x, 69, 'n')                                       # los bancos de los cantores
    for (x, y) in ((47, 100), (54, 100)):
        c.put(x, y, 'l')
    for y in range(68, 72):
        c.put(x1, y, '.')                                       # del Coro Alto a las Galerías
    h.fill(x1, 68, x1, 71, '3')
    for y in range(86, 95):
        c.put(x1, y, '.')                                       # del Nártex a la nave
    # ================= las Galerías Altas, sobre la nave por el norte (desde ellas se ve la nave, abajo)
    gx0, gy0, gx1, gy1 = GALERIA
    h.fill(gx0, gy0 - 1, gx1, gy1, '3')                         # (con su muro)
    c.fill(gx0, gy0, gx1, gy1, '.')
    for x in range(gx0, gx1 + 1):
        c.put(x, gy0 - 1, '#')
    for x in range(gx0 + 3, gx1, 8):
        c.put(x, gy0, 'l')
    c.put(gx1, 70, '}')                                         # el paso del tejado, del Campanario
    c.put(gx1, 71, '}')
    # ================= la Nave
    x0, y0, x1, y1 = NAVE
    for x in range(x0, x1 + 1):
        c.put(x, y1 + 1, '#')
    for x in range(x0 + 3, x1 - 2, 6):
        c.put(x, 81, 'P')
        c.put(x, 99, 'P')                                       # las dos filas de columnas
    for x in range(x0 + 2, x1 - 3, 2):
        for y in (77, 79, 101, 103):
            c.put(x, y, 'n')                                    # los bancos, en las naves de los lados
    for (x, y) in ((x0 + 6, 86), (x0 + 6, 94), (x0 + 22, 86), (x0 + 22, 94), (x0 + 36, 86), (x0 + 36, 94)):
        c.put(x, y, 'F')                                        # braseros
    # ================= el crucero: la sacristía al norte, el pasillo del coro al sur
    x0, y0, x1, y1 = CRUCERO
    c.house(x0, y0, x1, y1)
    for y in range(NAVE[1], NAVE[3] + 1):
        c.put(x0, y, '.')                                       # abierto a la nave
    for x in range(x0 + 1, x1):
        c.put(x, NAVE[1] - 1, '#')
        c.put(x, NAVE[3] + 1, '#')
    for x in (105, 106, 107, 108, 109):
        c.put(x, NAVE[1] - 1, 'D')                              # la reja de la sacristía
        c.put(x, NAVE[3] + 1, '.')                              # la puerta del pasillo del coro
        c.put(x, y1, '.')                                       # la puerta del coro, al Camino del Coro
        c.put(x, y1 + 1, '/')
        c.put(x, y1 + 2, '/')                                   # y sus escalones, del recinto al monte
        c.put(x, y1 + 3, '/')
    c.put(102, 46, 'B')
    c.put(103, 46, 'B')
    c.put(107, 52, 'J')                                         # el atril con el libro de la sacristía
    c.put(107, 46, '>')                                         # la escalera que baja al laboratorio (II-e2)
    c.put(108, 46, '>')
    for (x, y, k) in ((112, 46, 'k'), (112, 47, 'k'), (101, 72, 'u'), (113, 72, 'u'), (102, 60, 'l'), (112, 60, 'l')):
        c.put(x, y, k)
    for y in range(112, 170, 10):                               # (los de la puerta los apaga el aire)
        c.put(101, y, 'l')
        c.put(113, y, 'l')
    # ================= el presbiterio, tras su reja: el altar de la Santa y los santos de cera
    x0, y0, x1, y1 = PRESB
    c.house(x0, y0, x1, y1)
    for y in range(76, 105):
        c.put(x0, y, 'V')
    # (II-e3) el suelo de en medio, libre: ahí pelea la Madre Ilse (jefes.ARENAS['presbiterio'], x 116..140, y 75..101).
    # El altar va en el ábside del norte; las velas, por fuera de la pelea.
    c.put(128, 72, 'A')
    c.put(130, 104, 'v')                                        # la escalera de debajo del altar, del laboratorio
    c.put(131, 104, 'v')
    for (x, y) in ((125, 73), (131, 73), (122, 72), (134, 72), (115, 80), (115, 88), (115, 96), (141, 82), (141, 98),
                   (126, 106), (135, 106)):
        c.put(x, y, 'l')
    for x in range(117, 141, 3):
        c.put(x, y0 + 1, 'Z')
        c.put(x, y1 - 1, 'Z')
    for y in (78, 102):
        c.put(x1 - 1, y, 'Z')
    for y in range(87, 94):
        c.put(x1, y, 'Q')                                       # el rastrillo de la puerta de atrás
    # ================= el Patio de los Peregrinos: los carros del oro de la Iglesia, y la salida al desierto
    x0, y0, x1, y1 = PEREGRINOS
    for x in range(x0, x1 + 1):
        c.put(x, y0 - 1, '#')
        c.put(x, y1 + 1, '#')
    c.fill(x0, 87, x1, 93, ',')
    c.fill(x1 + 1, 87, x1 + 1, 93, '/')
    c.fill(x1 + 2, 87, x1 + 3, 93, '/')                         # los escalones de la salida al desierto
    for (x, y) in ((160, 78), (176, 78), (192, 102), (210, 78)):
        c.put(x, y, 'c')
    for (x, y) in ((150, 84), (150, 96), (200, 84), (200, 96), (230, 84), (230, 96)):
        c.put(x, y, 'l')
    # ================= el Cementerio de los Hermanos (al norte del Atrio): tumbas, árboles muertos y la verja del Claustro
    for (x, y) in [(18 + 6 * i, 8 + 7 * j) for i in range(5) for j in range(6)]:
        if (x + y) % 3:
            c.put(x, y, 'x')
    for (x, y) in ((20, 50), (40, 12), (44, 44), (16, 30)):
        c.put(x, y, 'T')
    c.fill(28, 46, 32, 60, ',')
    c.fill(32, 29, 49, 33, ',')
    # ================= el Claustro de los Cantores
    x0, y0, x1, y1 = CLAUSTRO
    c.house(x0, y0, x1, y1)
    for y in range(29, 34):
        c.put(x0, y, '.')                                       # su puerta, al Cementerio
        c.put(x1, y, '.')                                       # y la de la Cerería
    # el jardín del claustro, con su pozo, y la galería alrededor con columnas
    c.fill(64, 17, 86, 45, '"')                                 # la hierba del jardín, cuidada
    for (x, y, k) in ((75, 31, 'o'), (68, 21, 'T'), (82, 41, 'T'), (70, 40, 'f'), (80, 22, 'f'), (72, 26, 'f')):
        c.put(x, y, k)
    for x in range(63, 88, 3):
        c.put(x, 16, 'P')
        c.put(x, 46, 'P')
    for y in range(19, 46, 3):
        c.put(63, y, 'P')
        c.put(87, y, 'P')
    for x in (74, 75, 76):
        c.put(x, 16, '.')
        c.put(x, 46, '.')
    # el dormitorio de los niños (al norte): camas pequeñas en fila; en algunas, cintas atadas
    c.house(x0, y0, 76, 13, doors=[(63, 13), (64, 13)])
    for x in range(53, 75, 3):
        c.put(x, 5, 'E')
        c.put(x, 10, 'E')
    c.put(56, 7, 'Y')
    c.put(68, 8, 'Y')
    # el aula de canto: bancos, el atril del maestro
    c.house(76, y0, 90, 13, doors=[(83, 13)])
    for y in (6, 8, 10):
        for x in range(78, 89, 2):
            c.put(x, y, 'n')
    c.put(83, 4, 't')
    # la celda del maestro de capilla (la del Hermano Odo)
    c.house(90, y0, x1, 13, doors=[(92, 13)])
    c.put(97, 5, 'E')
    c.put(94, 5, 'N')                                           # lo que dejó Odo
    c.put(98, 10, 'B')
    # el refectorio (al oeste)
    c.house(x0, 15, 61, y1, doors=[(61, 24), (61, 25), (61, 48)])
    for y in range(18, 56, 4):
        c.put(54, y, 't')
        c.put(57, y, 't')
    c.put(52, 56, 'H')
    for y in range(29, 34):
        c.put(x0, y, '.')                                       # (la puerta del Cementerio cruza el refectorio)
        c.put(61, y, '.')
    # ================= la Cerería
    x0, y0, x1, y1 = CERERIA
    c.house(x0 - 1, y0, x1, y1)
    for y in range(29, 34):
        c.put(x0 - 1, y, '.')
    for (x, y) in [(108 + 9 * i, 9) for i in range(6)] + [(108 + 9 * i, 34) for i in range(6)]:
        c.put(x, y, 'H')                                        # los calderos de cera
        c.put(x + 1, y, ';')
    for x in range(110, 164, 4):
        c.put(x, 15, '&')                                       # secaderos de velas
        c.put(x, 28, '&')
    for (x, y) in ((118, 21), (122, 21), (126, 21), (140, 22), (144, 22), (148, 21)):
        c.put(x, y, 'z')                                        # moldes del tamaño de un niño
    c.put(104, 6, 'M')                                          # el libro de pedidos de cera
    for (x, y, k) in ((104, 37, 'k'), (105, 37, 'k'), (166, 37, 'u'), (166, 36, 'u'), (166, 5, 'k')):
        c.put(x, y, k)
    for y in range(19, 24):
        c.put(x1, y, '.')                                       # al Patio de las Campanas
    # ================= el Patio de las Campanas y el Campanario
    x0, y0, x1, y1 = CAMPANAS
    for x in range(x0, x1 + 1):
        c.put(x, y1 + 1, '#')
    c.fill(115, 41, 168, 68, ' ')                               # el patio sigue al sur de la Cerería, en L
    c.fill(x0, y0, x1, y1, ' ')
    c.fill(169, 19, 236, 23, ',')                               # el camino de la Cerería al Campanario
    c.fill(203, 24, 206, 26, ',')
    for (x, y, k) in ((130, 50, 'x'), (140, 56, 'x'), (150, 48, 'T'), (124, 60, 'b'), (160, 62, 'x')):
        c.put(x, y, k)
    c.house(196, 8, 214, 26, doors=[(204, 26), (205, 26)])        # el Campanario
    c.put(204, 10, '^')
    c.put(205, 10, '^')
    for (x, y, k) in ((180, 20, 'x'), (186, 44, 'x'), (222, 40, 'x'), (190, 56, 'b'), (176, 50, 'T'), (226, 14, 'T')):
        c.put(x, y, k)
    for (x, y) in ((200, 30), (210, 30)):
        c.put(x, y, 'l')
    # ================= al sur del Atrio, fuera del camino: el Quemadero y la Casa de la Inquisición
    c.fill(45, 105, 49, 119, '#')                               # (al Quemadero solo se va por la verja del Atrio)
    for (x, y) in ((20, 130), (26, 130), (32, 130), (20, 140), (26, 140), (32, 140), (38, 136)):
        c.put(x, y, 'K')                                        # las estacas
    for (x, y) in ((23, 135), (35, 133)):
        c.put(x, y, 'F')
    for (x, y) in ((22, 128), (30, 142), (36, 128), (40, 146)):
        c.put(x, y, 'b')
    c.fill(28, 119, 32, 160, ',')
    c.fill(32, 156, 49, 160, ',')
    c.house(50, 106, 99, 176, doors=[(50, 157), (50, 158), (50, 159)])
    c.house(50, 106, 99, 140, doors=[(74, 140), (75, 140)])     # el tribunal
    for y in range(116, 136, 3):
        for x in range(56, 94, 2):
            c.put(x, y, 'n')
    c.put(74, 109, 't')
    c.put(75, 109, 't')
    c.put(76, 109, 'L')                                         # el libro de herejes
    for x0_ in range(52, 92, 8):                                # las celdas de los herejes
        c.fill(x0_, 164, x0_ + 6, 175, '.')
        for x in range(x0_ + 1, x0_ + 6):
            c.put(x, 163, 'W')
        c.put(x0_ + 3, 172, 'b')
        c.fill(x0_ + 7, 163, x0_ + 7, 175, '#')
    c.fill(51, 163, 51, 175, '#')
    c.fill(93, 163, 98, 175, '#')
    # ================= fuera del recinto: el monte, al sureste (detrás del crucero y del presbiterio), y macizo el lienzo
    # entre el Claustro y las Galerías (el muro norte de la nave)
    c.fill(115, 112, W - 1, H - 1, ' ')
    h.fill(115, 112, W - 1, H - 1, '0')
    # la roca del monte alrededor del recinto: solo se sube por la Escalinata, por la escalera del coro y por la salida
    # de los peregrinos (sin ella se rodearía la Catedral por fuera, de la Escalinata a la puerta del coro)
    open_ = {(x, y) for x in range(0, 14) for y in range(84, 97)} | \
            {(x, y) for x in range(105, 110) for y in range(177, H)} | \
            {(x, y) for x in range(237, W) for y in range(87, 94)}
    rows = c.rows()
    for y in range(H):
        for x in range(W):
            if (x, y) in open_:
                continue
            if x < 14 or x > 237 or y < 2 or y > 177 or (x >= 115 and y >= 112):
                if rows[y][x] == ' ':
                    c.put(x, y, '@')                            # (la roca; '%' en Canvas es «deja el mundo»)
    c.fill(57, 59, 99, 66, '#')
    c.fill(50, 59, 56, 61, '#')
    # ================= la guarnición
    for (x, y, k) in (
            # el Cementerio
            (24, 20, '2'), (40, 36, '2'),
            # el Claustro: hermanos en la galería y en el refectorio, un ballestero junto al pozo, cantoras en el aula
            (66, 30, '1'), (84, 22, '1'), (78, 44, '1'), (55, 36, '1'), (58, 44, '1'), (80, 9, '6'), (86, 11, '6'),
            (70, 18, '3'),
            # la Cerería y el Cerero Mayor
            (112, 20, '2'), (130, 30, '1'), (150, 12, '2'), (158, 30, '1'), (136, 12, '3'), (140, 26, '7'),
            # el Patio de las Campanas
            (184, 30, '4'), (220, 50, '4'), (190, 14, '3'), (228, 26, '3'), (200, 44, '2'),
            # las Galerías Altas y el Coro Alto
            (70, 71, '3'), (84, 72, '3'), (94, 70, '2'), (62, 72, '2'), (52, 66, '5'),
            # el Nártex
            (52, 96, '1'),
            # el Quemadero y la Casa de la Inquisición
            (26, 136, '2'), (36, 150, '5'), (62, 126, '4'), (88, 126, '4'), (75, 113, '5'), (60, 150, '2'),
            (86, 152, '1')):
        c.put(x, y, k)
    return c.rows(), h.rows()


def _cuerdas():
    """El Campanario, primera planta (22×22): la sala de las cuerdas, donde los hermanos tocan a misa."""
    c = Canvas(22, 22)
    c.house(0, 0, 21, 21)
    c.put(10, 20, '>')
    c.put(11, 20, '>')
    c.put(10, 1, '<')
    c.put(11, 1, '<')
    for (x, y, k) in ((5, 8, 'u'), (16, 8, 'u'), (3, 3, 'k'), (18, 3, 'k'), (8, 12, '1'), (14, 6, '1'), (4, 16, '5'),
                      (17, 16, 'l'), (4, 4, 'l')):
        c.put(x, y, k)
    return c.rows()


def _campanas():
    """El Campanario, arriba (26×22): las campanas, y la puerta del paso del tejado a las Galerías Altas."""
    c = Canvas(26, 22)
    c.house(0, 0, 25, 21)
    c.put(12, 20, '>')
    c.put(13, 20, '>')
    for (x, y) in ((6, 6), (13, 5), (19, 6), (9, 13), (17, 13)):
        c.put(x, y, 'C')
    c.put(1, 10, '{')
    c.put(1, 11, '{')
    for (x, y, k) in ((4, 16, '3'), (21, 16, '3'), (12, 9, '2')):
        c.put(x, y, k)
    return c.rows()


def _banos():
    """El laboratorio de santos, primera planta (80×52): los Baños de Cera. Se baja por la escalera de la sacristía.
    El rellano; la Espera, el pasillo de las celdas donde esperan los niños la noche que llegan (en una pared, sus
    nombres); la Sala de los Baños, con las tinas y sus poleas (la Hermana Clemencia); la Despensa de la sangre de santo;
    el Escritorio del Pontífice (la carta de Lucan); y la Bajada al Coro, con la portezuela de servicio que vuelve al
    rellano (se abre desde abajo: atajo)."""
    c = Canvas(80, 52, '#')
    c.fill(1, 1, 10, 12, '.')                                   # el rellano
    c.put(4, 1, '<')
    c.put(5, 1, '<')
    c.put(2, 11, 'l')
    c.put(9, 11, 'l')
    c.fill(11, 4, 56, 8, '.')                                   # la Espera
    for i, x0 in enumerate(range(13, 53, 7)):
        c.fill(x0, 10, x0 + 5, 17, '.')
        for x in range(x0 + 1, x0 + 5):
            c.put(x, 9, 'W')
        c.put(x0 + 1, 16, 'E')
        c.put(x0 + 4, 16, 'E')
        if i == 3:                                              # la celda abierta, con los nombres en la pared
            c.put(x0 + 2, 9, '.')
            c.put(x0 + 3, 9, '.')
            c.put(x0 + 2, 11, 'y')
    c.fill(57, 1, 78, 30, '.')                                  # la Sala de los Baños
    for x in (61, 67, 73):
        for y in (5, 11, 17, 23):
            c.put(x, y, 'q')
    for (x, y) in ((58, 2), (77, 2), (58, 29), (77, 29)):
        c.put(x, y, 'l')
    c.fill(65, 31, 68, 32, '.')
    c.fill(57, 33, 78, 50, '.')                                 # la Despensa de la sangre de santo
    for y in (36, 39, 42):
        for x in range(60, 76, 2):
            c.put(x, y, 'u')
    c.put(60, 47, 'j')
    c.put(61, 47, ';')
    c.put(76, 47, ';')
    c.fill(12, 44, 56, 48, '.')                                 # el pasillo del sur
    c.fill(14, 21, 40, 40, '.')                                 # el Escritorio del Pontífice
    c.fill(26, 41, 28, 43, '.')
    for x in range(15, 40, 2):
        c.put(x, 22, 'B')
    for (x, y) in ((20, 28), (21, 28), (32, 28), (33, 28), (20, 34), (21, 34)):
        c.put(x, y, 't')
    c.put(27, 31, 'p')                                          # la carta de Lucan
    c.put(15, 39, 'l')
    c.put(39, 39, 'l')
    c.fill(1, 40, 11, 50, '.')                                  # la Bajada
    c.put(3, 50, '>')
    c.put(4, 50, '>')
    c.fill(4, 14, 6, 39, '.')                                   # el pasadizo de servicio, con su portezuela
    for x in (4, 5, 6):
        c.put(x, 13, '$')
    for (x, y, k) in ((20, 6, '1'), (38, 7, '1'), (50, 5, '2'), (62, 14, '3'), (74, 26, '3'), (67, 20, '8'), (64, 40, '1'),
                      (72, 45, '2'), (40, 46, '4'), (27, 36, '5'), (8, 46, '1')):
        c.put(x, y, k)
    return c.rows()


def _coro():
    """El laboratorio de santos, abajo (84×56): el Coro de Cera. Una sala redonda con cientos de santos de cera de pie,
    en dos filas, mirando hacia arriba, hacia el altar de la Santa; entre ellos, Tilo y el molde roto de Ébano. Al
    este, la escalera que sube al presbiterio, con su gracia. Al sur, el Pasadizo de los Viejos, por donde Lázaro se
    lleva al osario los santos que ya no cantan; su reja se abre desde este lado (atajo a la Necrópolis)."""
    c = Canvas(84, 56, '#')
    c.fill(1, 1, 14, 26, '.')                                   # la llegada
    c.put(3, 1, '<')
    c.put(4, 1, '<')
    c.put(2, 25, 'l')
    c.put(13, 25, 'l')
    c.fill(15, 20, 19, 24, '.')
    c.ellipse(42, 22, 24, 17, '.', over='#')                    # el Coro de Cera
    import math
    for (rx, ry, n) in ((21, 14.5, 40), (13, 8.5, 24)):
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = int(round(42 + rx * math.cos(a))), int(round(22 + ry * math.sin(a)))
            if c.get(x, y) == '.' and not (abs(y - 22) <= 3 and (x < 30 or x > 54)) and not (abs(x - 42) <= 3 and y > 30):
                c.put(x, y, 'Z')
    c.put(42, 22, 'A')                                          # el altar de cera
    for (x, y) in ((39, 20), (45, 20), (39, 24), (45, 24)):
        c.put(x, y, 'l')
    c.put(31, 9, 'r')                                           # Tilo
    c.put(34, 8, 'e')                                           # el molde roto de Ébano
    c.fill(64, 20, 68, 24, '.')
    c.fill(67, 14, 82, 30, '.')                                 # la escalera de la Santa, con su gracia
    c.put(81, 21, '^')
    c.put(81, 22, '^')
    c.put(73, 22, 'G')
    c.put(68, 15, 'l')
    c.put(68, 29, 'l')
    c.fill(40, 38, 44, 43, '.')                                 # el Pasadizo de los Viejos
    c.fill(2, 44, 81, 49, '.')
    for (x, y) in ((22, 46), (38, 47), (60, 46), (74, 47)):
        c.put(x, y, 'i')
    for y in range(44, 50):
        c.put(10, y, 'X')                                       # la reja del osario
    c.put(3, 46, '{')
    c.put(3, 47, '{')
    for (x, y, k) in ((6, 8, '1'), (10, 18, '1'), (30, 16, '6'), (54, 16, '6'), (36, 32, '6'), (50, 31, '6'), (42, 12, '4'),
                      (42, 33, '4'), (26, 24, '5'), (30, 46, '2'), (56, 47, '2'), (70, 46, '1')):
        c.put(x, y, k)
    return c.rows()


PLAN, HEIGHT = _plan()
FLOOR_PLANS = {'ct_cuerdas': _cuerdas(), 'ct_campanas': _campanas(), 'ct_banos': _banos(), 'ct_coro': _coro()}


def _ground(rows):
    """El suelo de debajo de cada marca: lo que más hay alrededor (losas, el enlosado del atrio o la tierra)."""
    out = []
    for y, row in enumerate(rows):
        line = []
        for x, ch in enumerate(row):
            if ch in ',. "':
                line.append(ch)
                continue
            seen = {}
            for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < len(rows) and 0 <= xx < len(row) and rows[yy][xx] in ',. "':
                    seen[rows[yy][xx]] = seen.get(rows[yy][xx], 0) + 1
            line.append(max(seen, key=seen.get) if seen else '.')
        out.append(''.join(line))
    return out


GROUND = _ground(PLAN)


def register():
    """Da de alta las plantas del Campanario, sus escaleras y cómo se unen (plantas.py). La llama planos.py."""
    import plantas
    for k, name, amb, grace in FLOOR_DEFS:
        plantas.floor(k, name, k, amb=amb, above=SURFACE, region=0, grace=grace)
    for (sec, ch, kind, out) in STAIRS:
        plantas.stairs(sec, ch, kind, out)
    for (a, ca), (b, cb) in LINKS:
        plantas.link(a, ca, b, cb)


# ------------------------------------------------------------ en el mundo
def plan_of(section):
    if section == OSARIO:
        import planos
        return planos.PLANOS[OSARIO]
    return PLAN if section == SURFACE else FLOOR_PLANS[section]


def find_in(section, ch):
    return [(x, y) for y, row in enumerate(plan_of(section)) for x, c in enumerate(row) if c == ch]


def find(ch):
    return find_in(SURFACE, ch)


def off(ch, i=0):
    x, y = find(ch)[i]
    return x - CENTER[0], y - CENTER[1]


def origin(section=SURFACE):
    if section == SURFACE:
        import mundo
        pl = mundo.PLACE_BY_KEY['catedral']
        return pl['x'] - W // 2, pl['y'] - H // 2
    import plantas
    return plantas.origin(section)


def tiles(ch, sections=SECTIONS):
    out = []
    for sec in sections:
        sx, sy = origin(sec)
        out += [(sx + x, sy + y) for (x, y) in find_in(sec, ch)]
    return out


def px(ch, sections=SECTIONS):
    from data import TILE
    return [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in tiles(ch, sections)]


def look_pts():
    """[(clave de LOOK, x, y)] en píxeles de lo que se mira con [E]."""
    from data import TILE
    out = []
    for (sec, ch), key in sorted(LOOKS.items()):
        sx, sy = origin(sec)
        for (x, y) in find_in(sec, ch):
            out.append((key, (sx + x) * TILE + TILE // 2, (sy + y) * TILE + TILE // 2))
    return out


def door_px(k):
    return px(DOORS[k], (SURFACE,))


def door_tiles(k):
    if k in DOORS:
        return tiles(DOORS[k], (SURFACE,))
    sec, ch, _side = FLOOR_DOORS[k]
    return tiles(ch, (sec,))


def cells(opened):
    """La capa 'catedral' de BigMap.over: las puertas abiertas quedan como suelo limpio. Con 'tilo' (II-f2: le has
    cantado la canción del Árbol Hueco), su santo de cera queda rajado y vacío, como el molde de Ébano."""
    from data import T_FLOOR, D_MOLD
    out = {t: (T_FLOOR, 0) for d in opened if d in DOORS or d in FLOOR_DOORS for t in door_tiles(d)}
    if 'tilo' in opened:
        out.update({t: (T_FLOOR, D_MOLD) for t in tiles('r', ('ct_coro',))})
    return out


def garrison():
    """[(clase, x, y)] de la guarnición, en píxeles, siempre en el mismo orden."""
    out = []
    for ch in sorted(GARRISON):
        for (x, y) in px(ch):
            out.append((GARRISON[ch], x, y))
    return out


def plan_xy(x, y):
    """Casilla del mundo de una casilla del plano de arriba."""
    sx, sy = origin()
    return sx + x, sy + y


# ------------------------------------------------------------ textos
LOOK = {
    'puerta': ('La Puerta Grande', 'Dos hojas de roble con la llama roja de la Iglesia, atrancadas por dentro. Por la '
               'rendija se oye cantar muy bajito, siempre la misma canción.'),
    'sacristia': ('La reja de la sacristía', 'Una reja con la llama roja de la Iglesia en la cerradura. Detrás, una mesa '
                  'con un libro abierto y, al fondo, una escalera que baja. Sube de ella un olor a cera caliente y a '
                  'otra cosa. La llave la lleva el Hermano Bastian.'),
    'presbiterio': ('La reja del presbiterio', 'Al otro lado, el altar de la Santa entre cientos de velas encendidas. '
                    'Alrededor, de pie contra las paredes, hay santos de cera del tamaño de un niño. Algunos tienen la '
                    'boca abierta, como si cantaran. Esta reja no tiene cerradura por este lado.'),
    'altar': ('El altar de la Santa', 'Una losa de cera tan gruesa que ya no se ve la piedra. Encima, un cojín hundido con '
              'la forma de unas rodillas muy grandes, y alrededor cientos de cabos de vela. En el frente, raspado con una '
              'uña cuando la cera aún era blanda, se lee: «Ilse. Cuidar de los pequeños. Que no se los lleven».'),
    'atras': ('El rastrillo de la puerta de atrás', 'Un rastrillo bajado, con la llama roja de la Iglesia. Por aquí '
              'salen los peregrinos hacia el desierto con el oro de la Catedral. No hay palanca por este lado.'),
    'libro': ('El libro de la sacristía', 'Cuentas de cera, con la letra cuidadosa del Hermano Bastian. «Luna nueva: tres '
              'que cantan, del Muelle. Uno no aguantó el baño. Dos, a la Madre.» Y más abajo: «La Madre pide más. Abajo '
              'no cabe nadie más de pie: que Lázaro baje a los viejos al osario». La última hoja dice solo: «Odo lo sabe».'),
    'santo': ('Un santo de cera', 'Del tamaño de un niño, con una vela encendida entre las manos. La cera está fría pero '
              'blanda, y por debajo se ve algo más oscuro, como una sombra. En el pie, con letra de monje: «Tomé, de '
              'los Palafitos. Cantaba en la barca».'),
    'santos': ('Los santos fundadores', 'Estatuas de piedra de los que fundaron la Iglesia de la Llama Velada. Debajo, '
               'grabado: «Manolo murió porque quiso. Nosotros cantamos para que no se le olvide».'),
    'camas': ('Las camas del dormitorio', 'Camas pequeñas, en fila, con la manta doblada. En el cabecero de algunas hay '
              'una cinta atada: verde, azul, roja. Nadie ha dormido en ellas hace tiempo. Los niños que suben a cantar no '
              'pasan aquí más de una noche.'),
    'celda': ('La celda del maestro de capilla', 'La celda del Hermano Odo. Se fue deprisa: la cama sin hacer, el hábito '
              'de los domingos en el clavo. Encima de la mesa, una lista de nombres con voces al lado («Garza: soprano, '
              'muy afinada»), y en la última línea, de otra mano: «Ya no hace falta que los enseñes, Odo. La Madre los '
              'quiere como vienen».'),
    'pedidos': ('El libro de pedidos de la Cerería', 'Pedidos de cera, con la letra grande del Hermano Fabián. «Para la '
                'Madre: cera que no se enfríe. Dos calderos.» «Para abajo: moldes, talla de nueve años, seis.» Y en el '
                'margen: «Cirilo se ha ido. Mejor. No tenía estómago para los moldes».'),
    'moldes': ('Un molde de cera', 'Medio molde de yeso, del tamaño de un niño de pie, con las manos juntas y un hueco para '
               'la vela. Dentro, en la cera que quedó pegada, la huella de unos dedos pequeños.'),
    'herejes': ('El libro de herejes', 'Nombres, y al lado de cada uno lo que preguntó. «Ezequiel, maestro del coro: '
                'preguntó adónde van los niños. Tapiado.» «Una mujer de los Palafitos: preguntó por su hija. Al osario.» '
                'La letra es la del Hermano Bastian, y las últimas hojas están en blanco, esperando.'),
    'organo': ('El órgano del Coro Alto', 'Un órgano enorme, con los tubos llenos de polvo de cera. En el atril, una sola '
               'partitura, gastada de tanto tocarla: «Canto para la Santa». Las notas altas están subrayadas: son las que '
               'cantan los niños.'),
    'campanas': ('Las campanas', 'Cinco campanas de bronce. En cada una, un nombre de niño grabado, y una fecha. Tocan a '
                 'misa cada vez que sube una barca: así sabe la Madre que llegan voces nuevas.'),
    # el laboratorio de santos (II-e2)
    'nombres': ('La pared de la celda', 'A la altura de un niño, nombres rayados con una uña o con la punta de una vela. '
                'Muchos. Los de abajo, casi borrados: «Ébano», «Tilo», y debajo, de la misma mano, «recuerda». Los de '
                'arriba, nuevos: «Tomé», «Garza». Al lado de «Garza» alguien escribió «mañana» y luego lo tachó.'),
    'tinas': ('Una tina de cera', 'Una tina de cobre llena de cera blanca, caliente, sobre las brasas. Encima, una polea '
              'con un arnés de cuero pequeño. En el borde hay rayas hechas a cuchillo, una por baño. Esta tiene treinta y '
              'una.'),
    'sangre': ('Los barriles de la despensa', 'Barriles con la llama de la Iglesia y una etiqueta: «Sangre de santo. De '
               'los Hermanos Sanguijuela. Para la cera». La sangre de los que no cantaban, sacada a peso por las '
               'sanguijuelas de Senén. Con ella la cera no se enfría.'),
    'lucan': ('Una carta con el sello del Pontífice', '«Hermana Clemencia: el Resquicio de la Madre no se aquieta con '
              'oraciones. Se aquieta con voces. Que sean niños, que canten afinado y que no hayan conocido otra madre. La '
              'cera guarda la voz cuando el cuerpo ya no puede. Cuando la Madre esté llena, la subiremos a Solmeria, y el '
              'Rey nos dará las gracias. Lucan, Pontífice de la Llama Velada.»'),
    'tilo': ('Un santo de cera viejo', 'Más viejo que los otros, amarillento y agrietado. En el pie, casi borrado: «Tilo, '
             'de los Descendientes». Lleva atada a la muñeca una cinta descolorida, de las del Árbol Hueco. Si acercas la '
             'oreja, por dentro, muy bajito, alguien tararea.'),
    'hueco': ('Un molde roto', 'Rajado de arriba abajo, abierto y vacío. Por dentro se ve la forma de una niña con las '
              'manos juntas, y arañazos en la cera, de dentro hacia fuera. En el pie: «Ébano, de los Descendientes». '
              'Debajo, con otra letra: «Se rajó. Que no se repita».'),
    'viejos': ('Un carro del pasadizo', 'Santos de cera viejos, amarillos y rajados, tumbados unos encima de otros como '
               'leña. Una etiqueta atada a la vara: «Para el Hermano Lázaro, al osario. Ya no cantan».'),
    'coro': ('El Coro de Cera', 'Un altar de cera en medio de la sala y, alrededor, en dos filas, de pie, cientos de '
             'santos del tamaño de un niño. Todos miran hacia arriba, hacia donde está la Madre. Se oye cantar, muy '
             'bajito, sin que se mueva ninguna boca.'),
    'servicio': ('La portezuela de servicio', 'Una portezuela de hierro con el cerrojo echado por el otro lado. Por la '
                 'rendija sube el calor de las tinas.'),
    'osario': ('La reja del pasadizo', 'Una reja con el pasador echado por el otro lado. Al fondo, un pasadizo largo con '
               'carros, y un olor a cera vieja. Por aquí bajan los santos que ya no cantan.'),
}
GOAL = 'Sube a la Catedral de la Llama Velada'
