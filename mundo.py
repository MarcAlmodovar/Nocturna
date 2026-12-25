# -*- coding: utf-8 -*-
"""Modo historia: el mundo grande (H1).

El mundo mide WORLD×WORLD casillas (~15 min a caballo de punta a punta). No se guarda entero: hay un plano
de diseño (regiones, costa, caminos, ríos, lagos, ciudades y Lugares de Gracia) y cada trozo de GCH×GCH casillas
se genera al pedirlo, siempre igual, a partir de ese plano y de ruido determinista. El servidor y el cliente
generan los mismos trozos por su cuenta: por la red solo viajan los cambios (árboles talados, etc.).
"""
import corrupcion as _CO
import math
import random
from collections import OrderedDict
from data import *
from worldgen import GameMap
import planos
import zonas

WORLD = 6144            # casillas de lado (2026-12-09, el usuario: «el mundo se siente muy vacío» → de 9216 a 6144)
GCH = 64                # casillas por trozo de generación
NGC = WORLD // GCH      # trozos por lado (96)
import plantas as _plantas
HWORLD = WORLD + _plantas.BAND     # debajo del mundo, la franja de las plantas (interiores: plantas.py)
NGC_H = HWORLD // GCH
SEED = 20261206         # el mundo de la historia es siempre el mismo
VERSION = 36
# Las posiciones del diseño se escribieron para un mundo de 9216 casillas: los lugares y los sitios «sueltos» se escalan
# (SC); lo que va pegado a otro sitio se escribe relativo a él (at=(ancla, dx, dy)) y no se escala.
OLD_WORLD = 9216
SC = WORLD / OLD_WORLD


def _sc(v):
    return int(round(v * SC))


