# -*- coding: utf-8 -*-
"""Modo historia: la casa del jugador (decisión del usuario del 2026-12-10: «que siga el sistema de construir tu casa en
una ciudad intermedia del juego»; antes, una casita en Brezal y otra grande en el Puerto).

- **Arena Eterna** (Acto III): el solar de la calle del Patrono, junto al palacio del Patrono de los Juegos. Lo vende
  Casiano, su mayordomo, y la escritura lleva un lacre que no es del Patrono: **una ramita de brezo** (el de Remedios, el
  Primer Velo, el mismo que dice «No» en las cartas de la castellana del Castillo Gris). La casa se hace por **módulos**
  (como en Tears of the Kingdom) en una cuadrícula de 3 × 2; los levanta la Maestra Ilduara, constructora del Gremio.
  Cada módulo sirve para algo. Aquí vendrán luego el noviazgo y la boda.

El estado (`{'arena': {'0': 'salon', ...}, 'bless': False}`) lo guarda el servidor en la partida y lo manda a los
clientes; los dos levantan la casa en el mapa con `cells(state)` (casillas de muro, suelo y muebles), así que no hace
falta mandar el mapa.
"""
import mundo
import planos
from data import (TILE, T_WALL, T_FLOOR, T_ROAD, D_BED, D_TABLE, D_HEARTH, D_SHELF, D_PEDESTAL, D_ALTAR, D_RACK, D_ANVIL,
                  D_HERBS, D_CROPS, D_BENCH, D_BARREL, D_CRATES, D_FENCE_H, D_FENCE_V, D_WELL)

PLOTS = {
    'arena': dict(place='arena_eterna', price=6000, seller='mayordomo', name='el solar de la calle del Patrono',
                  desc='El solar vallado junto al palacio del Patrono de los Juegos, en Arena Eterna.'),
}
HOME = 'arena'

# --- los módulos: cuadrícula de 3 × 2 en el solar (x 90..108, y 24..32 del plano de Arena Eterna; pueblos._arena). Cada
# módulo es un cuarto de 7 × 5 casillas con los muros compartidos con sus vecinos (de ahí el paso de 6 y 4).
GRID_AT = (90, 24)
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
    """Estado válido a partir de lo que venga (de la partida o de la red). Lo de antes (la casita de Brezal y la casa
    del Puerto) se olvida: las partidas empiezan de cero con el mundo lineal."""
    out = {HOME: None, 'bless': bool((state or {}).get('bless'))}
    pu = (state or {}).get(HOME)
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
        out[HOME] = mods
    return out


def owned(state, plot=HOME):
    return clean(state).get(plot) is not None


def center():
    """El centro del solar y el punto de la calle delante de él, en casillas del mundo."""
    ox, oy = origin(PLOTS[HOME]['place'])
    gw, gh = GRID_W * (MOD_W - 1) + 1, GRID_H * (MOD_H - 1) + 1
    cx, cy = ox + GRID_AT[0] + gw / 2, oy + GRID_AT[1] + gh / 2
    return (cx, cy), (cx, oy + GRID_AT[1] + gh + 1.5)


def slot_box(i):
    """(x0, y0, x1, y1) del módulo `i` en casillas del plano de la ciudad."""
    c, r = i % GRID_W, i // GRID_W
    x0, y0 = GRID_AT[0] + c * (MOD_W - 1), GRID_AT[1] + r * (MOD_H - 1)
    return x0, y0, x0 + MOD_W - 1, y0 + MOD_H - 1


def cells(state):
    """{(x, y): (casilla, decoración)} en casillas del mundo para las casas compradas y sus módulos."""
    st = clean(state)
    out = {}
    if st[HOME] is not None:
        ox, oy = origin(PLOTS[HOME]['place'])
        mods = {int(k): v for k, v in st[HOME].items()}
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
    if st[HOME] is not None:
        ox, oy = origin(PLOTS[HOME]['place'])
        for k, mk in sorted(st[HOME].items()):
            if MODULES[mk].get('open'):
                continue
            x0, y0, x1, y1 = slot_box(int(k))
            X0, Y0 = ox + x0, oy + y0
            out.append(((X0 * TILE, Y0 * TILE, (ox + x1 + 1) * TILE, (oy + y1 + 1) * TILE), 'azotea', 5000 + int(k),
                        PLOTS[HOME]['place']))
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
