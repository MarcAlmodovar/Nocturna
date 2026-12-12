# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-g, opcional): Aguaclara, la Ciudad hundida (datos; servidor en server_hundida.py, cliente en
client_hundida.py). Escenario entero, como la Catedral (decisión del usuario del 2026-12-11): el recorrido y su porqué,
en HUNDIDA.md.

La historia
-----------
Aguaclara era la ciudad del lago, antes de que hubiera Ciénaga: azoteas blancas, un puerto, una plaza con su fuente y
el palacio de su reina, Nerea. Los Primeros habían dejado piedras con letras alrededor del lago («Debajo duerme el agua.
Quien levante esta piedra, que sepa nadar»), y los de Aguaclara las usaron de cimiento, del revés.
La Noche Roja cayó un Resquicio en el lago. Doscientos años después el Rey lo supo y mandó a la Guardia Gris a hacer la
Cosecha de Aguaclara: entregadlo o lo sacaremos de vuestros cuerpos, como en Espigal. La reina no lo entregó: bajó al
lago, se lo tragó, y le mandó al agua que subiera para ahogar a la columna en la Calzada. El agua obedeció a la reina y
ya no paró: se tragó a la Guardia, a la ciudad y a ella. Desde entonces la reina respira debajo, y el agua sube y baja
con ella: es la marea («la marea sube cuando la luna llora», dice Marisma). Con la Larga Noche respira peor, y cada año
el agua llega un poco más arriba en los Palafitos.

Dentro de la ciudad viven:
- los ahogados de Aguaclara, que siguen andando por sus calles (se hunden cuando sube la marea y vuelven al bajar);
- la columna de la Guardia Gris, ahogada en la Calzada con la armadura puesta;
- los buzos del Gremio de la Bolsa, que bajan a buscar el Resquicio de la reina para subastarlo (nadie ha vuelto del
  Salón del Trono);
- Ambrosio, el capitán del puerto, atado a su ancla al final del muelle largo (élite).

El plano (200×150; se entra por el sureste, del Campanario del Arrabal). Alturas: 0, el agua y las calles; 1, las
azoteas, la Calzada, la Plaza, el Puerto y el Palacio. Las calles (marca 't') se inundan con la marea alta (server_hundida):
1. **La Calzada** sube del Arrabal a la **Puerta del Lago** (gracia). A los lados, en el agua, la columna de la Guardia.
2. Tras la Puerta, **el Patio de la Puerta**. La **Calle Mayor** va derecha a la Plaza, pero tiene la reja echada desde
   el otro lado (se abre desde la Plaza: el atajo).
3. **El Barrio de los Tejados**: manzanas de casas con azotea entre calles inundadas. Con la marea baja se anda por las
   calles; con la alta, por las azoteas y por los tablones que echaron los pescadores de los Palafitos. Lleva al norte,
   a **la Casa de las Mareas**, y de allí baja la Cuesta de las Mareas a la Plaza.
4. **La Plaza de la Fuente** (gracia), con la estatua de la reina joven. Al sur, la Calle del Puerto; al oeste, el
   **Paseo de la Reina**, que se inunda con la marea, hasta la Puerta del Paseo del Palacio (se abre desde dentro: atajo).
5. **El Puerto**: el muelle, la Lonja (el campamento del Gremio) y los embarcaderos sobre el agua honda. En el largo,
   Ambrosio y su ancla. Del muelle se sube a los Jardines del Palacio por la Puerta del Agua.
6. **El Palacio de la Reina**: el Salón de la Corte (el banquete de aquella noche), los Aposentos (la orden de la
   Cosecha, el diario de la reina y la piedra de los Primeros), **la Antesala** (gracia) y, hundido, **el Salón del
   Trono**, donde respira la Reina Ahogada (II-g2).
