# -*- coding: utf-8 -*-
"""Modo historia, H4c: el Castillo Gris y el diezmo de Brezal (datos; servidor en server_castillo.py, cliente en
client_castillo.py).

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

El castillo (rehecho el 2026-12-09: el usuario quería castillos «enormes y con varias plantas», como el de Godrick)
-------------------------------------------------------------------------------------------------------------------
La fortaleza de la Guardia Gris en las Praderas de Limhaven, donde se juntan los carros de la Cosecha de todo Limhaven
antes de bajar a Solmeria. Está en terrazas (planos.HEIGHTS) y tiene plantas (plantas.py):
- Delante, el Patio del Heraldo (la arena de Sir Gaspar, jefes.ARENAS['puerta_gris']) y la Encrucijada (una gracia).
- La Puerta Mayor: dos torres y el rastrillo, bajado mientras Gaspar guarda el patio; cuando cae, la guarnición lo sube.
- El Patio de los Carros (abajo): los carros-jaula de la Cosecha (en uno, la tablilla de tiza con lo que falta por
  recoger), la cocina y la despensa, el pozo, la herrería de la guarnición y las cuadras. En la muralla del oeste, la
  poterna por donde salen los carros de noche: atrancada por dentro (al abrirla, un atajo desde la Encrucijada).
- Una escalinata sube al Patio de Armas: la horca de Aldric (el soldado que se negó a llevarse a un niño; su espada
  sigue a sus pies, armas_historia 'h_juramento_roto'), los muñecos y la hoguera de la tropa, la capilla de la Guardia
  (una gracia, el sello del capellán y su misal) con el cementerio de la guarnición, el dormitorio de la tropa y el
  cuerpo de guardia, de donde baja la escalera a los calabozos. En un rincón, otra escalera baja hasta una reja.
- Otra escalinata sube al Patio Alto: el Gran Salón de la Guardia, el jardín de los cuervos de la castellana y la torre
  del homenaje, con su rastrillo bajado hasta que vuelves a Brezal con los niños (entonces un cuervo te trae una nota
  de la castellana: «Sube a mi torre y paga tú»).
- El adarve da la vuelta a las murallas, con torres en las esquinas: desde arriba disparan los ballesteros.
Plantas:
- Los calabozos (bajo el Patio de Armas): el pasillo de las celdas (en la de en medio, Nico y Liebre), la sala de la
  Cosecha donde se cuenta a los niños, el cuarto de Bodo, el carcelero (lleva las llaves), y al oeste la reja con su
  palanca: abierta, la escalera del rincón del Patio de Armas baja directa a las celdas (el atajo).
- La torre del homenaje: el Archivo (el Libro de la Cosecha, con tu nombre), los aposentos de la castellana (sus
  cartas al Rey sin enviar; una gracia en la antesala) y, arriba del todo, el Salón de los Cuervos: Lady Corvina (H4d,
  jefes 'corvina', arena 'torre').
"""
from pueblos import Canvas

STAGES = ['antes', 'diezmo', 'castillo', 'libres', 'vuelta']
IDX = {s: i for i, s in enumerate(STAGES)}

# puertas que se abren (marca del plano de cada una)
DOORS = {'rastrillo': 'R', 'reja': 'W', 'celda': 'D', 'torre': 'K', 'poterna': 'Q'}

# la guarnición: marca → clase de enemigo
GARRISON = {'1': 'gris_soldado', '2': 'gris_ballestero', '3': 'gris_lancero', '4': 'gris_carcelero'}

REWARD = 800        # lo que Brezal guardaba para pagar el diezmo

# las partes del castillo: el plano de arriba y sus plantas (plantas.py), con su nombre y su luz
SURFACE = 'castillo_gris'
FLOOR_DEFS = [
    ('cg_calabozos', 'Calabozos del Castillo Gris', (50, 46, 62)),
    ('cg_archivo', 'Torre del homenaje: el Archivo', (104, 90, 72)),
    ('cg_aposentos', 'Torre del homenaje: los aposentos', (108, 92, 80)),
    ('cg_salon', 'Salón de los Cuervos', (86, 82, 102)),
]
SECTIONS = [SURFACE] + [k for k, _, _ in FLOOR_DEFS]
FLOOR_GRACES = {'cg_aposentos': 'Antesala de la Castellana'}

