# -*- coding: utf-8 -*-
"""Modo historia: el mundo lineal y conectado, como Dark Souls 3 (decisión del usuario, 2026-12-10).

En vez de un mundo abierto, el mundo es un camino principal de **zonas anchas que se exploran**, unidas por **pasos**
(un desfiladero, un puente, una puerta), con ramas opcionales. Fuera de las zonas el terreno sube y se cierra: riscos de
cara al sur, rebordes de piedra a los lados y bosque o roca tan espesos que no se pasa (mundo.py).

Cada zona es una unión de «valles»: cadenas de puntos (x, y, r) en casillas; entre dos puntos seguidos, una cápsula
cuyo radio va del uno al otro. El borde serpentea con ruido para que no se vea el compás. Los pasos son valles
estrechos (r pequeño), con nombre, porque luego (paso 2) algunos tendrán su puerta o su atajo.

Las posiciones son las de mundo.PLACES y mundo.DESIGNED_SITES (casillas del mundo de 6144).
"""
import math

GCH = 64                 # como mundo.GCH (no se importa mundo para no hacer un ciclo)
WORLD = 6144

# (clave, nombre, valles). Orden = orden del camino principal.
ZONES = [
    # Prólogo: Espigal y sus alrededores, dentro del valle de Solmeria (el resto del valle se abre en el Acto V)
    ('espigal', 'Espigal', [
        [(2771, 3040, 52), (2830, 3095, 70), (2859, 3135, 78), (2859, 3196, 46)],
    ]),
    # Acto I. Las Praderas de Limhaven: el río, Brezal (el santuario) y el camino real hasta el Castillo Gris
    ('limhaven', 'Praderas de Limhaven', [
        # la vereda del río: del Recodo del Náufrago al Puesto del Vado y a Brezal
        [(2548, 4622, 46), (2470, 4590, 62), (2340, 4540, 70), (2200, 4540, 76), (2043, 4515, 74), (1877, 4520, 112)],
        # el camino real, por la horca y la atalaya, hasta la Encrucijada del Heraldo
        [(1877, 4520, 80), (1960, 4390, 66), (2005, 4318, 64), (2062, 4213, 68), (2120, 4135, 66), (2169, 3996, 58),
         (2205, 3920, 60)],
        # el Castillo Gris (su plano entero) y su patio
        [(2219, 3779, 108), (2219, 3870, 70)],
        # (opcional) la granja de los Olmedo, al noroeste de Brezal
        [(1820, 4480, 46), (1690, 4400, 44), (1560, 4300, 52)],
        # (opcional) el camino de la costa, hasta el Puerto de Limhaven
        [(1800, 4560, 52), (1640, 4650, 58), (1484, 4727, 62), (1349, 4793, 56), (1217, 4859, 54), (1082, 4918, 54),
         (900, 4968, 58), (720, 4995, 66), (493, 5017, 112)],
        # (opcional) la Garra y el Túmulo, al norte del camino de la costa
        [(1484, 4727, 50), (1400, 4648, 52), (1250, 4590, 50), (1180, 4558, 46)],
        # (opcional) la Ermita de la Llama, al este del castillo (el camino sigue hacia Solmeria: Acto V)
        [(2230, 3889, 44), (2378, 3867, 46), (2520, 3842, 48), (2699, 3815, 52)],
        # mapa nuevo (2026-12-11): el Camino Real sigue hasta la Puerta de Solmeria, que se ve cerrada desde el Acto I
        [(2699, 3815, 52), (2850, 3700, 56), (2980, 3600, 60), (3072, 3560, 74)],
    ]),
    # Acto I. El Bosque Umbrío: la linde, el claro del Ciervo, la Perrera, las Ruinas y, al norte, los Descendientes
    ('umbrio', 'Bosque Umbrío', [
        # la linde: del castillo al claro, por el carro volcado
        [(2205, 3900, 40), (2049, 3812, 44), (1907, 3740, 50), (1800, 3640, 42), (1694, 3530, 42), (1625, 3430, 54)],
        # el claro del Ciervo de Musgo: la puerta del bosque
        [(1580, 3371, 48)],
        # dentro del bosque: la Perrera, la cabaña de los monteros, las Ruinas y el altar
        [(1560, 3340, 50), (1500, 3265, 92), (1470, 3160, 96), (1330, 3200, 70), (1228, 3236, 50)],
        [(1500, 3200, 60), (1549, 3121, 50)],
        # hacia el norte: el camino de los Descendientes, el Árbol Hueco y su aldea
        [(1408, 3115, 72), (1329, 2973, 70), (1217, 2778, 76), (1110, 2620, 72), (1040, 2510, 68), (1113, 2424, 46),
         (960, 2400, 70), (853, 2304, 104)],
    ]),
    # Acto II. La Ciénaga Podrida: el Paso del Espinazo, los Palafitos, el embarcadero y la Ciudad hundida (opcional)
    ('cienaga', 'Ciénaga Podrida', [
        [(1210, 1830, 80), (1310, 1726, 100), (1412, 1630, 112), (1514, 1539, 104), (1664, 1408, 120), (1800, 1320, 96),
         (1925, 1290, 72), (2003, 1174, 88), (2124, 1037, 80), (2261, 853, 104)],
    ]),
    # Acto II. La Necrópolis Maldita: de las puertas (Osric) a la Catedral de la Llama Velada
    ('necropolis', 'Necrópolis Maldita', [
        [(2800, 935, 64), (2930, 937, 92), (3072, 917, 96), (3224, 880, 96), (3400, 830, 90), (3584, 768, 112)],
    ]),
    # ---- mapa nuevo (2026-12-11, MAPA_NUEVO.md): la mitad este del anillo, de momento solo la forma (sin contenido)
    ('desierto', 'Desierto de Ceniza Dorada', [                 # Acto III: las dunas de Zahir y Arena Eterna
        [(4200, 860, 60), (4360, 880, 80), (4540, 820, 96), (4700, 940, 80), (4620, 1120, 70), (4480, 1270, 120)],
        [(4480, 1270, 90), (4640, 1420, 70), (4780, 1560, 90)],                     # el Gran Coliseo
        [(4540, 820, 50), (4760, 700, 50), (4940, 640, 66)],                        # (opcional) las tumbas reales
    ]),
    ('volcan', 'Fauces del Volcán', [                           # Acto III: la Fragua y la Forja de Bruna
        [(4890, 2180, 60), (4880, 2320, 96), (4930, 2500, 70), (5060, 2720, 96)],
        [(4880, 2320, 50), (4700, 2440, 50), (4580, 2600, 64)],                     # (opcional) las Minas de Gorm
    ]),
    ('cumbres', 'Cumbres Gélidas', [                            # Acto IV: el Bastión y la Ciudadela de Halvard
        [(5120, 3420, 64), (5120, 3560, 96), (5260, 3760, 70), (5470, 3980, 100)],
        [(5120, 3560, 50), (5330, 3460, 50), (5520, 3380, 70)],                     # (opcional) el lago helado
    ]),
    ('cristal', 'Bosque Cristalino', [                          # Acto IV: la Torre de las Mil Lentes
        [(4740, 4580, 64), (4560, 4660, 90), (4380, 4760, 110)],
        [(4380, 4760, 80), (4150, 4560, 70), (3900, 4320, 70), (3680, 4100, 64)],
        [(4380, 4760, 50), (4280, 5000, 50), (4180, 5160, 64)],                     # (opcional) el observatorio
    ]),
    ('solmeria', 'Solmeria, la Ciudad Dorada', [                # Acto V: de la Puerta a la ciudad, sobre la meseta
        [(3080, 3330, 44), (3110, 3200, 60), (3140, 3060, 70), (3072, 2901, 120)],
    ]),
]