# =================================================================== ruido determinista
def _h(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def vnoise(x, y, period, s):
    """Ruido de valor suave en [0, 1]."""
    fx, fy = x / period, y / period
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx = tx * tx * (3 - 2 * tx)
    ty = ty * ty * (3 - 2 * ty)
    a = _h(ix, iy, s)
    b = _h(ix + 1, iy, s)
    c = _h(ix, iy + 1, s)
    d = _h(ix + 1, iy + 1, s)
    return a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty


def fbm(x, y, period, s, oct_=3):
    v, amp, tot = 0.0, 1.0, 0.0
    for i in range(oct_):
        v += vnoise(x, y, period, s + i * 101) * amp
        tot += amp
        period /= 2
        amp *= 0.5
    return v / tot


# =================================================================== el plano (diseño)
C = 32  # casillas por celda del plano (del mundo de 9216: todo lo que se escribe con C se escala con SC)

# regiones: (clave, nombre, bioma, centro en celdas)
REGIONS = [
    ('limhaven', 'Praderas de Limhaven', B_PLAINS, (82, 206)),
    ('umbrio', 'Bosque Umbrío', B_FOREST, (52, 126)),
    ('cienaga', 'Ciénaga Podrida', B_SWAMP, (92, 56)),
    ('necropolis', 'Necrópolis Maldita', B_CURSED, (162, 44)),
    # mapa nuevo (2026-12-11, MAPA_NUEVO.md): el anillo alrededor de Solmeria en el orden de los actos; la mitad este va
    # Necrópolis → Desierto (NE) → Volcán (E) → Cumbres (E-SE) → Cristal (SE) → de vuelta a la Puerta de Solmeria
    ('cumbres', 'Cumbres Gélidas', B_SNOW, (248, 178)),
    ('cristal', 'Bosque Cristalino', B_CRYSTAL, (204, 218)),
    ('volcan', 'Fauces del Volcán', B_VOLCANO, (248, 115)),
    ('desierto', 'Desierto de Ceniza Dorada', B_DESERT, (218, 52)),
    ('solmeria', 'Solmeria, la Ciudad Dorada', B_PLAINS, (144, 140)),
]
REGION_BY_KEY = {r[0]: i for i, r in enumerate(REGIONS)}
# 2026-12-09 (el usuario: «que no sea tan por biomas tan separados, sino más homogéneo»): el bioma de cada casilla sale del
# clima, que es una mezcla suave del de las regiones cercanas más ruido. Así hay manchas de bosque en las praderas, prados
# dentro del bosque, nieve que baja por las montañas, desierto que se come la pradera poco a poco...
# clima de cada región: (temperatura, humedad, volcán, maldición, cristal), de 0 a 1
REGION_CLIMATE = {
    'limhaven': (0.62, 0.46, 0, 0, 0), 'umbrio': (0.55, 0.80, 0, 0, 0), 'cienaga': (0.58, 0.97, 0, 0.18, 0),
    'necropolis': (0.42, 0.56, 0, 0.74, 0), 'cumbres': (0.14, 0.62, 0, 0, 0), 'cristal': (0.40, 0.64, 0, 0, 0.76),
    'volcan': (0.92, 0.22, 0.76, 0, 0), 'desierto': (0.90, 0.08, 0.12, 0, 0), 'solmeria': (0.62, 0.50, 0, 0, 0),
}
CLIMATE_SIGMA = 470         # casillas: cuánto se extiende el clima de una región sobre las de al lado
SOL_C = (144 * C * SC, 140 * C * SC)          # centro de Solmeria en casillas
SOL_R0, SOL_R1 = 23 * C * SC, 26 * C * SC     # anillo de montañas que la rodea

# lugares con nombre (casillas): ciudades, aldeas, castillos... y si tienen plano
PLACES = [
    dict(k='brezal', name='Brezal', x=88 * C, y=212 * C, plan='brezal', grace=True),
    # H4c (castillo.py): la puerta da al sur, al Patio del Heraldo; los caminos llegan a la encrucijada de delante
    dict(k='castillo_gris', name='Castillo Gris', x=104 * C, y=5669, plan='castillo_gris', grace=True, road=(0, 147)),
    dict(k='aldea_desc', name='Aldea de los Descendientes', x=40 * C, y=108 * C, plan='descendientes', grace=True),
    dict(k='ruinas_primeros', name='Ruinas de los Primeros', x=66 * C, y=146 * C, plan='ruina', grace=False),
    dict(k='palafitos', name='Aldea de los Palafitos', x=78 * C, y=66 * C, plan='palafitos', grace=True),
    # (paso 3: rama opcional) II-g: Aguaclara, escenario entero (hundida.py); el camino llega a la Calzada, al sureste
    dict(k='ciudad_hundida', name='Ciudad hundida', x=96 * C, y=34.5 * C, plan='hundida', grace=True, road=(62, 84)),
    dict(k='catedral', name='Catedral de la Llama Velada', x=168 * C, y=36 * C, plan='catedral', grace=True),
    dict(k='arena_eterna', name='Arena Eterna', x=150 * C, y=236 * C, plan='arena', grace=True),
    dict(k='coliseo', name='Gran Coliseo', x=164 * C, y=250 * C, plan='coliseo', grace=False, road=(0, 16)),
    dict(k='fragua', name='Fragua de los Juramentos', x=218 * C, y=228 * C, plan='fragua', grace=True),
    dict(k='forja', name='Forja de los Juramentos', x=236 * C, y=208 * C, plan='castillo', grace=False),
    dict(k='bastion_norte', name='Bastión de las Cumbres', x=220 * C, y=74 * C, plan='bastion', grace=True),
    dict(k='ciudadela', name='Ciudadela del Invierno', x=244 * C, y=48 * C, plan='castillo', grace=False),
    dict(k='torre_lentes', name='Torre de las Mil Lentes', x=248 * C, y=146 * C, plan='ruina', grace=True),
    dict(k='solmeria', name='Solmeria', x=144 * C, y=136 * C, plan='castillo', grace=True),
    dict(k='puerto', name='Puerto de Limhaven', x=720, y=7525, plan='puerto', grace=True),   # ver pueblos.PUERTO_ORIGIN
    dict(k='puerta_sol', name='Puerta de Solmeria', x=144 * C, y=164 * C, plan='puerta', grace=True),
    # H4f (perrera.py): el pabellón de caza del Rey en el Bosque Umbrío; su puerta, al este, da a un sendero que sale al
    # camino del Castillo Gris a las Ruinas (EXTRA_PATHS). Sin gracia propia en el plano: la de su puerta va en EXTRA_GRACES.
    dict(k='perrera', name='Perrera Real', x=2234, y=4921, plan='perrera', grace=False, spur=(25, 3)),
]
for _p in PLACES:
    _p['x'], _p['y'] = _sc(_p['x']), _sc(_p['y'])
import pueblos as _pb                      # noqa: E402
for _p in PLACES:
    if _p['k'] == 'puerto':                # encaja en la costa (pueblos.PUERTO_ORIGIN): el centro del plano
        _p['x'], _p['y'] = _pb.PUERTO_ORIGIN[0] + 70, _pb.PUERTO_ORIGIN[1] + 55
# mapa nuevo (2026-12-11, MAPA_NUEVO.md): los lugares de los actos III a V, en su sitio del anillo (casillas del mundo
# de 6144, sin escalar). El porqué de la ruta: de la Catedral, el Camino de los Peregrinos baja al desierto (el oro);
# de Arena Eterna, las caravanas van a la Fragua (las cadenas); de la Forja, los carros de hierro suben a las Cumbres
# (Halvard guarda a los Hijos); al sur de las Cumbres, en su falda, la Torre de las Mil Lentes; y de allí, a la Puerta.
NEW_POS = {'arena_eterna': (4480, 1270), 'coliseo': (4780, 1560), 'fragua': (4880, 2320), 'forja': (5060, 2720),
           'bastion_norte': (5120, 3560), 'ciudadela': (5470, 3980), 'torre_lentes': (4380, 4760)}
for _p in PLACES:
    if _p['k'] in NEW_POS:
        _p['x'], _p['y'] = NEW_POS[_p['k']]
# el Castillo Gris grande (2026-12-12, castillo.py): crece hacia el norte, sobre su cerro; la Puerta Mayor se queda donde
# estaba (el centro de su plano de 220×200 está 100 casillas por encima de su borde de abajo)
for _p in PLACES:
    if _p['k'] == 'castillo_gris':
        _p['x'], _p['y'] = 2219, 3742
PLACE_BY_KEY = {p['k']: p for p in PLACES}


def place_pt(k, dx, dy=None):
    """Píxel (centro de casilla) en el lugar `k`: a (dx, dy) casillas de su centro o, si dx es un carácter, en esa marca de
    su plano (p. ej. '4' = Mirla en Brezal). None si el lugar no existe."""
    pl = PLACE_BY_KEY.get(k)
    if pl is None and k in _plantas.FLOORS:
        pl = dict(plan=_plantas.FLOORS[k]['plan'])
        pl['x'], pl['y'] = anchor(k)
    if pl is None:
        return None
    if isinstance(dx, str):
        dx, dy = planos.mark_off(pl['plan'], dx)
    return (pl['x'] + dx) * TILE + TILE // 2, (pl['y'] + dy) * TILE + TILE // 2

# gracias que no son de un lugar ni de un camino: (ancla, dx, dy en casillas, nombre). El ancla es un lugar o un sitio.
EXTRA_GRACES = [
    # H4c: la encrucijada ante el Patio del Heraldo, donde se juntan los caminos de Brezal, las Ruinas y Solmeria. Desde
    # aquí se ve el rastrillo del Castillo Gris y, delante, al hombre que lo guarda.
    ('castillo_gris', 0, 149, 'Encrucijada del Heraldo'),
    # H4e: donde el camino del Castillo Gris entra en el Bosque Umbrío, a la vista del claro del Ciervo de Musgo. Los
    # carreteros de la Cosecha paraban aquí a dar de beber a los caballos antes de meterse en el bosque.
    ('claro_ciervo', 33, 42, 'Linde del Bosque Umbrío'),
    # H4f: delante de la puerta de la Perrera Real, donde el sendero sale del camino. Aquí paraba el carro de la Cosecha.
    ('perrera', 30, 6, 'Puerta de la Perrera Real'),
    # La Catedral grande (2026-12-11, catedral.py): el pozo del Claustro de los Cantores, donde los niños se lavaban la
    # cara antes de ensayar, y el Nártex, al pie de la escalera del Coro Alto, donde esperan los que van a cantar
    ('catedral', -45, -52, 'Claustro de los Cantores'),
    ('catedral', -70, 2, 'Nártex de la Catedral'),
    # II-g, Aguaclara (hundida.py): la fuente de la Plaza, junto a la estatua de la reina joven, y la Antesala del Palacio,
    # delante de la bajada al Salón del Trono (la de la Puerta del Lago es la del lugar)
    ('ciudad_hundida', -7, -4, 'La Fuente de Aguaclara'),
    ('ciudad_hundida', -54, -22, 'La Antesala de la Reina'),
    # Mundo lineal, paso 2 (2026-12-10): menos gracias y cada una con su razón (las de «Camino de A a B» se quitan).
    # La hoguera de Sir Aldren en el Recodo, donde despiertas tras el Salto. Él se queda aquí con Ceniza toda la historia
    # (en el Acto II te cuenta tu origen junto a este fuego).
    ('recodo', -2, 1, 'Hoguera de Aldren'),
    # Al final del Paso del Espinazo, donde el desfiladero se abre a la Ciénaga: los de los Palafitos cuelgan aquí un farol
    # para que los que bajan de noche no se metan en el agua honda. Es el último sitio seco antes de las pasarelas.
    (None, 1222, 1815, 'Farol del Espinazo'),
    # Pasadas las Puertas de la Necrópolis: el banco de piedra donde los dolientes dejaban a sus muertos para que los
    # recogiera el Sepulturero. Los de fuera no pasaban de aquí.
    (None, 2933, 937, 'Banco de los Dolientes'),
    # II-d (2026-12-11): donde se acaba el agua, antes de las Puertas de la Necrópolis. Las barcas blancas dejan aquí a los
    # niños, que siguen a pie; los de los Palafitos encienden velas en la barca varada (sitios.py 'barca_varada').
    ('barca_varada', 0, 4, 'La Barca Varada'),
    # III-a (2026-12-15), el Desierto: la palmera donde se sientan los peregrinos al salir de los riscos, la última sombra
    # antes de las dunas; y la Caravana Enterrada, al abrigo de los carros, antes de la Garganta del Simún
    (None, 4262, 878, 'La Última Sombra'),
    ('caravana_enterrada', 0, 5, 'La Caravana Enterrada'),
]

# caminos entre lugares (se trazan con curvas suaves): (a, b) o (a, b, opciones)
#   via=[ancla, ...]  sitios por los que pasa el camino
#   main=False        camino secundario (antes del mundo lineal, los principales llevaban una gracia a media ruta)
# Los lugares y sitios con spur=(dx, dy) (su puerta, relativa al centro) sacan un sendero hasta el camino más cercano.
ROADS = [
    # el camino real y los que salen de él (los de 2026-12-07; cada uno con su gracia a media ruta)
    # (paso 2 del mapa nuevo: todos con sus puntos fijos, los que tenían antes. Sin puntos, cada camino tira del mismo
    # azar en cadena y cambiar uno movía los de detrás)
    ('brezal', 'castillo_gris', dict(path=[(2062.4, 4213.77)])), ('castillo_gris', 'ruinas_primeros', dict(path=[
        (2120, 3860), (2049, 3812), (1960, 3770), (1907, 3748), (1850, 3695), (1800, 3640), (1694, 3530), (1625, 3430),
        (1580, 3371), (1545, 3320), (1540, 3245), (1510, 3165), (1450, 3125)])),       # por la linde, el claro y la Perrera
    ('ruinas_primeros', 'aldea_desc', dict(path=[(1300, 3060), (1170, 2960), (1060, 2820), (1010, 2660), (1040, 2510),
                                                  (1100, 2440), (960, 2400)])),     # rodeando la Hondonada
    ('aldea_desc', 'palafitos', dict(path=[(1219.37, 1820.58)])),
    # paso 3 del mapa nuevo: el camino de las barcas va por la Garita del Diezmo hasta la Barca Varada, y de allí a pie
    # por las Puertas y la Necrópolis hasta la Catedral; la Ciudad hundida queda en su rama
    ('palafitos', 'barca_varada', dict(path=[(1800, 1330), (1930, 1255), (2003, 1180), (2050, 1146), (2085, 1102),
                                             (2122, 1045), (2170, 988), (2210, 940), (2270, 895)])),
    ('barca_varada', 'catedral', dict(path=[(2400, 880), (2481, 893), (2631, 918), (2800, 935), (2930, 937), (3040, 880),
                                            (3150, 855), (3260, 830), (3370, 805), (3440, 776), (3462, 768)])),   # a la Escalinata
    ('cripta_cantores', 'catedral', dict(main=False, path=[(3300, 935), (3370, 930), (3450, 935), (3530, 905),
                                                            (3562, 878), (3571, 860), (3571, 800)])),   # el Camino del Coro (atajo):
    # llega a la puerta del coro, en el crucero de la Catedral (catedral.py)
    ('ciudad_hundida', 'barca_varada', dict(main=False, path=[(2112, 832), (2148, 872), (2210, 940), (2270, 895)])),
    # mapa nuevo (2026-12-11): la mitad este del anillo, en el orden de los actos (MAPA_NUEVO.md)
    # (cada uno por dentro de sus zonas y de su paso: zonas.py)
    ('catedral', 'arena_eterna', dict(path=[(3706, 768), (3760, 768), (3880, 780), (4040, 810), (4200, 860), (4360, 880), (4540, 830),
                                            (4670, 920), (4690, 1000), (4655, 1075), (4615, 1150)])),     # el Camino de los Peregrinos
    ('arena_eterna', 'coliseo', dict(path=[(4640, 1420)])),
    ('coliseo', 'fragua', dict(path=[(4800, 1660), (4840, 1720), (4880, 1880), (4900, 2040), (4890, 2180)])),  # las caravanas
    ('fragua', 'forja', dict(path=[(4930, 2500)])),
    ('forja', 'bastion_norte', dict(path=[(5100, 2900), (5140, 3080), (5150, 3260), (5120, 3420)])),  # los carros de hierro
    ('bastion_norte', 'ciudadela', dict(path=[(5260, 3760)])),
    ('ciudadela', 'torre_lentes', dict(path=[(5320, 4170), (5140, 4340), (4940, 4480), (4740, 4580), (4560, 4660)])),
    ('torre_lentes', 'puerta_sol', dict(path=[(4150, 4560), (3900, 4320), (3680, 4100), (3480, 3920), (3300, 3760),
                                              (3160, 3640)])),                # la Senda del Alba
    ('brezal', 'recodo', dict(path=[(2039.82, 4538.82), (2200, 4572), (2359.82, 4571.74)])),   # la vereda del río, por el Puesto del Vado
    # paso 2: los atajos (zonas.LINKS), sendas estrechas con su cancela de un lado (atajos.py)
    ('granja_olmedo', 'carro_volcado', dict(main=False, path=[(1590, 4285), (1660, 4150), (1730, 4040), (1790, 3930),
                                                               (1850, 3820), (1895, 3765)])),   # la Trocha de los Lobos
    ('arbol_hueco', 'ruinas_primeros', dict(main=False, path=[(1125, 2455), (1190, 2590), (1250, 2740), (1310, 2880),
                                                               (1375, 3050)])),                  # la Senda de las Raíces
    ('castillo_gris', 'puerta_sol', dict(path=[(2378, 3867), (2520, 3842), (2699, 3815), (2850, 3700), (2980, 3600)])),
    ('puerta_sol', 'solmeria', dict(path=[(3080, 3330), (3110, 3200), (3140, 3060)])),
    # el camino de la costa, por dentro de su zona (antes se salía por el norte y la costa se quedaba sin camino)
    ('brezal', 'puerto', dict(path=[(1800, 4560), (1640, 4650), (1484, 4727), (1349, 4793), (1217, 4859), (1082, 4918),
                                    (900, 4968), (720, 4995)])),
    # (paso 2 del mapa nuevo: fuera las sendas del mundo abierto, Puerto–Descendientes, Palafitos–Ruinas y Ciudad
    # hundida–Descendientes, que ahora acababan contra la roca; las rutas distintas son los atajos y las ramas)
]

# =================================================================== montañas (2026-12-09)
# El usuario: «quiero que haya montañas que se puedan subir». Cada casilla tiene una altura de 0 a 4. Al sur de un escalón
# hay acantilado (FR filas por nivel, se ve de frente en la vista 3/4); a los lados y detrás, un reborde de piedras. Se
# sube por escaleras talladas (donde cruza un camino y, de vez en cuando, sendas de pastores) y por rampas en los rebordes.
FR = 2              # filas de acantilado por cada nivel
MAXL = 4            # altura máxima
# cordilleras: (puntos en casillas del mundo nuevo, anchura, altura de la cresta)
RANGES = [
    # mapa nuevo (2026-12-11): las Cumbres al este-sureste, después del volcán; los carros de hierro suben por su lado norte
    ([(5000, 3250), (5400, 3420), (5760, 3760), (5820, 4320)], 380, 4.3),    # las Cumbres Gélidas
    ([(5020, 4380), (4760, 4520), (4560, 4560)], 150, 2.4),                  # la falda de las Cumbres, sobre el Cristal
    ([(620, 2060), (1220, 2160), (1840, 2300), (2360, 2140)], 120, 2.5),     # el Espinazo, entre la Ciénaga y el Umbrío
    ([(3950, 280), (4170, 880), (3960, 1500)], 130, 3.1),                   # la sierra de la Necrópolis
    ([(4560, 1760), (4860, 1900), (5180, 1820)], 130, 2.3),                 # las Lomas de Ceniza (desierto y volcán)
    # III-a: la Gran Duna, que el camino sube por los escalones de piedra del camino viejo: desde arriba se ve el Simún
    ([(4600, 800), (4645, 890)], 70, 2.0),
    ([(4700, 4980), (5080, 5220), (5480, 5120)], 160, 2.8),                 # los Riscos de Cristal, al sur del Cristal
    ([(820, 3700), (1180, 3900), (1350, 4250)], 90, 1.8),                   # los Cerros del Umbrío, al oeste de Brezal
    # paso 2 del mapa nuevo (Limhaven y el Umbrío): la subida del camino real a las Lomas del Brezo, donde está la Atalaya
    # (mira a Brezal desde arriba; el Castillo Gris, con sus alturas propias, se queda en el llano), y el Otero de los
    # Primeros, el cerro sobre el que están sus Ruinas
    ([(2060, 4230), (2170, 4080)], 140, 2.6),                               # las Lomas del Brezo
    ([(1380, 3130), (1430, 3090)], 120, 2.6),                               # el Otero de los Primeros
    # paso 3: el Monte de la Llama, con la Catedral en lo alto y la Necrópolis subiendo hacia ella por terrazas
    ([(3380, 820), (3590, 770)], 230, 2.8),
]
# conos: (x, y, radio, altura, radio del cráter): el volcán
CONES = [(5480, 2480, 380, 4.6, 85)]              # el volcán, al este (mapa nuevo)

# ríos: puntos de paso en celdas (de las montañas al mar)
RIVERS = [[(60, 160), (70, 178), (64, 196), (48, 214), (30, 232), (14, 246)],
          [(120, 80), (110, 100), (118, 118), (112, 160), (122, 190), (118, 222), (126, 262), (128, 284)],
          [(200, 100), (214, 120), (232, 160), (258, 176), (280, 182)],
          [(180, 196), (196, 230), (206, 262), (210, 286)]]
# (mapa nuevo, 2026-12-11) el último es el oasis del desierto, al este de Arena Eterna (fuera del camino)
LAKES = [((120, 108), 7), ((196, 150), 6), ((62, 88), 5), ((233, 62), 4)]


# Sitios pequeños. Decisión del usuario (2026-12-07): nada genérico; cada sitio se diseña a mano con su historia y su razón de
# estar ahí, región por región (H4, H6–H8), y se añade a DESIGNED_SITES como
#   dict(k='campamento', x=..., y=..., name='Campamento de los desertores de Ulric', story='...')
DESIGNED_SITES = [
    # H3: arenas de los primeros jefes (jefes.ARENAS tiene su centro; aquí se estampa el plano)
    dict(k='arena_cosecha', at=('espigal', 0, 36), name='Plaza de la Cosecha',
         story='Donde la Guardia Gris reúne cada año a los elegidos para la Cosecha. Ulric, el verdugo, los espera.'),
    dict(k='arena_heraldo', at=('castillo_gris', 0, 120), name='Patio del Heraldo',
         story='Explanada ante la Puerta del Castillo Gris. Sir Gaspar la guarda desde que el Rey le encargó encontrarte.'),
    # H4b: Brezal y la Bestia del Molino (molino.py)
    dict(k='arena_molino', at=('brezal', 42, -40), name='Prado del Molino',
         story='El prado al norte del molino de Brezal. Las ovejas ya no pastan aquí: aquí duerme lo que salió del molino.'),
    # H4a: el prólogo (prologo.py)
    dict(k='espigal', x=4288, y=4700, name='Espigal',
         story='Aldea de segadores que cultiva el trigo de Solmeria. En primavera cayó un Resquicio en su pozo; en otoño llegó la Cosecha.'),
    dict(k='salto', at=('espigal', 0, 61), name='Salto del Segador',
         story='Cornisa sobre el torrente donde Ulric tiraba a los que no servían para la Cosecha. El agua baja hasta el río.'),
    dict(k='recodo', x=3772, y=6915, name='Recodo del Náufrago',
         story='Playa de grava donde el río deja lo que se lleva de Solmeria. Un caballero viejo y sin blasón acampa aquí.'),
    dict(k='cuartel', at=('espigal', -88, -88), name='Cuartel de la Guardia Gris',
         story='El cuartel de las afueras de Solmeria donde duerme la tropa de la Cosecha. Aquí te criaste después del orfanato.'),
    # H4e: el claro del Ciervo de Musgo, donde el camino del Castillo Gris entra en el Bosque Umbrío (bosque.py)
    dict(k='claro_ciervo', x=2370, y=5056, name='Claro del Ciervo',
         story='Un claro redondo en la linde del Bosque Umbrío, con piedras de los Primeros cubiertas de musgo. El guardián '
               'del bosque no deja pasar a nadie que huela al Rey.'),
    dict(k='puesto', x=3300, y=6858, name='Puesto del Vado',
         story='Un puesto de la Guardia Gris entre el río y Brezal. Desde la noche de Espigal, en su tablón cuelga tu cara.'),
]

# paso 5c (2026-12-09): los sitios pequeños del Acto I, con su historia (sitios.py); al final, para no cambiar los ids
import sitios as _si          # noqa: E402
DESIGNED_SITES += _si.DESIGNED
SITE_BY_KEY = {d['k']: d for d in DESIGNED_SITES}


def anchor(k):
    """(x, y) en casillas del centro de un lugar (PLACES) o de un sitio diseñado (DESIGNED_SITES)."""
    if k in PLACE_BY_KEY:
        p = PLACE_BY_KEY[k]
        return p['x'], p['y']
    if k in _plantas.FLOORS:                     # una planta (bajo el mundo): el centro de su plano
        f = _plantas.layout()[k]
        return f['x0'] + f['w'] // 2, f['y0'] + f['h'] // 2
    d = SITE_BY_KEY[k]
    if 'x' not in d:
        if 'at' in d:
            ax, ay = anchor(d['at'][0])
            d['x'], d['y'] = ax + d['at'][1], ay + d['at'][2]
    return d['x'], d['y']


for _d in DESIGNED_SITES:
    if 'at' not in _d and not _d.get('abs'):
        _d['x'], _d['y'] = _sc(_d['x']), _sc(_d['y'])
for _d in DESIGNED_SITES:
    anchor(_d['k'])


def anchor_pt(k, dx=0, dy=0):
    """Píxel del centro de la casilla (dx, dy) respecto al ancla k."""
    x, y = anchor(k)
    return (x + dx) * TILE + TILE // 2, (y + dy) * TILE + TILE // 2


# Tipos de sitio (plantillas): nombre por defecto, plano, peso, preferencia por bioma, enemigos (mín, máx), grupo, élite, +nivel de cofre
SITES = {
    'campamento': dict(name='Campamento de bandidos', plan='campamento', w=5, pack=(3, 5), group='gente', elite=0.35),
    'ruina': dict(name='Ruinas olvidadas', plan='ruina_peq', w=5, pack=(2, 4), group='region', elite=0.2,
                  pref={B_FOREST: 1.6, B_CRYSTAL: 1.4}),
    'torre': dict(name='Torre de vigía', plan='torre', w=3, pack=(2, 3), group='gente', elite=0.3, pref={B_PLAINS: 1.5, B_SNOW: 1.4}),
    'cementerio': dict(name='Cementerio', plan='cementerio', w=2.5, pack=(3, 5), group='muertos', elite=0.25,
                       pref={B_CURSED: 3.0, B_SWAMP: 1.5}),
    'santuario': dict(name='Santuario', plan='santuario', w=2, pack=(0, 0)),
    'circulo': dict(name='Círculo de piedras', plan='circulo', w=2, pack=(1, 2), group='region', elite=1.0, tier=1),
    'mina': dict(name='Mina abandonada', plan='mina', w=3, pack=(2, 4), group='region', elite=0.3, tier=1,
                 pref={B_SNOW: 1.8, B_VOLCANO: 1.8, B_DESERT: 1.5, B_FOREST: 0.4, B_SWAMP: 0.2}),
    'mercader': dict(name='Mercader ambulante', plan='mercader', w=1.2, pack=(0, 0)),
    'guarida': dict(name='Guarida', plan='guarida', w=2, pack=(1, 1), group='bestia', elite=1.0, tier=1),
    'arena_cosecha': dict(name='Plaza de la Cosecha', plan='plaza_cosecha', w=0, pack=(0, 0)),
    'arena_heraldo': dict(name='Patio del Heraldo', plan='patio_heraldo', w=0, pack=(0, 0)),
    'arena_molino': dict(name='Prado del Molino', plan='prado_molino', w=0, pack=(0, 0)),
    'espigal': dict(name='Espigal', plan='espigal', w=0, pack=(0, 0)),
    'salto': dict(name='Salto del Segador', plan='salto', w=0, pack=(0, 0)),
    'recodo': dict(name='Recodo del Náufrago', plan='recodo', w=0, pack=(0, 0)),
    'cuartel': dict(name='Cuartel de la Guardia Gris', plan='cuartel', w=0, pack=(0, 0)),
    'claro_ciervo': dict(name='Claro del Ciervo', plan='claro_ciervo', w=0, pack=(0, 0)),
    'puesto': dict(name='Puesto del Vado', plan='puesto', w=0, pack=(3, 3), kinds=['gris_soldado', 'gris_lancero', 'gris_ballestero'],
                   elite=0.0),
}
SITES.update(_si.SITES if '_si' in globals() else __import__('sitios').SITES)     # los sitios pequeños del Acto I
# grupos de enemigos por bioma para los sitios
SITE_GROUPS = {
    'gente': {B_PLAINS: ['bandido', 'arquero', 'capitan', 'espadachin', 'ballestero', 'lancero'], B_BEACH: ['bandido', 'pirata', 'arquero'],
              B_FOREST: ['duende', 'druida', 'ballestero', 'acechador'], B_SWAMP: ['bruja', 'hereje', 'ahogado'],
              B_DESERT: ['nomada', 'sacerdote_sol', 'danzarin'], B_SNOW: ['guardia_norte', 'mago_hielo', 'ballestero'],
              B_VOLCANO: ['cultista', 'piro_renegado', 'caballero_ceniza'], B_CRYSTAL: ['monje', 'arquero_cristal', 'centinela'],
              B_CURSED: ['templario', 'inquisidor', 'nigromante']},
    'muertos': {None: ['esqueleto', 'esq_arquero', 'gul', 'espectro'], B_CURSED: ['esqueleto', 'esq_arquero', 'caballero_maldito', 'banshee', 'gul']},
    'bestia': {B_PLAINS: ['oso'], B_BEACH: ['oso'], B_FOREST: ['treant', 'oso'], B_SWAMP: ['golem_lodo'], B_DESERT: ['gusano'],
               B_SNOW: ['yeti', 'mamut'], B_VOLCANO: ['golem_magma'], B_CRYSTAL: ['golem_cristal'], B_CURSED: ['caballero_maldito']},
}


# charcas por bioma: (casilla del centro, casilla del borde, umbral de ruido; más alto = más charcas)
POOLS = {B_VOLCANO: (T_LAVA, T_ASH, 0.365), B_SNOW: (T_ICE, T_ICE, 0.351), B_SWAMP: (T_SHALLOW, T_SHALLOW, 0.408),
         B_DESERT: (T_SHALLOW, T_GRASS, 0.304), B_CURSED: (T_SHALLOW, T_SWAMP, 0.328), B_FOREST: (T_SHALLOW, T_SHALLOW, 0.300),
         B_PLAINS: (T_SHALLOW, T_SHALLOW, 0.292)}


def pool_noise(x, y):
    """Ruido para charcas: coordenadas giradas para que no salgan formas de rombo."""
    u, v = x * 0.8 - y * 0.6, x * 0.6 + y * 0.8
    return fbm(u, v, 150, 91, 3) * 0.55 + fbm(v, -u, 95, 97, 2) * 0.45


def _rim(e):
    """¿Está la elevación e justo en el borde de un escalón alto (meseta)?"""
    lv = int(e * 7)
    return lv >= 4 and e * 7 - lv < 0.1


def _catmull(pts, n=8):
    out = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                                    (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1])
    return out


