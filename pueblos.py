# -*- coding: utf-8 -*-
"""Planos de los pueblos y ciudades de la historia, construidos por código (casas con puertas, vallas, caminos, plazas)
para que cada uno tenga su forma y su historia. Los usa planos.py (se añaden a PLANOS).

Marcas propias de los pueblos (además de las de planos.py):
  -  valla (de este a oeste)   |  valla (de norte a sur)   o  pozo        p  puesto de mercado   u  barril
  k  cajas                      h  almiar                   c  carro       l  farola              n  banco
  s  tablón o cartel            a  yunque                   e  bancal de hierbas                  g  bancal de huerta
  X  la torre del molino (la dibuja el cliente; X es el centro de la base, delante)  z  su pie, macizo
  ^  lava (el canal de la Fragua)
  *  palmera   $  muñeco de entrenamiento   &  armero   ;  tinajas
  i  empedrado (calles de ciudad)   q  fuente   v  barco amarrado   j  faro   d  barco a medio hacer (los tres los dibuja
     el cliente; 'z' alrededor es su pie macizo)
  4..9 y +  sitios de NPCs y objetos de cada pueblo (ver MARKS)
"""
import math
import random


class Canvas:
    def __init__(self, w, h, fill=' '):
        self.w, self.h = w, h
        self.g = [[fill] * w for _ in range(h)]

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else '`'

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def fill(self, x0, y0, x1, y1, c, only=None):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if only is None or self.get(x, y) in only:
                    self.put(x, y, c)

    def house(self, x0, y0, x1, y1, doors=(), floor='.'):
        """Casa: muros alrededor, suelo dentro y huecos de puerta en los muros."""
        self.fill(x0, y0, x1, y1, '#')
        self.fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, floor)
        for (x, y) in doors:
            self.put(x, y, '.')

    def fence(self, x0, y0, x1, y1, gates=()):
        for x in range(x0, x1 + 1):
            self.put(x, y0, '-')
            self.put(x, y1, '-')
        for y in range(y0 + 1, y1):
            self.put(x0, y, '|')
            self.put(x1, y, '|')
        for (x, y) in gates:
            self.put(x, y, ' ')

    def road(self, pts, w=1, over=' Tf'):
        """Camino por tramos rectos (horizontales o verticales) entre los puntos."""
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(abs(bx - ax), abs(by - ay))
            for i in range(n + 1):
                x = ax + (bx - ax) * i // max(1, n)
                y = ay + (by - ay) * i // max(1, n)
                for dx in range(w):
                    for dy in range(w):
                        if self.get(x + dx, y + dy) in over:
                            self.put(x + dx, y + dy, ',')

    def ellipse(self, cx, cy, rx, ry, c, over=' Tf'):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2 <= 1 and self.get(x, y) in over:
                    self.put(x, y, c)

    def scatter(self, c, n, rng, x0=0, y0=0, x1=None, y1=None, clear=1):
        """Pone `c` en n casillas vacías, sin nada alrededor en `clear` casillas."""
        x1 = self.w - 1 if x1 is None else x1
        y1 = self.h - 1 if y1 is None else y1
        for _ in range(n * 6):
            if n <= 0:
                break
            x, y = rng.randint(x0, x1), rng.randint(y0, y1)
            if all(self.get(x + i, y + j) in ' `' for i in range(-clear, clear + 1) for j in range(-clear, clear + 1)):
                self.put(x, y, c)
                n -= 1

    def reserve(self, x0, y0, x1, y1):
        """Zona que debe quedar despejada (no se le echan árboles ni flores al final)."""
        self.fill(x0, y0, x1, y1, '_', only=' ')

    def rows(self):
        return [''.join(r).replace('_', ' ').replace('%', '`') for r in self.g]


PUEBLOS = {}
MARKS = {}         # qué es cada marca de cada pueblo (para la documentación y las pruebas)


