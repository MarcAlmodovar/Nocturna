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

El castillo
-----------
Fortaleza de la Guardia Gris en las Praderas de Limhaven, donde se juntan los carros de la Cosecha antes de bajar a
Solmeria. Delante, el Patio del Heraldo (la arena de Sir Gaspar, jefes.ARENAS['puerta_gris']), y al sur de él la
Encrucijada del Heraldo, donde se juntan los caminos de Brezal, de las Ruinas y de la Puerta de Solmeria (una gracia).
- El rastrillo de la puerta está bajado mientras Gaspar guarda el patio; cuando cae, la guarnición lo sube.
- El patio de armas, con la horca de Aldric (el soldado que se negó a llevarse a un niño en la Cosecha; su espada sigue a
  sus pies, armas_historia 'h_juramento_roto'), los muñecos de la tropa y la hoguera de la guardia.
- La capilla de la Guardia (una gracia, el sello del capellán y su misal) y, detrás, el cementerio de la guarnición.
- La cocina, las cuadras y el dormitorio de la tropa. Por las cuadras se llega al dormitorio y por él a los calabozos.
- Los calabozos: tres celdas; en la de en medio, Nico y Liebre. El carcelero guarda las llaves. Una reja de hierro da al
  patio: se abre con la palanca de dentro (el atajo: ya no hay que volver a cruzar cuadras y dormitorio).
- La torre del homenaje: su rastrillo está bajado hasta que vuelves a Brezal con los niños; entonces un cuervo te trae
  una nota de la castellana («Sube a mi torre y paga tú») y el rastrillo aparece subido. Detrás, el vestíbulo, y por la
  escalera del muro, el salón de los cuervos: Lady Corvina (H4d, jefes 'corvina', arena 'torre').