# lo que se mira con [E] (marca de una parte → texto de LOOK)
LOOKS = {(SURFACE, 'L'): 'carro', ('cg_archivo', 'J'): 'libro', ('cg_aposentos', 'J'): 'cartas'}

# escaleras: (parte, marca, 'dn'/'up', hacia dónde sales) y cómo se unen
STAIRS = [(SURFACE, '>', 'dn', (-1, 0)), (SURFACE, '}', 'dn', (0, 1)), (SURFACE, '^', 'up', (0, 1)),
          ('cg_calabozos', '<', 'up', (-1, 0)), ('cg_calabozos', '{', 'up', (0, -1)),
          ('cg_archivo', '>', 'dn', (0, 1)), ('cg_archivo', '<', 'up', (0, 1)),
          ('cg_aposentos', '>', 'dn', (0, 1)), ('cg_aposentos', '<', 'up', (0, 1)),
          ('cg_salon', '>', 'dn', (0, -1))]
LINKS = [((SURFACE, '>'), ('cg_calabozos', '<')), ((SURFACE, '}'), ('cg_calabozos', '{')),
         ((SURFACE, '^'), ('cg_archivo', '>')), (('cg_archivo', '<'), ('cg_aposentos', '>')),
         (('cg_aposentos', '<'), ('cg_salon', '>'))]