# ==================================================================================================== Brezal
def _brezal():
    """Brezal, aldea de pastores y herbolarios entre los brezales de Limhaven, lejos del Rey y de su Guardia.
    La plaza guarda la horca de los que se levantaron contra la primera Cosecha. Remedios, la alcaldesa, vive al
    oeste de la plaza; la posada de la Oveja Negra, al este. Mirla cultiva sus hierbas al noroeste; Anselmo tiene la
    fragua abierta al suroeste. El molino del noreste está cerrado desde que el molinero «enfermó». Al sureste, el
    terreno vallado de los Ferrán, vacío desde que se los llevó la Guardia."""
    r = random.Random(212)
    C = Canvas(66, 42)
    # caminos: el de norte a sur (al Castillo Gris) y el de este a oeste (a Arena Eterna), cruzan en la plaza
    C.road([(32, 0), (32, 41)], 2)
    C.road([(0, 27), (65, 27)], 1)
    C.ellipse(33, 20, 9, 5, ',')
    # --- casa de la alcaldesa (oeste de la plaza)
    C.house(10, 15, 21, 21, doors=[(21, 18), (21, 19)])
    C.road([(22, 18), (24, 18)])
    C.put(19, 18, '6')
    C.put(23, 16, 'n')
    C.put(23, 21, 'f')
    # --- posada de la Oveja Negra (este de la plaza)
    C.house(45, 15, 56, 21, doors=[(45, 18), (45, 19)])
    C.road([(42, 18), (44, 18)])
    C.put(47, 18, '7')
    C.put(57, 16, 'u')
    C.put(57, 17, 'u')
    C.put(43, 22, 'n')
    C.put(57, 20, 'k')
    # --- la plaza: gracia, pozo, horca, tablón, altar, mercader, bancos, farolas
    C.put(33, 19, 'G')
    C.put(28, 18, 'o')
    C.put(30, 23, '8')
    C.put(38, 17, 's')
    C.put(38, 23, 'S')
    C.put(37, 23, '9')
    C.put(36, 21, 'p')
    C.put(37, 22, 'M')
    C.put(27, 22, 'n')
    for (x, y) in ((24, 15), (42, 15), (24, 25), (42, 25)):
        C.put(x, y, 'l')
    # --- casa de Mirla (noroeste) y sus bancales
    C.house(6, 3, 12, 8, doors=[(9, 8)])
    C.road([(9, 9), (9, 12), (31, 12)])
    C.put(9, 6, '4')
    C.fence(14, 2, 22, 9, gates=[(14, 6)])
    for y in (3, 5, 7):
        for x in (16, 18, 20):
            C.put(x, y, 'e')
    C.put(5, 9, 'u')
    # --- la casa de las velas (ebano.py): detrás del huerto de Mirla, donde esconde a Ébano, la Dama de Cera
    import ebano as _EB
    C.house(*_EB.HOUSE, doors=[_EB.DOOR])
    C.road([(_EB.DOOR[0], _EB.DOOR[1] + 1), (_EB.DOOR[0], 12)])
    # --- el molino (noreste), vallado y cerrado
    C.fence(45, 1, 61, 11, gates=[(53, 11)])
    # la torre redonda: pie macizo de 5×3 (más estrecho delante y detrás), la puerta mira al sur
    for (x0, x1, y) in ((52, 54, 5), (51, 55, 6), (51, 55, 7), (52, 54, 8)):
        for x in range(x0, x1 + 1):
            C.put(x, y, 'z')
    C.put(53, 8, 'X')
    C.put(47, 4, 'h')
    C.put(59, 3, 'h')
    C.put(59, 8, 'c')
    C.put(47, 9, 'k')
    C.road([(53, 9), (53, 13), (34, 13)])
    C.put(55, 12, 's')
    # --- fragua de Anselmo (suroeste), abierta por delante
    C.house(13, 29, 20, 33, doors=[(15, 33), (16, 33), (17, 33), (18, 33)])
    C.put(16, 35, 'a')
    C.put(17, 35, '5')
    C.put(12, 35, 'k')
    C.put(21, 34, 'u')
    C.put(21, 35, 'u')
    C.road([(16, 34), (16, 36), (31, 36)])
    # --- huertas y granero (oeste)
    C.fence(2, 29, 10, 35, gates=[(6, 29)])
    for y in (30, 32, 34):
        for x in (4, 6, 8):
            C.put(x, y, 'g')
    C.house(2, 37, 9, 40, doors=[(9, 38)])
    C.put(11, 39, 'h')
    C.put(12, 37, 'c')
    # --- casas de los vecinos (sur)
    C.house(38, 30, 43, 34, doors=[(40, 30)])
    C.house(46, 30, 51, 34, doors=[(48, 30)])
    C.house(24, 37, 29, 41, doors=[(26, 37)])
    C.put(44, 33, 'u')
    for (x, y) in ((36, 31), (36, 38)):
        C.put(x, y, 'l')
    # --- el terreno de los Ferrán (sureste): vacío desde que se los llevó la Guardia; su cartel ya no dice nada
    C.fence(54, 30, 63, 38, gates=[(58, 30), (59, 30)])
    C.put(57, 29, 's')
    C.put(58, 34, '+')
    C.road([(58, 28), (58, 29)])
    # --- lo que debe quedar despejado: dentro de las vallas, delante de las casas y alrededor de la plaza
    for z in ((15, 3, 21, 8), (46, 2, 60, 10), (3, 30, 9, 34), (55, 31, 62, 37), (22, 13, 44, 26), (12, 34, 22, 36),
              (37, 28, 52, 29), (8, 9, 10, 11)):
        C.reserve(*z)
    # --- alrededores: árboles y brezo en flor
    C.scatter('T', 26, r, clear=1)
    C.scatter('f', 40, r, clear=0)
    MARKS['brezal'] = {'4': 'Mirla, la herbolaria', '5': 'Anselmo, el herrero', '6': 'Remedios, la alcaldesa',
                       '7': 'la posadera de la Oveja Negra', '8': 'la horca clavada en la plaza', '9': 'el altar de la plaza',
                       '+': 'el terreno de los Ferrán', 'X': 'el molino'}
    return C.rows()


PUEBLOS['brezal'] = _brezal()


