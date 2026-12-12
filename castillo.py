# -*- coding: utf-8 -*-
"""Modo historia, H4c: el Castillo Gris y el diezmo de Brezal (datos; servidor en server_castillo.py, cliente en
client_castillo.py). Rehecho el 2026-12-12 como escenario entero (el usuario: «que los castillos sean escenarios enteros,
que sean gigantes»; unos 30 minutos la primera vez). El recorrido y por qué va así, en CASTILLO.md.

La historia
-----------
La Guardia Gris pasa por Brezal cada siete años a cobrar su «Cosecha»: se lleva a los niños al orfanato de la Guardia,
en Solmeria, para hacer de ellos soldados (así te criaste tú). Faltaban dos años. Pero un pueblo que esconde una bestia
del Rey (el Resquicio del molino) paga antes: la noche después de que caiga Ruperto, la Guardia baja del Castillo Gris
con antorchas y se lleva a Nico y a Liebre. Sir Gaspar, que te busca desde Espigal, deja dicho en la plaza: «Que venga el
desertor a por ellos». Los niños esperan en los calabozos del castillo el carro de la Cosecha.

Etapas (se guardan en la partida como 'castillo' → {'s': etapa, 'open': [puertas abiertas]}):
- 'antes':    todavía no ha pasado nada.
- 'diezmo':   has descansado en una gracia después de vencer a la Bestia: esa noche la Guardia ha bajado a Brezal.
- 'castillo': has vuelto a Brezal y te lo han contado. Los niños están en la celda del castillo.
- 'libres':   has abierto la celda; los niños se van corriendo a casa.
- 'vuelta':   has vuelto a Brezal. El pueblo te da lo que guardaba para el diezmo.

El castillo (220×200 casillas y cinco plantas)
------------------------------------------------
La fortaleza de la Guardia Gris en las Praderas de Limhaven, donde se juntan los carros de la Cosecha de todo Limhaven
antes de bajar a Solmeria. Está en lo alto de un cerro de roca, en terrazas (planos.HEIGHTS), y se recorre así:
- Delante, el Patio del Heraldo (Sir Gaspar) y la Encrucijada (gracia). **Cuando cae Gaspar, el rastrillo no sube**: la
  guarnición ha trabado el torno. No se abrirá hasta que la castellana lo mande (al volver a Brezal con los niños).
- A la izquierda, por la Cuesta, al pie de la muralla: **el real de los carreteros**, los que llevan los carros de la
  Cosecha a Solmeria y cobran por cada niño que llega vivo. Esperan aquí la luna nueva con sus jaulas y los sabuesos
  que les presta la Perrera; en su tablón está tu cara. En la muralla, la poterna por donde salen los carros de noche,
  atrancada por dentro.
- Detrás, **la obra de la Cuervera**: la castellana quiere una torre para doscientos cuervos y los canteros han echado
  una rampa de piedra contra la muralla para subir los sillares. Por la rampa se sube al adarve del oeste.
- **El adarve del oeste** lleva a **la Cuervera**: en la azotea, las perchas y los cuervos; dentro, la casa de Tobías,
  el cuervero de la castellana (élite), con su cuaderno de qué cuervo llevó qué cara a qué puesto. Su escalera baja al
  Patio de los Carros.
- **El Patio de los Carros** (abajo): los carros-jaula de la Cosecha (en uno, la tablilla de tiza de Ivo, el sargento
  de la Cosecha, élite, que los manda), el pozo, la herrería, las cuadras, la despensa y la cocina. La poterna se
  desatranca desde aquí: el atajo al real y a la Encrucijada. La escalinata al Patio de Armas está cerrada con una
  barricada de carros volcados: se pasa por debajo.
- **Las bodegas** (planta): de la cocina bajan las bodegas del vino de la tropa y el granero del diezmo (el libro del
  granero, con lo que paga cada pueblo); suben a la cantina, en el Patio de Armas.
- **El Patio de Armas**: la horca de Aldric (su espada a sus pies, armas_historia 'h_juramento_roto'), los muñecos y la
  hoguera de la tropa, la capilla de la Guardia (gracia; el sello del capellán y su misal) con el cementerio, el
  dormitorio, la cantina y el cuerpo de guardia, de donde baja la escalera a los calabozos. La barricada se echa abajo
  desde aquí (atajo al Patio de los Carros). En un rincón, otra escalera baja hasta una reja.
- **Los calabozos** (planta): las celdas (en la de en medio, Nico y Liebre), la sala de la Cosecha, el cuarto de Bodo
  el carcelero (lleva las llaves), las celdas de castigo (en la de Aldric, lo que rayó la última noche) y al oeste la
  reja con su palanca: abierta, la escalera del rincón del Patio de Armas baja directa a las celdas (el atajo).
- **El Patio Alto**, tras la reja del cuervo (se abre al volver a Brezal con los niños, con la nota de la castellana):
  el Gran Salón de la Guardia con el muro de los escudos, el jardín de los cuervos y la torre del homenaje, con su
  rastrillo. La guardan los Caballeros de la Castellana.
- La torre del homenaje (plantas): el Archivo (el Libro de la Cosecha, con tu nombre), los aposentos de la castellana
  (sus cartas al Rey sin enviar; una gracia en la antesala) y, arriba del todo, el Salón de los Cuervos: Lady Corvina
  (H4d, jefes 'corvina', arena 'torre').
"""
from pueblos import Canvas

STAGES = ['antes', 'diezmo', 'castillo', 'libres', 'vuelta']
IDX = {s: i for i, s in enumerate(STAGES)}

