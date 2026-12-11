# -*- coding: utf-8 -*-
"""Modo historia: lo podrido que está el mundo en cada sitio (2026-12-11, decisión del usuario: «veo demasiado verde, para
ser un mundo reventado y corrupto»; DESARROLLO.md, «El mundo, corroído y reventado»).

A peor por zonas: Limhaven enferma pero con algo de vida (Brezal, el refugio), el Bosque Umbrío oscuro y podrido, la
Ciénaga y la Necrópolis reventadas. Cuanto más cerca del Rey (el Castillo Gris) o de la Catedral, peor; donde cayó un
Resquicio (el pozo de Espigal, el molino...) la tierra está enferma alrededor.

at(tx, ty) da de 0 (sano) a 1 (reventado), suave, por casillas. Lo usan el dibujo del suelo y de los árboles (gfx.py,
gfx34.py), el tinte de la luz por zona (client.py) y la generación del mundo (huesos, escombros y carne: mundo.py).
"""
import math

# lo podrido de cada zona (y los pasos, entre las dos que unen)
ZONE = {'limhaven': 0.5, 'umbrio': 0.62, 'cienaga': 0.86, 'necropolis': 1.0,
        # mapa nuevo (2026-12-11): la mitad este del anillo. El desierto, seco pero vivo en la ciudad; el volcán, quemado;
        # las Cumbres, heladas y muertas; el Cristal, envenenado por la Torre; Solmeria, lo peor: el Rey
        'desierto': 0.6, 'volcan': 0.9, 'cumbres': 0.72, 'cristal': 0.82, 'solmeria': 0.96}
PASS = {'espinazo': 0.75, 'puertas_necropolis': 0.94, 'peregrinos': 0.8, 'caravanas': 0.75, 'carros': 0.82, 'falda': 0.78,
        'alba': 0.66, 'puerta_sol': 0.8}
OUTSIDE = 0.7                  # las mesetas de fuera de las zonas (no se pisan, pero se ven desde el borde)
# sitios con su propia podredumbre: (lugar o sitio, radio en casillas, valor en el centro)
# Brezal es el refugio; el Castillo Gris y la Catedral, lo peor de cada acto; donde cayó un Resquicio, la tierra enferma.
SPOTS = [('brezal', 150, 0.12), ('castillo_gris', 170, 0.78), ('espigal', 110, 0.82),
         ('perrera', 120, 0.8), ('catedral', 260, 1.0), ('ciudad_hundida', 120, 0.95)]
# donde cayó un Resquicio o donde la Iglesia hace sus santos, la tierra echa carne (D_FLESH): (lugar, radio)
FLESH = [('espigal', 60), ('perrera', 55), ('catedral', 150), ('castillo_gris', 45)]

# el color de la tierra podrida de cada zona (hacia dónde va el suelo cuando se pudre) y el tinte de su luz
ROT = {'limhaven': (118, 110, 80), 'umbrio': (58, 60, 50), 'cienaga': (54, 56, 44), 'necropolis': (70, 64, 72),
       'desierto': (150, 128, 92), 'volcan': (58, 48, 44), 'cumbres': (118, 122, 132), 'cristal': (78, 68, 96),
       'solmeria': (128, 112, 80)}
GRADE = {'limhaven': (226, 214, 190), 'umbrio': (170, 184, 186), 'cienaga': (178, 190, 156), 'necropolis': (196, 180, 206),
         'desierto': (236, 210, 170), 'volcan': (226, 168, 148), 'cumbres': (190, 202, 224), 'cristal': (200, 182, 226),
         'solmeria': (236, 214, 168)}

_spots = None
_cache = {}
CELL = 8                       # se calcula por celdas de 8×8 casillas y se interpola


def _spot_pts():
    global _spots
    if _spots is None:
        import mundo
        out = []
        for k, r, v in SPOTS:
            try:
                x, y = mundo.anchor(k)
            except KeyError:
                continue
            out.append((x, y, r, v))
        _spots = out
    return _spots


def zone_of(tx, ty):
    import zonas
    z = zonas.zone_at(tx, ty)
    if z and z.startswith('paso:'):
        k = z[5:]
        return k, PASS.get(k, OUTSIDE)
    return z, ZONE.get(z, OUTSIDE)


def _raw(tx, ty):
    _z, v = zone_of(tx, ty)
    for x, y, r, sv in _spot_pts():
        d = math.hypot(tx - x, ty - y)
        if d < r:
            u = 1 - d / r
            u = u * u * (3 - 2 * u)
            v = v + (sv - v) * u
    return max(0.0, min(1.0, v))