# ==================================================================================================== Aldea de los Descendientes
def _descendientes():
    """Los herbolarios del Bosque Umbrío viven entre las ruinas de los Primeros, de quienes descienden sin saberlo del
    todo. Sus casas de madera hacen corro alrededor del Árbol de los Nombres (donde graban a sus muertos); al este, el
    círculo de monolitos con estrellas talladas, donde está la gracia; al norte, las estatuas rotas de dos gigantes.
    Huertos de hierbas por todas partes: venden remedios a quien no pregunte de dónde salen."""
    r = random.Random(108)
    C = Canvas(58, 40)
    C.road([(28, 0), (28, 39)], 1)
    C.road([(0, 21), (57, 21)], 1)
    # el Árbol de los Nombres, en el centro, con un claro alrededor
    C.ellipse(28, 20, 6, 4, ',')
    for (x, y) in ((27, 19), (29, 19), (28, 21), (27, 21), (29, 21)):
        C.put(x, y, 'T')
    C.put(28, 20, '8')
    for (x, y) in ((22, 18), (34, 18), (22, 23), (34, 23)):
        C.put(x, y, 'm')
    # casas en corro
    for (x0, y0, door) in ((12, 9, (15, 14)), (21, 6, (24, 11)), (33, 6, (36, 11)), (42, 10, (42, 13)),
                           (12, 26, (15, 26)), (40, 26, (43, 26))):
        C.house(x0, y0, x0 + 6, y0 + 5, doors=[door])
    C.put(15, 11, '4')        # la Abuela Sauce, la más vieja
    C.put(36, 8, '6')         # el escriba que copia las inscripciones
    # huertos de hierbas
    for (x, y) in ((6, 10), (6, 12), (8, 10), (8, 12), (20, 30), (22, 30), (24, 30), (34, 31), (36, 31), (38, 31)):
        C.put(x, y, 'e')
    C.fence(4, 8, 10, 14, gates=[(10, 11)])
    # el círculo de monolitos (este) con la gracia
    for i in range(10):
        import math
        a = i / 10 * math.tau
        C.put(50 + round(math.cos(a) * 5), 21 + round(math.sin(a) * 4), 'P')
    C.fill(47, 19, 53, 23, '.', only=' ,')
    C.put(50, 21, 'G')
    C.put(46, 24, 'M')
    C.put(45, 24, 'p')
    # las estatuas rotas de los gigantes (norte) y muros caídos de los Primeros
    C.put(24, 2, 'S')
    C.put(32, 2, 'S')
    for (x, y) in ((20, 1), (21, 1), (35, 2), (36, 2), (9, 33), (10, 33), (10, 34), (47, 33), (48, 33), (48, 34)):
        C.put(x, y, '#')
    for (x, y) in ((22, 3), (34, 1), (11, 35), (46, 34)):
        C.put(x, y, 'r')
    C.put(28, 25, 's')
    C.put(17, 20, 'u')
    C.put(38, 19, 'k')
    for z in ((4, 8, 10, 14), (45, 16, 55, 26), (16, 13, 40, 27)):
        C.reserve(*z)
    C.scatter('T', 60, r, clear=1)
    C.scatter('m', 10, r, clear=1)
    C.scatter('f', 20, r, clear=0)
    MARKS['descendientes'] = {'4': 'la Abuela Sauce', '6': 'el escriba de las inscripciones', '8': 'el Árbol de los Nombres'}
    return C.rows()


# ==================================================================================================== Aldea de los Palafitos
def _palafitos():
    """En la Ciénaga Podrida nadie construye en tierra: la tierra se traga las casas. Los del pantano viven en palafitos
    unidos por pasarelas, pescan anguilas y no se fían de nadie que llegue en barca de la Iglesia. La gracia está en la
    plataforma grande del centro, junto a la lonja; al sur, el embarcadero."""
    r = random.Random(66)
    C = Canvas(56, 38, '~')
    C.ellipse(28, 19, 30, 21, 'w', over='~')
    C.ellipse(28, 19, 22, 14, 'w', over='w')
    # orillas de juncos (tierra) al norte y al oeste
    C.fill(0, 0, 55, 2, ' ')
    C.fill(0, 0, 3, 37, ' ')
    # plataforma central (la lonja) y la gracia
    C.fill(22, 15, 34, 23, '.')
    C.put(28, 19, 'G')
    C.put(31, 17, 'p')
    C.put(32, 18, 'M')
    C.put(24, 21, 'u')
    C.put(25, 21, 'u')
    C.put(33, 22, 'k')
    for (x, y) in ((22, 15), (34, 15), (22, 23), (34, 23)):
        C.put(x, y, 'l')
    # palafitos alrededor, cada uno con su pasarela a la plataforma
    houses = [((8, 6), (11, 11), [(11, 12), (11, 14), (21, 14), (21, 17)]),
              ((24, 4), (27, 9), [(27, 10), (27, 14)]),
              ((40, 6), (43, 11), [(43, 12), (43, 14), (35, 14), (35, 17)]),
              ((8, 26), (11, 26), [(11, 25), (11, 22), (21, 22)]),
              ((42, 26), (45, 26), [(45, 25), (45, 22), (35, 22)]),
              ((25, 29), (28, 29), [(28, 28), (28, 24)])]
    for (x0, y0), door, path in houses:
        C.house(x0, y0, x0 + 6, y0 + 5, doors=[door])
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            n = max(abs(bx - ax), abs(by - ay))
            for i in range(n + 1):
                x = ax + (bx - ax) * i // max(1, n)
                y = ay + (by - ay) * i // max(1, n)
                if C.get(x, y) in 'w~':
                    C.put(x, y, '=')
    C.put(11, 8, '4')          # la vieja Marisma, que lee las mareas
    C.put(44, 8, '6')          # el anguilero
    # el embarcadero (sur) y la pasarela a la orilla (norte)
    C.fill(26, 33, 30, 34, '=')
    C.road([(28, 30), (28, 32)], over='w~')
    for y in range(3, 4):
        C.put(27, y, '=')
    C.put(27, 4, '.')          # (2026-12-10) la pasarela de la orilla entra por detrás en el palafito del norte: sin esta
                               # puerta, la aldea no tenía entrada andando
    for x in (26, 30):
        C.put(x, 35, 'u')
    C.put(28, 2, 's')
    for (x, y) in ((24, 33), (32, 33)):
        C.put(x, y, 'l')
    # juncos y árboles muertos en la orilla
    for y in range(0, 3):
        for x in range(0, 56):
            if r.random() < 0.18 and C.get(x, y) == ' ':
                C.put(x, y, 'T' if r.random() < 0.3 else 'f')
    MARKS['palafitos'] = {'4': 'la vieja Marisma', '6': 'el anguilero'}
    return C.rows()