class Plan:
    """Todo lo que el mundo tiene «por diseño», en casillas. Se construye rápido y es igual en todos los equipos."""

    def __init__(self):
        r = random.Random(SEED)
        self.centers = [((c[0] + 0.5) * C * SC, (c[1] + 0.5) * C * SC) for _, _, _, c in REGIONS]
        # caminos: pasan por sus sitios (via) y entre medias se desvían para que serpenteen
        self.roads = []
        self.road_info = []          # (a, b, main)
        for rd in ROADS:
            a, b = rd[0], rd[1]
            opt = rd[2] if len(rd) > 2 else {}
            stops = [a] + list(opt.get('via', [])) + [b]
            if opt.get('path'):
                # (mapa nuevo) el camino va por estos puntos (casillas): por dentro de su zona y por su paso, para que
                # suba los riscos por escaleras talladas
                pts = [self._road_end(a)] + [tuple(q) for q in opt['path']] + [self._road_end(b)]
                self.roads.append(_catmull(pts, 10))
                self.road_info.append((a, b, opt.get('main', True)))
                continue
            pts = []
            for si in range(len(stops) - 1):
                ka, kb = stops[si], stops[si + 1]
                ax, ay = self._road_end(ka)
                bx, by = self._road_end(kb)
                L = math.hypot(bx - ax, by - ay) or 1
                n = max(2, int(L / 460))
                if not pts:
                    pts.append((ax, ay))
                nx, ny = -(by - ay) / L, (bx - ax) / L
                for i in range(1, n):
                    t = i / n
                    off = r.uniform(-1, 1) * min(175, L * 0.12)
                    pts.append((ax + (bx - ax) * t + nx * off, ay + (by - ay) * t + ny * off))
                pts.append((bx, by))
            self.roads.append(_catmull(pts, 10))
            self.road_info.append((a, b, opt.get('main', True)))
        # senderos de las puertas hasta el camino más cercano
        for k, (dx, dy) in [(p['k'], p['spur']) for p in PLACES if p.get('spur')] + \
                [(d['k'], d['spur']) for d in DESIGNED_SITES if d.get('spur')]:
            x0, y0 = anchor(k)
            x0, y0 = x0 + dx, y0 + dy
            best, bd = None, 1e18
            for pts in self.roads:
                for q in pts:
                    d2 = (q[0] - x0) ** 2 + (q[1] - y0) ** 2
                    if d2 < bd:
                        best, bd = q, d2
            if best is not None:
                ox, oy = (1 if dx > 0 else -1 if dx < 0 else 0), (1 if dy > 0 and abs(dy) > abs(dx) else 0)
                mid = ((x0 + best[0]) / 2 + ox * 3, (y0 + best[1]) / 2 + oy * 3)
                self.roads.append(_catmull([(x0 - ox * 2, y0), (x0 + ox * 4, y0), mid, best], 8))
                self.road_info.append((k, None, False))
        self.rivers = []
        rr_ = random.Random(SEED + 7)
        for ri_, rv in enumerate(RIVERS):
            pts = [(x * C * SC + rr_.uniform(-14, 14), y * C * SC + rr_.uniform(-14, 14)) for x, y in rv]
            if ri_ == 0:
                # el río de Limhaven acaba cruzando el Puerto por donde lo dibuja su plano (pueblos.PUERTO_RIVER)
                ox, oy = _pb.PUERTO_ORIGIN
                a_, b_ = _pb.PUERTO_RIVER
                pts = pts[:3] + [(ox + a_ + b_ * py, oy + py) for py in (-70, 10, 60, 110, 170)]
            self.rivers.append((_catmull(pts, 12), 3.0 + rr_.random() * 2.5))
        self.lakes = [((x * C * SC, y * C * SC), rr * C * SC) for (x, y), rr in LAKES]
        self.range_segs = [([(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(len(pts) - 1)], w, pk)
                           for pts, w, pk in RANGES]
        # segmentos indexados por trozo para buscarlos rápido
        self.road_idx = self._index([(pts, 3.0) for pts in self.roads], 14)
        self.river_idx = self._index(self.rivers, 18)
        # estructuras (planos) colocadas
        self.structs = []
        for p in PLACES:
            bp = planos.PLANOS[p['plan']]
            h, w = len(bp), len(bp[0])
            self.structs.append((p['x'] - w // 2, p['y'] - h // 2, w, h, p['plan'], p['k']))
        self.graces = []
        self.grace_names = []
        for p in PLACES:
            if p['grace']:
                bp = planos.PLANOS[p['plan']]
                gx, gy = planos.grace_pos(p['plan'])
                self.graces.append(((p['x'] - len(bp[0]) // 2 + gx) * TILE + TILE // 2, (p['y'] - len(bp) // 2 + gy) * TILE + TILE // 2))
                self.grace_names.append(p['name'])
        # (mundo lineal, paso 2: ya no hay gracias a media ruta de cada camino principal, «Camino de A a B»; van a mano en
        # EXTRA_GRACES, pocas y con su razón, como las hogueras de Dark Souls)
        # gracias sueltas con su historia (ancla None: dx, dy son casillas del mundo)
        for (k, dx, dy, name) in EXTRA_GRACES:
            self.graces.append(anchor_pt(k, dx, dy) if k else (dx * TILE + TILE // 2, dy * TILE + TILE // 2))
            self.grace_names.append(name)
        # gracias de las plantas (interiores bajo el mundo, plantas.py): la 'G' de su plano
        for f in _plantas.layout().values():
            if f.get('grace'):
                for (gx, gy) in planos.find(f['plan'], 'G'):
                    self.graces.append(((f['x0'] + gx) * TILE + TILE // 2, (f['y0'] + gy) * TILE + TILE // 2))
                    self.grace_names.append(f['grace'])
        sp = PLACE_BY_KEY['brezal']
        self.spawn = (sp['x'] * TILE + 16, (sp['y'] + len(planos.PLANOS[sp['plan']]) // 2 + 5) * TILE + 16)
        # sitios pequeños repartidos por todo el mundo
        self.sites = []
        self._place_sites()
        for st in self.sites:
            self.structs.append((st['sx'], st['sy'], st['w'], st['h'], st['plan'], st['id']))
        self.struct_idx = {}
        for stc in self.structs:
            sx, sy, w, h = stc[:4]
            for gx in range(sx // GCH, (sx + w) // GCH + 1):
                for gy in range(sy // GCH, (sy + h) // GCH + 1):
                    self.struct_idx.setdefault((gx, gy), []).append(stc)
        # zonas llanas (pueblos, sitios, arenas de jefe y gracias): se quedan a la altura de su centro
        self.flats = []
        for (sx, sy, w, h, bp, key) in self.structs:
            self.flats.append(('r', sx - 2, sy - 2, sx + w + 2, sy + h + 2))
        import jefes as _J
        for a in _J.ARENAS.values():
            self.flats.append(('c', a['tx'], a['ty'], a['r'] / TILE + 4))
        for (gx_, gy_) in self.graces:
            self.flats.append(('c', gx_ // TILE, gy_ // TILE, 5))
        self.flat_idx = {}
        for fi, f in enumerate(self.flats):
            if f[0] == 'r':
                x0, y0, x1, y1 = f[1] - 10, f[2] - 10, f[3] + 10, f[4] + 10
            else:
                x0, y0, x1, y1 = f[1] - f[3] - 10, f[2] - f[3] - 10, f[1] + f[3] + 10, f[2] + f[3] + 10
            cx_, cy_ = ((x0 + x1) / 2, (y0 + y1) / 2)
            lv = self.base_level(cx_, cy_)
            self.flats[fi] = f + (lv,)
            for gx in range(int(x0) // GCH, int(x1) // GCH + 1):
                for gy in range(int(y0) // GCH, int(y1) // GCH + 1):
                    self.flat_idx.setdefault((gx, gy), []).append(self.flats[fi])
        # estructuras con alturas propias (planos.HEIGHTS: patios, adarves, terrazas de un castillo): su suelo es el de la
        # zona llana más lo que diga su capa de alturas
        self.hstructs = []
        self.hstruct_idx = {}
        for (sx, sy, w, h, bp, key), f in zip(self.structs, self.flats):
            if bp in planos.HEIGHTS:
                hs = (sx, sy, w, h, bp, f[-1])
                self.hstructs.append(hs)
                for gx in range((sx - 12) // GCH, (sx + w + 12) // GCH + 1):
                    for gy in range((sy - 12) // GCH, (sy + h + 12) // GCH + 1):
                        self.hstruct_idx.setdefault((gx, gy), []).append(hs)
        # el mundo lineal (zonas.py): las estructuras que caen dentro de una zona cuentan enteras como «dentro», aunque el
        # borde con ruido les muerda una esquina
        self.zcover = {}
        # (las de planos.ZTIGHT ponen ellas su borde, con su roca: cuentan como dentro solo de su borde para adentro, y
        # se sale por las entradas que les dejan las zonas, los caminos y los atajos)
        for (sx, sy, w, h, bp, key) in self.structs:
            if zonas.field(sx + w / 2, sy + h / 2) > 0:
                m = -10 if bp in planos.ZTIGHT else 6
                for gx in range((sx - 8) // GCH, (sx + w + 8) // GCH + 1):
                    for gy in range((sy - 8) // GCH, (sy + h + 8) // GCH + 1):
                        self.zcover.setdefault((gx, gy), []).append((sx - m, sy - m, sx + w + m, sy + h + m))
        self.site_idx = {}
        for st in self.sites:
            self.site_idx.setdefault((st['x'] // GCH, st['y'] // GCH), []).append(st)
        # cofres y mercaderes
        self.chests = {}
        self.merchants = []
        for st in self.sites:
            for (cx, cy) in planos.find(st['plan'], 'C'):
                cid = 1000 + st['id']
                st['chest'] = cid
                self.chests[cid] = ((st['sx'] + cx) * TILE + 16, (st['sy'] + cy) * TILE + 16, st['tier'])
            for (mx, my) in planos.find(st['plan'], 'M'):
                self.merchants.append(((st['sx'] + mx) * TILE + 16, (st['sy'] + my) * TILE + 16, st['tier']))
        for p in PLACES:
            bp = planos.PLANOS[p['plan']]
            for (mx, my) in planos.find(p['plan'], 'M'):       # pueblos con su mercader puesto en el plano
                self.merchants.append(((p['x'] - len(bp[0]) // 2 + mx) * TILE + 16, (p['y'] - len(bp) // 2 + my) * TILE + 16,
                                       BIOMES[REGIONS[self.region(p['x'], p['y'])[0]][2]]['tier']))
            if p['plan'] == 'aldea':
                bp = planos.PLANOS['aldea']
                gx, gy = planos.grace_pos('aldea')
                self.merchants.append(((p['x'] - len(bp[0]) // 2 + gx + 4) * TILE + 16, (p['y'] - len(bp) // 2 + gy + 1) * TILE + 16,
                                       BIOMES[REGIONS[self.region(p['x'], p['y'])[0]][2]]['tier']))
        self.chest_idx = {}
        for cid, (x, y, t) in self.chests.items():
            self.chest_idx.setdefault((int(x // TILE) // GCH, int(y // TILE) // GCH), []).append(cid)

    def zone(self, x, y):
        """Distancia (casillas) al borde de las zonas del mundo lineal: >0 dentro, <0 fuera (con el ruido del borde)."""
        for (x0, y0, x1, y1) in self.zcover.get((int(x) // GCH, int(y) // GCH), ()):
            if x0 <= x < x1 and y0 <= y < y1:
                return 60.0
        return zonas.field(x, y, _znoise)

    @staticmethod
    def _road_end(k):
        if k in PLACE_BY_KEY:
            p = PLACE_BY_KEY[k]
            return p['x'] + p.get('road', (0, 0))[0], p['y'] + p.get('road', (0, 0))[1]
        return anchor(k)

    def _near_line(self, idx, x, y, d):
        for (x1, y1, x2, y2, wdt) in idx.get((int(x) // GCH, int(y) // GCH), ()):
            if _seg_dist2(x, y, x1, y1, x2, y2) < (d + wdt) ** 2:
                return True
        return False

    def _place_sites(self):
        """Coloca los sitios diseñados a mano (DESIGNED_SITES). Cada uno tiene su razón de estar en la historia."""
        for sid, d in enumerate(DESIGNED_SITES):
            cfg = SITES[d['k']]
            bp = planos.PLANOS[cfg['plan']]
            h, w = len(bp), len(bp[0])
            x, y = d['x'], d['y']
            ri = self.region(x, y)[0]
            b = REGIONS[ri][2]
            tier = BIOMES[b]['tier'] + cfg.get('tier', 0)
            self.sites.append(dict(id=sid, k=d['k'], x=x, y=y, sx=x - w // 2, sy=y - h // 2, w=w, h=h, plan=cfg['plan'],
                                   name=d.get('name', cfg['name']), biome=b, region=ri, tier=max(1, min(4, tier)),
                                   story=d.get('story', '')))

    def _index(self, lines, margin):
        idx = {}
        for li, (pts, wdt) in enumerate(lines):
            for i in range(len(pts) - 1):
                (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                m = margin + wdt
                for gx in range(int((min(x1, x2) - m) // GCH), int((max(x1, x2) + m) // GCH) + 1):
                    for gy in range(int((min(y1, y2) - m) // GCH), int((max(y1, y2) + m) // GCH) + 1):
                        idx.setdefault((gx, gy), []).append((x1, y1, x2, y2, wdt))
        return idx

    # ----------------------------------------------------------- campos
    def land(self, x, y):
        """>0 tierra, <0 mar (en casillas aproximadas hasta la costa)."""
        cx, cy = WORLD / 2, WORLD / 2
        dx, dy = (x - cx) / (WORLD / 2), (y - cy) / (WORLD / 2)
        d = (dx ** 4 + dy ** 4) ** 0.25
        a = math.atan2(dy, dx)
        rr = 0.905 + 0.05 * math.sin(a * 3 + 1.3) + 0.035 * math.sin(a * 7 + 0.4) + 0.05 * (fbm(x / SC, y / SC, 900, 7, 2) - 0.5)
        return (rr - d) * WORLD / 2

    def hstruct_at(self, tx, ty, m=0):
        """La estructura con alturas propias que cubre la casilla (tx, ty) (con m casillas de margen), o None."""
        for hs in self.hstruct_idx.get((int(tx) // GCH, int(ty) // GCH), ()):
            if hs[0] - m <= tx < hs[0] + hs[2] + m and hs[1] - m <= ty < hs[1] + hs[3] + m:
                return hs
        return None

    def base_level(self, x, y):
        """Altura (entera) del terreno en (x, y) como la calcula la generación, sin las zonas llanas."""
        m = self.mountain(x, y) * min(1.0, max(0.0, (self.land(x, y) - 6) / 24))
        if self.climate(x, y)[1] > 0.9:
            m *= 0.35
        k = (int(x) // GCH, int(y) // GCH)
        wd, wwid = 1e9, 0
        for (x1, y1, x2, y2, wdt) in self.river_idx.get(k, ()):
            d2 = _seg_dist2(x, y, x1, y1, x2, y2)
            if d2 < wd:
                wd, wwid = d2, wdt
        m -= max(0.0, 1 - (math.sqrt(wd) - wwid) / 12) * 3.2
        rd = 1e9
        for (x1, y1, x2, y2, wdt) in self.road_idx.get(k, ()):
            rd = min(rd, _seg_dist2(x, y, x1, y1, x2, y2))
        if not SOL_R0 - 8 < math.hypot(x - SOL_C[0], y - SOL_C[1]) < SOL_R1 + 220:
            m -= max(0.0, 1 - math.sqrt(rd) / 11) * 1.3
        return max(0, min(MAXL, int(m)))

    def mountain(self, x, y):
        """Altura «en bruto» (en niveles, con decimales) de las cordilleras, los conos, el anillo de Solmeria y las colinas."""
        m = 0.0
        jit = (fbm(x, y, 150, 311, 2) - 0.5) * 140
        for segs, wdt, peak in self.range_segs:
            d = 1e9
            for (x1, y1, x2, y2) in segs:
                d2 = _seg_dist2(x, y, x1, y1, x2, y2)
                if d2 < d:
                    d = d2
            d = math.sqrt(d) + jit
            if d < wdt:
                u = 1 - d / wdt
                m = max(m, peak * (u * u * (3 - 2 * u)))
        for (cx, cy, r, peak, cr) in CONES:
            d = math.hypot(x - cx, y - cy) + jit * 0.5
            if d < r:
                u = 1 - d / r
                v = peak * (0.35 + 0.65 * u)
                if d < cr:
                    v = peak - 1.6          # el cráter
                m = max(m, v)
        # el anillo de Solmeria: por fuera sube poco a poco; por dentro cae a pico
        ds = math.hypot(x - SOL_C[0], y - SOL_C[1])
        mid = (SOL_R0 + SOL_R1) / 2
        if SOL_R0 - 6 < ds < mid:
            m = max(m, 3.4)
        elif mid <= ds < mid + 200:
            u = 1 - (ds - mid) / 200
            m = max(m, 3.4 * u + jit * 0.004)
        # colinas por todas partes (menos dentro del valle de Solmeria)
        if ds > SOL_R0:
            hn = fbm(x, y, 250, 301, 3)
            m = max(m, min(2.3, (hn - 0.56) * 11))
        return m

    def climate(self, x, y):
        """(temperatura, humedad, volcán, maldición, cristal) en la casilla (x, y): mezcla de las regiones cercanas + ruido."""
        # deformación grande: las fronteras del clima serpentean cientos de casillas
        x, y = x + (fbm(x, y, 700, 171, 3) - 0.5) * 620, y + (fbm(x, y, 700, 173, 3) - 0.5) * 620
        acc = [0.0] * 5
        tot = 0.0
        k = -0.5 / (CLIMATE_SIGMA * CLIMATE_SIGMA)
        for i, (cx, cy) in enumerate(self.centers):
            d2 = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            w = math.exp(d2 * k * (3.0 if i == 8 else 1.0)) + 1e-9
            c = REGION_CLIMATE[REGIONS[i][0]]
            for j in range(5):
                acc[j] += c[j] * w
            tot += w
        t, h, v, cr, cy_ = (a / tot for a in acc)
        t += (fbm(x, y, 420, 121, 2) - 0.5) * 0.30
        h += (fbm(x, y, 230, 131, 3) - 0.5) * 0.62
        v += (fbm(x, y, 190, 141, 3) - 0.5) * 0.7
        cr += (fbm(x, y, 180, 151, 3) - 0.5) * 0.7
        cy_ += (fbm(x, y, 170, 161, 3) - 0.5) * 0.7
        t += (fbm(x, y, 200, 181, 3) - 0.5) * 0.25
        return t, h, v, cr, cy_

    def region(self, x, y):
        """Índice de región más cercana y distancia a la frontera (en casillas)."""
        best, b2, bi, bj = 1e18, 1e18, 0, 0
        for i, (cx, cy) in enumerate(self.centers):
            d = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            if i == 8:
                d *= 2.2      # Solmeria ocupa menos
            if d < best:
                b2, bj, best, bi = best, bi, d, i
            elif d < b2:
                b2, bj = d, i
        self.second = bj
        return bi, math.sqrt(b2) - math.sqrt(best)


PLAN = None


def _znoise(x, y):
    return fbm(x, y, 60, 777, 2) * 0.7 + vnoise(x, y, 17, 779) * 0.3


_zd_cache = {}


def _zd_pt(x, y):
    v = _zd_cache.get((x, y))
    if v is None:
        if len(_zd_cache) > 200000:
            _zd_cache.clear()
        v = _zd_cache[(x, y)] = plan().zone(x, y)
    return v


def zone_d(tx, ty):
    """Distancia (casillas) de (tx, ty) al borde de las zonas: >0 dentro (se puede andar), <0 fuera. Igual que la
    generación: interpolada entre los puntos de la rejilla de 8 casillas."""
    tx, ty = int(tx), int(ty)
    x0, y0 = tx - tx % 8, ty - ty % 8
    fx, fy = (tx - x0) / 8, (ty - y0) / 8
    a, b = _zd_pt(x0, y0), _zd_pt(x0 + 8, y0)
    c, d = _zd_pt(x0, y0 + 8), _zd_pt(x0 + 8, y0 + 8)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def road_inside(pts, m=4):
    """El tramo de una polilínea (casillas) que queda dentro de las zonas (el más largo)."""
    return zonas.clip(pts, lambda x, y: zone_d(x, y) > m)


def classify(t, h, v, cr, cy, dith=0.0):
    """Bioma de tierra adentro a partir del clima (dith: un poco de ruido fino para que los bordes no sean rectos)."""
    if v + dith > 0.55:
        return B_VOLCANO
    if cr + dith > 0.55:
        return B_CURSED
    if cy + dith > 0.58:
        return B_CRYSTAL
    if t + dith < 0.27:
        return B_SNOW
    if h + dith < 0.24 and t - dith > 0.58:
        return B_DESERT
    if h + dith > 0.88:
        return B_SWAMP
    if h + dith > 0.61:
        return B_FOREST
    return B_PLAINS


def plan():
    global PLAN
    if PLAN is None:
        PLAN = Plan()
    return PLAN


# =================================================================== generación de un trozo
_base_cache = OrderedDict()   # (gx, gy) -> (tiles, decor, biome, region) compartido entre servidor y cliente del mismo proceso


def _seg_dist2(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    L2 = vx * vx + vy * vy
    if L2 <= 0:
        return (px - x1) ** 2 + (py - y1) ** 2
    t = ((px - x1) * vx + (py - y1) * vy) / L2
    t = 0 if t < 0 else (1 if t > 1 else t)
    qx, qy = x1 + vx * t - px, y1 + vy * t - py
    return qx * qx + qy * qy


_partial = {}                 # (gx, gy) -> generador a medias


def gen_chunk(gx, gy):
    """Devuelve el trozo (lo termina de generar si hace falta)."""
    k = (gx, gy)
    got = _base_cache.get(k)
    if got is not None:
        _base_cache.move_to_end(k)
        return got
    it = _partial.pop(k, None) or _gen_iter(gx, gy)
    for _ in it:
        pass
    return _base_cache[k]


def gen_step(gx, gy):
    """Avanza un poco (~4 filas) la generación de un trozo. Devuelve True si ya está hecho."""
    k = (gx, gy)
    if k in _base_cache:
        return True
    it = _partial.get(k)
    if it is None:
        it = _partial[k] = _gen_iter(gx, gy)
    try:
        next(it)
        return False
    except StopIteration:
        _partial.pop(k, None)
        return True


def prefetch(tx, ty, rad=2):
    """Avanza la generación del trozo pendiente más cercano a la casilla (tx, ty). Devuelve False si no queda nada."""
    gx, gy = int(tx) // GCH, int(ty) // GCH
    for r in range(rad + 1):
        for oy in range(-r, r + 1):
            for ox in range(-r, r + 1):
                if max(abs(ox), abs(oy)) != r:
                    continue
                k = (gx + ox, gy + oy)
                if 0 <= k[0] < NGC and 0 <= k[1] < NGC and k not in _base_cache:
                    gen_step(*k)
                    return True
    return False


def _flat_dist(f, x, y):
    """Distancia (en casillas) de (x, y) al borde de una zona llana; <= 0 dentro."""
    if f[0] == 'r':
        dx = max(f[1] - x, 0, x - f[3])
        dy = max(f[2] - y, 0, y - f[4])
        if dx == 0 and dy == 0:
            return -1.0
        return math.hypot(dx, dy)
    return math.hypot(x - f[1], y - f[2]) - f[3]


# la espesura de fuera de las zonas (2026-12-10, mundo lineal): no se puede pasar (lo cierran los riscos del borde), pero
# tiene que parecer un monte cerrado y no un prado vacío: (decoración, probabilidad), y un árbol gigante cada 4×4 casillas
THICKET = {
    B_PLAINS: [(D_TREE, 0.16), (D_BUSH, 0.16), (D_FERN, 0.08), (D_BOULDER, 0.02), (D_TUFT, 0.12)],
    B_FOREST: [(D_TREE, 0.22), (D_PINE, 0.06), (D_BUSH, 0.16), (D_FERN, 0.12)],
    B_SWAMP: [(D_DEADTREE, 0.16), (D_REEDS, 0.18), (D_BUSH, 0.08)],
    B_CURSED: [(D_DEADTREE, 0.16), (D_TOMB, 0.02), (D_BOULDER, 0.05), (D_ROCK, 0.10)],
    B_SNOW: [(D_SNOWPINE, 0.24), (D_BOULDER, 0.05), (D_ICESPIKE, 0.03)],
    B_DESERT: [(D_BOULDER, 0.10), (D_ROCK, 0.14), (D_CACTUS, 0.04)],
    B_VOLCANO: [(D_OBSIDIAN, 0.07), (D_BOULDER, 0.08), (D_DEADTREE, 0.06)],
    B_CRYSTAL: [(D_CRYSTAL, 0.10), (D_PINE, 0.14), (D_BOULDER, 0.03)],
    B_BEACH: [(D_PALM, 0.06), (D_BOULDER, 0.06), (D_ROCK, 0.08)],
}
GIANT = {B_PLAINS: D_GIANTTREE, B_FOREST: D_GIANTTREE, B_SWAMP: D_DEADTREE}


# junto al borde (las primeras casillas de fuera), un seto cerrado: que se vea que por ahí no se pasa
HEDGE = {
    B_PLAINS: [(D_TREE, 0.34), (D_BUSH, 0.40), (D_FERN, 0.1)],
    B_FOREST: [(D_TREE, 0.30), (D_PINE, 0.14), (D_BUSH, 0.36), (D_FERN, 0.1)],
    B_SWAMP: [(D_DEADTREE, 0.30), (D_REEDS, 0.40), (D_BUSH, 0.16)],
    B_CURSED: [(D_DEADTREE, 0.30), (D_BOULDER, 0.18), (D_ROCK, 0.3)],
    B_SNOW: [(D_SNOWPINE, 0.42), (D_BOULDER, 0.18), (D_ICESPIKE, 0.1)],
    B_DESERT: [(D_BOULDER, 0.34), (D_ROCK, 0.36)],
    B_VOLCANO: [(D_OBSIDIAN, 0.24), (D_BOULDER, 0.3), (D_ROCK, 0.2)],
    B_CRYSTAL: [(D_CRYSTAL, 0.3), (D_PINE, 0.3), (D_BOULDER, 0.12)],
    B_BEACH: [(D_BOULDER, 0.3), (D_ROCK, 0.3), (D_PALM, 0.1)],
}


def _thicket(b, tx, ty, z=-99.0):
    if z > -5:
        rv = _h(tx, ty, 9)
        acc = 0.0
        for d_, p in HEDGE.get(b, HEDGE[B_PLAINS]):
            acc += p
            if rv < acc:
                return d_
        return 0
    g = GIANT.get(b)
    if g is not None:
        cxq, cyq = tx // 4, ty // 4
        if (tx - cxq * 4, ty - cyq * 4) == (1 + int(_h(cxq, cyq, 211) * 2), 1 + int(_h(cxq, cyq, 212) * 2)) and \
                _h(cxq, cyq, 213) < 0.8:
            return g
    rv = _h(tx, ty, 9)
    acc = 0.0
    for d_, p in THICKET.get(b, THICKET[B_PLAINS]):
        acc += p
        if rv < acc:
            return d_
    return 0


def _gen_iter(gx, gy):
    k = (gx, gy)
    P = plan()
    N = GCH
    X0, Y0 = gx * N, gy * N
    tiles = bytearray(N * N)
    decor = bytearray(N * N)
    biome = bytearray(N * N)
    region = bytearray(N * N)
    hgt = bytearray(N * N)
    # campos gruesos cada 8 casillas (se interpolan); con un punto de margen alrededor para el borde (acantilados)
    S = 8
    G = N // S + 3                       # índices -1..N/S+1
    warp = [[(0.0, 0.0)] * G for _ in range(G)]
    landg = [[0.0] * G for _ in range(G)]
    ridge = [[0.0] * G for _ in range(G)]
    grove = [[0.0] * G for _ in range(G)]
    pool = [[0.0] * G for _ in range(G)]
    mnt = [[0.0] * G for _ in range(G)]
    zf = [[0.0] * G for _ in range(G)]
    clim = [[[0.0] * G for _ in range(G)] for _ in range(5)]
    for j in range(G):
        for i in range(G):
            x, y = X0 + (i - 1) * S, Y0 + (j - 1) * S
            warp[j][i] = ((fbm(x, y, 220, 11, 2) - 0.5) * 120, (fbm(x, y, 220, 23, 2) - 0.5) * 120)
            landg[j][i] = P.land(x, y)
            ridge[j][i] = fbm(x, y, 90, 31, 2)
            grove[j][i] = fbm(x, y, 110, 51, 2)
            pool[j][i] = pool_noise(x + warp[j][i][0] * 0.8, y + warp[j][i][1] * 0.8)
            mnt[j][i] = P.mountain(x, y)
            zf[j][i] = P.zone(x, y)
            c = P.climate(x + warp[j][i][0] * 0.5, y + warp[j][i][1] * 0.5)
            for q in range(5):
                clim[q][j][i] = c[q]
    yield
    roads = P.road_idx.get(k, ())
    rivers = P.river_idx.get(k, ())
    lakes = [(c, rr) for c, rr in P.lakes if abs(c[0] - X0 - N / 2) < rr + N + 20 and abs(c[1] - Y0 - N / 2) < rr + N + 20]
    flats = P.flat_idx.get(k, ())
    hsl = P.hstruct_idx.get(k, ())
    scx, scy = SOL_C
    sol_mid = (SOL_R0 + SOL_R1) / 2

    def interp(g, x, y):
        """Interpola un campo grueso en la casilla (x, y) relativa al trozo (de -8 a N+7)."""
        fx, fy = (x + S) / S, (y + S) / S
        i0, j0 = int(fx), int(fy)
        fi, fj = fx - i0, fy - j0
        a, b, c, d = g[j0][i0], g[j0][i0 + 1], g[j0 + 1][i0], g[j0 + 1][i0 + 1]
        return a + (b - a) * fi + (c - a) * fj + (a - b - c + d) * fi * fj

    # ---- primera pasada: altura, caminos y agua del trozo y de su margen (MAXL·FR+1 filas al norte, 1 a los lados y al sur)
    MY = MAXL * FR + 1
    EW, EH = N + 2, N + MY + 1
    lvl = bytearray(EW * EH)
    wet = bytearray(EW * EH)
    rda = [0.0] * (EW * EH)
    wda = [(0.0, 0.0)] * (EW * EH)
    outs = bytearray(EW * EH)            # 1: fuera de las zonas del mundo lineal (el muro)
    zza = [0.0] * (EW * EH)
    for jj in range(EH):
        if jj % 6 == 5:
            yield
        y = jj - MY
        ty = Y0 + y
        for ii in range(EW):
            x = ii - 1
            tx = X0 + x
            e = jj * EW + ii
            land = interp(landg, x, y)
            z = interp(zf, x, y)
            zza[e] = z
            if z < 0:
                # fuera de las zonas: el mar se hace hondo y la tierra sube al nivel más alto, sin ríos ni caminos
                outs[e] = 1
                rda[e], wda[e] = 1e9, (1e9, 0)
                if land < 0:
                    wet[e] = 2
                else:
                    lvl[e] = MAXL
                continue
            rd = 1e9
            for (x1, y1, x2, y2, wdt) in roads:
                d2 = _seg_dist2(tx, ty, x1, y1, x2, y2)
                if d2 < rd:
                    rd = d2
            rd = math.sqrt(rd)
            wd, wwid = 1e9, 0
            for (x1, y1, x2, y2, wdt) in rivers:
                d2 = _seg_dist2(tx, ty, x1, y1, x2, y2)
                if d2 < wd:
                    wd, wwid = d2, wdt
            wd = math.sqrt(wd)
            hsh = _h(tx, ty, 5)
            water = 0
            if land < 0:
                water = 2
            elif wd < wwid + (hsh - 0.5):
                water = 2 if wd < wwid - 1.5 else 1
            lk = 1e9
            for (cx, cy), rr in lakes:
                dd = math.hypot(tx - cx, ty - cy) - rr * (0.85 + 0.3 * interp(ridge, x, y))
                lk = min(lk, dd)
                if dd < 0:
                    water = max(water, 2 if dd < -3 else 1)
            rda[e], wda[e] = rd, (wd, wwid)
            wet[e] = water
            if water:
                continue
            m = interp(mnt, x, y) + (vnoise(tx, ty, 21, 331) - 0.5) * 0.2
            m *= min(1.0, max(0.0, (land - 6) / 24))                   # la costa, llana
            if interp(clim[1], x, y) > 0.9:
                m *= 0.35                                              # la ciénaga, casi llana
            m -= max(0.0, 1 - (wd - wwid) / 12) * 3.2                 # los ríos excavan su valle
            m -= max(0.0, 1 - lk / 10) * 3.2                          # y los lagos el suyo
            sol = SOL_R0 - 8 < math.hypot(tx - scx, ty - scy) < SOL_R1 + 220
            if not sol:
                m -= max(0.0, 1 - rd / 11) * 1.3                       # los caminos buscan los pasos
            if z < zonas.WALL:
                m = min(m, MAXL - 1 + 0.5 * z / zonas.WALL)           # junto al muro, siempre un escalón por debajo
            for f in flats:
                d_ = _flat_dist(f, tx, ty)
                if d_ <= 0:
                    m = f[-1] + 0.5
                    break
                if d_ < 8:
                    u = d_ / 8
                    m = (f[-1] + 0.5) * (1 - u) + m * u
            for (sx_, sy_, w_, h_, bp_, blv) in hsl:
                if sx_ <= tx < sx_ + w_ and sy_ <= ty < sy_ + h_:
                    c_ = planos.HEIGHTS[bp_][ty - sy_][tx - sx_]
                    m = blv + (int(c_) if c_.isdigit() else 0) + 0.5
                    break
            lvl[e] = max(0, min(MAXL, int(m)))

    def L_(x, y):
        return lvl[(y + MY) * EW + x + 1]

    def W_(x, y):
        return wet[(y + MY) * EW + x + 1]

    def O_(x, y):
        return outs[(y + MY) * EW + x + 1]

    def is_face(x, y):
        """¿Cae aquí el acantilado de un escalón que está al norte?"""
        if W_(x, y):
            return 0
        h0 = L_(x, y)
        for kk in range(1, MAXL * FR + 1):
            if y - kk < -MY:
                break
            hk = L_(x, y - kk)
            if (hk - h0) * FR >= kk:
                return hk
        return 0

    # ---- segunda pasada: casillas, bioma, acantilados, escaleras y decoración
    for j in range(N):
        if j % 4 == 3:
            yield
        ty = Y0 + j
        for i in range(N):
            tx = X0 + i
            e = (j + MY) * EW + i + 1
            idx = j * N + i
            w00 = warp[(j + S) // S][(i + S) // S]
            wx, wy = tx + w00[0], ty + w00[1]
            ri, bd = P.region(wx, wy)
            region[idx] = ri
            ds = math.hypot(tx - scx, ty - scy)
            lv = lvl[e]
            hgt[idx] = lv
            land = interp(landg, i, j)
            water = wet[e]
            rd = rda[e]
            wd, wwid = wda[e]
            out = outs[e]
            if land < -30 or (land < 0 and out):
                tiles[idx], biome[idx] = T_DEEP, B_OCEAN
                continue
            if land < 0:
                tiles[idx], biome[idx] = T_SHALLOW, B_BEACH
                continue
            dith = (vnoise(tx, ty, 9, 61) * 0.7 + _h(tx, ty, 63) * 0.3 - 0.5) * 0.09
            if ds < SOL_R0 - 4:
                b = B_PLAINS            # el valle de Solmeria, dentro de su anillo de montañas
            else:
                b = classify(interp(clim[0], i, j) - 0.075 * (1 if out else lv), interp(clim[1], i, j), interp(clim[2], i, j),
                             interp(clim[3], i, j), interp(clim[4], i, j), dith)
            if land < 14 + 8 * interp(ridge, i, j) and b not in (B_SWAMP, B_VOLCANO) and lv == 0:
                b = B_BEACH
            biome[idx] = b
            t = BIOMES[b]['ground']
            hsh = _h(tx, ty, 5)
            road = rd < 1.7 + (hsh - 0.5) * 0.8
            inner_sol = SOL_R0 - 30 < ds < sol_mid + 4        # la cara de dentro del anillo de Solmeria: sin escaleras
            inh = bool(hsl) and any(sx_ - 1 <= tx < sx_ + w_ + 1 and sy_ - 1 <= ty < sy_ + h_ + 1 for (sx_, sy_, w_, h_, bp_, blv) in hsl)
            if inh:
                inner_sol = True                               # un castillo: solo las escaleras de su plano
            # acantilado (al sur de un escalón) o reborde (a los lados y detrás)
            cliff = 0
            top = is_face(i, j)
            # el muro del mundo lineal: riscos cuya parte alta está fuera de las zonas (sin escaleras ni rampas)
            wallc = out or (top and any(O_(i, j - kk) for kk in range(1, MAXL * FR + 1) if j - kk >= -MY))
            if wallc:
                inner_sol = True
            if out and any(not O_(i + ox, j + oy) or L_(i + ox, j + oy) < lv for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                cliff = 1                       # el borde del muro: roca, sin excepciones
            elif top:
                cliff = 1
                if (road or rd < 2.4) and not inh and not wallc:
                    cliff = 2
                elif not inner_sol:
                    col = tx // 23
                    o = int(_h(col, top * 7 + lv, 401) * 20)
                    if o <= tx - col * 23 <= o + 1 and _h(col, top * 7 + lv, 402) < 0.6:
                        cliff = 2                       # sendas de pastores: escalones tallados
            else:
                for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    hn = L_(i + ox, j + oy)
                    if hn < lv and (oy != 1 or W_(i + ox, j + oy)) and not is_face(i + ox, j + oy):
                        cliff = 1
                        if (road or rd < 2.4) and not inh and not wallc:
                            cliff = 2
                        elif not inner_sol:
                            along = ty if ox else tx
                            col = along // 19
                            o = int(_h(col, tx // 64 * 31 + ty // 64 + lv, 403) * 15)
                            if o <= along - col * 19 <= o + 2 and _h(col, lv * 13 + (ox + 2) * 3 + oy, 404) < 0.55:
                                cliff = 2              # una rampa en el reborde
                        break
            if water:
                t = T_DEEP if water == 2 else T_SHALLOW
                if road:
                    t = T_BRIDGE
            elif cliff == 1:
                t = T_CLIFF
            elif cliff == 2:
                t = T_STAIRS
            elif out:
                pass                                        # el muro: suelo de su bioma, cubierto de espesura (abajo)
            elif road:
                t = T_ROAD
            elif rd > 5 and b in POOLS:
                # charcas propias de cada bioma (lava, hielo, agua de ciénaga, oasis); menguan cerca de la costa
                pv = interp(pool, i, j)
                inner, outer, lim = POOLS[b]
                lim -= max(0.0, (90 - land) / 90) * 0.1
                if pv < lim:
                    t = inner if pv < lim - 0.02 else outer
            for (cx, cy, r_, peak, cr) in CONES:
                if math.hypot(tx - cx, ty - cy) < cr - 12 and t not in (T_CLIFF, T_STAIRS):
                    t = T_LAVA                              # el cráter del volcán
            if t == BIOMES[b]['ground'] and b == B_PLAINS and ri == 8:
                # Solmeria: losas doradas alrededor del centro
                if ds < SOL_R0 * 0.45 and (int(tx) // 3 + int(ty) // 3) % 7:
                    t = T_FLOOR
            tiles[idx] = t
            # decoración
            if out and t not in (T_CLIFF, T_DEEP):
                decor[idx] = _thicket(b, tx, ty, zza[e])
                continue
            if t in (T_ROAD, T_BRIDGE, T_DEEP, T_SHALLOW, T_ROCK, T_FLOOR, T_LAVA, T_ICE, T_CLIFF, T_STAIRS) or rd < 4:
                continue
            gv = interp(grove, i, j)
            # árboles gigantes (2026-12-09, el usuario: «menos cantidad de árboles pero más grandes»): uno como mucho por
            # cada cuadro de 6×6 casillas, en su centro más o menos, para que siempre quede paso entre ellos
            if b in (B_FOREST, B_PLAINS, B_SWAMP) and rd > 6 and wd > wwid + 3:
                cxq, cyq = tx // 6, ty // 6
                if (tx - cxq * 6, ty - cyq * 6) == (1 + int(_h(cxq, cyq, 201) * 4), 1 + int(_h(cxq, cyq, 202) * 4)):
                    pg = {B_FOREST: 0.62, B_SWAMP: 0.10, B_PLAINS: 0.0}[b]
                    if b == B_PLAINS and gv > 0.56:
                        pg = min(0.5, (gv - 0.56) * 6)          # arboledas en la pradera
                    if b == B_FOREST and gv < 0.42:
                        pg = 0.15                               # claros dentro del bosque
                    if _h(cxq, cyq, 203) < pg and L_(i, j + 1) == lv and L_(i, min(j + 2, N)) == lv:
                        decor[idx] = D_GIANTTREE if b != B_SWAMP else D_DEADTREE
                        continue
            dec = BIOMES[b].get('decor')
            if b == B_BEACH:
                dec = [(D_PALM, 0.012), (D_ROCK, 0.01), (D_TUFT, 0.02)]
            if lv >= 2 and b in (B_PLAINS, B_FOREST):
                # en lo alto: pinos, peñas, hierba y flores de montaña
                dec = [(D_PINE, 0.03), (D_BOULDER, 0.008), (D_ROCK, 0.03), (D_TUFT, 0.09), (D_FLOWERS, 0.03)]
            if not dec:
                continue
            # el mundo podrido (corrupcion.py): menos flores, huesos, escombros, troncos caídos y carne
            dec = _CO.decor_list(dec, _CO.at(tx, ty), _CO.flesh_near(tx, ty))
            rv = _h(tx, ty, 9)
            dens = 0.7 + 0.6 * interp(ridge, i, j)
            if gv > 0.545:
                dens *= min(1.5, 1 + (gv - 0.545) * 12)
                if b == B_PLAINS and gv > 0.6 and lv < 2:
                    dec = [(D_TREE, 0.03), (D_BUSH, 0.05), (D_FERN, 0.05), (D_FLOWERS, 0.03), (D_TUFT, 0.06)]
            elif gv < 0.4:
                dens *= 0.5
            acc = 0.0
            for d_, p in dec:
                acc += p * dens
                if rv < acc:
                    decor[idx] = d_
                    break
    # estructuras con plano
    for (sx, sy, w, h, bp, key) in P.struct_idx.get(k, ()):
        if sx + w < X0 or sx >= X0 + N or sy + h < Y0 or sy >= Y0 + N:
            continue
        if bp in planos.HEIGHTS:
            keep = {ii: tiles[ii] for ii in range(N * N) if tiles[ii] == T_CLIFF and
                    sx <= X0 + ii % N < sx + w and sy <= Y0 + ii // N < sy + h}
            planos.stamp(bp, sx, sy, X0, Y0, N, tiles, decor, biome)
            for ii in keep:
                # el muro de contención de un patio más alto se queda, salvo que el plano ponga ahí un muro o una escalera
                if tiles[ii] not in (T_WALL, T_STAIRS):
                    tiles[ii], decor[ii] = T_CLIFF, 0
        else:
            planos.stamp(bp, sx, sy, X0, Y0, N, tiles, decor, biome)
    # arenas de jefe a campo abierto que no llevan plano (jefes.ARENAS con clear): sin nada con lo que chocar
    import jefes as _J
    for a in _J.ARENAS.values():
        R = a['r'] / TILE + 1
        if not a.get('clear') or not (X0 - R < a['tx'] < X0 + N + R and Y0 - R < a['ty'] < Y0 + N + R):
            continue
        for ii in range(N * N):
            if decor[ii] in SOLID_DECOR and math.hypot(X0 + ii % N - a['tx'], Y0 + ii // N - a['ty']) < R:
                decor[ii] = 0
    # claros alrededor de las gracias
    for (gx_, gy_) in P.graces:
        cx, cy = gx_ // TILE, gy_ // TILE
        if X0 - 3 <= cx < X0 + N + 3 and Y0 - 3 <= cy < Y0 + N + 3:
            for yy in range(cy - 2, cy + 3):
                for xx in range(cx - 2, cx + 3):
                    if X0 <= xx < X0 + N and Y0 <= yy < Y0 + N:
                        ii = (yy - Y0) * N + xx - X0
                        if tiles[ii] in SOLID_TILES or tiles[ii] in (T_SHALLOW,):
                            tiles[ii] = T_ROAD
                        decor[ii] = 0
    got = (bytes(tiles), bytes(decor), bytes(biome), bytes(region), bytes(hgt))
    _base_cache[k] = got
    if len(_base_cache) > 600:
        _base_cache.popitem(last=False)


# =================================================================== el mapa que usan servidor y cliente
class _Layer:
    """Capa perezosa con la misma interfaz que el bytearray de GameMap (índice plano y * w + x)."""

    def __init__(self, m, li):
        self.m, self.li = m, li
        self.lk = None
        self.lc = None
        self.le = -1

    def __getitem__(self, i):
        y, x = divmod(i, WORLD)
        k = (x >> 6, y >> 6)
        if k != self.lk or self.le != self.m.epoch:
            self.lc = self.m.chunk(*k)[self.li]
            self.lk, self.le = k, self.m.epoch
        return self.lc[((y & 63) << 6) | (x & 63)]

    def __setitem__(self, i, v):
        y, x = divmod(i, WORLD)
        c = self.m.chunk(x >> 6, y >> 6)
        c[self.li][((y & 63) << 6) | (x & 63)] = v
        if self.li == 1:
            self.m.mods[(x, y)] = v

    def __len__(self):
        return WORLD * HWORLD


class BigMap(GameMap):
    big = True

    def __init__(self, mods=None):
        super().__init__(1, 1)
        self.w = self.ih = WORLD
        self.h = HWORLD          # con la franja de las plantas debajo (ih: donde acaba el mundo de arriba)
        self.seed = SEED
        self.mods = dict(mods or {})
        self.over = {}          # casillas cambiadas por la historia (la casa del jugador): (gx, gy) -> [(x, y, casilla, decor)]
        self.chunks = OrderedDict()
        self.max_chunks = 160
        self.epoch = 0
        self.tiles, self.decor, self.biome, self.solid = _Layer(self, 0), _Layer(self, 1), _Layer(self, 2), _Layer(self, 3)
        self.hgt = _Layer(self, 5)          # altura de cada casilla (0..MAXL)
        P = plan()
        self.graces = list(P.graces)
        self.spawn = P.spawn
        self.final_arena = (0, 0)
        self.places = PLACES
        self.sites = P.sites
        self.chests = dict(P.chests)
        self.d_cfg = {'pacts': [], 'nl': 0}

    def chests_near(self, x, y):
        """Cofres en los trozos que rodean al punto (x, y) en píxeles."""
        P = plan()
        gx, gy = int(x // TILE) // GCH, int(y // TILE) // GCH
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                for cid in P.chest_idx.get((gx + ox, gy + oy), ()):
                    yield cid, self.chests[cid]

    def sites_near(self, x, y, r=1):
        """Sitios pequeños en los trozos que rodean al punto (x, y) en píxeles."""
        P = plan()
        gx, gy = int(x // TILE) // GCH, int(y // TILE) // GCH
        for oy in range(-r, r + 1):
            for ox in range(-r, r + 1):
                yield from P.site_idx.get((gx + ox, gy + oy), ())

    # ----------------------------------------------------------- trozos
    def chunk(self, gx, gy):
        k = (gx, gy)
        c = self.chunks.get(k)
        if c is not None:
            self.chunks.move_to_end(k)
            return c
        if 0 <= gx < NGC and NGC <= gy < NGC_H:
            t, d, b, r, hg = _plantas.gen_chunk(gx, gy, GCH)
            X0, Y0 = gx * GCH, gy * GCH
            for (x, y), v in self.mods.items():
                if X0 <= x < X0 + GCH and Y0 <= y < Y0 + GCH:
                    d[(y - Y0) * GCH + x - X0] = v
            for (x, y, tv, dv) in self.over.get(k, ()):
                t[(y - Y0) * GCH + x - X0] = tv
                d[(y - Y0) * GCH + x - X0] = dv
            s = bytearray(GCH * GCH)
            for i in range(GCH * GCH):
                if t[i] in SOLID_TILES or d[i] in SOLID_DECOR:
                    s[i] = 1
            c = [t, d, b, s, r, hg]
        elif not (0 <= gx < NGC and 0 <= gy < NGC):
            c = [bytearray([T_DEEP]) * (GCH * GCH), bytearray(GCH * GCH), bytearray(GCH * GCH), bytearray([1]) * (GCH * GCH),
                 bytearray(GCH * GCH), bytearray(GCH * GCH)]
        else:
            t, d, b, r, hg = gen_chunk(gx, gy)
            t, d, b, r = bytearray(t), bytearray(d), bytearray(b), bytearray(r)
            X0, Y0 = gx * GCH, gy * GCH
            for (x, y), v in self.mods.items():
                if X0 <= x < X0 + GCH and Y0 <= y < Y0 + GCH:
                    d[(y - Y0) * GCH + x - X0] = v
            for (x, y, tv, dv) in self.over.get(k, ()):
                t[(y - Y0) * GCH + x - X0] = tv
                d[(y - Y0) * GCH + x - X0] = dv
            s = bytearray(GCH * GCH)
            for i in range(GCH * GCH):
                if t[i] in SOLID_TILES or d[i] in SOLID_DECOR:
                    s[i] = 1
            c = [t, d, b, s, r, hg]
        self.chunks[k] = c
        if len(self.chunks) > self.max_chunks:
            self.chunks.popitem(last=False)
            self.epoch += 1
        return c

    def has_chunk(self, gx, gy):
        return (gx, gy) in self.chunks

    def tile(self, tx, ty):
        if 0 <= tx < WORLD and 0 <= ty < HWORLD:
            return self.chunk(tx >> 6, ty >> 6)[0][((ty & 63) << 6) | (tx & 63)]
        return T_DEEP

    def is_solid(self, tx, ty):
        if 0 <= tx < WORLD and 0 <= ty < HWORLD:
            return self.chunk(tx >> 6, ty >> 6)[3][((ty & 63) << 6) | (tx & 63)]
        return 1

    def biome_at(self, x, y):
        tx, ty = int(x // TILE), int(y // TILE)
        if 0 <= tx < WORLD and 0 <= ty < HWORLD:
            return self.chunk(tx >> 6, ty >> 6)[2][((ty & 63) << 6) | (tx & 63)]
        return B_OCEAN

    def region_at(self, x, y):
        tx, ty = int(x // TILE), int(y // TILE)
        if 0 <= tx < WORLD and 0 <= ty < HWORLD:
            return self.chunk(tx >> 6, ty >> 6)[4][((ty & 63) << 6) | (tx & 63)]
        return 0

    def floor_at(self, x, y):
        """La planta (interior bajo el mundo, plantas.py) en el punto (x, y) en píxeles, o None."""
        return _plantas.floor_at(x, y) if y >= WORLD * TILE else None

    def region_name(self, x, y):
        tx, ty = x / TILE, y / TILE
        if ty >= WORLD:
            f = _plantas.floor_at(x, y)
            return f['name'] if f else ''
        for p in PLACES:
            bp = planos.PLANOS[p['plan']]
            if abs(tx - p['x']) < len(bp[0]) / 2 + 6 and abs(ty - p['y']) < len(bp) / 2 + 6:
                return p['name']
        z = zonas.zone_at(tx, ty)          # mundo lineal: el nombre de la zona o del paso (zonas.py)
        if self.biome_at(x, y) == B_BEACH:
            return 'Costa de ' + (zonas.ZONE_NAME[z] if z else REGIONS[self.region_at(x, y)][1]).split(' de ')[-1].split(',')[0]
        if z:
            return zonas.ZONE_NAME[z]
        return REGIONS[self.region_at(x, y)][1]

    def rebuild_solid(self):
        pass

    def set_over(self, cells, layer='casa'):
        """Cambia las casillas de una capa de la historia ({(x, y): (casilla, decor)}): 'casa' (casas.py), 'castillo'
        (las puertas abiertas del Castillo Gris)... Devuelve los trozos tocados, que se vuelven a generar (y que el cliente
        tiene que volver a dibujar)."""
        layers = self.__dict__.setdefault('over_layers', {})
        layers[layer] = dict(cells)
        merged = {}
        for ly in sorted(layers):
            merged.update(layers[ly])
        new = {}
        for (x, y), (tv, dv) in merged.items():
            new.setdefault((x >> 6, y >> 6), []).append((x, y, tv, dv))
        touched = set(self.over) | set(new)
        changed = {k for k in touched if sorted(self.over.get(k, ())) != sorted(new.get(k, ()))}
        self.over = new
        for k in changed:
            self.chunks.pop(k, None)
        if changed:
            self.epoch += 1
        return changed

    def set_decor(self, tx, ty, v):
        self.decor[ty * WORLD + tx] = v
        c = self.chunk(tx >> 6, ty >> 6)
        i = ((ty & 63) << 6) | (tx & 63)
        c[3][i] = 1 if (c[0][i] in SOLID_TILES or v in SOLID_DECOR) else 0

    # ----------------------------------------------------------- red
    def to_net(self):
        return {'big': VERSION, 'mods': [[x, y, v] for (x, y), v in self.mods.items()], 'pois': self.pois, 'chests': {},
                'graces': self.graces, 'spawn': self.spawn}

    @staticmethod
    def from_net(d):
        m = BigMap({(x, y): v for x, y, v in d.get('mods', [])})
        m.pois = d.get('pois', [])
        return m

    def in_dungeon(self, x, y):
        return None


# =================================================================== mapa general (para el mapa del juego)
def overview(size=288):
    """Imagen pequeña del mundo entero sacada del plano (sin generar trozos). Devuelve bytes RGB size×size."""
    P = plan()
    k = WORLD / size
    buf = bytearray(size * size * 3)
    for j in range(size):
        for i in range(size):
            x, y = (i + 0.5) * k, (j + 0.5) * k
            land = P.land(x, y)
            if land < -30:
                c = (16, 30, 58)
            elif land < 0:
                c = (40, 80, 120)
            else:
                wx_, wy_ = (fbm(x, y, 220, 11, 2) - 0.5) * 120, (fbm(x, y, 220, 23, 2) - 0.5) * 120
                ds = math.hypot(x - SOL_C[0], y - SOL_C[1])
                b = B_PLAINS if ds < SOL_R1 + 10 else classify(*P.climate(x + wx_ * 0.5, y + wy_ * 0.5))
                if land < 18 and b not in (B_SWAMP, B_VOLCANO):
                    b = B_BEACH
                c = TILE_COLORS[BIOMES[b]['ground']]
                if b == B_FOREST:
                    c = (int(c[0] * 0.85), int(c[1] * 0.85), int(c[2] * 0.85))
                if ds < SOL_R0:
                    c = (186, 166, 110)
                # el relieve: cada nivel, un poco más claro; nieve en lo alto si hace frío
                lv = max(0, min(MAXL, int(P.mountain(x, y) * min(1.0, max(0.0, (land - 6) / 24)))))
                if lv:
                    if lv >= 3 and P.climate(x, y)[0] - 0.075 * lv < 0.3:
                        c = (226, 230, 238)
                    f = 1 + 0.09 * lv
                    c = (min(255, int(c[0] * f + 6 * lv)), min(255, int(c[1] * f + 4 * lv)), min(255, int(c[2] * f + 4 * lv)))
                    lv2 = max(0, min(MAXL, int(P.mountain(x, y - k) * min(1.0, max(0.0, (land - 6) / 24)))))
                    if lv2 != lv:
                        c = (int(c[0] * 0.55), int(c[1] * 0.55), int(c[2] * 0.55))
                c = _CO.rot_color(c, _CO.at(x, y), _CO.zone_cell(x, y))     # el mundo podrido (corrupcion.py)
            buf[(j * size + i) * 3:(j * size + i) * 3 + 3] = bytes(c)
    # agua y caminos encima
    def dot(x, y, c, r=0):
        for oy in range(-r, r + 1):
            for ox in range(-r, r + 1):
                ii, jj = int(x / k) + ox, int(y / k) + oy
                if 0 <= ii < size and 0 <= jj < size:
                    buf[(jj * size + ii) * 3:(jj * size + ii) * 3 + 3] = bytes(c)
    for pts, wdt in P.rivers:
        for a, b in zip(pts, pts[1:]):
            for s_ in range(6):
                dot(a[0] + (b[0] - a[0]) * s_ / 6, a[1] + (b[1] - a[1]) * s_ / 6, (44, 96, 138))
    for (cx, cy), rr in P.lakes:
        for a in range(0, 360, 4):
            for f in (0.3, 0.6, 0.9):
                dot(cx + math.cos(math.radians(a)) * rr * f, cy + math.sin(math.radians(a)) * rr * f, (44, 96, 138))
    for pts in P.roads:
        for a, b in zip(pts, pts[1:]):
            for s_ in range(5):
                dot(a[0] + (b[0] - a[0]) * s_ / 5, a[1] + (b[1] - a[1]) * s_ / 5, (168, 142, 100))
    for p in PLACES:
        dot(p['x'], p['y'], (60, 54, 50), 1)
    return bytes(buf)