# ---------------------------------------------------------------- los planos
def _surface():
    """El castillo de arriba (150×126): tres patios en terrazas, el adarve y la Puerta Mayor al sur. Devuelve (plano,
    alturas)."""
    W, H = 150, 126
    c = Canvas(W, H)
    h = Canvas(W, H, '0')
    # --- terrazas: Patio Alto (2), Patio de Armas (1), Patio de los Carros (0) y el adarve (3) alrededor
    h.fill(6, 6, 143, 35, '2')
    h.fill(6, 36, 143, 67, '1')
    h.fill(2, 2, 147, 5, '3')
    h.fill(2, 2, 5, 106, '3')
    h.fill(144, 2, 147, 106, '3')
    h.fill(2, 104, 147, 106, '3')
    # --- la muralla (al oeste, al norte y al este; al sur, la cara del adarve es la muralla) y las torres de las esquinas
    c.fill(2, 2, 147, 2, '#')
    c.fill(2, 2, 2, 106, '#')
    c.fill(147, 2, 147, 106, '#')
    for (x0, y0) in ((2, 2), (140, 2), (2, 99), (140, 99)):
        c.fill(x0, y0, x0 + 7, y0 + 7, '#')
        h.fill(x0, y0, x0 + 7, y0 + 7, '4')
    # --- la Puerta Mayor: dos torres, el pasadizo y el rastrillo; fuera, el camino al Patio del Heraldo
    c.fill(63, 94, 71, 112, '#')
    c.fill(78, 94, 86, 112, '#')
    h.fill(63, 94, 86, 125, '0')
    h.fill(63, 94, 71, 112, '4')                                     # las torres, más altas que el adarve
    h.fill(78, 94, 86, 112, '4')
    for x in range(72, 78):
        c.put(x, 108, 'R')
        c.fill(x, 113, x, 125, ',')
    c.put(72, 98, 'l')
    c.put(77, 98, 'l')
    # --- la poterna del oeste, por donde salen los carros de noche (atrancada por dentro)
    h.fill(2, 86, 5, 87, '0')
    c.put(2, 86, 'Q')
    c.put(2, 87, 'Q')
    # --- escaleras: dos escalinatas por el centro y subidas al adarve
    c.fill(68, 68, 81, 69, '/')
    c.fill(68, 36, 81, 37, '/')
    for (x, y) in ((30, 104), (31, 104), (118, 104), (119, 104), (5, 50), (5, 51), (144, 56), (144, 57), (100, 6), (101, 6),
                   (100, 7), (101, 7), (5, 20), (5, 21)):
        c.put(x, y, '/')
    for (x, y) in ((66, 70), (83, 70), (66, 38), (83, 38)):
        c.put(x, y, 'l')
    # ================= el Patio de los Carros
    c.house(8, 72, 32, 88, doors=[(32, 79), (32, 80)])               # la cocina
    c.put(12, 73, 'H')
    for x in (17, 18, 24, 25):
        c.put(x, 79, 't')
        c.put(x, 83, 't')
    for (x, y, k) in ((9, 86, ';'), (10, 86, ';'), (11, 86, ';'), (30, 86, 'u'), (29, 86, 'u'), (30, 74, 'k'), (29, 74, 'k')):
        c.put(x, y, k)
    c.house(12, 90, 28, 101, doors=[(20, 90), (21, 90)])             # la despensa
    for (x, y, k) in ((13, 92, ';'), (13, 93, ';'), (13, 94, ';'), (27, 92, 'u'), (27, 93, 'u'), (26, 100, 'k'), (27, 100, 'k'),
                      (13, 100, 'u'), (14, 100, 'u')):
        c.put(x, y, k)
    c.put(40, 76, 'o')                                               # el pozo
    for x in (44, 50, 56):                                           # los carros-jaula de la Cosecha
        c.put(x, 84, 'c')
        c.put(x, 88, 'h')
    c.put(62, 84, 'L')                                               # el de la tablilla
    c.put(45, 88, 'h')
    c.put(58, 90, 'k')
    c.put(59, 90, 'k')
    c.put(95, 88, 'a')                                               # la herrería de la guarnición
    c.put(98, 86, 'F')
    for (x, y, k) in ((92, 92, '&'), (94, 92, '&'), (100, 92, 'u'), (101, 92, 'k'), (91, 85, 'k')):
        c.put(x, y, k)
    c.house(112, 72, 138, 97, doors=[(112, 85), (112, 86)])         # las cuadras
    for y in range(74, 96):
        if y % 4:
            c.put(128, y, '|')
    for y in range(75, 95, 4):
        c.put(136, y, 'h')
        c.put(135, y + 1, 'h')
    c.put(116, 97, 'c')
    c.put(114, 74, 'u')
    for (x, y, k) in ((50, 76, '1'), (86, 78, '1'), (66, 92, '3'), (90, 99, '1'), (22, 81, '1'), (20, 96, '1'),
                      (120, 80, '3'), (126, 92, '1'), (100, 88, '1'), (40, 105, '2'), (110, 105, '2'), (4, 94, '2')):
        c.put(x, y, k)
    # ================= el Patio de Armas
    c.house(8, 40, 34, 58, doors=[(34, 48), (34, 49)])               # la capilla de la Guardia
    c.put(10, 49, 'S')
    for (x, y) in ((14, 43), (14, 55), (28, 43), (28, 55)):
        c.put(x, y, 'P')
    for y in (44, 46, 52, 54):
        for x in (18, 21, 24, 27):
            c.put(x, y, 'n')
    c.put(20, 49, 'G')
    c.put(9, 42, 'x')
    c.put(9, 56, 'x')
    c.put(12, 46, '6')                                               # el sello del capellán (magia)
    c.put(12, 52, '7')                                               # su misal (magia)
    for y in range(60, 67):                                          # el cementerio de la guarnición
        if y != 63:
            c.put(35, y, '|')
    for y in (61, 64):
        for x in (12, 16, 20, 24, 28, 32):
            if (x + y) % 3:
                c.put(x, y, 'x')
    c.put(9, 64, 'T')
    c.put(58, 50, 'Y')                                               # la horca de Aldric
    c.put(58, 52, '5')                                               # su espada (armas_historia)
    for y in (44, 48, 52):
        c.put(44, y, '$')
    for (x, y, k) in ((48, 58, '&'), (50, 58, '&'), (64, 60, 'F'), (62, 62, 'k'), (63, 62, 'k'), (90, 41, 'k')):
        c.put(x, y, k)
    c.house(98, 40, 141, 53, doors=[(98, 46), (98, 47)])             # el dormitorio de la tropa
    for x in range(102, 140, 6):
        c.put(x, 42, 'E')
        c.put(x, 51, 'E')
    for (x, y, k) in ((118, 46, 't'), (119, 46, 't'), (118, 47, 't'), (119, 47, 't'), (139, 46, '&'), (100, 51, 'u')):
        c.put(x, y, k)
    c.house(98, 56, 126, 66, doors=[(98, 60), (98, 61)])             # el cuerpo de guardia: baja a los calabozos
    c.put(125, 60, '>')
    c.put(125, 61, '>')
    for (x, y, k) in ((110, 61, 't'), (111, 61, 't'), (100, 57, 'l'), (124, 57, 'l'), (100, 65, '&'), (124, 65, 'k')):
        c.put(x, y, k)
    c.fill(38, 61, 41, 61, '#')                                      # el hueco de la escalera de la reja
    c.fill(38, 61, 38, 64, '#')
    c.fill(41, 61, 41, 64, '#')
    c.put(39, 62, '}')
    c.put(40, 62, '}')
    for (x, y, k) in ((56, 44, '1'), (76, 56, '1'), (90, 48, '1'), (70, 46, '3'), (86, 62, '3'), (112, 63, '1'),
                      (120, 58, '1'), (128, 48, '1'), (4, 60, '2'), (145, 48, '2')):
        c.put(x, y, k)
    # ================= el Patio Alto
    c.house(10, 10, 58, 32, doors=[(33, 32), (34, 32), (35, 32)])    # el Gran Salón de la Guardia, sobre su terraza
    h.fill(10, 10, 58, 32, '3')
    c.fill(32, 33, 36, 34, '/')
    c.put(34, 11, 'H')
    for y in (16, 22):
        for x in list(range(16, 31)) + list(range(38, 53)):
            c.put(x, y, 't')
            if x % 2:
                c.put(x, y - 1, 'n')
                c.put(x, y + 1, 'n')
    for (x, y) in ((13, 13), (13, 29), (55, 13), (55, 29), (24, 28), (44, 28)):
        c.put(x, y, 'P')
    for (x, y) in ((12, 20), (56, 20), (12, 26), (56, 26)):
        c.put(x, y, 'l')
    c.house(64, 8, 86, 30)                                           # la torre del homenaje, en lo más alto
    h.fill(64, 8, 86, 30, '4')
    c.fill(73, 31, 76, 34, '/')
    c.put(74, 30, 'K')
    c.put(75, 30, 'K')
    c.put(74, 9, '^')
    c.put(75, 9, '^')
    for (x, y) in ((67, 12), (82, 12), (67, 26), (82, 26)):
        c.put(x, y, 'P')
    c.put(66, 9, 'l')
    c.put(84, 9, 'l')
    for (x, y) in ((96, 12), (104, 26), (122, 12), (134, 24), (112, 30), (128, 16)):   # el jardín de los cuervos
        c.put(x, y, 'T')
    c.put(116, 21, 'q')
    for (x, y, k) in ((100, 18, 'b'), (110, 15, 'b'), (124, 27, 'b'), (132, 19, 'b'), (106, 21, 'n'), (126, 21, 'n')):
        c.put(x, y, k)
    for (x, y, k) in ((30, 19, '1'), (42, 25, '1'), (20, 27, '3'), (48, 12, '1'), (110, 14, '1'), (130, 28, '1'),
                      (92, 26, '3'), (50, 4, '2'), (120, 4, '2'), (145, 20, '2')):
        c.put(x, y, k)
    # --- el suelo: losas en el Patio Alto y el adarve, empedrado en el de Armas, tierra pisada en el de los Carros
    c.fill(6, 6, 143, 35, '.', only=' ')
    c.fill(6, 36, 143, 67, 'i', only=' ')
    c.fill(6, 68, 143, 103, ',', only=' ')
    for (x0, y0, x1, y1) in ((3, 3, 146, 5), (3, 3, 5, 106), (144, 3, 146, 106), (3, 104, 146, 106)):
        c.fill(x0, y0, x1, y1, '.', only=' ')
    c.fill(72, 94, 77, 112, ',', only=' ')
    c.fill(3, 86, 5, 87, ',', only=' .')
    return c.rows(), [''.join(r) for r in h.g]