W, H = 220, 200
CENTER = (W // 2, H // 2)
GATE_X = 110                 # la Puerta Mayor: su centro es el del lugar en el mundo (el Patio del Heraldo, delante)

# puertas que se abren (marca del plano de cada una)
DOORS = {'rastrillo': 'R', 'reja': 'W', 'celda': 'D', 'torre': 'K', 'poterna': 'Q', 'barricada': 'Z', 'alto': 'U'}
ACT_MARKS = 'RKWD!QZU'       # lo que responde a [E]: las puertas y la palanca de la reja ('!')

# la guarnición: marca → clase de enemigo. Nivel GLEVEL (los élites, uno más)
GARRISON = {'1': 'gris_soldado', '2': 'gris_ballestero', '3': 'gris_lancero', '4': 'gris_carcelero',
            '8': 'gris_carretero', '9': 'sabueso_rey', 'g': 'cuervo', 'm': 'gris_sargento', 'y': 'gris_cuervero',
            'z': 'gris_caballero'}
GLEVEL = 2

REWARD = 800        # lo que Brezal guardaba para pagar el diezmo

# las partes del castillo: el plano de arriba y sus plantas (plantas.py), con su nombre y su luz
SURFACE = 'castillo_gris'
FLOOR_DEFS = [
    ('cg_cuervera', 'La Cuervera', (104, 98, 112)),
    ('cg_bodegas', 'Bodegas del Castillo Gris', (112, 94, 74)),
    ('cg_calabozos', 'Calabozos del Castillo Gris', (50, 46, 62)),
    ('cg_archivo', 'Torre del homenaje: el Archivo', (104, 90, 72)),
    ('cg_aposentos', 'Torre del homenaje: los aposentos', (108, 92, 80)),
    ('cg_salon', 'Salón de los Cuervos', (86, 82, 102)),
]
SECTIONS = [SURFACE] + [k for k, _, _ in FLOOR_DEFS]
FLOOR_GRACES = {'cg_aposentos': 'Antesala de la Castellana'}

# lo que se mira con [E] (marca de una parte → texto de LOOK)
LOOKS = {(SURFACE, 'L'): 'carro', (SURFACE, 's'): 'tablon', (SURFACE, 'd'): 'obra', (SURFACE, 'X'): 'escudos',
         ('cg_cuervera', 'I'): 'cuaderno', ('cg_bodegas', 'd'): 'granero', ('cg_calabozos', 'e'): 'aldric',
         ('cg_archivo', 'J'): 'libro', ('cg_aposentos', 'J'): 'cartas'}

# escaleras: (parte, marca, 'dn'/'up', hacia dónde sales) y cómo se unen. Arriba: '(' la azotea de la Cuervera, '[' su
# puerta de abajo; '>' la cocina; ')' la cantina; ']' el cuerpo de guardia; '}' el rincón de la reja; '^' la torre
STAIRS = [(SURFACE, '(', 'dn', (-1, 0)), (SURFACE, '[', 'up', (1, 0)), (SURFACE, '>', 'dn', (0, -1)),
          (SURFACE, ')', 'dn', (-1, 0)), (SURFACE, ']', 'dn', (-1, 0)), (SURFACE, '}', 'dn', (0, 1)),
          (SURFACE, '^', 'up', (0, 1)),
          ('cg_cuervera', '<', 'up', (0, 1)), ('cg_cuervera', '>', 'dn', (0, -1)),
          ('cg_bodegas', '<', 'up', (0, 1)), ('cg_bodegas', '^', 'up', (-1, 0)),
          ('cg_calabozos', '<', 'up', (-1, 0)), ('cg_calabozos', '{', 'up', (0, -1)),
          ('cg_archivo', '>', 'dn', (0, 1)), ('cg_archivo', '<', 'up', (0, 1)),
          ('cg_aposentos', '>', 'dn', (0, 1)), ('cg_aposentos', '<', 'up', (0, 1)),
          ('cg_salon', '>', 'dn', (0, -1))]
LINKS = [((SURFACE, '('), ('cg_cuervera', '<')), ((SURFACE, '['), ('cg_cuervera', '>')),
         ((SURFACE, '>'), ('cg_bodegas', '<')), ((SURFACE, ')'), ('cg_bodegas', '^')),
         ((SURFACE, ']'), ('cg_calabozos', '<')), ((SURFACE, '}'), ('cg_calabozos', '{')),
         ((SURFACE, '^'), ('cg_archivo', '>')), (('cg_archivo', '<'), ('cg_aposentos', '>')),
         (('cg_aposentos', '<'), ('cg_salon', '>'))]

# zonas del plano de arriba (x0, y0, x1, y1, incluidas), para CASTILLO.md, el objetivo y las pruebas
FRENTE = (100, 184, 119, 199)        # la explanada de delante de la Puerta Mayor
CUESTA = (6, 190, 106, 197)          # al pie de la muralla del sur
REAL = (6, 120, 43, 189)             # el real de los carreteros
OBRA = (6, 84, 43, 119)              # la obra de la Cuervera, con la rampa
RAMPA = (38, 104, 43, 109)
ADARVE = (45, 104, 48, 139)          # el adarve del oeste
CUERVERA = (38, 140, 57, 157)        # la torre de los cuervos (la azotea, en lo alto: 4)
CARROS = (50, 128, 209, 177)         # el Patio de los Carros (0)
ARMAS = (50, 64, 209, 127)           # el Patio de Armas (1)
ALTO = (50, 8, 209, 62)              # el Patio Alto (2)
MUROS = (44, 2, 213, 183)            # todo lo amurallado


def _surface():
    """El cerro del castillo (220×200): fuera, la Cuesta, el real de los carreteros y la obra; dentro, tres patios en
    terrazas, el adarve y la Cuervera. Lo demás es roca. Devuelve (plano, alturas)."""
    c = Canvas(W, H, '@')
    h = Canvas(W, H, '0')
    # ================= fuera, abajo (0): la explanada de la Puerta, la Cuesta, el real y la obra
    c.fill(*FRENTE, ',')
    c.fill(*CUESTA, ',')
    c.fill(6, 84, 43, 189, ',')
    for (cx, cy, rx, ry) in ((12, 92, 5, 6), (38, 124, 4, 3), (10, 186, 4, 3), (60, 194, 7, 2), (24, 104, 3, 2)):
        c.ellipse(cx, cy, rx, ry, '"', over=',')                   # hierba seca donde no pisan los carros
    # ================= las alturas de lo amurallado: el adarve (3) alrededor y los patios, más bajos hacia el sur
    h.fill(*MUROS, '3')
    h.fill(*ALTO, '2')
    h.fill(50, 63, 209, 63, '2')                                     # (el muro de la reja del cuervo)
    h.fill(*ARMAS, '1')
    h.fill(*CARROS, '0')
    # la muralla: la cara de fuera es muro; por dentro, el adarve (solo se pisa el del oeste, entre la obra y la Cuervera)
    c.fill(44, 2, 213, 183, '.')
    c.fill(44, 2, 213, 2, '#')
    c.fill(44, 2, 44, 183, '#')
    c.fill(213, 2, 213, 183, '#')
    c.fill(44, 183, 213, 183, '#')
    c.fill(45, 103, 49, 103, '#')                                    # (el adarve del oeste acaba en la obra)
    c.fill(*ALTO, '.')                                               # los suelos: losas arriba, empedrado en el de Armas,
    c.fill(*ARMAS, 'i')                                              # tierra pisada en el de los Carros
    c.fill(*CARROS, ',')
    for (x0, y0, x1, y1) in ((44, 2, 57, 15), (200, 2, 213, 15), (200, 170, 213, 183)):   # torres de las esquinas
        c.fill(x0, y0, x1, y1, '#')
        h.fill(x0, y0, x1, y1, '4')
    # ================= la Puerta Mayor: dos torres y el pasadizo con el rastrillo (trabado: sube al volver a Brezal)
    c.fill(99, 172, 106, 187, '#')
    c.fill(113, 172, 120, 187, '#')
    h.fill(99, 172, 120, 187, '4')
    h.fill(107, 172, 112, 199, '0')
    c.fill(107, 172, 112, 189, ',')
    for x in range(107, 113):
        c.put(x, 180, 'R')
    c.put(107, 174, 'l')
    c.put(112, 174, 'l')
    c.put(107, 188, 'l')
    c.put(112, 188, 'l')
    # ================= la obra de la Cuervera: los sillares, la mesa del maestro cantero y la rampa al adarve
    x0, y0, x1, y1 = RAMPA
    h.fill(38, y0, 39, y1, '1')
    h.fill(40, y0, 41, y1, '2')
    h.fill(42, y0, 43, y1, '3')
    c.fill(x0, y0, x1, y1, '.')
    for y in range(y0, y1 + 1):
        for x in (38, 40, 42):
            c.put(x, y, '/')
        c.put(44, y, '.')                                            # el hueco de la muralla donde llega la rampa
    for (x, y) in ((10, 88), (16, 90), (30, 88), (34, 94), (12, 112), (20, 116), (30, 100), (8, 104)):
        c.put(x, y, 'O')                                             # sillares a medio labrar
    for (x, y) in ((11, 89), (17, 91), (28, 92), (31, 101), (13, 111), (26, 112), (35, 100), (36, 110), (22, 98)):
        c.put(x, y, 'r')
    c.put(18, 100, 'd')                                              # la mesa del maestro cantero, con la traza
    c.put(19, 100, 't')
    for (x, y, k) in ((16, 96, 'u'), (17, 96, 'u'), (22, 104, 'k'), (23, 104, 'k'), (36, 90, '&'), (8, 96, 'l')):
        c.put(x, y, k)
    # ================= el real de los carreteros: las tiendas, la lumbre, las jaulas de repuesto y el tablón
    for (x, y) in ((12, 128), (12, 138), (12, 148), (36, 132), (36, 142)):
        c.put(x, y, 'A')
    c.put(24, 150, 'F')
    for (x, y) in ((21, 150), (27, 150), (24, 147), (24, 153)):
        c.put(x, y, 'n')
    c.put(30, 138, 's')                                              # el tablón: tu cara y el turno de los carros
    for (x, y) in ((28, 162), (35, 166), (26, 174), (16, 180), (34, 182), (20, 166)):
        c.put(x, y, 'c')
    for (x, y) in ((29, 162), (36, 166), (27, 174), (17, 180), (12, 170), (13, 170), (12, 171)):
        c.put(x, y, 'h')
    for (x, y, k) in ((14, 130, 'u'), (14, 131, 'u'), (38, 133, 'k'), (10, 150, 'k'), (40, 150, 'u'), (8, 160, ';'),
                      (40, 178, 'k'), (39, 178, 'k'), (18, 124, 'l'), (40, 186, 'l')):
        c.put(x, y, k)
    for (x, y, k) in ((20, 134, '8'), (30, 146, '8'), (16, 156, '8'), (32, 170, '8'), (22, 184, '8'), (26, 157, '9'),
                      (29, 159, '9'), (20, 96, '8'), (32, 112, '1'), (26, 90, '1')):
        c.put(x, y, k)
    # ================= el adarve del oeste (de la rampa a la Cuervera) y la Cuervera
    for (x, y, k) in ((46, 118, '2'), (47, 130, '2'), (46, 112, '1'), (46, 106, 'l')):
        c.put(x, y, k)
    x0, y0, x1, y1 = CUERVERA
    c.house(x0, y0, x1, y1)
    h.fill(x0, y0, x1, y1, '4')
    c.put(46, y0, '/')                                               # del adarve a la azotea
    c.put(47, y0, '/')
    c.put(55, 154, '(')                                              # la escalera que baja a la casa del cuervero
    c.put(55, 155, '(')
    for (x, y) in ((40, 142), (44, 142), (52, 142), (56, 146), (40, 150), (40, 155), (50, 156), (56, 150)):
        c.put(x, y, 'w')
    for (x, y, k) in ((48, 148, 'b'), (43, 152, 'b'), (53, 145, 'b'), (44, 146, 'g'), (50, 150, 'g'), (52, 144, 'g'),
                      (42, 154, 'g'), (48, 152, '2')):
        c.put(x, y, k)
    c.put(58, 148, '[')                                              # la puerta de abajo, al Patio de los Carros
    c.put(58, 149, '[')
    # ...y la muralla del suroeste, con la poterna por donde salen los carros de noche (atrancada por dentro)
    c.fill(44, 158, 49, 183, '#')
    h.fill(44, 158, 49, 183, '0')
    c.fill(45, 168, 49, 169, ',')
    c.put(44, 168, 'Q')
    c.put(44, 169, 'Q')
    # ================= el Patio de los Carros (0)
    c.fill(104, 128, 115, 129, '/')                                  # la escalinata al Patio de Armas...
    c.house(60, 156, 92, 176, doors=[(75, 156), (76, 156), (77, 156)])   # la cocina
    c.put(66, 157, 'H')
    c.put(84, 157, 'H')
    for x in (68, 69, 70, 80, 81, 82):
        c.put(x, 164, 't')
        c.put(x, 168, 't')
    for (x, y, k) in ((61, 160, ';'), (61, 161, ';'), (61, 162, ';'), (91, 160, 'u'), (91, 161, 'u'), (62, 175, 'k'),
                      (63, 175, 'k'), (75, 172, 'u'), (76, 172, 'u')):
        c.put(x, y, k)
    c.put(89, 175, '>')                                              # la bajada a las bodegas
    c.put(90, 175, '>')
    c.house(124, 158, 152, 176, doors=[(137, 158), (138, 158)])      # la despensa
    for y in (161, 164, 167, 170):
        for x in (127, 128, 129, 147, 148, 149):
            c.put(x, y, ';' if y % 2 else 'u')
    for (x, y, k) in ((140, 174, 'k'), (141, 174, 'k'), (132, 174, 'h'), (133, 174, 'h')):
        c.put(x, y, k)
    c.put(112, 150, 'o')                                             # el pozo
    for y in range(134, 171, 9):                                     # los faroles, de la Puerta Mayor a la escalinata
        c.put(102, y, 'l')
        c.put(117, y, 'l')
    for (x, y, k) in ((60, 132, 'k'), (61, 132, 'k'), (60, 133, 'h'), (156, 146, 'c'), (158, 150, 'h'), (159, 150, 'h'),
                      (178, 172, 'k'), (179, 172, 'u'), (122, 132, 'u'), (123, 132, 'u'), (166, 130, 'h'), (167, 130, 'h'),
                      (94, 176, 'k'), (95, 176, 'u')):
        c.put(x, y, k)
    for x in (66, 74, 82, 90, 124, 132):                             # los carros-jaula de la Cosecha
        c.put(x, 140, 'c')
        c.put(x + 1, 144, 'h')
    c.put(98, 140, 'L')                                              # el de la tablilla de Ivo
    c.put(140, 140, 'c')
    for (x, y, k) in ((99, 144, 'h'), (100, 144, 'k'), (150, 140, 'k'), (151, 140, 'k')):
        c.put(x, y, k)
    c.put(170, 146, 'a')                                             # la herrería de la guarnición
    c.put(174, 144, 'F')
    for (x, y, k) in ((166, 152, '&'), (168, 152, '&'), (176, 150, 'u'), (177, 150, 'k'), (164, 144, 'k')):
        c.put(x, y, k)
    c.house(180, 132, 207, 168, doors=[(180, 150), (180, 151)])     # las cuadras
    for y in range(134, 167):
        if y % 4:
            c.put(196, y, '|')
    for y in range(135, 166, 4):
        c.put(205, y, 'h')
        c.put(204, y + 1, 'h')
    for (x, y, k) in ((184, 134, 'u'), (185, 134, 'u'), (184, 166, 'c')):
        c.put(x, y, k)
    for (x, y, k) in ((70, 150, '1'), (104, 136, 'm'), (92, 146, '1'), (120, 150, '3'), (140, 152, '1'), (160, 136, '1'),
                      (172, 160, '3'), (190, 140, '1'), (198, 156, '1'), (84, 170, '1'), (136, 168, '1'),
                      (64, 134, '9')):
        c.put(x, y, k)
    # ================= el Patio de Armas (1)
    c.fill(107, 64, 112, 65, '/')                                    # la escalinata al Patio Alto
    for x in range(104, 116):
        c.put(x, 127, 'Z')                                           # ...cerrada con carros volcados (se echan desde aquí)
    c.house(54, 72, 80, 90, doors=[(80, 80), (80, 81)])              # la capilla de la Guardia (gracia)
    c.put(56, 81, 'S')
    for (x, y) in ((60, 75), (60, 87), (74, 75), (74, 87)):
        c.put(x, y, 'P')
    for y in (76, 78, 84, 86):
        for x in (64, 67, 70, 73):
            c.put(x, y, 'n')
    c.put(66, 81, 'G')
    c.put(55, 74, 'x')
    c.put(55, 88, 'x')
    c.put(58, 78, '6')                                               # el sello del capellán (magia)
    c.put(58, 84, '7')                                               # su misal (magia)
    for y in range(96, 125):                                         # el cementerio de la guarnición
        if y not in (109, 110):
            c.put(86, y, '|')
    for y in range(100, 124, 4):
        for x in range(58, 84, 4):
            if (x + y) % 3:
                c.put(x, y, 'x')
    c.put(56, 104, 'T')
    c.put(80, 120, 'T')
    for y in range(70, 126, 9):                                      # los faroles de la calle, de la barricada a la reja
        c.put(103, y, 'l')
        c.put(116 if y not in (88, 97) else 118, y, 'l')
    for x in range(124, 134, 3):
        c.put(x, 70, '$')                                            # las dianas de los ballesteros
    for (x, y, k) in ((122, 70, '&'), (122, 72, 'k'), (132, 74, 'u'), (88, 92, 'k'), (89, 92, 'k'), (88, 93, 'k'),
                      (134, 96, 'u'), (134, 97, 'u'), (130, 124, 'c'), (131, 122, 'h'), (98, 124, 'u'), (170, 95, 'h'),
                      (171, 95, 'h'), (206, 95, 'k')):
        c.put(x, y, k)
    c.put(116, 88, 'Y')                                              # la horca de Aldric
    c.put(116, 90, '5')                                              # su espada (armas_historia)
    for y in (76, 82, 88):
        c.put(96, y, '$')                                            # los muñecos
    for (x, y, k) in ((100, 97, '&'), (102, 97, '&'), (126, 104, 'F'), (123, 104, 'n'), (129, 104, 'n'), (126, 101, 'n'),
                      (126, 107, 'n'), (90, 68, 'k'), (91, 68, 'k')):
        c.put(x, y, k)
    c.house(136, 68, 206, 92, doors=[(136, 79), (136, 80)])         # el dormitorio de la tropa
    for x in range(140, 205, 6):
        c.put(x, 70, 'E')
        c.put(x, 90, 'E')
    for (x, y, k) in ((170, 79, 't'), (171, 79, 't'), (170, 80, 't'), (171, 80, 't'), (205, 79, '&'), (138, 90, 'u')):
        c.put(x, y, k)
    c.house(136, 98, 166, 122, doors=[(136, 109), (136, 110)])       # el cuerpo de guardia: baja a los calabozos
    c.put(165, 109, ']')
    c.put(165, 110, ']')
    for (x, y, k) in ((150, 110, 't'), (151, 110, 't'), (138, 99, 'l'), (164, 99, 'l'), (138, 121, '&'), (164, 121, 'k')):
        c.put(x, y, k)
    c.house(172, 98, 206, 122, doors=[(172, 109), (172, 110)])       # la cantina de la tropa: sube de las bodegas
    c.put(205, 109, ')')
    c.put(205, 110, ')')
    c.put(189, 99, 'H')
    for (x, y) in ((180, 104), (181, 104), (190, 114), (191, 114), (182, 116), (183, 116)):
        c.put(x, y, 't')
    for (x, y) in ((180, 103), (181, 105), (190, 113), (191, 115), (182, 115), (183, 117)):
        c.put(x, y, 'n')
    for (x, y, k) in ((205, 100, 'u'), (205, 101, 'u'), (204, 100, 'u'), (174, 121, 'k'), (205, 121, 'u')):
        c.put(x, y, k)
    c.fill(92, 110, 95, 110, '#')                                    # el hueco de la escalera de la reja
    c.fill(92, 110, 92, 113, '#')
    c.fill(95, 110, 95, 113, '#')
    c.put(93, 111, '}')
    c.put(94, 111, '}')
    for (x, y, k) in ((100, 72, '1'), (120, 80, '1'), (130, 96, '1'), (110, 110, '1'), (150, 95, '1'),
                      (100, 118, '3'), (124, 118, '3'), (80, 125, '2'), (150, 125, '2'), (150, 104, '1'), (160, 116, '1'),
                      (180, 108, '1'), (188, 112, '1'), (150, 86, '1'), (190, 74, '1')):
        c.put(x, y, k)
    # ================= el Patio Alto (2), tras la reja del cuervo
    c.fill(50, 63, 209, 63, '#')
    for x in range(107, 113):
        c.put(x, 63, 'U')
    c.house(60, 12, 126, 44, doors=[(x, 44) for x in range(91, 96)])    # el Gran Salón de la Guardia, sobre su terraza
    h.fill(60, 12, 126, 44, '3')
    c.fill(91, 45, 95, 46, '/')
    c.put(93, 13, 'H')
    for y in (22, 32):
        for x in list(range(66, 89)) + list(range(98, 122)):
            c.put(x, y, 't')
            if x % 2:
                c.put(x, y - 1, 'n')
                c.put(x, y + 1, 'n')
    for x in list(range(66, 90, 4)) + list(range(100, 124, 4)):
        c.put(x, 13, 'X')                                            # el muro de los escudos
    for (x, y) in ((64, 16), (64, 40), (122, 16), (122, 40), (80, 38), (106, 38)):
        c.put(x, y, 'P')
    for (x, y) in ((62, 26), (124, 26), (62, 36), (124, 36)):
        c.put(x, y, 'l')
    c.house(140, 10, 168, 34)                                        # la torre del homenaje, en lo más alto
    h.fill(140, 10, 168, 34, '4')
    c.fill(152, 35, 155, 38, '/')
    c.put(153, 34, 'K')
    c.put(154, 34, 'K')
    c.put(153, 11, '^')
    c.put(154, 11, '^')
    for (x, y) in ((144, 14), (164, 14), (144, 30), (164, 30)):
        c.put(x, y, 'P')
    c.put(142, 11, 'l')
    c.put(166, 11, 'l')
    for (x, y) in ((148, 42), (159, 42)):
        c.put(x, y, 'S')                                             # los cuervos de piedra de la escalera de la torre
    for (x, y) in ((180, 16), (196, 20), (186, 30), (202, 38), (180, 46), (196, 54), (176, 58)):   # el jardín de los cuervos
        c.put(x, y, 'T')
    c.put(190, 38, 'q')
    for (x, y) in ((184, 22), (200, 28), (184, 50), (204, 50)):
        c.put(x, y, 'w')
    for (x, y, k) in ((186, 24, 'b'), (198, 32, 'b'), (182, 44, 'b'), (194, 46, 'n'), (186, 46, 'n')):
        c.put(x, y, k)
    for (x, y, k) in ((90, 52, 'z'), (130, 46, 'z'), (150, 46, 'z'), (186, 40, 'z'), (160, 56, 'z'), (70, 26, '1'),
                      (110, 36, '1'), (102, 16, '1'), (80, 61, '2'), (190, 61, '2'), (184, 18, 'g'), (198, 44, 'g'),
                      (188, 56, 'g'), (178, 30, 'g')):
        c.put(x, y, k)
    return c.rows(), [''.join(r) for r in h.g]


def _cuervera():
    """La Cuervera por dentro (36×30): la casa de Tobías, el cuervero. Jaulas y perchas, sacos de grano, su catre y la
    mesa del cuaderno. De la azotea (arriba a la izquierda) a la puerta del Patio de los Carros (abajo a la derecha)."""
    c = Canvas(36, 30, '#')
    c.fill(1, 1, 34, 28, '.')
    c.put(2, 1, '<')
    c.put(3, 1, '<')
    c.fill(1, 10, 26, 10, '#')                                       # los tabiques: se baja dando la vuelta
    c.fill(9, 19, 34, 19, '#')
    c.put(33, 28, '>')
    c.put(34, 28, '>')
    for x in range(6, 34, 4):
        c.put(x, 1, 'w')
    for (x, y) in ((1, 13), (1, 16), (34, 13), (34, 16), (1, 24), (1, 27), (16, 28), (22, 28)):
        c.put(x, y, 'w')
    c.put(16, 14, 'I')                                               # el cuaderno del cuervero
    c.put(17, 14, 't')
    for (x, y, k) in ((30, 3, 'E'), (31, 3, 'E'), (26, 3, 'k'), (27, 3, 'k'), (12, 6, 'b'), (20, 16, 'b'), (8, 25, 'b'),
                      (28, 8, 'l'), (2, 18, 'l'), (32, 22, 'l'), (24, 26, 'k'), (25, 26, 'k')):
        c.put(x, y, k)
    for (x, y, k) in ((18, 15, 'y'), (10, 5, 'g'), (24, 7, 'g'), (8, 15, 'g'), (28, 14, 'g'), (14, 24, 'g'), (28, 24, 'g')):
        c.put(x, y, k)
    return c.rows()


def _bodegas():
    """Las bodegas (84×44), bajo el Patio de los Carros y el de Armas: el vino de la tropa, el granero del diezmo y la
    bodega de la cantina. De la cocina (arriba a la izquierda) a la cantina (abajo a la derecha)."""
    c = Canvas(84, 44, '#')
    c.fill(1, 1, 40, 20, '.')                                        # la bodega del vino
    c.put(2, 1, '<')
    c.put(3, 1, '<')
    for y in (5, 9, 13, 17):
        for x in range(8, 38):
            if x % 7 != 0:
                c.put(x, y, 'u')
    c.fill(18, 21, 21, 26, '.')
    c.fill(4, 27, 40, 41, '.')                                       # el pasillo de la cisterna
    c.fill(10, 31, 34, 37, '#')
    c.fill(12, 33, 32, 35, 'v')                                      # la cisterna (agua honda)
    c.fill(41, 30, 46, 33, '.')
    c.fill(47, 1, 82, 22, '.')                                       # el granero del diezmo
    c.fill(41, 10, 46, 13, '.')
    for y in (4, 8, 12, 16):
        for x in range(51, 80):
            if (x // 4) % 2 == 0:
                c.put(x, y, 'h')
    c.put(64, 20, 'd')                                               # el libro del granero
    c.put(65, 20, 't')
    c.fill(62, 23, 65, 26, '.')
    c.fill(47, 27, 82, 42, '.')                                      # la bodega de la cantina
    for y in (30, 34, 38):
        for x in range(50, 76, 2):
            c.put(x, y, 'u' if x % 4 else 'k')
    c.put(81, 40, '^')
    c.put(81, 41, '^')
    for (x, y, k) in ((2, 19, 'l'), (39, 2, 'l'), (48, 2, 'l'), (81, 2, 'l'), (48, 41, 'l'), (6, 40, 'l')):
        c.put(x, y, k)
    for (x, y, k) in ((20, 7, '1'), (30, 15, '1'), (6, 30, '3'), (36, 40, '1'), (60, 10, '1'), (74, 18, '2'),
                      (56, 32, '1'), (70, 40, '1')):
        c.put(x, y, k)
    return c.rows()


def _calabozos():
    """Los calabozos (80×34), bajo el Patio de Armas."""
    c = Canvas(80, 34)
    c.house(0, 0, 79, 33)
    c.fill(1, 1, 78, 10, '#')                                        # las celdas, al norte del pasillo
    for i, x0 in enumerate((4, 13, 22, 31, 40, 49)):
        c.fill(x0, 2, x0 + 6, 9, '.')
        for x in range(x0 + 2, x0 + 5):
            c.put(x, 10, 'D' if i == 2 else 'V')
        c.put(x0 + 1, 3, 'h')
        if i % 2:
            c.put(x0 + 5, 8, 'b')
    c.put(25, 5, 'N')                                                # Nico y Liebre
    c.put(78, 12, '<')                                               # la escalera del cuerpo de guardia
    c.put(78, 13, '<')
    c.house(44, 15, 62, 32, doors=[(50, 15), (51, 15)])              # el cuarto de Bodo
    for (x, y, k) in ((52, 22, 't'), (53, 22, 't'), (55, 24, '4'), (60, 30, 'k'), (61, 30, 'k'), (46, 17, '&'), (57, 28, '1'),
                      (61, 17, 'l')):
        c.put(x, y, k)
    c.house(16, 15, 40, 32, doors=[(27, 15), (28, 15)])              # la sala de la Cosecha
    for y in (19, 22, 25):
        for x in range(19, 38, 3):
            c.put(x, y, 'n')
    for (x, y, k) in ((27, 30, 't'), (28, 30, 't'), (17, 16, 'l'), (39, 16, 'l'), (24, 27, '1'), (34, 28, '1'), (28, 20, '3')):
        c.put(x, y, k)
    c.house(64, 15, 78, 32, doors=[(70, 15), (71, 15)])              # las celdas de castigo; en la del fondo, Aldric
    c.fill(65, 24, 77, 24, '#')
    for x in (73, 74):
        c.put(x, 24, 'V')
    c.put(68, 24, '.')                                               # (la de Aldric, abierta: nadie la ha vuelto a usar)
    c.put(69, 24, '.')
    c.fill(71, 25, 71, 31, '#')
    c.put(67, 31, 'e')                                               # lo que rayó Aldric en la pared
    for (x, y, k) in ((66, 30, 'h'), (75, 30, 'b'), (65, 16, 'l'), (72, 20, '1')):
        c.put(x, y, k)
    c.fill(1, 15, 15, 32, '#')                                       # el pasadizo de la reja, al oeste
    c.fill(3, 15, 6, 31, '.')
    for x in range(3, 7):
        c.put(x, 22, 'W')
    c.put(6, 18, '!')
    c.put(4, 31, '{')
    c.put(5, 31, '{')
    for (x, y, k) in ((20, 12, '1'), (40, 13, '1'), (10, 12, '3'), (58, 13, '1'), (70, 12, '1')):
        c.put(x, y, k)
    return c.rows()


def _archivo():
    """La torre, primera planta: el Archivo de la Cosecha (36×28)."""
    c = Canvas(36, 28)
    c.house(0, 0, 35, 27)
    c.put(2, 1, '>')
    c.put(3, 1, '>')
    c.put(32, 1, '<')
    c.put(33, 1, '<')
    for y in (6, 10, 14):
        for x in list(range(6, 15)) + list(range(21, 30)):
            c.put(x, y, 'B')
    c.put(17, 21, 'J')                                               # el atril con el Libro de la Cosecha
    c.put(18, 21, 'J')
    for (x, y, k) in ((1, 26, 'l'), (34, 26, 'l'), (16, 24, 'n'), (19, 24, 'n'), (10, 20, '1'), (26, 24, '1'), (30, 12, '2'),
                      (2, 18, 'k'), (33, 18, ';')):
        c.put(x, y, k)
    return c.rows()


def _aposentos():
    """La torre, segunda planta: los aposentos de la castellana y la antesala (36×28)."""
    c = Canvas(36, 28)
    c.house(0, 0, 35, 27)
    c.fill(18, 1, 18, 26, '#')
    c.put(18, 13, '.')
    c.put(18, 14, '.')
    c.put(2, 1, '>')
    c.put(3, 1, '>')
    c.put(32, 1, '<')
    c.put(33, 1, '<')
    for (x, y, k) in ((4, 8, 'E'), (5, 8, 'E'), (9, 2, 'H'), (12, 20, 'J'), (13, 20, 'J'), (2, 24, 'B'), (3, 24, 'B'),
                      (15, 4, 'V'), (15, 6, 'V'), (16, 25, 'l'), (1, 12, 'l'), (8, 14, '3')):
        c.put(x, y, k)
    for (x, y, k) in ((27, 20, 'G'), (20, 2, 'l'), (34, 25, 'l'), (25, 6, '2'), (30, 24, 'n'), (24, 24, 'n')):
        c.put(x, y, k)
    return c.rows()


def _salon():
    """Lo alto de la torre: el Salón de los Cuervos (30×26), la arena de Lady Corvina."""
    c = Canvas(30, 26)
    c.house(0, 0, 29, 25)
    c.put(14, 24, '>')
    c.put(15, 24, '>')
    # la alfombra de la Castellana, de la escalera a su sitial, bajo la estatua del cuervo de la casa
    c.fill(13, 3, 16, 23, '=')
    c.put(15, 2, 'S')
    for (x, y) in ((5, 5), (24, 5), (5, 19), (24, 19)):
        c.put(x, y, 'P')
    for (x, y) in ((2, 2), (27, 2), (2, 22), (27, 22)):
        c.put(x, y, 'l')
    # las perchas de sus cuervos, contra los muros (el centro queda libre para el duelo)
    for (x, y) in ((9, 2), (21, 2), (2, 9), (27, 9), (2, 15), (27, 15)):
        c.put(x, y, 'w')
    # los que subieron antes
    for (x, y) in ((9, 8), (20, 15), (11, 18), (19, 6)):
        c.put(x, y, 'b')
    return c.rows()


PLAN, HEIGHT = _surface()


def _ground(rows):
    """El suelo de debajo de cada casilla: el del patio (lo que más hay alrededor) bajo las marcas."""
    out = []
    for y, row in enumerate(rows):
        line = []
        for x, ch in enumerate(row):
            if ch in ',.i"':
                line.append(ch)
                continue
            seen = {}
            for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < len(rows) and 0 <= xx < len(row) and rows[yy][xx] in ',.i"':
                    seen[rows[yy][xx]] = seen.get(rows[yy][xx], 0) + 1
            g_ = max(seen, key=seen.get) if seen else '.'
            line.append('.' if g_ == 'i' else g_)          # bajo lo del empedrado, una losa (el empedrado es decoración)
        out.append(''.join(line))
    return out


GROUND = _ground(PLAN)
FLOOR_PLANS = {'cg_cuervera': _cuervera(), 'cg_bodegas': _bodegas(), 'cg_calabozos': _calabozos(),
               'cg_archivo': _archivo(), 'cg_aposentos': _aposentos(), 'cg_salon': _salon()}


def plan_of(section):
    return PLAN if section == SURFACE else FLOOR_PLANS[section]


def find_in(section, ch):
    return [(x, y) for y, row in enumerate(plan_of(section)) for x, c in enumerate(row) if c == ch]


def find(ch):
    """Marcas del plano de arriba (en su sistema de casillas)."""
    return find_in(SURFACE, ch)


def off(ch, i=0):
    x, y = find(ch)[i]
    return x - CENTER[0], y - CENTER[1]


def register():
    """Da de alta las plantas del castillo, sus escaleras y cómo se unen (plantas.py). La llama planos.py."""
    import plantas
    for k, name, amb in FLOOR_DEFS:
        plantas.floor(k, name, k, amb=amb, above=SURFACE, region=0, grace=FLOOR_GRACES.get(k))
    for (sec, ch, kind, out) in STAIRS:
        plantas.stairs(SURFACE if sec == SURFACE else sec, ch, kind, out)
    for (a, ca), (b, cb) in LINKS:
        plantas.link(a, ca, b, cb)


# ---------------------------------------------------------------- en el mundo
def origin(section=SURFACE):
    """Esquina (casillas) del plano de una parte del castillo."""
    if section == SURFACE:
        import mundo
        pl = mundo.PLACE_BY_KEY['castillo_gris']
        return pl['x'] - W // 2, pl['y'] - H // 2
    import plantas
    return plantas.origin(section)


def tiles(ch, sections=SECTIONS):
    """Casillas del mundo con la marca ch, en todas las partes del castillo (arriba y plantas)."""
    out = []
    for sec in sections:
        sx, sy = origin(sec)
        out += [(sx + x, sy + y) for (x, y) in find_in(sec, ch)]
    return out


def px(ch, sections=SECTIONS):
    from data import TILE
    return [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in tiles(ch, sections)]


def plan_pt(x, y):
    """Píxel del mundo del centro de la casilla (x, y) del plano de arriba."""
    from data import TILE
    sx, sy = origin()
    return (sx + x) * TILE + TILE // 2, (sy + y) * TILE + TILE // 2


def inside(px_, py_):
    """¿Está el píxel (px_, py_) dentro de las murallas o en una de las plantas del castillo?"""
    from data import TILE
    import plantas
    tx, ty = int(px_ // TILE), int(py_ // TILE)
    for k, _, _ in FLOOR_DEFS:
        f = plantas.layout()[k]
        if f['x0'] <= tx < f['x0'] + f['w'] and f['y0'] <= ty < f['y0'] + f['h']:
            return True
    sx, sy = origin()
    x, y = tx - sx, ty - sy
    x0, y0, x1, y1 = MUROS
    return x0 < x < x1 and y0 < y < y1 and not (CUERVERA[0] <= x <= CUERVERA[2] and CUERVERA[1] <= y <= CUERVERA[3]) \
        and not (RAMPA[0] <= x <= RAMPA[2] + 1 and RAMPA[1] <= y <= RAMPA[3]) \
        and not (ADARVE[0] <= x <= ADARVE[2] and ADARVE[1] <= y <= ADARVE[3])


def look_pts():
    """[(texto de LOOK, x, y)] en píxeles de lo que se mira con [E] (el carro de la tablilla, el Libro, las cartas...)."""
    from data import TILE
    out = []
    for (sec, ch), key in sorted(LOOKS.items()):
        sx, sy = origin(sec)
        for (x, y) in find_in(sec, ch):
            out.append((key, (sx + x) * TILE + TILE // 2, (sy + y) * TILE + TILE // 2))
    return out


def cells(opened):
    """La capa 'castillo' de BigMap.over: las puertas abiertas quedan como suelo limpio."""
    from data import T_FLOOR
    return {t: (T_FLOOR, 0) for d in opened if d in DOORS for t in tiles(DOORS[d])}


def garrison():
    """[(clase, x, y)] de la guarnición, en píxeles, siempre en el mismo orden."""
    out = []
    for ch in sorted(GARRISON):
        for (x, y) in px(ch):
            out.append((GARRISON[ch], x, y))
    return out


# ---------------------------------------------------------------- textos
GOALS = {
    'diezmo': 'Vuelve a Brezal: esta noche ha pasado algo',
    'castillo': 'Rescata a Nico y a Liebre del Castillo Gris',
    'libres': 'Vuelve a Brezal',
}
GOAL_RODEO = 'El rastrillo está trabado: rodea la muralla por el real de los carreteros y sube por la obra de la Cuervera'
GOAL_POTERNA = 'Entra en el Castillo Gris por la poterna del real de los carreteros'

# lo que ves al usar cada cosa (título, texto)
LOOK = {
    'rastrillo': ('El rastrillo del Castillo Gris', 'Bajado, con las puntas clavadas en el suelo. Al otro lado, antorchas y '
                  'el ruido de la guarnición. Mientras Sir Gaspar guarde el patio, nadie lo subirá.'),
    'trabado': ('El rastrillo del Castillo Gris', 'Sir Gaspar ya no lo guarda, pero no se mueve: arriba han metido una cuña '
                'en el torno. Desde la muralla, un sargento grita que ese rastrillo no sube sin la orden de la castellana. '
                'A la izquierda, al pie de la muralla, sube humo: el real de los carreteros.'),
    'torre': ('La torre del homenaje', 'Otro rastrillo, este con el escudo de la castellana: un cuervo. Arriba graznan los '
              'cuervos, muchos, y alguien les habla con voz de mujer.'),
    'alto': ('La reja del cuervo', 'La reja del Patio Alto, con un cuervo de hierro en lo alto. Detrás están el Gran Salón y '
             'la torre de la castellana. Solo se sube cuando ella lo manda.'),
    'barricada': ('La barricada', 'Carros volcados y atados con cadenas, de arriba abajo de la escalinata: así cierra la '
                  'guarnición el Patio de Armas cuando hay alarma. Desde aquí abajo no se mueven.'),
    'reja': ('Una reja de hierro', 'Al otro lado, el pasillo de los calabozos y una palanca en la pared. Desde aquí no llegas.'),
    'palanca': ('La palanca', 'La reja ya está subida. Por aquí se sale al patio de armas.'),
    'celda_vacia': ('Una celda', 'Vacía. En la pared, rayas de tiza: alguien contaba los días. Hay muchas.'),
    'celda_abierta': ('La celda', 'Vacía. Nico se ha dejado una piedra pintada con una liebre.'),
}

# escenas (quién, texto), con los nombres de prologo.NAMES
DIEZMO = [
    ('casilda', '¡Tú! ¡Han venido esta noche! La Guardia Gris, con antorchas y a caballo, como hace treinta años.'),
    ('remedios', 'Se han llevado a Nico y a Liebre. Dicen que es el diezmo de la Cosecha. Faltaban dos años... pero un '
                 'pueblo que esconde una bestia del Rey paga antes.'),
    ('remedios', 'Los tienen en el Castillo Gris, subiendo por el camino del norte. De allí, en el carro, al orfanato de '
                 'la Guardia. Como te llevaron a ti, ¿verdad? Lo llevas en la cara.'),
    ('casilda', 'El que mandaba dejó dicho en la plaza: «Que venga el desertor a por ellos». Cojeaba.'),
]
CELDA = [
    ('liebre', '¡Lo sabía! ¡Le dije a Nico que vendrías! ...Bueno, no se lo dije. Pero lo pensé muy fuerte.'),
    ('nico', 'La señora de los cuervos subió a la torre. Dijo que mañana nos llevaban a la Perrera Real, a ver al perro '
             'del Rey. Que tiene hambre.'),
    ('liebre', '¡Nos vamos a casa corriendo! ¡Yo corro más que nadie, ya lo sabes!'),
]
VUELTA = [
    ('casilda', 'Han vuelto los dos, llenos de barro, corriendo como liebres. Treinta años esperando que alguien bajara '
                'del Castillo Gris con los niños. Julián lo intentó. Tú lo has hecho.'),
    ('remedios', 'El pueblo ha juntado lo que guardaba para pagar el diezmo. Ya no hace falta. Es tuyo.'),
    ('remedios', 'Pero la Guardia volverá, y esa castellana de los cuervos no olvida. Y lo de la Perrera Real... '
                 'Si el Rey tiene un perro que come niños, alguien tendría que ir a verlo.'),
    ('voz', '(Un cuervo se posa en la valla de la plaza. Lleva una nota atada a la pata: «Has dejado sin cena al perro del '
            'Rey. Sube a mi torre y paga tú. El rastrillo está abierto. — C.»)'),
]

LOOK['cerrada'] = ('La celda', 'Nico y Liebre te miran desde el fondo, abrazados. Está cerrada con llave: las llaves las '
                   'lleva Bodo, el carcelero, colgadas del cinto.')

# 2026-12-09, el castillo nuevo: lo que se mira con [E] y la poterna
LOOK['carro'] = ('Un carro de la Cosecha', 'Una jaula con ruedas y paja limpia: está listo para salir. En la vara, una '
                 'tablilla con tiza, con la letra grande de Ivo, el sargento: «Brezal: dos. Espigal: ninguno (ya no queda '
                 'nadie). Bajar a Solmeria con la luna nueva.»')
LOOK['libro'] = ('El Libro de la Cosecha', 'Siete años por hoja, un pueblo por renglón, un nombre por niño. Pasas las '
                 'hojas hacia atrás hasta Espigal. Ahí está el tuyo, con la letra apretada del escribano: «Sano. Callado. '
                 'Servirá».')
LOOK['cartas'] = ('Las cartas de la castellana', 'Cartas al Rey, todas sin enviar. «Majestad: vuestro perro tiene hambre y '
                  'Limhaven ya no tiene niños que darle. Os ruego que me relevéis de la Cosecha.» La última está a '
                  'medias. Debajo, con otra letra, una sola palabra: «No». Lo cierra un lacre que no es el del Rey: '
                  'una ramita de brezo.')
LOOK['poterna'] = ('La poterna', 'Una puerta pequeña en la muralla, por donde salen los carros de noche. Está atrancada '
                   'por dentro.')
# 2026-12-12, el castillo como escenario entero (CASTILLO.md)
LOOK['tablon'] = ('El tablón de los carreteros', 'Clavado en un poste, entre las tiendas. Arriba, tu cara, ya muy '
                  'manoseada: «Desertor de la Guardia Gris. Visto en Espigal. Cien coronas, y sin preguntas». Debajo, el '
                  'turno de los carros: «Luna nueva: Brezal, dos. Cuatro reales por cabeza que llegue a Solmeria. Por '
                  'cabeza que no llegue, nada. Los que vayan a la Perrera, aparte: esos los lleva el montero».')
LOOK['obra'] = ('La traza de la Cuervera', 'Un pergamino sujeto con piedras: la torre nueva, con perchas en cada '
                'tronera. Al margen, con la letra fina de la castellana: «Sitio para doscientos. Que se vean desde el '
                'camino de Brezal». Más abajo, el maestro cantero ha echado cuentas: no le salen los jornales.')
LOOK['cuaderno'] = ('El cuaderno del cuervero', 'Tobías apunta qué cuervo sale, adónde y con qué: «Ceniza, al Puesto '
                    'del Vado: la cara del desertor. Pizarra, a la Atalaya: lo mismo. Hollín, a Brezal: nada, allí no '
                    'saben leer; que mire y vuelva». La última línea, con la letra temblona: «La señora pregunta cada '
                    'noche si ha vuelto Hollín. No ha vuelto».')
LOOK['granero'] = ('El libro del granero', 'Lo que paga cada pueblo en fanegas de trigo, año por año. Brezal paga '
                   'siempre, aunque cada vez menos. Espigal pagaba más que nadie hasta este otoño; en la última línea, '
                   'otra mano ha tachado el número y ha escrito: «Ni trigo ni niños. Que lo apunte el Rey».')
LOOK['escudos'] = ('El muro de los escudos', 'Un escudo por cada pueblo de Limhaven que paga la Cosecha, colgados en '
                   'fila. Algunos llevan una cinta negra: los pueblos que ya no tienen a quién dar. El de Espigal tiene '
                   'la cinta puesta y aún está húmeda la cola.')
LOOK['aldric'] = ('La celda de Aldric', 'Rayado en la piedra con la hebilla del cinto, a la altura de un hombre sentado: '
                  '«No me lo llevo». Y debajo, más torcido, como si lo hubiera escrito a oscuras: «Que alguien se lo '
                  'diga a su madre».')
