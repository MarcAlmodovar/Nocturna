# -*- coding: utf-8 -*-
"""Modo historia: la casa del jugador (decisión del usuario del 2026-12-07: pequeña en Brezal y grande en el Puerto).

- **Brezal**: el terreno del sureste, el de la valla, se le compra a Remedios, la alcaldesa. Allí se levanta una casita
  con su cama (dormir: curarse, rellenar los frascos y volver aquí al morir) y su hogar.
- **Puerto de Limhaven**: el solar del Barrio Alto se le compra a Maese Ordóñez, el Contador Mayor del Gremio. La casa
  se hace por **módulos** (como en Tears of the Kingdom) en una cuadrícula de 3 × 2; los construye la Maestra Ilduara,
  la constructora del Gremio, que espera junto al solar. Cada módulo sirve para algo.

El estado (`{'brezal': True, 'puerto': {'0': 'salon', ...}}`) lo guarda el servidor en la partida y lo manda a los
clientes; los dos levantan la casa en el mapa con `cells(state)` (casillas de muro, suelo y muebles), así que no hace
falta mandar el mapa.
"""
import mundo
import planos
from data import (TILE, T_WALL, T_FLOOR, T_ROAD, D_BED, D_TABLE, D_HEARTH, D_SHELF, D_PEDESTAL, D_ALTAR, D_RACK, D_ANVIL,
                  D_HERBS, D_CROPS, D_BENCH, D_BARREL, D_CRATES, D_FENCE_H, D_FENCE_V, D_WELL)

PLOTS = {
    'brezal': dict(place='brezal', price=1500, seller='remedios', name='la casita de Brezal',
                   desc='El terreno de la valla, al sureste de Brezal. Remedios lo vende barato a quien no traiga a la Guardia.'),
    'puerto': dict(place='puerto', price=6000, seller='ordonez', name='el solar del Barrio Alto',
                   desc='El solar vallado del Barrio Alto del Puerto. Caro, como todo lo bueno del Gremio.'),
}

# --- la casita de Brezal (dentro de la valla del terreno: x 55..62, y 31..37 del plano de Brezal). Puerta al norte,
# hacia la cancela.
CASITA_AT = (55, 32)
CASITA = [
    '###.####',
    '#......#',
    '#H....B#',
    '#......#',
    '#T.n..k#',
    '########',
]

# --- los módulos del Puerto: cuadrícula de 3 × 2 en el solar (x 9..29, y 5..16 del plano del Puerto). Cada módulo es un
# cuarto de 7 × 5 casillas con los muros compartidos con sus vecinos (de ahí el paso de 6 y 4).
GRID_AT = (10, 6)
GRID_W, GRID_H = 3, 2
MOD_W, MOD_H = 7, 5

MODULES = {
    'salon': dict(name='Salón', price=1200, room=['H.T.n', '.....', 'u...k'],
                  desc='El hogar y la mesa. Descansar junto al fuego te cura y rellena los frascos.'),
    'dormitorio': dict(name='Dormitorio', price=1500, room=['B...B', '.....', 'k...T'],
                       desc='Dormir aquí te cura, rellena los frascos y hace de tu casa el sitio donde despiertas al morir.'),
    'armeria': dict(name='Armería', price=1800, room=['&.&.&', '.....', '&...&'],
                    desc='Armeros para lucir tus armas. Las armas con historia que tengas se exponen solas.'),
    'forja': dict(name='Forja', price=2500, room=['..a..', '.....', 'k.H.u'],
                  desc='Un yunque propio: puedes reforzar tus armas con esquirlas como en la fragua de Anselmo.'),
    'jardin': dict(name='Jardín', price=1000, room=['e.e.e', '.....', 'g.g.g'], open=True,
                   desc='Bancales de hierbas al aire libre: con ellas rellenas un frasco cada cinco minutos.'),
    'trofeos': dict(name='Sala de trofeos', price=2000, room=['P.P.P', '.....', 'P.P.P'],
                    desc='Pedestales para el recuerdo de cada jefe vencido. Se llenan solos al vencerlos.'),
    'biblioteca': dict(name='Biblioteca', price=1600, room=['LLLLL', '.....', '.T.n.'],
                       desc='Estanterías con lo que has ido sabiendo: la historia de cada jefe vencido, para releerla.'),
    'capilla': dict(name='Capilla', price=3000, room=['..A..', '.....', 'n.n.n'],
                    desc='Un altar a Santa Brea de las Redes. Rezar la primera vez te da un frasco más para siempre.'),
}
MOD_ORDER = ['salon', 'dormitorio', 'armeria', 'forja', 'jardin', 'trofeos', 'biblioteca', 'capilla']

FURN = {'H': D_HEARTH, 'B': D_BED, 'T': D_TABLE, 'n': D_BENCH, 'u': D_BARREL, 'k': D_CRATES, '&': D_RACK, 'a': D_ANVIL,
        'e': D_HERBS, 'g': D_CROPS, 'P': D_PEDESTAL, 'L': D_SHELF, 'A': D_ALTAR}
# lo que se usa con [E] en cada mueble
USE = {D_BED: 'dormir', D_HEARTH: 'fuego', D_ANVIL: 'forja', D_ALTAR: 'rezar', D_SHELF: 'leer', D_HERBS: 'hierbas',
       D_PEDESTAL: 'trofeo'}