def _calabozos():
    """Los calabozos (64×34), bajo el Patio de Armas."""
    c = Canvas(64, 34)
    c.house(0, 0, 63, 33)
    c.fill(1, 1, 62, 10, '#')                                        # las celdas, al norte del pasillo
    for i, x0 in enumerate((4, 13, 22, 31, 40, 49)):
        c.fill(x0, 2, x0 + 6, 9, '.')
        for x in range(x0 + 2, x0 + 5):
            c.put(x, 10, 'D' if i == 2 else 'V')
        c.put(x0 + 1, 3, 'h')
        if i % 2:
            c.put(x0 + 5, 8, 'b')
    c.put(25, 5, 'N')                                                # Nico y Liebre
    c.put(62, 12, '<')                                               # la escalera del cuerpo de guardia
    c.put(62, 13, '<')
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
    c.fill(1, 15, 15, 32, '#')                                       # el pasadizo de la reja, al oeste
    c.fill(3, 15, 6, 31, '.')
    for x in range(3, 7):
        c.put(x, 22, 'W')
    c.put(6, 18, '@')
    c.put(4, 31, '{')
    c.put(5, 31, '{')
    for (x, y, k) in ((20, 12, '1'), (40, 13, '1'), (10, 12, '3'), (58, 13, '1')):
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
            if ch in ',.i':
                line.append(ch)
                continue
            seen = {}
            for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < len(rows) and 0 <= xx < len(row) and rows[yy][xx] in ',.i':
                    seen[rows[yy][xx]] = seen.get(rows[yy][xx], 0) + 1
            g_ = max(seen, key=seen.get) if seen else '.'
            line.append('.' if g_ == 'i' else g_)          # bajo lo del empedrado, una losa (el empedrado es decoración)
        out.append(''.join(line))
    return out


