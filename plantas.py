# -*- coding: utf-8 -*-
"""Modo historia: las plantas (2026-12-09, el usuario: castillos «enormes y con varias plantas»).

Una planta es un interior que no cabe en el mapa de arriba: los calabozos bajo un castillo, cada piso de una torre...
Están todas en una franja de casillas por debajo del mundo (filas mundo.WORLD … mundo.HWORLD), una al lado de otra, y
alrededor no hay nada (T_VOID). Se llega a ellas por escaleras: pisar una escalera (D_STAIR_DN baja, D_STAIR_UP sube)
te lleva a la escalera con la que está unida, en otra planta o en el mapa de arriba.

- Cada planta es un plano de planos.PLANOS (con sus marcas propias en planos.LOCAL) y se registra con `floor()`.
- Las escaleras de un plano se declaran con `stairs()` (un carácter del plano; si ocupa varias casillas, todas son la
  misma escalera) y se unen de dos en dos con `link()`. Un lado puede ser un lugar o sitio de arriba (su clave de
  mundo.PLACES o DESIGNED_SITES): entonces la escalera está en su plano.
"""
from data import (T_VOID, T_FLOOR, D_STAIR_DN, D_STAIR_UP, TILE, SOLID_TILES, SOLID_DECOR, B_OCEAN)

BAND = 512                 # casillas de alto de la franja (8 filas de trozos)
GAP = 72                   # casillas de nada entre una planta y otra (más que una pantalla: no se ven entre ellas)

FLOORS = {}                # clave -> dict(key, name, plan, amb, above, region, x0, y0, w, h)
_ORDER = []
STAIRS = {}                # plano -> {carácter: (tipo 'dn'/'up', (dx, dy) hacia donde sales al llegar)}
LINKS = []                 # ((lado, carácter), (lado, carácter))
_layout = None
_portals = None


def floor(key, name, plan, amb=(70, 66, 84), above=None, region=0, grace=None):
    """Registra una planta. `plan`: clave de planos.PLANOS. `amb`: la luz de dentro (color del ambiente). `above`: clave
    del lugar de arriba (para el mapa del mundo y la muerte), p. ej. 'castillo_gris'. `grace`: si su plano tiene una 'G',
    el nombre de esa gracia."""
    global _layout, _portals
    FLOORS[key] = dict(key=key, name=name, plan=plan, amb=amb, above=above, region=region, grace=grace)
    if key not in _ORDER:
        _ORDER.append(key)
    _layout = _portals = None


def stairs(plan, ch, kind, out=(0, 1)):
    """El carácter `ch` del plano `plan` es una escalera ('dn' baja, 'up' sube); al llegar a ella sales hacia `out`."""
    global _portals
    STAIRS.setdefault(plan, {})[ch] = (kind, out)
    _portals = None


def link(a, ca, b, cb):
    """Une la escalera `ca` de `a` con la `cb` de `b` (cada lado: clave de una planta o de un lugar/sitio de arriba)."""
    global _portals
    LINKS.append(((a, ca), (b, cb)))
    _portals = None


def local_marks(plan):
    """Lo que hay que añadir a planos.LOCAL[plan] para las escaleras del plano."""
    return {ch: (T_FLOOR, D_STAIR_DN if k == 'dn' else D_STAIR_UP) for ch, (k, out) in STAIRS.get(plan, {}).items()}


# ---------------------------------------------------------------- dónde está cada una
def _do_layout():
    global _layout
    import mundo
    import planos
    x, y, rowh = 48, mundo.WORLD + 48, 0
    for k in _ORDER:
        f = FLOORS[k]
        rows = planos.PLANOS[f['plan']]
        w, h = len(rows[0]), len(rows)
        if x + w + 48 > mundo.WORLD:
            x, y, rowh = 48, y + rowh + GAP, 0
        f.update(x0=x, y0=y, w=w, h=h)
        assert y + h + 48 <= mundo.HWORLD, 'no caben las plantas en la franja'
        x += w + GAP
        rowh = max(rowh, h)
    _layout = True


def layout():
    if _layout is None:
        _do_layout()
    return FLOORS


def origin(side):
    """Esquina (casillas) del plano de `side`: una planta o un lugar/sitio de arriba."""
    if side in FLOORS:
        f = layout()[side]
        return f['x0'], f['y0']
    import mundo
    import planos
    key = _plan_of(side)
    rows = planos.PLANOS[key]
    cx, cy = mundo.anchor(side)
    return cx - len(rows[0]) // 2, cy - len(rows) // 2


def _plan_of(side):
    if side in FLOORS:
        return FLOORS[side]['plan']
    import mundo
    p = mundo.PLACE_BY_KEY.get(side)
    if p:
        return p['plan']
    return mundo.SITES[side]['plan']          # un sitio diseñado (sitios.py): su plano lleva su clave


def floor_at_tile(tx, ty):
    """La planta en la casilla (tx, ty), o None (también fuera de la franja)."""
    import mundo
    if ty < mundo.WORLD:
        return None
    for f in layout().values():
        if f['x0'] - 8 <= tx < f['x0'] + f['w'] + 8 and f['y0'] - 8 <= ty < f['y0'] + f['h'] + 8:
            return f
    return None