def origin(place):
    pl = mundo.PLACE_BY_KEY[place]
    rows = planos.PLANOS[pl['plan']]
    return pl['x'] - len(rows[0]) // 2, pl['y'] - len(rows) // 2


def clean(state):
    """Estado válido a partir de lo que venga (de la partida o de la red)."""
    out = {'brezal': bool((state or {}).get('brezal')), 'puerto': None, 'bless': bool((state or {}).get('bless'))}
    pu = (state or {}).get('puerto')
    if pu is not None and pu is not False:
        mods = {}
        if isinstance(pu, dict):
            for k, v in pu.items():
                try:
                    i = int(k)
                except (TypeError, ValueError):
                    continue
                if 0 <= i < GRID_W * GRID_H and v in MODULES:
                    mods[str(i)] = v
        out['puerto'] = mods
    return out


def slot_box(i):
    """(x0, y0, x1, y1) del módulo `i` en casillas del plano del Puerto."""
    c, r = i % GRID_W, i // GRID_W
    x0, y0 = GRID_AT[0] + c * (MOD_W - 1), GRID_AT[1] + r * (MOD_H - 1)
    return x0, y0, x0 + MOD_W - 1, y0 + MOD_H - 1


def cells(state):
    """{(x, y): (casilla, decoración)} en casillas del mundo para las casas compradas y sus módulos."""
    st = clean(state)
    out = {}
    if st['brezal']:
        ox, oy = origin('brezal')
        x0, y0 = CASITA_AT
        for j, row in enumerate(CASITA):
            for i, ch in enumerate(row):
                t = T_WALL if ch == '#' else T_FLOOR
                out[(ox + x0 + i, oy + y0 + j)] = (t, FURN.get(ch, 0))
    if st['puerto'] is not None:
        ox, oy = origin('puerto')
        mods = {int(k): v for k, v in st['puerto'].items()}
        built = set(mods)
        for i, mk in sorted(mods.items()):
            m = MODULES[mk]
            x0, y0, x1, y1 = slot_box(i)
            c, r = i % GRID_W, i // GRID_W
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    edge = x in (x0, x1) or y in (y0, y1)
                    if m.get('open'):
                        # el jardín: sin muros, con una valla baja por fuera (las cancelas, en medio de cada lado)
                        if edge and (x, y) not in out:
                            mid = (x == (x0 + x1) // 2) or (y == (y0 + y1) // 2)
                            fence = D_FENCE_H if y in (y0, y1) else D_FENCE_V
                            out[(ox + x, oy + y)] = (T_ROAD, 0 if mid else fence)
                        elif not edge:
                            out[(ox + x, oy + y)] = (T_ROAD, 0)
                        continue
                    key = (ox + x, oy + y)
                    if edge:
                        if key not in out or out[key][0] != T_FLOOR:
                            out[key] = (T_WALL, 0)
                    else:
                        out[key] = (T_FLOOR, 0)
            # muebles
            for j, row in enumerate(m['room']):
                for k, ch in enumerate(row):
                    if ch in FURN:
                        out[(ox + x0 + 1 + k, oy + y0 + 1 + j)] = (T_FLOOR if not m.get('open') else T_ROAD, FURN[ch])
            # puertas: con los vecinos (huecos en el muro compartido) y a la calle (abajo, o arriba si no hay nadie
            # debajo y es la fila de arriba)
            mx, my = (x0 + x1) // 2, (y0 + y1) // 2
            if (c + 1) < GRID_W and (i + 1) in built:
                out[(ox + x1, oy + my)] = (T_FLOOR, 0)
            if r == 0 and (i + GRID_W) in built:
                out[(ox + mx, oy + y1)] = (T_FLOOR, 0)
            if r == GRID_H - 1 or (i + GRID_W) not in built:
                out[(ox + mx, oy + y1)] = (T_FLOOR, 0)
    return out


def roofs(state):
    """Tejados de las casas compradas: [((L, T, R, B) en píxeles, estilo, semilla, lugar)]."""
    st = clean(state)
    out = []
    if st['brezal']:
        ox, oy = origin('brezal')
        x0, y0 = ox + CASITA_AT[0], oy + CASITA_AT[1]
        out.append(((x0 * TILE, y0 * TILE, (x0 + len(CASITA[0])) * TILE, (y0 + len(CASITA)) * TILE), 'paja', 4242, 'brezal'))
    if st['puerto'] is not None:
        ox, oy = origin('puerto')
        for k, mk in sorted(st['puerto'].items()):
            if MODULES[mk].get('open'):
                continue
            x0, y0, x1, y1 = slot_box(int(k))
            X0, Y0 = ox + x0, oy + y0
            out.append(((X0 * TILE, Y0 * TILE, (ox + x1 + 1) * TILE, (oy + y1 + 1) * TILE), 'teja', 5000 + int(k), 'puerto'))
    return out


def furniture(state):
    """[(x, y, decoración)] en píxeles (centro de casilla) de los muebles que se usan con [E]."""
    out = []
    for (x, y), (t, d) in cells(state).items():
        if d in USE:
            out.append((x * TILE + TILE // 2, y * TILE + TILE // 2, d))
    return out


def chunks_of(cells_):
    return {(x >> 6, y >> 6) for (x, y) in cells_}