# ==================================================================================================== Fragua de los Juramentos
def _fragua():
    """El pueblo de los herreros del volcán: aquí se forjaban las espadas de los juramentos de la Guardia antes de que
    Bruna se encerrara en la Forja con sus cadenas. Las fraguas están abiertas a la calle y el canal de lava que baja de
    la montaña calienta los hornos; se cruza por puentes de piedra. En la plaza, el Yunque del Primer Juramento."""
    r = random.Random(228)
    C = Canvas(58, 36)
    C.road([(0, 18), (57, 18)], 2)
    C.road([(29, 0), (29, 35)], 1)
    # el canal de lava (de norte a sur, al oeste) con puentes
    for y in range(36):
        x = 10 + (y // 7) % 2
        C.put(x, y, '^')
        C.put(x + 1, y, '^')
    for y in (18, 19):
        C.put(10, y, '=')
        C.put(11, y, '=')
    for x in (10, 11):
        C.put(x, 7, '=')
    # plaza del Yunque
    C.ellipse(29, 18, 7, 4, ',')
    C.put(29, 16, 'S')
    C.put(29, 17, '8')
    C.put(26, 20, 'G')
    C.put(33, 20, 'M')
    C.put(34, 19, 'p')
    for (x, y) in ((22, 15), (36, 15), (22, 21), (36, 21)):
        C.put(x, y, 'l')
    # fraguas abiertas a la calle (el muro de delante sin hacer) con su yunque, barriles y cajas
    for i, (x0, y0) in enumerate(((15, 6), (35, 6), (45, 6), (15, 24), (37, 25), (46, 25))):
        top = y0 < 18
        C.house(x0, y0, x0 + 7, y0 + 5)
        dy = y0 + 5 if top else y0
        for x in range(x0 + 2, x0 + 6):
            C.put(x, dy, '.')
        ay = dy + (1 if top else -1)
        C.put(x0 + 3, ay, 'a')
        C.put(x0 + 1, ay, 'u' if i % 2 else 'k')
        if i == 1:
            C.put(x0 + 4, ay, '4')        # el maestro herrero que aún forja juramentos
    C.put(21, 12, 'c')
    C.put(42, 30, 'c')
    C.put(5, 30, 'k')
    for z in ((14, 5, 54, 31),):
        C.reserve(*z)
    C.scatter('B', 16, r, clear=1)
    C.scatter('r', 10, r, clear=0)
    MARKS['fragua'] = {'4': 'el maestro herrero', '8': 'el Yunque del Primer Juramento'}
    return C.rows()


# ==================================================================================================== Bastión de las Cumbres
def _bastion():
    """El último pueblo antes de la Ciudadela del Invierno: una plaza fuerte que la Guardia Gris levantó para vigilar el
    paso y que ahora es casi un pueblo, con familias de soldados, leñadores y cazadores. Muralla con una puerta al sur,
    torres en las esquinas, el cuartel al norte y la plaza con la gracia. Los del Bastión obedecen a Halvard antes que al
    Rey, y eso se nota."""
    r = random.Random(74)
    C = Canvas(54, 40)
    # muralla (con la puerta al sur) y torres en las esquinas
    C.fill(4, 4, 49, 35, '#')
    C.fill(5, 5, 48, 34, ' ')
    for (x, y) in ((3, 3), (46, 3), (3, 32), (46, 32)):
        C.house(x, y, x + 4, y + 4, doors=[])
    for x in (25, 26, 27, 28):
        C.put(x, 35, ',')
    C.road([(26, 36), (26, 39)], 2)
    C.road([(26, 8), (26, 34)], 2)
    C.road([(7, 20), (46, 20)])
    # el cuartel (norte)
    C.house(12, 6, 32, 12, doors=[(26, 12), (27, 12)])
    C.put(18, 9, '6')
    # plaza con la gracia
    C.ellipse(27, 21, 6, 3, ',')
    C.put(27, 21, 'G')
    C.put(31, 22, 'M')
    C.put(32, 21, 'p')
    C.put(23, 19, 'o')
    C.put(30, 19, 's')
    for (x, y) in ((20, 18), (34, 18), (20, 24), (34, 24)):
        C.put(x, y, 'l')
    # casas de las familias
    for (x0, y0, door) in ((8, 15, (13, 17)), (36, 14, (36, 17)), (8, 25, (13, 27)), (36, 25, (36, 27)),
                           (15, 30, (18, 30)), (31, 30, (34, 30))):
        C.house(x0, y0, x0 + 5, y0 + 4, doors=[door])
    C.put(10, 17, '4')        # la cazadora que conoce el paso
    # leña, carros y barriles
    C.put(40, 8, 'c')
    C.put(42, 9, 'k')
    C.put(9, 8, 'u')
    C.put(10, 8, 'u')
    C.put(44, 22, 'k')
    for z in ((5, 5, 48, 34),):
        C.reserve(*z)
    C.scatter('T', 30, r, clear=1)
    MARKS['bastion'] = {'4': 'la cazadora del paso', '6': 'el capitán del Bastión'}
    return C.rows()


PUEBLOS['descendientes'] = _descendientes()
PUEBLOS['palafitos'] = _palafitos()
PUEBLOS['fragua'] = _fragua()
PUEBLOS['bastion'] = _bastion()


# ==================================================================================================== Puerto de Limhaven
# Encaja en la costa de verdad (mundo.py): el mar entra en diagonal por el suroeste y el río cruza la esquina sureste.
# Medidos sobre el mundo con el plano en (650, 7470): costa x = -16.8 + 0.9·y y río x = 237.6 − 1.05·y (casillas del plano).
# 2026-12-09: el mundo pasó de 9216 a 6144 casillas; la costa se escala igual (mundo.land), así que el plano va en
# (423, 4962) y el río de abajo se traza por la línea del plano (mundo.Plan, PUERTO_RIVER).
PUERTO_ORIGIN = (423, 4962)
PUERTO_RIVER = (237.6, -1.05)       # x = a + b·y en casillas del plano


def _puerto():
    """El Puerto de Limhaven, puerto franco del Gremio de la Bolsa. La Guardia Gris no entra: el Gremio le paga al Rey
    para que lo dejen en paz, y por eso aquí vive gente que en otro sitio colgarían (desertores incluidos). Muralla por
    tierra con la Puerta del Gremio al este (por donde llega el camino de Brezal); la Plaza de la Balanza con su fuente y
    el mercado; la Casa de la Bolsa, donde se cuenta todo; el Barrio Alto con su solar vendido; los
    muelles con sus barcos, la lonja, la posada de la Sirena Desdentada y la capilla de Santa Brea de las Redes (la santa
    de los marineros, que no es de la Iglesia); el espigón con el faro; los almacenes del Gremio, el barrio del río y el
    astillero en la desembocadura."""
    r = random.Random(1717)
    W, H = 140, 110
    C = Canvas(W, H)

    def coast(y):
        return -16.8 + 0.9 * y

    def river(y):
        return 237.6 - 1.05 * y

    def pave(x0, y0, x1, y1):
        C.fill(x0, y0, x1, y1, 'i', only=' ,_')

    # --- el mar, el muelle (4 casillas de piedra a lo largo de la costa) y el río con su orilla
    for y in range(H):
        c = coast(y)
        rc = river(y)
        for x in range(W):
            if x < c - 2:
                C.put(x, y, '%')         # el mar del mundo (somero cerca de la costa)
            elif x < c:
                C.put(x, y, 'w')         # el canal hondo al pie del muelle
            elif x < c + 4:
                C.put(x, y, 'i')
            if abs(x - rc) <= 4.5:
                C.put(x, y, 'w')
            elif rc - 6.5 <= x < rc - 4.5 and x >= c:
                C.put(x, y, 'i')
    # --- la muralla por tierra (norte y este) con torres, y la Puerta del Gremio
    for x in range(0, 135):
        C.put(x, 3, '#')
    for y in range(3, 94):
        if C.get(134, y) != 'w':
            C.put(134, y, '#')
    for (x0, y0) in ((0, 1), (44, 1), (89, 1), (130, 1), (132, 64)):
        C.house(x0, y0, x0 + 4, y0 + 4, doors=[])
    C.house(131, 34, 136, 38, doors=[])
    C.house(131, 44, 136, 48, doors=[])
    pave(130, 39, 139, 43)
    C.put(129, 38, 'l')
    C.put(129, 44, 'l')
    C.put(127, 37, 's')           # «Aquí no entra la Guardia Gris. Aquí entra el dinero.»
    # --- calles (empedradas)
    pave(85, 40, 133, 42)          # calle del Gremio, de la puerta a la plaza
    pave(20, 40, 60, 42)           # calle del Muelle, de la plaza al mar
    pave(4, 18, 92, 19)            # calle Alta
    pave(93, 4, 95, 96)            # calle del Río (norte a sur)
    pave(71, 30, 72, 33)           # subida a la Casa de la Bolsa
    pave(70, 49, 73, 64)           # bajada a la capilla
    pave(73, 61, 133, 62)          # calle de los Almacenes
    pave(60, 76, 133, 77)          # calle de las Redes
    pave(66, 88, 120, 89)          # calle del Astillero
    pave(45, 30, 46, 40)
    # --- la Plaza de la Balanza: fuente en medio, la gracia delante, puestos alrededor
    C.ellipse(72, 41, 14, 8, 'i', over=' ,_i')
    for (x, y) in ((71, 39), (73, 39), (71, 40), (73, 40)):
        C.put(x, y, 'z')
    C.put(72, 39, 'z')
    C.put(72, 40, 'q')
    C.put(72, 45, 'G')
    C.put(84, 38, 'M')
    C.put(85, 37, 'p')
    for i in range(14):
        a = i / 14 * math.tau
        x, y = 72 + round(math.cos(a) * 11.5), 41 + round(math.sin(a) * 6.2)
        if abs(y - 41) <= 1 or (abs(x - 72) <= 1 and y < 41) or (abs(x - 72) <= 2 and y > 44):
            continue                     # que no tapen las calles ni la gracia
        if C.get(x, y) == 'i':
            C.put(x, y, 'p')
    for (x, y) in ((59, 35), (85, 35), (59, 47), (85, 47)):
        C.put(x, y, 'l')
    for (x, y) in ((64, 36), (80, 36), (64, 46), (80, 46)):
        C.put(x, y, 'n')
    C.put(87, 44, 'u')
    C.put(88, 44, 'k')
    C.put(57, 38, 'k')
    # --- la Casa de la Bolsa (el Gremio), al norte de la plaza
    C.house(61, 21, 82, 30, doors=[(71, 30), (72, 30)])
    C.put(64, 23, 'S')
    C.put(79, 23, 'S')
    C.put(71, 24, '6')            # el Contador Mayor
    C.put(69, 31, 's')
    # --- el Barrio Alto: el solar vendido (lo compró alguien de fuera, en oro viejo) y casas de mercaderes ricos
    C.fence(8, 5, 30, 16, gates=[(19, 16), (20, 16)])
    C.put(19, 10, '+')
    C.put(22, 17, 's')            # «Vendido.»
    for (x0, y0, door) in ((34, 5, (39, 12)), (47, 5, (52, 12)), (58, 5, (63, 12)), (70, 5, (75, 12)),
                           (16, 21, (20, 21)), (28, 21, (32, 21)), (40, 21, (44, 21)), (50, 21, (54, 21))):
        C.house(x0, y0, x0 + 9, y0 + 7, doors=[door])
    for (x, y) in ((33, 15), (57, 15), (69, 15), (14, 17), (38, 17)):
        C.put(x, y, 'T')
    for x in (10, 30, 50, 70, 88):
        C.put(x, 17, 'l')
    # --- casas del noreste (calle de las Velas)
    for bx in (98, 110, 121):
        for by in (6, 16, 26):
            C.house(bx, by, bx + 8, by + 6, doors=[(bx + 4, by + 6)])
    pave(97, 13, 133, 14)
    pave(97, 23, 133, 24)
    pave(97, 33, 133, 34)
    # --- el barrio del muelle: la posada, la lonja y la capilla
    C.house(40, 46, 54, 55, doors=[(47, 55), (40, 50)])
    C.put(47, 50, '7')            # la posadera de la Sirena Desdentada
    C.put(46, 56, 's')
    C.put(55, 56, 'u')
    C.put(55, 57, 'u')
    C.house(50, 60, 62, 67, doors=[(50, 62), (50, 63), (50, 64), (50, 65)])
    for (x, y) in ((53, 62), (53, 65), (57, 62), (57, 65)):
        C.put(x, y, 'p')
    C.put(60, 63, 'u')
    C.put(60, 64, 'k')
    C.house(63, 50, 69, 58, doors=[(66, 58)])
    C.put(66, 52, 'S')            # Santa Brea, con su red
    C.put(65, 55, '8')            # la hermana de las Redes
    # --- los muelles: pantalanes de madera y barcos amarrados
    for (py, ln, ship) in ((36, 13, True), (48, 14, True), (60, 13, True), (72, 12, False), (90, 12, True), (101, 10, False)):
        c = math.ceil(coast(py))
        for x in range(c - ln, c):
            for y in (py, py + 1):
                if C.get(x, y) in 'w%':
                    C.put(x, y, '=')
        C.put(c - ln, py, 'l')
        if ship:                         # atraque hondo para el barco
            vx, vy = c - ln // 2 - 1, py + 5
            C.fill(vx - 7, py + 2, c - 1, vy + 2, 'w', only='%')
            C.put(vx, vy, 'v')
    for y in range(10, H, 7):          # bolardos, barriles y cajas por el muelle
        c = math.ceil(coast(y))
        if 0 <= c + 3 < W and C.get(c + 3, y) == 'i':
            C.put(c + 3, y, r.choice('uukk'))
    # --- el espigón y el faro
    for i in range(27):
        x, y = 53 - i, 78 + i
        for dx in range(-1, 2):
            if C.get(x + dx, y) in 'w=%':
                C.put(x + dx, y, 'i')
            if C.get(x + dx, y + 1) in 'w%':
                C.put(x + dx, y + 1, 'i')
    C.ellipse(25, 105, 5, 4, 'i', over='w%')
    for (x0, x1, y) in ((24, 26, 103), (23, 27, 104), (23, 27, 105), (24, 26, 106)):
        for x in range(x0, x1 + 1):
            C.put(x, y, 'z')
    C.put(25, 106, 'j')
    for i in range(4, 26, 7):
        C.put(53 - i + 1, 78 + i, 'l')
    # --- los almacenes del Gremio (al sur de la plaza) y el barrio del río
    C.house(76, 50, 90, 58, doors=[(83, 58), (84, 58)])
    C.house(76, 64, 90, 72, doors=[(83, 64), (84, 64)])
    for (x, y) in ((77, 59), (78, 59), (89, 59), (77, 73), (88, 73), (89, 73)):
        C.put(x, y, r.choice('kku'))
    for bx in (98, 110, 121):
        for by in (46, 52, 66):
            if bx + 8 < river(by + 6) - 7:
                C.house(bx, by, bx + 8, by + 4, doors=[(bx + 4, by + 4 if by != 66 else by)])
    for bx in (97, 108):
        C.house(bx, 79, bx + 8, 85, doors=[(bx + 4, 79)])
    # --- el astillero, en la desembocadura: un barco a medio hacer en la grada
    pave(84, 92, 112, 108)
    for (x0, x1, y) in ((95, 103, 99), (94, 104, 100), (94, 104, 101), (95, 103, 102)):
        for x in range(x0, x1 + 1):
            C.put(x, y, 'z')
    C.put(99, 102, 'd')
    C.house(104, 90, 113, 96, doors=[(108, 96)])
    C.put(91, 99, '9')            # el maestro carpintero de ribera
    for (x, y) in ((88, 95), (89, 95), (88, 104), (109, 104), (110, 104), (106, 99)):
        C.put(x, y, r.choice('kkuh'))
    # --- más casas donde quedaba hueco: entre la calle Alta y la del Muelle, y entre las Redes y el Astillero
    for (x0, y0, door) in ((22, 31, (26, 31)), (33, 31, (37, 31)), (48, 31, (52, 31)), (66, 79, (70, 79)), (76, 79, (80, 79)),
                           (24, 24, (28, 24))):
        if all(C.get(x, y) in ' _f' for x in range(x0, x0 + 9) for y in range(y0, y0 + 7)):
            C.house(x0, y0, x0 + 8, y0 + 6, doors=[door])
    pave(20, 29, 58, 29)
    # --- árboles y jardines donde queda hueco (dentro de la muralla, pocos)
    C.scatter('T', 26, r, 4, 5, 130, 100, clear=2)
    C.scatter('f', 30, r, 4, 5, 130, 100, clear=1)
    MARKS['puerto'] = {'6': 'el Contador Mayor del Gremio', '7': 'la posadera de la Sirena Desdentada',
                       '8': 'la hermana de las Redes (capilla de Santa Brea)', '9': 'el maestro carpintero de ribera',
                       '+': 'el solar vendido del Barrio Alto', 'q': 'la fuente de la Balanza', 'v': 'barcos amarrados',
                       'j': 'el faro', 'd': 'el barco a medio hacer'}
    return C.rows()


PUEBLOS['puerto'] = _puerto()


# ==================================================================================================== Arena Eterna
def _blocks(C, r, x0, y0, x1, y1, wmin=6, wmax=9, hmin=5, hmax=7, gap=2, dens=0.9):
    """Rellena una zona de casas apretadas (barrio de ciudad), con la puerta abajo y callejones entre ellas."""
    y = y0
    while y + hmin <= y1:
        h = r.randint(hmin, hmax)
        x = x0
        while x + wmin <= x1:
            w = r.randint(wmin, wmax)
            xe, ye = min(x + w - 1, x1), min(y + h - 1, y1)
            if xe - x >= 4 and ye - y >= 4 and r.random() < dens and \
                    all(C.get(i, j) in ' _' for i in range(x - 1, xe + 2) for j in range(y - 1, ye + 2)):
                C.house(x, y, xe, ye, doors=[((x + xe) // 2, ye)])
            x = xe + 1 + gap
        y += h + gap


def _arena():
    """Arena Eterna, la ciudad del Gran Coliseo, en el Desierto de Ceniza Dorada. Vive de los juegos: los nobles vienen a
    ver morir a la gente y a apostar, el Gremio cobra las apuestas y la Iglesia bendice a los que ganan. Muralla de
    arenisca con cuatro puertas (la de Brezal al oeste, la de Solmeria al norte, la de la Fragua al este y la del
    Coliseo al sureste); el Gran Zoco en el centro con la gracia y el aljibe; el oasis de las palmeras; el palacio del
    Patrono de los Juegos; la escuela de gladiadores de la lanista; el caravasar; el templo de la Llama; la casa de
    apuestas del Gremio; el solar de la calle del Patrono (tu casa, casas.py); y el Zoco Bajo, un laberinto de
    callejones donde dicen que está el mercado negro."""
    r = random.Random(2424)
    W, H = 124, 100
    C = Canvas(W, H)

    def pave(x0, y0, x1, y1):
        C.fill(x0, y0, x1, y1, 'i', only=' ,_')

    # --- la muralla de arenisca, torres y puertas
    C.fill(6, 6, 117, 93, '#')
    C.fill(7, 7, 116, 92, ' ')
    for (x, y) in ((4, 4), (114, 4), (4, 90), (114, 90), (60, 4), (4, 30), (4, 60), (114, 28), (114, 72), (30, 90), (70, 90)):
        C.house(x, y, x + 4, y + 4, doors=[])
    gates = {'oeste': (0, 44, 10, 46), 'norte': (65, 0, 67, 10), 'este': (113, 51, 123, 53), 'sur': (103, 89, 105, 99)}
    for (x0, y0, x1, y1) in gates.values():
        C.fill(x0, y0, x1, y1, 'i')
    for (x, y) in ((8, 42), (8, 48), (63, 8), (69, 8), (115, 49), (115, 55), (101, 91), (107, 91)):
        C.put(x, y, 'l')
    # --- calles principales (empedradas): de cada puerta al Gran Zoco
    pave(7, 44, 50, 46)
    pave(65, 7, 67, 40)
    pave(76, 51, 116, 53)
    pave(103, 70, 105, 92)
    pave(78, 68, 105, 69)
    pave(66, 56, 67, 68)
    pave(66, 68, 79, 69)
    # --- el Gran Zoco: puestos en hileras, el aljibe y la gracia
    C.ellipse(62, 48, 15, 9, 'i', over=' ,_i')
    C.put(62, 46, 'o')            # el aljibe
    C.put(62, 50, 'G')
    C.put(70, 44, 'M')
    C.put(71, 43, 'p')
    for row in (41, 55):
        for x in range(51, 75, 3):
            if abs(x - 66) > 1:
                C.put(x, row, 'p')
    for (x, y) in ((50, 48), (74, 48)):
        C.put(x, y, ';')
    for (x, y) in ((48, 40), (76, 40), (48, 56), (76, 56)):
        C.put(x, y, 'l')
    C.put(57, 47, 'n')
    C.put(67, 47, 'n')
    # --- el oasis (noroeste): estanque con palmeras alrededor
    C.ellipse(28, 22, 11, 7, '~')
    C.ellipse(28, 22, 6, 3, 'w', over='~')
    for i in range(16):
        a = i / 16 * math.tau
        x, y = 28 + round(math.cos(a) * 14), 22 + round(math.sin(a) * 9)
        if C.get(x, y) == ' ':
            C.put(x, y, '*')
    for (x, y) in ((16, 14), (40, 30), (13, 26), (43, 15)):
        C.put(x, y, '*')
    C.put(36, 29, 'n')
    C.put(20, 29, 'n')
    pave(28, 31, 29, 43)
    C.put(31, 30, '4')            # el aguador del oasis
    # --- el palacio del Patrono de los Juegos (norte)
    C.house(74, 10, 95, 19, doors=[(84, 19), (85, 19)])
    C.put(77, 12, 'S')
    C.put(92, 12, 'S')
    C.put(84, 13, '6')            # el mayordomo del Patrono
    pave(84, 20, 85, 40)
    pave(68, 39, 85, 40)
    for (x, y) in ((80, 21), (89, 21)):
        C.put(x, y, '*')
    # --- la escuela de gladiadores (sureste): patio de arena con muñecos y armeros, y el barracón
    C.fill(78, 72, 101, 88, '_', only=' ')
    for x in range(78, 102):
        C.put(x, 71, '#')
        C.put(x, 89, '#')
    for y in range(71, 90):
        C.put(77, y, '#')
        C.put(102, y, '#')
    for y in (78, 79, 80):
        C.put(102, y, 'i')
    C.house(79, 72, 100, 77, doors=[(89, 77), (90, 77)])
    for (x, y) in ((82, 81), (86, 83), (90, 81), (94, 83), (98, 81)):
        C.put(x, y, '$')
    for x in range(81, 99, 3):
        C.put(x, 88, '&')
    C.put(90, 85, '7')            # la lanista
    pave(103, 78, 103, 80)
    # --- el caravasar (oeste, junto a la puerta de Brezal): tres naves alrededor de un patio
    C.house(9, 49, 30, 53, doors=[(19, 49), (20, 49)])
    C.house(9, 54, 14, 66, doors=[(14, 60)])
    C.house(25, 54, 30, 66, doors=[(25, 60)])
    for (x, y) in ((17, 57), (21, 63), (18, 61)):
        C.put(x, y, 'c')
    for (x, y) in ((16, 64), (22, 56), (19, 65)):
        C.put(x, y, r.choice('hku'))
    C.put(20, 58, '9')            # el caravanero
    # --- el templo de la Llama (sur)
    C.house(42, 72, 56, 83, doors=[(49, 72)])
    C.put(49, 76, 'S')
    C.put(47, 78, '8')            # el sacerdote que bendice a los que ganan
    pave(49, 57, 50, 71)
    # --- la casa de apuestas del Gremio (este de la plaza)
    C.house(88, 40, 101, 47, doors=[(94, 47)])
    C.put(94, 43, '+')            # el corredor de apuestas
    C.put(92, 49, 's')
    # --- el solar de la calle del Patrono (al este del palacio): la casa del jugador (casas.py, GRID_AT = (90, 24)). Lo
    # vende Casiano, el mayordomo; la escritura lleva el lacre de brezo de Remedios. Tierra pisada dentro de la valla.
    C.fence(88, 22, 110, 35, gates=[(99, 35), (100, 35)])
    C.fill(89, 23, 109, 34, ',')
    pave(86, 36, 110, 37)
    C.put(102, 38, 's')           # «Solar de la calle del Patrono. Razón en el palacio.»
    # --- el Zoco Bajo (suroeste): callejones apretados; en uno, la puerta del mercado negro
    C.house(33, 86, 38, 91, doors=[(33, 88)])
    C.put(36, 89, '5')            # la puerta del Zoco Bajo
    _blocks(C, r, 8, 68, 40, 92, wmin=5, wmax=7, hmin=5, hmax=6, gap=1, dens=0.95)
    # --- los barrios: casas de azotea donde queda hueco
    for z in ((7, 7, 64, 40), (68, 21, 116, 38), (7, 7, 116, 92)):
        _blocks(C, r, *z)
    _blocks(C, r, 8, 8, 115, 91, wmin=5, wmax=7, hmin=5, hmax=6, gap=1, dens=1.0)
    _blocks(C, r, 9, 9, 115, 91, wmin=5, wmax=6, hmin=5, hmax=5, gap=1, dens=1.0)
    # --- tinajas y palmeras sueltas
    C.scatter(';', 16, r, 8, 8, 115, 91, clear=1)
    C.scatter('*', 10, r, 8, 8, 115, 91, clear=2)
    # --- fuera de la muralla: dunas con alguna palmera y rocas
    for _ in range(40):
        x, y = r.randint(0, W - 1), r.randint(0, H - 1)
        if (x < 4 or x > 119 or y < 4 or y > 95) and C.get(x, y) == ' ':
            C.put(x, y, r.choice('*BBr'))
    MARKS['arena'] = {'4': 'el aguador del oasis', '5': 'la puerta del Zoco Bajo (mercado negro)',
                      '6': 'el mayordomo del Patrono de los Juegos', '7': 'la lanista de la escuela de gladiadores',
                      '8': 'el sacerdote de la Llama', '9': 'el caravanero', '+': 'el corredor de apuestas del Gremio'}
    return C.rows()


PUEBLOS['arena'] = _arena()