def _cell(cx, cy):
    k = (cx, cy)
    v = _cache.get(k)
    if v is None:
        v = _cache[k] = _raw(cx * CELL + CELL // 2, cy * CELL + CELL // 2)
        if len(_cache) > 200000:
            _cache.clear()
    return v


_zcache = {}


def zone_cell(tx, ty):
    """La zona de la celda de (tx, ty) (en caché: el dibujo del suelo lo pide casilla a casilla)."""
    k = (int(tx) // CELL, int(ty) // CELL)
    z = _zcache.get(k, 0)
    if z == 0:
        z = _zcache[k] = zone_of(k[0] * CELL + CELL // 2, k[1] * CELL + CELL // 2)[0]
        if len(_zcache) > 200000:
            _zcache.clear()
    return z


def ground(c, t, tx, ty):
    """El color del suelo t en (tx, ty), podrido (gfx.base_color y tile_detail, solo en el mundo de la historia)."""
    from data import T_SHALLOW, T_DEEP, T_LAVA, T_WALL, T_FLOOR, T_BRIDGE
    if t in (T_LAVA, T_WALL, T_FLOOR, T_BRIDGE):
        return c                       # lo hecho por la gente y la lava, como está
    v = at(tx, ty)
    z = zone_cell(tx, ty)
    if t in (T_SHALLOW, T_DEEP):
        # el agua se vuelve negra y aceitosa (sobre todo en la Ciénaga y la Necrópolis)
        tgt = (34, 44, 38) if t == T_SHALLOW else (14, 20, 20)
        m = max(0.0, v - 0.3) * 1.2
        return tuple(int(c[i] + (tgt[i] - c[i]) * min(1.0, m)) for i in range(3))
    return rot_color(c, v, z)


def at(tx, ty):
    """Lo podrido de la casilla (tx, ty): 0 sano, 1 reventado (interpolado entre celdas)."""
    fx, fy = tx / CELL - 0.5, ty / CELL - 0.5
    cx, cy = math.floor(fx), math.floor(fy)
    ux, uy = fx - cx, fy - cy
    a, b = _cell(cx, cy), _cell(cx + 1, cy)
    c, d = _cell(cx, cy + 1), _cell(cx + 1, cy + 1)
    return (a * (1 - ux) + b * ux) * (1 - uy) + (c * (1 - ux) + d * ux) * uy


def bucket(tx, ty):
    """0 sano, 1 enfermo, 2 podrido, 3 muerto: para escoger el dibujo de un árbol (pocas variantes, en caché)."""
    v = at(tx, ty)
    return 0 if v < 0.25 else 1 if v < 0.5 else 2 if v < 0.75 else 3


def rot_color(c, v, zone=None):
    """El color c podrido según v: menos saturado, más oscuro y hacia la tierra podrida de su zona."""
    if v <= 0.01:
        return c
    g = (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11)
    k = 0.75 * v
    d = [c[i] + (g - c[i]) * k for i in range(3)]              # desaturar
    tgt = ROT.get(zone, (86, 80, 66))
    m = 0.55 * v
    d = [d[i] + (tgt[i] - d[i]) * m for i in range(3)]          # hacia la tierra podrida
    dk = 1 - 0.22 * v                                            # y más oscuro
    return tuple(max(0, min(255, int(d[i] * dk))) for i in range(3))


def grade(c, tx, ty):
    """La luz de fuera (client.ambient_target) teñida por la zona: apagada, verdosa en la Ciénaga, morada en la Necrópolis."""
    v = at(tx, ty)
    g = GRADE.get(zone_cell(tx, ty), (200, 196, 186))
    k = min(1.0, v * 1.3)
    return tuple(c[i] * (1 - (1 - g[i] / 255) * k) for i in range(3))


_flesh = None


def flesh_near(tx, ty):
    """De 0 a 1: lo cerca que está (tx, ty) de un sitio que echa carne (FLESH)."""
    global _flesh
    if _flesh is None:
        import mundo
        _flesh = []
        for k, r in FLESH:
            try:
                x, y = mundo.anchor(k)
            except KeyError:
                continue
            _flesh.append((x, y, r))
    best = 0.0
    for x, y, r in _flesh:
        d = math.hypot(tx - x, ty - y)
        if d < r:
            best = max(best, 1 - d / r)
    return best


def decor_list(dec, v, fl):
    """La lista (decoración, probabilidad) de un bioma, podrida (mundo.py al generar): menos flores y arbustos, árboles
    muertos, huesos, escombros, tocones y, donde hay carne, carne. Lo que se quita deja su hueco (decoración 0) y lo nuevo va
    al final: así los árboles y las peñas (lo sólido) siguen en las mismas casillas que antes y no se cierra ningún paso."""
    from data import D_FLOWERS, D_BUSH, D_FERN, D_BONES, D_RUBBLE, D_STUMP, D_DEADTREE, D_TREE, D_FLESH
    out = []
    for d_, p in dec:
        keep = 1.0
        if d_ == D_FLOWERS:
            keep = max(0.0, 1 - v * 1.4)
        elif d_ in (D_BUSH, D_FERN):
            keep = max(0.25, 1 - v)
        elif d_ == D_TREE and v > 0.75:
            out += [(D_DEADTREE, p * 0.5), (D_TREE, p * 0.5)]
            continue
        out.append((d_, p * keep))
        if keep < 1:
            out.append((0, p * (1 - keep)))
    if v > 0.3:
        k = v - 0.3
        out += [(D_BONES, 0.006 * k), (D_RUBBLE, 0.006 * k), (D_STUMP, 0.01 * k)]
    if fl > 0:
        out.append((D_FLESH, 0.07 * fl))
    elif v > 0.9:
        out.append((D_FLESH, 0.002))
    return out