# pasos entre zonas: (clave, nombre, de, a, valle estrecho)
PASSES = [
    ('espinazo', 'Paso del Espinazo', 'umbrio', 'cienaga',
     [(853, 2304, 40), (901, 2237, 26), (969, 2142, 14), (1049, 2032, 12), (1135, 1920, 16), (1210, 1830, 40)]),
    ('puertas_necropolis', 'Puertas de la Necrópolis', 'cienaga', 'necropolis',
     [(2261, 853, 40), (2352, 868, 22), (2481, 893, 13), (2631, 918, 13), (2800, 935, 40)]),
    # mapa nuevo (2026-12-11): los pasos de la mitad este, cada uno con su cancela (atajos.py)
    ('peregrinos', 'Camino de los Peregrinos', 'necropolis', 'desierto',            # por detrás de la Catedral
     [(3584, 768, 40), (3730, 760, 22), (3880, 780, 13), (4040, 810, 13), (4200, 860, 40)]),
    ('caravanas', 'Paso de las Caravanas', 'desierto', 'volcan',                     # por las Lomas de Ceniza
     [(4780, 1560, 40), (4840, 1720, 20), (4880, 1880, 13), (4900, 2040, 13), (4890, 2180, 40)]),
    ('carros', 'Subida de los Carros de Hierro', 'volcan', 'cumbres',                # las cadenas suben a las Cumbres
     [(5060, 2720, 40), (5100, 2900, 20), (5140, 3080, 13), (5150, 3260, 13), (5120, 3420, 40)]),
    ('falda', 'La Falda de las Cumbres', 'cumbres', 'cristal',
     [(5470, 3980, 40), (5320, 4170, 20), (5140, 4340, 13), (4940, 4480, 13), (4740, 4580, 40)]),
    ('alba', 'Senda del Alba', 'cristal', 'limhaven',                                 # de la Torre a la Puerta de Solmeria
     [(3680, 4100, 40), (3480, 3920, 20), (3300, 3760, 13), (3160, 3640, 13), (3072, 3560, 40)]),
    ('puerta_sol', 'Puerta de Solmeria', 'limhaven', 'solmeria',
     [(3072, 3560, 40), (3072, 3480, 16), (3076, 3400, 16), (3080, 3330, 40)]),
]