def floor_at(x, y):
    """La planta en el punto (x, y) en píxeles, o None."""
    return floor_at_tile(int(x // TILE), int(y // TILE))


# ---------------------------------------------------------------- escaleras
def _cells(side, ch):
    import planos
    ox, oy = origin(side)
    return [(ox + x, oy + y) for (x, y) in planos.find(_plan_of(side), ch)]


def portals():
    """{casilla: (lado, carácter, lado de destino, casillas de destino, salida (dx, dy))} de todas las escaleras unidas."""
    global _portals
    if _portals is None:
        out = {}
        for (a, ca), (b, cb) in LINKS:
            for (s0, c0), (s1, c1) in (((a, ca), (b, cb)), ((b, cb), (a, ca))):
                dst = _cells(s1, c1)
                o = STAIRS[_plan_of(s1)][c1][1]
                for cell in _cells(s0, c0):
                    out[cell] = (s0, c0, s1, dst, o)
        _portals = out
    return _portals


def arrival(gm, dst, o):
    """Dónde apareces al llegar por la escalera `dst` (lista de casillas): la casilla libre de delante, en píxeles."""
    pc = portals()
    xs = [x for x, y in dst]
    ys = [y for x, y in dst]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for d in (1, 2, 3):
        for (ox, oy) in (o, (o[1], o[0]), (-o[1], -o[0])):
            tx, ty = int(round(cx + ox * d)), int(round(cy + oy * d))
            if (tx, ty) not in pc and not gm.is_solid(tx, ty):
                return tx * TILE + TILE // 2, ty * TILE + TILE // 2
    return int(cx * TILE + TILE // 2), int(cy * TILE + TILE // 2)


def side_name(side):
    """Nombre de un lado (planta o lugar de arriba)."""
    if side in FLOORS:
        return FLOORS[side]['name']
    import mundo
    p = mundo.PLACE_BY_KEY.get(side) or mundo.SITE_BY_KEY.get(side)
    return p['name']


def surface_pt(x, y):
    """El punto de arriba que corresponde a (x, y) en píxeles: si estás en una planta, el centro de su lugar de arriba
    (para el mapa del mundo, la gracia más cercana al morir...); si no, el mismo punto."""
    f = floor_at(x, y)
    if f is None or not f.get('above'):
        return x, y
    import mundo
    return mundo.anchor_pt(f['above'], 0, 0)


def route_pt(src, dst):
    """Para guiar hacia el punto dst (píxeles) desde src: dst si están en la misma planta (o los dos arriba); si no, el
    centro de la primera escalera que hay que tomar desde donde estás (camino más corto entre plantas)."""
    a, b = floor_at(*src), floor_at(*dst)
    na, nb = (a['key'] if a else '^'), (b['key'] if b else '^')     # '^': el mundo de arriba (todos sus lugares)
    if na == nb:
        return dst
    node = lambda side: side if side in FLOORS else '^'
    edges = {}
    for (s0, c0), (s1, c1) in LINKS:
        edges.setdefault(node(s0), []).append((node(s1), s0, c0))
        edges.setdefault(node(s1), []).append((node(s0), s1, c1))
    prev = {na: None}
    q = [na]
    while q:
        n = q.pop(0)
        if n == nb:
            break
        for (m, side, ch) in edges.get(n, ()):
            if m not in prev:
                prev[m] = (n, side, ch)
                q.append(m)
    if nb not in prev:
        return dst
    n = nb
    while prev[n][0] != na:
        n = prev[n][0]
    side, ch = prev[n][1], prev[n][2]
    cells = _cells(side, ch)
    cx = sum(x for x, y in cells) / len(cells)
    cy = sum(y for x, y in cells) / len(cells)
    return cx * TILE + TILE // 2, cy * TILE + TILE // 2


# ---------------------------------------------------------------- generación de un trozo de la franja
def gen_chunk(gx, gy, N):
    """Casillas, decoración, bioma, región y altura del trozo (gx, gy) de la franja: nada, y las plantas que caigan en él."""
    import planos
    X0, Y0 = gx * N, gy * N
    tiles = bytearray([T_VOID]) * (N * N)
    decor = bytearray(N * N)
    biome = bytearray([B_OCEAN]) * (N * N)
    region = bytearray(N * N)
    hgt = bytearray(N * N)
    for f in layout().values():
        if f['x0'] >= X0 + N or f['x0'] + f['w'] <= X0 or f['y0'] >= Y0 + N or f['y0'] + f['h'] <= Y0:
            continue
        loc = {**planos.LOCAL.get(f['plan'], {}), **local_marks(f['plan'])}
        for j, row in enumerate(planos.PLANOS[f['plan']]):
            y = f['y0'] + j
            if not (Y0 <= y < Y0 + N):
                continue
            for i, ch in enumerate(row):
                x = f['x0'] + i
                if not (X0 <= x < X0 + N) or ch in ' `':
                    continue                     # lo que en el plano está en blanco no es nada
                ii = (y - Y0) * N + x - X0
                region[ii] = f['region']
                if ch in loc:
                    t_, d_ = loc[ch]
                    tiles[ii], decor[ii] = (T_FLOOR if t_ is None else t_), d_
                    continue
                t = planos.CH_TILE.get(ch)
                tiles[ii] = T_FLOOR if t is None else t
                decor[ii] = planos.CH_DECOR.get(ch, 0)
    return tiles, decor, biome, region, hgt
