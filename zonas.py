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
        # la vereda del río: del Recodo del Náufrago, por el vado, al Puesto y a Brezal. Paso 2 del mapa nuevo: entre el vado
        # y el Puesto se estrecha (el Estrecho del Vado): la Guardia Gris lo eligió porque nadie llega a Brezal sin pasar
        # por delante de su tablón
        [(2548, 4622, 46), (2470, 4592, 56), (2390, 4575, 36), (2300, 4568, 17), (2200, 4568, 19), (2110, 4545, 46),
         (2000, 4525, 84), (1877, 4520, 112)],
        # el camino real: la Horca al pie, la subida a las Lomas del Brezo con la Atalaya arriba (mira a Brezal) y la bajada
        # a la Encrucijada del Heraldo
        [(1877, 4520, 80), (1960, 4400, 58), (2001, 4320, 54), (2070, 4240, 46), (2128, 4150, 58), (2160, 4050, 42),
         (2195, 3960, 50), (2210, 3905, 62)],
        # el Castillo Gris (su plano entero, con su roca: castillo.py, planos.ZTIGHT) y el Patio del Heraldo, delante
        [(2219, 3742, 100), (2219, 3870, 70)],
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
        # la linde: del castillo al claro, por el carro volcado. Paso 2: en el carro el camino se mete entre la espesura (la
        # Hoz del Carro), donde los lobos esperaban a los carros de la Cosecha
        [(2205, 3900, 40), (2049, 3812, 44), (1960, 3770, 36), (1907, 3740, 19), (1850, 3690, 20), (1800, 3640, 40),
         (1694, 3530, 42), (1625, 3430, 54)],
        # el claro del Ciervo de Musgo: la puerta del bosque
        [(1580, 3371, 48)],
        # dentro del bosque: la Perrera, la cabaña de los monteros, las Ruinas y el altar
        [(1560, 3340, 50), (1500, 3265, 92), (1470, 3160, 96), (1330, 3200, 70), (1228, 3236, 50)],
        [(1500, 3200, 60), (1549, 3121, 50)],
        # hacia el norte: el camino de los Descendientes rodea la Hondonada de las Raíces por el oeste (paso 2) hasta el
        # Árbol Hueco y su aldea
        [(1408, 3115, 64), (1300, 3060, 56), (1170, 2960, 60), (1060, 2820, 62), (1010, 2660, 60), (1040, 2510, 60),
         (1113, 2424, 46), (960, 2400, 70), (853, 2304, 104)],
    ]),
    # Acto II. La Ciénaga Podrida: el Paso del Espinazo, los Palafitos, el embarcadero y la Ciudad hundida (opcional)
    ('cienaga', 'Ciénaga Podrida', [
        # del Farol del Espinazo a los Palafitos, entre los Cañaverales (HOLES), y al Embarcadero de los Sanguijuela
        [(1210, 1830, 80), (1310, 1726, 100), (1412, 1630, 112), (1514, 1539, 104), (1664, 1408, 120), (1800, 1320, 96),
         (1925, 1290, 72), (1995, 1205, 54)],
        # paso 3 del mapa nuevo: la Garita del Diezmo cierra la pasarela (todo el que va a la Catedral pasa por delante de
        # los que cobran la cera); detrás, la Choza de la Bruja y la orilla de la Barca Varada
        [(1995, 1205, 54), (2050, 1150, 21), (2082, 1108, 24), (2112, 1062, 50), (2170, 990, 56), (2210, 940, 60),
         (2270, 893, 56), (2325, 868, 52)],
        [(2112, 1062, 40), (2062, 1060, 30)],          # el rincón de la Choza de la Bruja, entre los juncos
        # (opcional) la Ciudad hundida, al noroeste, fuera del camino de las barcas: primero su arrabal, con el campanario
        # (II-g: la ciudad es un escenario con su roca, hundida.py; el camino acaba en su Calzada)
        [(2210, 940, 44), (2148, 872, 40), (2120, 836, 22), (2110, 816, 13)],
        [(2048, 736, 30), (2048, 740, 30)],
    ]),
    # Acto II. La Necrópolis Maldita: de las puertas (Osric) a la Catedral de la Llama Velada
    ('necropolis', 'Necrópolis Maldita', [
        # (la Catedral grande, 2026-12-11: la zona acaba en su Escalinata; el resto del Monte de la Llama es la roca sobre
        # la que está, catedral.py; el Camino del Coro llega a la puerta del coro por su senda, LINKS)
        [(2800, 935, 64), (2930, 937, 92), (3072, 917, 96), (3224, 880, 96), (3400, 830, 90), (3462, 776, 34),
         (3584, 768, 40)],
    ]),
    # ---- mapa nuevo (2026-12-11, MAPA_NUEVO.md): la mitad este del anillo, de momento solo la forma (sin contenido)
    ('desierto', 'Desierto de Ceniza Dorada', [                 # Acto III: las dunas de Zahir y Arena Eterna
        [(4200, 860, 60), (4360, 880, 80), (4535, 848, 104), (4690, 925, 72), (4684, 992, 50), (4662, 1052, 25),
         (4644, 1096, 25), (4590, 1185, 56), (4480, 1270, 120)],         # la Garganta del Simún (4655, 1075): el estrecho antes de la ciudad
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

# huecos: islas cerradas dentro de una zona (un peñón, una hondonada, la espesura) para que el camino dé su rodeo y
# quede un estrecho o un recodo: (zona, nombre, valle). Se restan de la zona (con menos ruido en el borde).
HOLES = [
    # El Bosque Umbrío. La Espesura del Rey: el monte cerrado entre la Perrera y las Ruinas, que los monteros dejan crecer
    # para que la caza no se escape; el camino la rodea por los dos lados (por la cabaña de los monteros o por el altar)
    ('umbrio', 'La Espesura del Rey', [(1405, 3225, 30), (1440, 3195, 26)]),
    # La Ciénaga. Los Cañaverales: juncos y árboles muertos tan cerrados que no se pasa ni en barca; entre ellos, las
    # lenguas de agua por las que se va de islote en islote (por el de los Herejes, por el de los Zuecos o por en medio)
    ('cienaga', 'El Cañaveral de los Herejes', [(1300, 1700, 24), (1340, 1650, 22)]),
    ('cienaga', 'El Cañaveral Grande', [(1450, 1660, 26), (1500, 1610, 30), (1560, 1580, 24)]),
    ('cienaga', 'El Cañaveral de los Zuecos', [(1540, 1440, 22), (1600, 1390, 24)]),
    # El Desierto. La Muela de los Nómadas: un peñón en mitad de las dunas; los nómadas acampan a su sombra y ven venir a
    # quien baja por el camino del oro (que lo rodea por el norte; por el sur queda la vaguada de los chacales)
    ('desierto', 'La Muela de los Nómadas', [(4520, 884, 17), (4568, 878, 17)]),
    # La Necrópolis. Las Calles de los Panteones: una manzana larga de panteones de las familias ricas de Solmeria, con
    # su tapia, parte el cementerio en dos calles (la del norte, por el Osario, sube a la Catedral; la del sur, por la
    # Cripta de los Cantores, acaba en el Camino del Coro, LINKS)
    ('necropolis', 'Las Calles de los Panteones', [(3000, 912, 16), (3110, 902, 20), (3220, 888, 22), (3340, 862, 22),
                                                   (3440, 846, 26), (3500, 880, 32), (3580, 902, 36), (3665, 885, 34)]),
]

# atajos: sendas estrechas que cruzan un hueco o unen dos partes de una zona por el camino corto, con su cancela de un
# solo lado (atajos.py: side): (clave, zona, valle). Se suman encima de todo, sin ruido.
LINKS = [
    # La Trocha de los Lobos: la senda de la manada, del Carro Volcado (Umbrío) a la Granja de los Olmedo (Limhaven), por
    # los cerros. Los hermanos Garra la cerraron con estacas junto al bosque para cazar a los lobos en la granja; se
    # abre desde el lado del bosque (atajos.py 'trocha_lobos')
    ('trocha_lobos', 'limhaven', [(1590, 4285, 9), (1660, 4150, 9), (1730, 4040, 9), (1790, 3930, 9), (1850, 3820, 9),
                                  (1895, 3765, 9)]),
    # El Camino del Coro: la senda por la que el coro de la Catedral bajaba en procesión a enterrar a sus maestros en la
    # Cripta de los Cantores. El Hermano Bastian la cerró con una reja por arriba cuando tapió a Ezequiel en su nicho;
    # se abre desde la Catedral (atajos.py 'coro')
    ('coro', 'necropolis', [(3370, 930, 9), (3450, 935, 9), (3530, 905, 9), (3562, 878, 9), (3571, 856, 9)]),
    # La Senda de las Raíces: de las Ruinas de los Primeros al Árbol Hueco, por el fondo de la Hondonada, entre raíces.
    # Los Descendientes bajaban por aquí a rezar a sus antepasados; cuando los monteros del Rey empezaron a cazarlos, la
    # cerraron con una valla de su lado (atajos.py 'senda_raices')
    ('senda_raices', 'umbrio', [(1125, 2455, 9), (1190, 2590, 9), (1250, 2740, 9), (1310, 2880, 9), (1375, 3050, 9)]),
]

WALL = 14          # casillas de borde por dentro de una zona: sin escaleras ni rampas, y sin cimas que igualen el muro


def _caps():
    """Todas las cápsulas: (x1, y1, r1, x2, y2, r2, clave, clase). Clase: 'z' zona, 'p' paso, 'h' hueco, 'a' atajo."""
    out = []

    def chain(v, key, kind):
        if len(v) == 1:
            x, y, r = v[0]
            out.append((x, y, r, x, y, r, key, kind))
        for i in range(len(v) - 1):
            out.append(v[i] + v[i + 1] + (key, kind))
    for zk, _, vs in ZONES:
        for v in vs:
            chain(v, zk, 'z')
    for pk, _, a, b, v in PASSES:
        chain(v, 'paso:' + pk, 'p')
    for zk, _, v in HOLES:
        chain(v, zk, 'h')
    for ak, zk, v in LINKS:
        chain(v, zk, 'a')
    return out


CAPS = _caps()
NOISE = 34         # amplitud máxima del ruido del borde (casillas)
_idx = {}
for _c in CAPS:
    x1, y1, r1, x2, y2, r2 = _c[:6]
    m = max(r1, r2) + NOISE + 16
    for gx in range(int((min(x1, x2) - m) // GCH), int((max(x1, x2) + m) // GCH) + 1):
        for gy in range(int((min(y1, y2) - m) // GCH), int((max(y1, y2) + m) // GCH) + 1):
            _idx.setdefault((gx, gy), []).append(_c)


def _cap_d(x, y, c):
    """Distancia con signo al borde de una cápsula (>0 dentro) y su radio en ese punto."""
    x1, y1, r1, x2, y2, r2 = c[:6]
    vx, vy = x2 - x1, y2 - y1
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 <= 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
    r = r1 + (r2 - r1) * t
    return r - math.hypot(x1 + vx * t - x, y1 + vy * t - y), r


def field(x, y, noise=None):
    """Distancia (casillas) al borde de la zona más cercana: >0 dentro, <0 fuera. noise(x, y) en [0, 1] mueve el borde.
    Los huecos (HOLES) se restan de las zonas y los atajos (LINKS) se suman encima de todo."""
    if y >= WORLD:
        return 999.0                   # la franja de las plantas (interiores bajo el mundo) no tiene zonas
    best = -999.0
    hole = -999.0
    link = -999.0
    n = None
    for c in _idx.get((int(x) // GCH, int(y) // GCH), ()):
        d, r = _cap_d(x, y, c)
        kind = c[7]
        if kind == 'a':
            link = max(link, d)          # el atajo, sin ruido: una senda estrecha y limpia
            continue
        if d > -NOISE - 2 and noise is not None:
            if n is None:
                n = noise(x, y) - 0.5
            d += n * min(NOISE, r * 0.45) * 2 * (0.6 if kind == 'h' else 1)
        if kind == 'h':
            hole = max(hole, d)
        elif d > best:
            best = d
    if hole > -999:
        best = min(best, -hole)
    return max(best, link)


def zone_at(x, y):
    """Clave de la zona (o 'paso:clave') que cubre la casilla, sin ruido; None si está fuera (o en un hueco)."""
    best, bk = 0.0, None
    hole, link, lk = 0.0, 0.0, None
    for c in _idx.get((int(x) // GCH, int(y) // GCH), ()):
        d, _ = _cap_d(x, y, c)
        if c[7] == 'h':
            hole = max(hole, d)
        elif c[7] == 'a':
            if d > link:
                link, lk = d, c[6]
        elif d > best:
            best, bk = d, c[6]
    if link > 0:
        return lk
    if hole > 0:
        return None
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