GROUND = _ground(PLAN)
FLOOR_PLANS = {'cg_calabozos': _calabozos(), 'cg_archivo': _archivo(), 'cg_aposentos': _aposentos(), 'cg_salon': _salon()}
CENTER = (len(PLAN[0]) // 2, len(PLAN) // 2)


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
        return pl['x'] - len(PLAN[0]) // 2, pl['y'] - len(PLAN) // 2
    import plantas
    return plantas.origin(section)


def tiles(ch):
    """Casillas del mundo con la marca ch, en todas las partes del castillo (arriba y plantas)."""
    out = []
    for sec in SECTIONS:
        sx, sy = origin(sec)
        out += [(sx + x, sy + y) for (x, y) in find_in(sec, ch)]
    return out


def px(ch):
    from data import TILE
    return [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in tiles(ch)]


def look_pts():
    """[(texto de LOOK, x, y)] en píxeles de lo que se mira con [E] (el carro de la tablilla, el Libro, las cartas)."""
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

# lo que ves al usar cada cosa (título, texto)
LOOK = {
    'rastrillo': ('El rastrillo del Castillo Gris', 'Bajado, con las puntas clavadas en el suelo. Al otro lado, antorchas y '
                  'el ruido de la guarnición. Mientras Sir Gaspar guarde el patio, nadie lo subirá.'),
    'torre': ('La torre del homenaje', 'Otro rastrillo, este con el escudo de la castellana: un cuervo. Arriba graznan los '
              'cuervos, muchos, y alguien les habla con voz de mujer.'),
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
                 'tablilla con tiza: «Brezal: dos. Espigal: ninguno (ya no queda nadie). Bajar a Solmeria con la luna '
                 'nueva.»')
LOOK['libro'] = ('El Libro de la Cosecha', 'Siete años por hoja, un pueblo por renglón, un nombre por niño. Pasas las '
                 'hojas hacia atrás hasta Espigal. Ahí está el tuyo, con la letra apretada del escribano: «Sano. Callado. '
                 'Servirá».')
LOOK['cartas'] = ('Las cartas de la castellana', 'Cartas al Rey, todas sin enviar. «Majestad: vuestro perro tiene hambre y '
                  'Limhaven ya no tiene niños que darle. Os ruego que me relevéis de la Cosecha.» La última está a '
                  'medias. Debajo, con otra letra, una sola palabra: «No». Lo cierra un lacre que no es el del Rey: '
                  'una ramita de brezo.')
LOOK['poterna'] = ('La poterna', 'Una puerta pequeña en la muralla, por donde salen los carros de noche. Está atrancada '
                   'por dentro.')