Al caer la reina, el agua baja: la marea se queda baja para siempre y el puerto se vacía hasta dejar ver la Escalera de
los Primeros, que baja por debajo de la ciudad (todavía con agua: más adelante, las Raíces del Dios).
"""
from pueblos import Canvas

IW, IH = 200, 150           # la ciudad
M = 10                      # y la roca de alrededor (el mundo lineal muerde los 10 de fuera: mundo.zcover)
W, H = IW + 2 * M, IH + 2 * M
CENTER = (W // 2, H // 2)
PLACE = 'ciudad_hundida'

# puertas que se abren desde un lado: clave → (marca, lado desde el que se abre). La reja de la Calle Mayor, desde la
# Plaza (al oeste); la Puerta del Paseo, desde la Antesala del Palacio (al oeste)
DOORS = {'reja': ('D', 'oeste'), 'paseo': ('Q', 'oeste')}

# la guarnición: marca → clase de enemigo (data.ENEMIES), y su nivel (entre la Ciénaga y la Necrópolis)
GARRISON = {'1': 'ahogado', '2': 'ahogado_gris', '3': 'buzo', '4': 'buzo_ballestero', '6': 'sanguijuela',
            '7': 'golem_lodo', '9': 'capitan_ahogado'}
GLEVEL = 4
# los que se hunden con la marea alta (y vuelven al bajar): los ahogados y lo que vive en el agua
SINKERS = {'ahogado', 'ahogado_gris', 'sanguijuela', 'capitan_ahogado'}

# lo que se mira con [E]: marca → clave de LOOK
LOOKS = {'C': 'columna', 'g': 'puerta', 'p': 'tablas', 'f': 'mesa', 'm': 'mareas', 'M': 'regla', 'Z': 'estatua',
         'L': 'gremio', 'K': 'campana', 'J': 'banquete', 'o': 'orden', 'd': 'diario', 'i': 'piedra', 'A': 'trono',
         'X': 'primeros'}

# las gracias de dentro (marca → nombre); la de la Puerta del Lago es la del lugar ('G')
GRACES = {'+': 'La Fuente de Aguaclara', '!': 'La Antesala de la Reina'}

# zonas del plano (x0, y0, x1, y1, incluidas)
CALZADA = (159, 104, 165, 149)
PATIO = (140, 92, 184, 103)
BARRIO = (111, 10, 195, 91)
MAREAS = (92, 8, 108, 24)
PLAZA = (76, 48, 109, 84)
PUERTO = (8, 100, 120, 145)
LONJA = (98, 107, 118, 121)
PALACIO = (8, 10, 64, 84)
JARDINES = (8, 85, 70, 98)
TRONO = (30, 12, 62, 44)          # el Salón del Trono (hundido, a altura 0): la arena de la Reina Ahogada
ANTESALA = (30, 46, 62, 60)
CORTE = (10, 62, 62, 83)
APOSENTOS = (10, 12, 28, 60)

# las manzanas del Barrio de los Tejados (columnas y filas) y las que se hundieron (quedan tejados en el agua)
COLS = [(114, 124), (128, 138), (142, 152), (156, 166), (170, 180), (184, 193)]
ROWS = [(12, 20), (24, 32), (36, 44), (48, 56), (60, 68), (72, 85)]
SUNK = {(1, 2), (4, 1), (2, 4), (5, 3), (0, 5)}
# los tablones de los pescadores (casillas, siempre de 2 de ancho): (x0, y0, x1, y1)
PLANKS = [
    (159, 86, 161, 91),           # del Patio de la Puerta a la primera azotea
    (153, 77, 155, 79), (139, 75, 141, 77), (131, 69, 133, 71), (133, 57, 135, 59), (125, 49, 127, 51),
    (117, 45, 119, 47), (119, 33, 121, 35), (115, 21, 117, 23),
    (109, 14, 113, 16),           # de la última azotea a la puerta de la Casa de las Mareas
    # ramales: hacia el este, el campamento del Gremio en las azoteas, y los callejones
    (167, 79, 169, 81), (173, 69, 175, 71), (159, 57, 161, 59), (153, 49, 155, 51), (167, 49, 169, 51),
    (173, 45, 175, 47), (181, 37, 183, 39), (187, 21, 189, 23), (145, 33, 147, 35), (139, 25, 141, 27),
    (153, 15, 155, 17), (181, 61, 183, 63),
]
# (de tres de ancho: el juego levanta un muro en el borde de lo alto, así que se anda por la del medio)
# bajadas de las azoteas a la calle (la casilla alta del borde): (x, y, ancho, 'h'/'v')
ROOF_STAIRS = [(156, 79, 2, 'v'), (142, 85, 2, 'h'), (138, 62, 2, 'v'), (124, 40, 2, 'v'), (114, 28, 2, 'v'),
               (166, 64, 2, 'v'), (176, 56, 2, 'h'), (152, 24, 2, 'v'), (180, 14, 2, 'v'), (128, 16, 2, 'v'),
               (184, 66, 2, 'v')]


def _plan():
    """Se dibuja en casillas de la ciudad (IW×IH) y luego se mete en la roca (M casillas alrededor)."""
    c = Canvas(IW, IH, 'w')
    h = Canvas(IW, IH, '0')
    # ================= la roca alrededor; la boca del sureste por donde llega la Calzada
    for x in range(IW):
        for y in range(IH):
            if x < 2 or x >= IW - 2 or y < 2 or y >= IH - 2:
                c.put(x, y, '@')
    # ================= 1. la Calzada y la Puerta del Lago
    x0, y0, x1, y1 = CALZADA
    c.fill(150, 113, 174, 146, 't')                              # el agua de los lados, donde se ahogó la columna
    c.fill(x0, 112, x1, 146, ',')
    h.fill(x0, 112, x1, 146, '1')
    c.fill(x0, 147, x1, 149, ',')                                # la boca, a ras del camino
    for x in range(x0, x1 + 1):
        c.put(x, 146, '/')
    c.fill(x0, 126, x1, 129, 't')                                # un trozo de la Calzada se hundió...
    h.fill(x0, 126, x1, 129, '0')
    c.fill(161, 126, 163, 129, '=')                              # ...y los pescadores echaron tablones
    h.fill(161, 126, 163, 129, '1')
    for (x, y) in ((159, 136), (159, 137), (165, 119), (165, 120)):
        c.put(x, y, '/')                                         # escalones al agua, a los lados
    for (x, y) in ((152, 118), (154, 131), (171, 124), (169, 139), (156, 142)):
        c.put(x, y, '2')                                         # la columna de la Guardia Gris
    c.put(170, 116, '2')
    c.put(151, 140, 'C')                                         # lo que se ve de la columna, en el agua
    c.put(173, 130, 'C')
    for (x, y) in ((158, 125), (166, 131), (150, 128)):
        c.put(x, y, 'R')                                         # un tejado que asoma
    c.put(162, 142, 'G')                                         # la gracia: la Puerta del Lago
    c.put(160, 132, '1')
    # la Puerta del Lago: dos torres y el arco
    c.house(146, 104, 178, 111)
    h.fill(146, 104, 178, 111, '1')
    c.fill(x0, 104, x1, 111, ',')
    for y in (107, 108):
        c.put(158, y, '.')
        c.put(166, y, '.')
    c.put(162, 111, 'g')                                         # la puerta, reventada desde fuera
    for (x, y, k) in ((148, 106, 'k'), (149, 106, 'u'), (176, 106, 'k'), (150, 109, 'b'), (174, 109, 'r'),
                      (152, 107, '3')):
        c.put(x, y, k)
    for x in range(132, 146):
        c.put(x, 108, '#')                                       # la muralla, que sigue un trozo y se hunde
        h.put(x, 108, '1')
    for x in range(179, 190):
        c.put(x, 108, '#')
        h.put(x, 108, '1')
    for x in (134, 139, 182, 187):
        c.put(x, 109, 'r')
    # ================= 2. el Patio de la Puerta y la Calle Mayor (con su reja)
    x0, y0, x1, y1 = PATIO
    c.fill(x0, y0, x1, y1, ',')
    h.fill(x0, y0, x1, y1, '1')
    for (x, y, k) in ((144, 94, 'c'), (182, 101, 'k'), (181, 101, 'u'), (148, 101, 'r'), (176, 94, 'r'), (171, 98, 'l'),
                      (153, 98, 'l'), (157, 95, '3'), (172, 96, '3'), (180, 95, '4'), (164, 100, '1')):
        c.put(x, y, k)
    c.fill(104, 93, 139, 97, ',')                                # la Calle Mayor
    h.fill(104, 93, 139, 97, '1')
    c.fill(104, 85, 110, 92, ',')
    h.fill(104, 85, 110, 92, '1')
    for x in range(100, 140):
        if c.get(x, 92) != ',':
            c.put(x, 92, '#')
            h.put(x, 92, '1')
        c.put(x, 98, '#')
        h.put(x, 98, '1')
    for y in range(93, 98):
        c.put(124, y, 'D')                                       # la reja, con el pasador del lado de la Plaza
    for (x, y, k) in ((130, 94, 'u'), (114, 96, 'k'), (107, 88, 'r')):
        c.put(x, y, k)
    # ================= 3. el Barrio de los Tejados
    x0, y0, x1, y1 = BARRIO
    c.fill(x0, y0, x1, y1, 't')
    for i, (cx0, cx1) in enumerate(COLS):
        for j, (ry0, ry1) in enumerate(ROWS):
            if (i, j) in SUNK:
                for (dx, dy) in ((2, 2), (6, 3), (4, 6), (8, 7)):
                    if cx0 + dx <= cx1 and ry0 + dy <= ry1:
                        c.put(cx0 + dx, ry0 + dy, 'R')            # tejados que asoman del agua
                c.put(cx0 + 5, ry0 + 1, 'r')
                continue
            c.fill(cx0, ry0, cx1, ry1, '.')
            h.fill(cx0, ry0, cx1, ry1, '1')
            # chimeneas, tinajas, macetas secas: lo que queda en las azoteas
            for (dx, dy, k) in ((1, 1, 'r'), (cx1 - cx0 - 1, 1, 'u'), (1, ry1 - ry0 - 1, 'k')):
                c.put(cx0 + dx, ry0 + dy, k)
    for (px0, py0, px1, py1) in PLANKS:
        c.fill(px0, py0, px1, py1, '=')
        h.fill(px0, py0, px1, py1, '1')
    for (sx, sy, n, o) in ROOF_STAIRS:
        for k in range(n):
            if o == 'v':
                c.put(sx, sy + k, '/')
            else:
                c.put(sx + k, sy, '/')
    # el agua del barrio: los ahogados de Aguaclara, los bichos y el barro; en las azoteas, los buzos del Gremio
    for (x, y) in ((126, 60), (140, 50), (154, 40), (168, 74), (112, 70), (146, 64), (154, 88), (182, 30),
                   (126, 22), (168, 36), (195, 60)):
        c.put(x, y, '1')
    for (x, y) in ((147, 66), (190, 52)):
        c.put(x, y, '6')
    c.put(133, 40, '7')                                          # el barro se levanta donde se hundió la manzana
    for (x, y) in ((148, 78), (134, 52), (120, 28), (188, 16), (176, 64)):
        c.put(x, y, '3')
    for (x, y) in ((186, 18), (176, 40), (162, 52)):
        c.put(x, y, '4')
    c.put(161, 80, 'p')                                          # las tablas de los Palafitos, con sus nombres
    c.put(118, 54, 'f')                                          # por un hueco de la azotea: la mesa puesta
    c.put(190, 14, 'k')
    # ================= la Casa de las Mareas y la Cuesta
    x0, y0, x1, y1 = MAREAS
    c.house(x0, y0, x1, y1)
    h.fill(x0, y0, x1, y1, '1')
    c.put(x1, 15, '.')
    for x in (99, 100, 101):
        c.put(x, y1, '.')
    c.put(100, 11, 'm')                                          # el libro de las mareas
    c.put(94, 16, 'M')                                           # la regla de las mareas, pintada en la pared
    for (x, y, k) in ((106, 10, 'B'), (105, 10, 'B'), (94, 10, 'u'), (95, 22, 'k'), (103, 20, '1'), (97, 13, 'u')):
        c.put(x, y, k)
    c.fill(98, 25, 102, 47, ',')                                 # la Cuesta de las Mareas, hasta la Plaza
    h.fill(98, 25, 102, 47, '1')
    c.put(100, 34, '3')
    # ================= 4. la Plaza de la Fuente y el Paseo de la Reina
    x0, y0, x1, y1 = PLAZA
    c.fill(x0, y0, x1, y1, ',')
    h.fill(x0, y0, x1, y1, '1')
    for y in range(y0, y1 + 1):
        c.put(110, y, '#')                                       # el pretil del este, sobre el barrio
        h.put(110, y, '1')
    c.put(93, 66, 'q')                                           # la fuente
    c.put(93, 64, 'Z')                                           # y la reina joven, con su cántaro
    c.put(93, 71, '+')                                           # la gracia: la Fuente de Aguaclara
    for (x, y, k) in ((80, 52, 'T'), (106, 52, 'T'), (80, 80, 'T'), (106, 80, 'T'), (86, 58, 'P'), (100, 58, 'P'),
                      (86, 76, 'P'), (100, 76, 'P'), (84, 66, 'n'), (102, 66, 'n'), (78, 70, 'r'), (104, 60, 'r'),
                      (96, 82, 'r'), (88, 62, '1'), (98, 74, '1'), (82, 74, '7'), (104, 70, '1')):
        c.put(x, y, k)
    c.fill(66, 50, 75, 54, 't')                                  # el Paseo de la Reina, que cubre la marea
    for y in range(50, 55):
        c.put(x0, y, '/')
        c.put(65, y, '/')                                        # (y su escalera, delante de la Puerta del Paseo)
        h.put(65, y, '1')
    for (x, y) in ((70, 49), (70, 55), (67, 49), (73, 55)):
        c.put(x, y, 'S')                                         # las estatuas del Paseo, con el agua al pecho
    # ================= 5. el Puerto: la Calle del Puerto, el muelle, la Lonja y los embarcaderos
    c.fill(86, 85, 94, 99, ',')
    h.fill(86, 85, 94, 99, '1')
    c.fill(8, 107, 118, 145, 'h')                                # el agua honda del puerto
    c.fill(8, 100, 120, 106, ',')                                # el muelle
    h.fill(8, 100, 120, 106, '1')
    for (x0_, x1_, y1_) in ((34, 36, 128), (58, 60, 138), (80, 82, 122)):
        c.fill(x0_, 107, x1_, y1_, '=')                          # los embarcaderos
        h.fill(x0_, 107, x1_, y1_, '1')
    c.put(59, 136, '9')                                          # Ambrosio, el capitán, al final del largo
    c.put(35, 125, 'K')                                          # la campana de buzo del Gremio
    for (x, y, k) in ((20, 103, 'u'), (21, 103, 'u'), (44, 102, 'k'), (70, 104, 'c'), (100, 101, 'u'), (116, 104, 'k'),
                      (50, 103, 'l'), (76, 103, 'l'), (28, 104, '1'), (66, 102, '1'), (88, 104, '3'), (110, 102, '4'),
                      (81, 118, '1'), (35, 112, '6')):
        c.put(x, y, k)
    for x in (30, 31):
        c.put(x, 106, '/')                                       # escalones al agua (cuando baje, a la Escalera)
    c.put(24, 140, 'X')                                          # la Escalera de los Primeros, bajo el agua
    for (x, y) in ((22, 138), (26, 138), (22, 142), (26, 142)):
        c.put(x, y, 'P')
    x0, y0, x1, y1 = LONJA
    c.house(x0, y0, x1, y1)
    h.fill(x0, y0, x1, y1, '1')
    for x in (106, 107, 108):
        c.put(x, y0, '.')
    for (x, y, k) in ((100, 109, 'E'), (100, 112, 'E'), (116, 109, 'k'), (116, 110, 'k'), (115, 119, 'u'), (101, 119, ';'),
                      (108, 114, 'L'), (110, 114, 'Y'), (104, 116, '3'), (112, 118, '4'), (108, 110, 'l')):
        c.put(x, y, k)
    # ================= 6. el Palacio de la Reina: los Jardines, la Corte, los Aposentos, la Antesala y el Trono
    x0, y0, x1, y1 = JARDINES
    c.fill(x0, y0, x1, y1, ',')
    h.fill(x0, y0, x1, y1, '1')
    for x in range(x0, x1 + 1):
        c.put(x, 99, '#' if not 20 <= x <= 26 else ',')          # la balaustrada; en medio, la Puerta del Agua
        h.put(x, 99, '1')
    for (x, y, k) in ((12, 90, 'T'), (20, 94, 'T'), (40, 90, 'T'), (52, 95, 'T'), (64, 90, 'T'), (30, 92, 'S'),
                      (46, 92, 'S'), (58, 92, 'r'), (16, 96, '2'), (36, 95, '2'), (60, 94, '1'), (26, 89, 'S')):
        c.put(x, y, k)
    x0, y0, x1, y1 = PALACIO
    c.house(x0, y0, x1, y1)
    h.fill(x0, y0, x1, y1, '1')
    for x in range(30, 37):
        c.put(x, y1, '.')                                        # la puerta de la Corte, a los Jardines
    # la Corte
    for x in range(x0 + 1, x1):
        c.put(x, 61, '#')
    for x in (16, 17, 18, 44, 45, 46, 47, 48):
        c.put(x, 61, '.')
    for x in range(16, 58, 8):
        c.put(x, 65, 'P')
        c.put(x, 80, 'P')
    for x in range(18, 56, 2):
        c.put(x, 72, 'J')                                        # la mesa larga del banquete
    c.put(36, 73, 'J')
    for (x, y, k) in ((24, 68, '1'), (40, 76, '1'), (50, 68, '1'), (14, 78, '2'), (58, 76, '2'), (30, 68, 'u'),
                      (46, 68, 'u'), (12, 64, 'u'), (60, 64, 'u')):
        c.put(x, y, k)
    # los Aposentos
    for y in range(y0 + 1, 61):
        c.put(29, y, '#')
    c.put(12, 16, 'E')
    c.put(13, 16, 'E')
    for (x, y, k) in ((20, 14, 'o'), (16, 24, 'd'), (14, 50, 'i'), (24, 14, 'B'), (25, 14, 'B'), (11, 30, 'u'),
                      (26, 40, 'u'), (12, 40, '1'), (22, 54, '1')):
        c.put(x, y, k)
    for x in range(x0 + 1, 29):
        c.put(x, 34, '#')
    for x in (18, 19):
        c.put(x, 34, '.')
    # la Antesala (de la Corte por su puerta; al este, la Puerta del Paseo)
    for y in range(46, 61):
        c.put(x1, y, '#')
    for y in range(50, 55):
        c.put(x1, y, 'Q')
    c.put(46, 53, '!')                                           # la gracia: la Antesala de la Reina
    for (x, y, k) in ((34, 48, 'S'), (58, 48, 'S'), (34, 58, 'S'), (58, 58, 'S')):
        c.put(x, y, k)
    for x in range(30, 63):
        c.put(x, 45, '#')
    for x in range(44, 49):
        c.put(x, 45, '/')                                        # la bajada al Trono, hundido
    # el Salón del Trono, hundido: suelo de agua somera, columnas, y el trono al norte
    x0, y0, x1, y1 = TRONO
    c.fill(x0, y0, x1, y1, '~')
    h.fill(x0, y0, x1, y1, '0')
    for x in range(x0, x1 + 1):
        c.put(x, y0 - 1, '#')
    for y in range(y0, y1 + 1):
        c.put(x0 - 1, y, '#')
        c.put(x1 + 1, y, '#')
    for (x, y) in ((34, 18), (58, 18), (34, 38), (58, 38), (34, 28), (58, 28)):
        c.put(x, y, 'P')
    c.put(46, 14, 'A')                                           # el trono
    # ================= las escaleras que bajan hacia el sur siguen por la cara del muro (en 3/4, las dos casillas de
    # debajo de lo alto son su pared: si no son escalera, son muro)
    for (x, y) in [(x, y) for y in range(IH) for x in range(IW) if c.get(x, y) == '/']:
        if h.get(x, y) == '1' and h.get(x, y + 1) == '0':
            for k in (1, 2):
                if h.get(x, y + k) == '0' and c.get(x, y + k) not in '@#':
                    c.put(x, y + k, '/')
    # ================= dentro de la roca; la Calzada la atraviesa hasta el borde, por donde llega el camino
    cc, hh = Canvas(W, H, '@'), Canvas(W, H, '0')
    for y, (row, hrow) in enumerate(zip(c.rows(), h.rows())):
        for x, (ch, hv) in enumerate(zip(row, hrow)):
            cc.put(x + M, y + M, ch)
            hh.put(x + M, y + M, hv)
    cc.fill(M + CALZADA[0], M + IH, M + CALZADA[2], H - 1, ',')
    return cc.rows(), hh.rows()


PLAN, HEIGHT = _plan()


def _sh(r):
    return tuple(v + M for v in r)


# (las zonas, en casillas del plano entero)
CALZADA, PATIO, BARRIO, MAREAS, PLAZA, PUERTO, LONJA, PALACIO, JARDINES, TRONO, ANTESALA, CORTE, APOSENTOS = map(
    _sh, (CALZADA, PATIO, BARRIO, MAREAS, PLAZA, PUERTO, LONJA, PALACIO, JARDINES, TRONO, ANTESALA, CORTE, APOSENTOS))


def _ground(rows):
    """El suelo de debajo de cada marca: lo que más hay alrededor (agua, azotea, empedrado...)."""
    base = ',.~twh='
    out = []
    for y, row in enumerate(rows):
        line = []
        for x, ch in enumerate(row):
            if ch in base:
                line.append(ch)
                continue
            seen = {}
            for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < len(rows) and 0 <= xx < len(row) and rows[yy][xx] in base:
                    seen[rows[yy][xx]] = seen.get(rows[yy][xx], 0) + 1
            line.append(max(seen, key=seen.get) if seen else '.')
        out.append(''.join(line))
    return out


GROUND = _ground(PLAN)


# ------------------------------------------------------------ en el mundo
def find(ch):
    return [(x, y) for y, row in enumerate(PLAN) for x, c in enumerate(row) if c == ch]


def off(ch, i=0):
    x, y = find(ch)[i]
    return x - CENTER[0], y - CENTER[1]


def origin():
    import mundo
    pl = mundo.PLACE_BY_KEY[PLACE]
    return pl['x'] - W // 2, pl['y'] - H // 2


def tiles(ch):
    sx, sy = origin()
    return [(sx + x, sy + y) for (x, y) in find(ch)]


def px(ch):
    from data import TILE
    return [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in tiles(ch)]


def plan_xy(x, y):
    sx, sy = origin()
    return sx + x, sy + y


def look_pts():
    """[(clave de LOOK, x, y)] en píxeles de lo que se mira con [E]."""
    return [(key, x, y) for ch, key in sorted(LOOKS.items()) for (x, y) in px(ch)]


def garrison():
    """[(clase, x, y)] de la guarnición, en píxeles, siempre en el mismo orden."""
    return [(GARRISON[ch], x, y) for ch in sorted(GARRISON) for (x, y) in px(ch)]


_CACHE = {}


def under(base):
    """Las casillas del mundo cuyo suelo es `base` en el plano ('t': las calles que cubre la marea; 'h': el puerto), con
    la decoración que tengan encima (un tejado que asoma, un ahogado...): {(x, y): decoración}."""
    if base not in _CACHE:
        import planos
        loc = planos.LOCAL['hundida']
        sx, sy = origin()
        _CACHE[base] = {(sx + x, sy + y): (loc[PLAN[y][x]][1] if PLAN[y][x] in loc else 0)
                        for y, row in enumerate(GROUND) for x, g in enumerate(row) if g == base and not face(x, y)}
    return _CACHE[base]


def face(x, y):
    """¿Es (x, y) la cara de un muro? En 3/4, las dos casillas de debajo de algo más alto son su pared (mundo.py)."""
    return HEIGHT[y][x] == '0' and PLAN[y][x] != '/' and any(y - k >= 0 and HEIGHT[y - k][x] == '1' for k in (1, 2))


def tide_tiles():
    """Las casillas del mundo que cubre la marea alta (las calles: suelo 't' del plano)."""
    if 'tset' not in _CACHE:
        _CACHE['tset'] = frozenset(under('t'))
    return _CACHE['tset']


def stair_tops():
    """Las casillas de escalera que bajan al agua de la marea: adonde te arrastra la marea si te pilla en la calle."""
    sx, sy = origin()
    out = []
    for (x, y) in find('/'):
        if any(0 <= y + dy < H and 0 <= x + dx < W and GROUND[y + dy][x + dx] == 't'
               for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out.append((sx + x, sy + y))
    return out


def rect_px():
    """El rectángulo de la ciudad en píxeles (x0, y0, x1, y1)."""
    from data import TILE
    sx, sy = origin()
    return sx * TILE, sy * TILE, (sx + W) * TILE, (sy + H) * TILE


def cells(opened, high, low_for_good):
    """La capa 'hundida' de BigMap.over: las puertas abiertas quedan como suelo; con la marea alta, las calles son agua
    honda; cuando ha caído la reina (low_for_good), el puerto se queda en agua somera."""
    from data import T_FLOOR, T_DEEP, T_SHALLOW
    out = {}
    for k in opened:
        if k in DOORS:
            out.update({t: (T_FLOOR, 0) for t in tiles(DOORS[k][0])})
    if high and not low_for_good:
        out.update({t: (T_DEEP, d) for t, d in under('t').items()})
    if low_for_good:
        out.update({t: (T_SHALLOW, d) for t, d in under('h').items()})
    return out


# ------------------------------------------------------------ la marea (segundos de cada fase)
# 0: baja (las calles se andan) · 1: sube (aviso: aún se andan) · 2: alta (agua honda) · 3: baja (aún honda)
TIDE_T = (34.0, 6.0, 26.0, 6.0)


# ------------------------------------------------------------ textos
LOOK = {
    'columna': ('La columna de la Guardia Gris', 'Debajo del agua, en fila de a cuatro, como si aún marcharan: cascos, '
                'escudos grises y lanzas, todo cubierto de verdín. Los de delante tienen la cara vuelta hacia la ciudad; '
                'los de atrás, hacia el camino. Algunos se agarran del de al lado.'),
    'puerta': ('La Puerta del Lago', 'Las dos hojas están reventadas hacia dentro, y el tronco con el que las golpearon '
               'sigue en el suelo, con el escudo de la Guardia Gris. En el arco, una corona sobre las olas y las letras '
               'de la ciudad: «Que el agua obedezca a la Reina».'),
    'tablas': ('Los tablones de los pescadores', 'Tablones de barca, clavados de azotea en azotea. Cada uno lleva el nombre '
               'de la barca de la que salió, a punta de navaja: «La Garza», «Anguila», «Fidel e hijo». Los de los '
               'Palafitos pescaban aquí, entre los tejados, cuando el agua aún no devolvía ahogados.'),
    'mesa': ('Por un hueco de la azotea', 'Debajo, la casa llena de agua clara. Hay una mesa puesta para cuatro: los '
             'platos, el pan convertido en una piedra verde, una jarra. Las sillas están echadas hacia atrás, como si se '
             'hubieran levantado todos a la vez a mirar por la ventana.'),
    'mareas': ('El libro de las mareas', 'Cien años de mareas, con letra de distintas manos: la hora, la altura y la '
               'luna. Las últimas páginas son de una sola noche. «A vísperas: la Guardia en la Calzada. Sube un palmo.» '
               '«A medianoche: la reina ha bajado al lago. Sube una vara.» «Al alba: no baja.» Después, nada.'),
    'regla': ('La regla de las mareas', 'Una escala pintada en la pared, del suelo al techo, con las alturas de las '
              'mareas grandes y sus años. La raya de más arriba no tiene año: está por encima de la ventana, y alguien '
              'la pintó desde fuera, desde una barca.'),
    'estatua': ('La reina joven', 'Una muchacha de mármol con corona de olas, vertiendo un cántaro en la fuente. En la '
                'base: «Nerea, reina de Aguaclara. El lago le da de beber a la ciudad, y la ciudad le canta al lago». '
                'El agua de la fuente sale negra, y de vez en cuando, muy hondo, se oye respirar algo.'),
    'gremio': ('Una carta del Gremio de la Bolsa', '«A los buzos de Aguaclara: el Gremio pagará mil coronas por lo que '
               'la reina se tragó, y cien por cada joya del palacio. No bajéis al Salón del Trono con la marea alta. '
               'Tampoco con la baja. Los que bajaron no han vuelto a cobrar. Para el Maestre de Subastas, del Muelle '
               'de Limhaven.» Al dorso, a lápiz: «Pim dice que es un Resquicio. Pim dice muchas cosas».'),
    'campana': ('La campana de buzo', 'Una campana de cobre colgada de una cabria, con un ventanuco de cristal. Debajo '
                'se mete un hombre y lo bajan al fondo con aire para un rato. La cuerda está cortada a la altura del '
                'agua, limpia, como con un cuchillo. O con unos dientes.'),
    'banquete': ('El banquete de aquella noche', 'Una mesa larga, puesta para cien. Fuentes de plata con espinas de '
                 'pescado, copas volcadas, velas que se apagaron solas. En la cabecera, una silla más alta, vacía, con '
                 'la servilleta doblada: la reina se levantó antes de que sirvieran el postre.'),
    'orden': ('La orden de la Cosecha', 'Un pergamino con el sello del sol del Rey: «A Nerea de Aguaclara. En vuestro '
              'lago cayó lo que es del Rey. Entregadlo a la Guardia Gris antes de la luna nueva, o la Guardia lo sacará '
              'del lago, y de los cuerpos de quienes lo escondan, como se hizo en Espigal. Por orden del Rey de la '
              'Aurora». Debajo, con la letra de la reina: «No».'),
    'diario': ('El diario de la reina', '«Han llegado a la Calzada con antorchas, en fila, cantando. Traen un tronco '
               'para la Puerta.» «Lo he sacado del lago. Está caliente, y late como un corazón pequeño. Si me lo trago '
               'no podrán sacarlo de nadie más que de mí.» «Le he dicho al agua que suba. Me ha obedecido. Le he dicho '
               'que pare.» La última línea está escrita encima de una mancha de agua: «No para».'),
    'piedra': ('La piedra de la cabecera', 'Una losa de los Primeros puesta de pie junto a la cama, como un adorno, con '
               'las letras gastadas de tanto pasarle la mano. Debajo, alguien de la corte escribió la traducción en un '
               'papel clavado: «Debajo duerme el agua. Quien levante esta piedra, que sepa nadar». Y la reina, al lado: '
               '«Sé nadar».'),
    'trono': ('El trono de Aguaclara', 'Un trono de piedra blanca, medio hundido. En el respaldo, la corona sobre las olas. '
              'El asiento está lleno de agua hasta el borde, quieta, y en el fondo hay algo que brilla y late, muy '
              'despacio, como quien duerme.'),
    'primeros': ('La Escalera de los Primeros', 'Con el agua del puerto baja se ve el fondo: una escalera de piedra de '
                 'los Primeros, enorme, de peldaños para gigantes, que baja por debajo de la ciudad. Los de abajo siguen '
                 'tapados por un agua negra que no se mueve. En el primer peldaño, las mismas letras que en las piedras '
                 'del lago.'),
    'reja': ('La reja de la Calle Mayor', 'Una reja de hierro con el pasador echado por el otro lado, el de la Plaza. '
             'Los de la ciudad la cerraron la noche de la Cosecha, para que la Guardia no llegara al palacio por la '
             'Calle Mayor.'),
    'paseo': ('La Puerta del Paseo', 'La puerta del Palacio que da al Paseo de la Reina: roble con clavos de bronce, '
              'cerrada por dentro. Por el ojo de la cerradura sale un aire húmedo que huele a lago.'),
}
GOAL = 'Busca a la Reina Ahogada en la Ciudad hundida'