WALL = 14          # casillas de borde por dentro de una zona: sin escaleras ni rampas, y sin cimas que igualen el muro


def _caps():
    """Todas las cápsulas: (x1, y1, r1, x2, y2, r2, zona)."""
    out = []
    for zk, _, vs in ZONES:
        for v in vs:
            if len(v) == 1:
                x, y, r = v[0]
                out.append((x, y, r, x, y, r, zk))
            for i in range(len(v) - 1):
                out.append(v[i] + v[i + 1] + (zk,))
    for pk, _, a, b, v in PASSES:
        for i in range(len(v) - 1):
            out.append(v[i] + v[i + 1] + ('paso:' + pk,))
    return out


CAPS = _caps()
NOISE = 34         # amplitud máxima del ruido del borde (casillas)
_idx = {}
for _c in CAPS:
    x1, y1, r1, x2, y2, r2, _ = _c
    m = max(r1, r2) + NOISE + 16
    for gx in range(int((min(x1, x2) - m) // GCH), int((max(x1, x2) + m) // GCH) + 1):
        for gy in range(int((min(y1, y2) - m) // GCH), int((max(y1, y2) + m) // GCH) + 1):
            _idx.setdefault((gx, gy), []).append(_c)


def _cap_d(x, y, c):
    """Distancia con signo al borde de una cápsula (>0 dentro) y su radio en ese punto."""
    x1, y1, r1, x2, y2, r2, _ = c
    vx, vy = x2 - x1, y2 - y1
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 <= 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
    r = r1 + (r2 - r1) * t
    return r - math.hypot(x1 + vx * t - x, y1 + vy * t - y), r


def field(x, y, noise=None):
    """Distancia (casillas) al borde de la zona más cercana: >0 dentro, <0 fuera. noise(x, y) en [0, 1] mueve el borde."""
    if y >= WORLD:
        return 999.0                   # la franja de las plantas (interiores bajo el mundo) no tiene zonas
    best = -999.0
    n = None
    for c in _idx.get((int(x) // GCH, int(y) // GCH), ()):
        d, r = _cap_d(x, y, c)
        if d > -NOISE - 2:
            if noise is not None:
                if n is None:
                    n = noise(x, y) - 0.5
                d += n * min(NOISE, r * 0.45) * 2
        if d > best:
            best = d
    return best


def zone_at(x, y):
    """Clave de la zona (o 'paso:clave') que cubre la casilla, sin ruido; None si está fuera."""
    best, bk = 0.0, None
    for c in _idx.get((int(x) // GCH, int(y) // GCH), ()):
        d, _ = _cap_d(x, y, c)
        if d > best:
            best, bk = d, c[6]
    return bk


ZONE_NAME = {k: n for k, n, _ in ZONES}
ZONE_NAME.update({'paso:' + k: n for k, n, *_ in PASSES})


def clip(pts, inside):
    """El tramo más largo de la polilínea pts (casillas) cuyos puntos cumplen inside(x, y)."""
    best, cur = [], []
    for q in pts:
        if inside(q[0], q[1]):
            cur.append(q)
            if len(cur) > len(best):
                best = cur
        else:
            cur = []
    return best