"""
from pueblos import Canvas

STAGES = ['antes', 'diezmo', 'castillo', 'libres', 'vuelta']
IDX = {s: i for i, s in enumerate(STAGES)}

# puertas que se abren (marca del plano de cada una)
DOORS = {'rastrillo': 'R', 'reja': 'W', 'celda': 'D', 'torre': 'K'}

# la guarnición: marca → clase de enemigo
GARRISON = {'1': 'gris_soldado', '2': 'gris_ballestero', '3': 'gris_lancero', '4': 'gris_carcelero'}

REWARD = 800        # lo que Brezal guardaba para pagar el diezmo


def _plan():
    """El Castillo Gris (64×50). La puerta al sur da al Patio del Heraldo."""
    c = Canvas(64, 50)
    # muralla y torres de las esquinas
    c.house(2, 2, 61, 46)
    for (x0, y0) in ((1, 1), (57, 1), (1, 42), (57, 42)):
        c.fill(x0, y0, x0 + 5, y0 + 5, '#')
    # la torre del homenaje (rastrillo bajado: Lady Corvina, H4d)
    c.house(24, 3, 39, 14)
    c.put(31, 14, 'K')
    c.put(32, 14, 'K')
    c.put(31, 6, 'S')
    for (x, y) in ((27, 6), (36, 6), (27, 11), (36, 11)):
        c.put(x, y, 'P')
    # la capilla de la Guardia: el altar con la estatua del Rey, bancos, la gracia
    c.house(3, 3, 17, 18, doors=[(17, 11), (17, 12)])
    c.put(5, 11, 'S')
    for (x, y) in ((8, 5), (14, 5), (8, 16), (14, 16)):
        c.put(x, y, 'P')
    for y in (6, 8, 14, 16):
        for x in (11, 13, 15):
            c.put(x, y, 'n')
    c.put(12, 11, 'G')
    c.put(4, 5, 'x')
    c.put(4, 16, 'x')
    # el cementerio de la guarnición (detrás de la capilla, junto a la muralla)
    c.fill(3, 19, 16, 31, ' ')
    for y in range(20, 31):
        if y not in (25, 26):
            c.put(17, y, '|')
    for y in (21, 24, 27, 30):
        for x in (5, 8, 11, 14):
            if (x + y) % 3:
                c.put(x, y, 'x')
    c.put(4, 28, 'T')
    # la cocina
    c.house(2, 32, 17, 46, doors=[(17, 38), (17, 39)])
    c.put(5, 34, 'H')
    c.put(9, 38, 't')
    c.put(10, 38, 't')
    c.put(4, 44, ';')
    c.put(5, 44, ';')
    c.put(14, 44, 'u')
    c.put(15, 44, 'u')
    c.put(15, 34, 'k')
    # el dormitorio de la tropa (se entra desde las cuadras; al norte, el pasillo de los calabozos)
    c.house(46, 15, 61, 30, doors=[(53, 15), (53, 30)])
    for y in (18, 21, 24, 27):
        c.put(48, y, 'E')
        c.put(59, y, 'E')
    c.put(53, 22, 't')
    c.put(54, 22, 't')
    c.put(56, 17, '&')
    # las cuadras
    c.house(46, 30, 61, 46, doors=[(46, 37), (46, 38), (53, 30)])
    for y in range(32, 45):
        if y % 3:
            c.put(57, y, '|')
    for y in (33, 36, 39, 42):
        c.put(59, y, 'h')
    c.put(49, 43, 'c')
    c.put(48, 32, 'u')
    # los calabozos: tres celdas al norte, el pasillo del carcelero y la reja al patio (con su palanca)
    c.house(40, 2, 61, 13, doors=[(55, 13)])
    c.fill(47, 14, 60, 14, '.')               # el pasillo del dormitorio a los calabozos...
    c.put(46, 14, '#')                        # ...que no da al patio
    for x in (46, 52):
        c.fill(x, 3, x, 6, '#')
    for x in range(41, 61):
        c.put(x, 7, '#' if x in (46, 52) else 'V')
    c.put(49, 7, 'D')
    c.put(50, 7, 'D')
    c.put(49, 4, 'N')
    c.put(43, 4, 'b')
    c.put(44, 5, 'b')
    c.put(55, 4, 'h')
    c.put(58, 5, 'h')
    c.put(57, 11, 't')
    c.put(59, 11, 'k')
    c.put(42, 12, '@')                        # la palanca
    c.put(43, 13, 'W')
    c.put(44, 13, 'W')
    # el patio de armas
    c.put(31, 25, 'Y')                        # la horca de Aldric
    for (x, y) in ((21, 20), (21, 23), (21, 26)):
        c.put(x, y, '$')
    c.put(20, 29, '&')
    c.put(20, 7, 'o')                         # el pozo del patio de atrás
    c.put(40, 33, 'F')
    c.put(39, 31, 'k')
    c.put(41, 35, 'u')
    c.put(25, 16, 'P')
    c.put(38, 16, 'P')
    c.put(27, 40, 'l')
    c.put(36, 40, 'l')
    # la puerta: torres, el pasadizo y el rastrillo
    c.fill(26, 40, 29, 47, '#')
    c.fill(34, 40, 37, 47, '#')
    c.fill(30, 40, 33, 47, '.')
    for x in range(30, 34):
        c.put(x, 46, 'R')
        for y in (48, 49):
            c.put(x, y, ',')
    # la guarnición
    for (x, y, k) in ((29, 27, '1'), (34, 22, '1'), (38, 36, '1'), (43, 38, '3'), (21, 10, '2'), (37, 17, '2'),
                      (50, 40, '1'), (52, 34, '3'), (50, 24, '1'), (56, 27, '1'), (55, 19, '2'), (58, 14, '1'),
                      (50, 10, '4'), (44, 10, '1'), (10, 41, '1')):
        c.put(x, y, k)
    return c.rows()


def _torre():
    """La torre del homenaje, que sobresale al norte de la muralla (64×22): el salón de los cuervos, donde Lady Corvina
    recibe (la arena de jefes.ARENAS['torre']). Se sube desde el vestíbulo de la torre (el cuadrado de detrás del
    rastrillo 'K') por la escalera del muro."""
    c = Canvas(64, 22)
    c.house(13, 0, 50, 21)
    c.put(32, 3, 'S')                         # la estatua del Rey, detrás del sitio de la castellana
    for (x, y) in ((18, 4), (45, 4), (18, 17), (45, 17), (24, 2), (39, 2)):
        c.put(x, y, 'P')
    for (x, y) in ((15, 2), (48, 2), (15, 19), (48, 19)):
        c.put(x, y, 'l')
    c.fill(31, 21, 32, 21, '.')               # la escalera baja al vestíbulo
    return c.rows()


# la torre va encima: el plano entero son las 22 filas de la torre y las 50 del castillo
_rows = _torre() + _plan()
for _y in (22, 23, 24, 25):                    # la escalera: entre muros, atraviesa la muralla y el muro del vestíbulo
    r_ = _rows[_y]
    if _y < 24:
        r_ = r_[:13] + '#' * 38 + r_[51:]          # el pie de la torre, macizo, pegado a la muralla
    _rows[_y] = r_[:31] + '..' + r_[33:]
PLAN = _rows
CENTER = (len(PLAN[0]) // 2, len(PLAN) // 2)


def find(ch):
    return [(x, y) for y, row in enumerate(PLAN) for x, c in enumerate(row) if c == ch]


def off(ch, i=0):
    x, y = find(ch)[i]
    return x - CENTER[0], y - CENTER[1]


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


# ---------------------------------------------------------------- en el mundo
def origin():
    import mundo
    pl = mundo.PLACE_BY_KEY['castillo_gris']
    return pl['x'] - len(PLAN[0]) // 2, pl['y'] - len(PLAN) // 2


def tiles(ch):
    sx, sy = origin()
    return [(sx + x, sy + y) for (x, y) in find(ch)]


def px(ch):
    from data import TILE
    return [(x * TILE + TILE // 2, y * TILE + TILE // 2) for (x, y) in tiles(ch)]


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
