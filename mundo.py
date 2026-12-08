# -*- coding: utf-8 -*-
"""Modo historia: el mundo grande (H1).

El mundo mide WORLD×WORLD casillas (~15 min a caballo de punta a punta). No se guarda entero: hay un plano
de diseño (regiones, costa, caminos, ríos, lagos, ciudades y Lugares de Gracia) y cada trozo de GCH×GCH casillas
se genera al pedirlo, siempre igual, a partir de ese plano y de ruido determinista. El servidor y el cliente
generan los mismos trozos por su cuenta: por la red solo viajan los cambios (árboles talados, etc.).
"""
import math
import random
from collections import OrderedDict
from data import *
from worldgen import GameMap
import planos

WORLD = 9216            # casillas de lado
GCH = 64                # casillas por trozo de generación
NGC = WORLD // GCH      # trozos por lado (144)
SEED = 20261206         # el mundo de la historia es siempre el mismo
VERSION = 11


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
C = 32  # casillas por celda del plano

# regiones: (clave, nombre, bioma, centro en celdas)
REGIONS = [
    ('limhaven', 'Praderas de Limhaven', B_PLAINS, (82, 206)),
    ('umbrio', 'Bosque Umbrío', B_FOREST, (52, 126)),
    ('cienaga', 'Ciénaga Podrida', B_SWAMP, (92, 56)),
    ('necropolis', 'Necrópolis Maldita', B_CURSED, (162, 44)),
    ('cumbres', 'Cumbres Gélidas', B_SNOW, (230, 62)),
    ('cristal', 'Bosque Cristalino', B_CRYSTAL, (242, 140)),
    ('volcan', 'Fauces del Volcán', B_VOLCANO, (226, 220)),
    ('desierto', 'Desierto de Ceniza Dorada', B_DESERT, (150, 242)),
    ('solmeria', 'Solmeria, la Ciudad Dorada', B_PLAINS, (144, 140)),
]
REGION_BY_KEY = {r[0]: i for i, r in enumerate(REGIONS)}
SOL_C = (144 * C, 140 * C)          # centro de Solmeria en casillas
SOL_R0, SOL_R1 = 23 * C, 26 * C     # anillo de montañas que la rodea

# lugares con nombre (casillas): ciudades, aldeas, castillos... y si tienen plano
PLACES = [
    dict(k='brezal', name='Brezal', x=88 * C, y=212 * C, plan='brezal', grace=True),
    # H4c (castillo.py): la puerta da al sur, al Patio del Heraldo; los caminos llegan a la encrucijada de delante
    dict(k='castillo_gris', name='Castillo Gris', x=104 * C, y=5669, plan='castillo_gris', grace=True, road=(0, 81)),
    dict(k='aldea_desc', name='Aldea de los Descendientes', x=40 * C, y=108 * C, plan='descendientes', grace=True),
    dict(k='ruinas_primeros', name='Ruinas de los Primeros', x=66 * C, y=146 * C, plan='ruina', grace=False),
    dict(k='palafitos', name='Aldea de los Palafitos', x=78 * C, y=66 * C, plan='palafitos', grace=True),
    dict(k='ciudad_hundida', name='Ciudad hundida', x=106 * C, y=40 * C, plan='ruina', grace=False),
    dict(k='catedral', name='Catedral de la Llama Velada', x=168 * C, y=36 * C, plan='castillo', grace=True),
    dict(k='arena_eterna', name='Arena Eterna', x=150 * C, y=236 * C, plan='arena', grace=True),
    dict(k='coliseo', name='Gran Coliseo', x=164 * C, y=250 * C, plan='coliseo', grace=False),
    dict(k='fragua', name='Fragua de los Juramentos', x=218 * C, y=228 * C, plan='fragua', grace=True),
    dict(k='forja', name='Forja de los Juramentos', x=236 * C, y=208 * C, plan='castillo', grace=False),
    dict(k='bastion_norte', name='Bastión del Norte', x=220 * C, y=74 * C, plan='bastion', grace=True),
    dict(k='ciudadela', name='Ciudadela del Invierno', x=244 * C, y=48 * C, plan='castillo', grace=False),
    dict(k='torre_lentes', name='Torre de las Mil Lentes', x=248 * C, y=146 * C, plan='ruina', grace=True),
    dict(k='solmeria', name='Solmeria', x=144 * C, y=136 * C, plan='castillo', grace=True),
    dict(k='puerto', name='Puerto de Limhaven', x=720, y=7525, plan='puerto', grace=True),   # ver pueblos.PUERTO_ORIGIN
    dict(k='puerta_sol', name='Puerta de Solmeria', x=144 * C, y=164 * C, plan='puerta', grace=True),
    # H4f (perrera.py): el pabellón de caza del Rey en el Bosque Umbrío; su puerta, al este, da a un sendero que sale al
    # camino del Castillo Gris a las Ruinas (EXTRA_PATHS). Sin gracia propia en el plano: la de su puerta va en EXTRA_GRACES.
    dict(k='perrera', name='Perrera Real', x=2234, y=4921, plan='perrera', grace=False),
]
PLACE_BY_KEY = {p['k']: p for p in PLACES}


def place_pt(k, dx, dy=None):
    """Píxel (centro de casilla) en el lugar `k`: a (dx, dy) casillas de su centro o, si dx es un carácter, en esa marca de
    su plano (p. ej. '4' = Mirla en Brezal). None si el lugar no existe."""
    pl = PLACE_BY_KEY.get(k)
    if pl is None:
        return None
    if isinstance(dx, str):
        dx, dy = planos.mark_off(pl['plan'], dx)
    return (pl['x'] + dx) * TILE + TILE // 2, (pl['y'] + dy) * TILE + TILE // 2

# gracias que no son de un lugar ni de un camino: (x, y en casillas, nombre)
EXTRA_GRACES = [
    # H4c: la encrucijada ante el Patio del Heraldo, donde se juntan los caminos de Brezal, las Ruinas y Solmeria. Desde
    # aquí se ve el rastrillo del Castillo Gris y, delante, al hombre que lo guarda.
    (104 * C, 5752, 'Encrucijada del Heraldo'),
    # H4e: donde el camino del Castillo Gris entra en el Bosque Umbrío, a la vista del claro del Ciervo de Musgo. Los
    # carreteros de la Cosecha paraban aquí a dar de beber a los caballos antes de meterse en el bosque.
    (2403, 5098, 'Linde del Bosque Umbrío'),
    # H4f: delante de la puerta de la Perrera Real, donde el sendero sale del camino. Aquí paraba el carro de la Cosecha.
    (2264, 4927, 'Puerta de la Perrera Real'),
]

# senderos sueltos (en casillas) que no unen dos lugares y no tienen gracia a media ruta
EXTRA_PATHS = [
    [(2259, 4924), (2270, 4926), (2283, 4924)],          # de la puerta de la Perrera Real al camino de las Ruinas
]

# caminos entre lugares (se trazan con curvas suaves)
ROADS = [('brezal', 'castillo_gris'), ('castillo_gris', 'ruinas_primeros'), ('ruinas_primeros', 'aldea_desc'), ('aldea_desc', 'palafitos'),
         ('palafitos', 'ciudad_hundida'), ('ciudad_hundida', 'catedral'), ('catedral', 'bastion_norte'), ('bastion_norte', 'ciudadela'),
         ('bastion_norte', 'torre_lentes'), ('torre_lentes', 'forja'), ('forja', 'fragua'), ('fragua', 'arena_eterna'),
         ('arena_eterna', 'coliseo'), ('arena_eterna', 'brezal'), ('castillo_gris', 'puerta_sol'), ('puerta_sol', 'solmeria'),
         ('arena_eterna', 'puerta_sol'), ('brezal', 'puerto')]

# ríos: puntos de paso en celdas (de las montañas al mar)
RIVERS = [[(60, 160), (70, 178), (64, 196), (48, 214), (30, 232), (14, 246)],
          [(120, 80), (110, 100), (118, 118), (112, 160), (122, 190), (118, 222), (126, 262), (128, 284)],
          [(200, 100), (214, 120), (232, 160), (258, 176), (280, 182)],
          [(180, 196), (196, 230), (206, 262), (210, 286)]]
LAKES = [((120, 108), 7), ((196, 150), 6), ((62, 88), 5), ((210, 40), 6)]


# Sitios pequeños. Decisión del usuario (2026-12-07): nada genérico; cada sitio se diseña a mano con su historia y su razón de
# estar ahí, región por región (H4, H6–H8), y se añade a DESIGNED_SITES como
#   dict(k='campamento', x=..., y=..., name='Campamento de los desertores de Ulric', story='...')
DESIGNED_SITES = [
    # H3: arenas de los primeros jefes (jefes.ARENAS tiene su centro; aquí se estampa el plano)
    dict(k='arena_cosecha', x=4288, y=4736, name='Plaza de la Cosecha',
         story='Donde la Guardia Gris reúne cada año a los elegidos para la Cosecha. Ulric, el verdugo, los espera.'),
    dict(k='arena_heraldo', x=3328, y=5724, name='Patio del Heraldo',
         story='Explanada ante la Puerta del Castillo Gris. Sir Gaspar la guarda desde que el Rey le encargó encontrarte.'),
    # H4b: Brezal y la Bestia del Molino (molino.py)
    dict(k='arena_molino', x=2858, y=6744, name='Prado del Molino',
         story='El prado al norte del molino de Brezal. Las ovejas ya no pastan aquí: aquí duerme lo que salió del molino.'),
    # H4a: el prólogo (prologo.py)
    dict(k='espigal', x=4288, y=4700, name='Espigal',
         story='Aldea de segadores que cultiva el trigo de Solmeria. En primavera cayó un Resquicio en su pozo; en otoño llegó la Cosecha.'),
    dict(k='salto', x=4288, y=4761, name='Salto del Segador',
         story='Cornisa sobre el torrente donde Ulric tiraba a los que no servían para la Cosecha. El agua baja hasta el río.'),
    dict(k='recodo', x=3772, y=6915, name='Recodo del Náufrago',
         story='Playa de grava donde el río deja lo que se lleva de Solmeria. Un caballero viejo y sin blasón acampa aquí.'),
    dict(k='cuartel', x=4200, y=4612, name='Cuartel de la Guardia Gris',
         story='El cuartel de las afueras de Solmeria donde duerme la tropa de la Cosecha. Aquí te criaste después del orfanato.'),
    # H4e: el claro del Ciervo de Musgo, donde el camino del Castillo Gris entra en el Bosque Umbrío (bosque.py)
    dict(k='claro_ciervo', x=2370, y=5056, name='Claro del Ciervo',
         story='Un claro redondo en la linde del Bosque Umbrío, con piedras de los Primeros cubiertas de musgo. El guardián '
               'del bosque no deja pasar a nadie que huela al Rey.'),
    dict(k='puesto', x=3300, y=6858, name='Puesto del Vado',
         story='Un puesto de la Guardia Gris entre el río y Brezal. Desde la noche de Espigal, en su tablón cuelga tu cara.'),
]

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
    'puesto': dict(name='Puesto del Vado', plan='puesto', w=0, pack=(3, 3), kinds=['espadachin', 'lancero', 'ballestero'], elite=0.0),
}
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
         B_DESERT: (T_SHALLOW, T_GRASS, 0.304), B_CURSED: (T_SHALLOW, T_SWAMP, 0.328)}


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
        self.centers = [(c[0] * C + C / 2, c[1] * C + C / 2) for _, _, _, c in REGIONS]
        # caminos: puntos intermedios desviados para que serpenteen
        self.roads = []
        for a, b in ROADS:
            pa, pb = PLACE_BY_KEY[a], PLACE_BY_KEY[b]
            ax, ay = pa['x'] + pa.get('road', (0, 0))[0], pa['y'] + pa.get('road', (0, 0))[1]
            bx, by = pb['x'] + pb.get('road', (0, 0))[0], pb['y'] + pb.get('road', (0, 0))[1]
            L = math.hypot(bx - ax, by - ay)
            n = max(2, int(L / 700))
            pts = [(ax, ay)]
            nx, ny = -(by - ay) / L, (bx - ax) / L
            for i in range(1, n):
                t = i / n
                off = r.uniform(-1, 1) * min(260, L * 0.12)
                pts.append((ax + (bx - ax) * t + nx * off, ay + (by - ay) * t + ny * off))
            pts.append((bx, by))
            self.roads.append(_catmull(pts, 10))
        for pts in EXTRA_PATHS:
            self.roads.append(_catmull([(float(x), float(y)) for x, y in pts], 6))
        self.rivers = []
        for rv in RIVERS:
            pts = [(x * C + r.uniform(-20, 20), y * C + r.uniform(-20, 20)) for x, y in rv]
            self.rivers.append((_catmull(pts, 12), 3.0 + r.random() * 2.5))
        self.lakes = [((x * C, y * C), rr * C) for (x, y), rr in LAKES]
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
        # gracias a media ruta: llevan el nombre del camino que une los dos lugares
        for (a, b), pts in zip(ROADS, self.roads):
            m = pts[len(pts) // 2]
            self.graces.append((int(m[0]) * TILE + 16 + 3 * TILE, int(m[1]) * TILE + 16))
            self.grace_names.append(f"Camino de {PLACE_BY_KEY[a]['name']} a {PLACE_BY_KEY[b]['name']}")
        # gracias sueltas con su historia (van al final: las de antes no cambian de número en las partidas guardadas)
        for (gx, gy, name) in EXTRA_GRACES:
            self.graces.append((gx * TILE + 16, gy * TILE + 16))
            self.grace_names.append(name)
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
        rr = 0.905 + 0.05 * math.sin(a * 3 + 1.3) + 0.035 * math.sin(a * 7 + 0.4) + 0.05 * (fbm(x, y, 900, 7, 2) - 0.5)
        return (rr - d) * WORLD / 2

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


def _gen_iter(gx, gy):
    k = (gx, gy)
    P = plan()
    N = GCH
    X0, Y0 = gx * N, gy * N
    tiles = bytearray(N * N)
    decor = bytearray(N * N)
    biome = bytearray(N * N)
    region = bytearray(N * N)
    # campos gruesos cada 8 casillas (se interpolan)
    S = 8
    G = N // S + 1
    warp = [[(0.0, 0.0)] * G for _ in range(G)]
    landg = [[0.0] * G for _ in range(G)]
    ridge = [[0.0] * G for _ in range(G)]
    elev = [[0.0] * G for _ in range(G)]
    grove = [[0.0] * G for _ in range(G)]
    mass = [[0.0] * G for _ in range(G)]
    pool = [[0.0] * G for _ in range(G)]
    for j in range(G):
        for i in range(G):
            x, y = X0 + i * S, Y0 + j * S
            warp[j][i] = ((fbm(x, y, 220, 11, 2) - 0.5) * 120, (fbm(x, y, 220, 23, 2) - 0.5) * 120)
            landg[j][i] = P.land(x, y)
            ridge[j][i] = fbm(x, y, 90, 31, 2)
            elev[j][i] = fbm(x, y, 260, 41, 2)
            grove[j][i] = fbm(x, y, 110, 51, 2)
            mass[j][i] = fbm(x, y, 170, 71, 3)
            pool[j][i] = pool_noise(x + warp[j][i][0] * 0.8, y + warp[j][i][1] * 0.8)
    yield
    roads = P.road_idx.get(k, ())
    rivers = P.river_idx.get(k, ())
    lakes = [(c, rr) for c, rr in P.lakes if abs(c[0] - X0 - N / 2) < rr + N and abs(c[1] - Y0 - N / 2) < rr + N]
    scx, scy = SOL_C
    for j in range(N):
        if j % 4 == 3:
            yield
        jy = j / S
        j0 = int(jy)
        fj = jy - j0
        ty = Y0 + j
        for i in range(N):
            ix = i / S
            i0 = int(ix)
            fi = ix - i0
            tx = X0 + i

            def L(g):
                a, b, c, d = g[j0][i0], g[j0][i0 + 1], g[j0 + 1][i0], g[j0 + 1][i0 + 1]
                return a + (b - a) * fi + (c - a) * fj + (a - b - c + d) * fi * fj
            w00, w10, w01, w11 = warp[j0][i0], warp[j0][i0 + 1], warp[j0 + 1][i0], warp[j0 + 1][i0 + 1]
            wx = tx + w00[0] + (w10[0] - w00[0]) * fi + (w01[0] - w00[0]) * fj
            wy = ty + w00[1] + (w10[1] - w00[1]) * fi + (w01[1] - w00[1]) * fj
            ri, bd = P.region(wx, wy)
            b = REGIONS[ri][2]
            # transición suave: cerca de la frontera aparecen manchas del bioma vecino
            if bd < 70:
                rj = P.second
                if rj != 8 and ri != 8 and vnoise(tx, ty, 9, 61) * 0.7 + _h(tx, ty, 63) * 0.3 < 0.5 * (1 - bd / 70):
                    b = REGIONS[rj][2]
            land = L(landg)
            idx = j * N + i
            region[idx] = ri
            # mar y costa
            if land < -30:
                tiles[idx], biome[idx] = T_DEEP, B_OCEAN
                continue
            if land < 0:
                tiles[idx], biome[idx] = T_SHALLOW, B_BEACH
                continue
            hsh = _h(tx, ty, 5)
            if land < 14 + 8 * L(ridge) and b not in (B_SWAMP, B_VOLCANO):
                b = B_BEACH
            biome[idx] = b
            t = BIOMES[b]['ground']
            # caminos
            rd = 1e9
            for (x1, y1, x2, y2, wdt) in roads:
                d2 = _seg_dist2(tx, ty, x1, y1, x2, y2)
                if d2 < rd:
                    rd = d2
            rd = math.sqrt(rd)
            # ríos y lagos
            wd, wwid = 1e9, 0
            for (x1, y1, x2, y2, wdt) in rivers:
                d2 = _seg_dist2(tx, ty, x1, y1, x2, y2)
                if d2 < wd:
                    wd, wwid = d2, wdt
            wd = math.sqrt(wd)
            water = 0
            if wd < wwid + (hsh - 0.5):
                water = 2 if wd < wwid - 1.5 else 1
            for (cx, cy), rr in lakes:
                dd = math.hypot(tx - cx, ty - cy) - rr * (0.85 + 0.3 * L(ridge))
                if dd < 0:
                    water = max(water, 2 if dd < -3 else 1)
            road = rd < 1.7 + (hsh - 0.5) * 0.8
            # anillo de montañas de Solmeria (con la puerta al sur)
            ds = math.hypot(tx - scx, ty - scy)
            rock = False
            if SOL_R0 < ds < SOL_R1 + 30 * L(ridge) and not rd < 7:
                rock = True
            # macizos rocosos sueltos
            elif ri != 8 and b not in (B_SWAMP,) and land > 60 and rd > 8 and wd > wwid + 3 and ds > SOL_R1 + 60 and L(mass) > 0.72:
                rock = True
            # montañas en las fronteras entre regiones
            elif ri != 8 and bd < 34 + 40 * L(ridge) and L(ridge) > 0.52 and rd > 9 and wd > wwid + 3 and land > 40:
                rock = True
            # mesetas: bordes de nivel con roca (con huecos para subir)
            elif b in (B_PLAINS, B_DESERT, B_SNOW, B_VOLCANO) and rd > 6 and wd > wwid + 4 and land > 30 and ds > SOL_R1 + 60 and \
                    _rim(L(elev)) and vnoise(tx, ty, 26, 77) < 0.7:
                rock = True
            if water:
                t = T_DEEP if water == 2 else T_SHALLOW
                if road:
                    t = T_BRIDGE
            elif rock:
                t = T_ROCK
            elif road:
                t = T_ROAD
            elif rd > 5 and b != B_BEACH and REGIONS[ri][2] in POOLS:
                # charcas propias de cada bioma (lava, hielo, agua de ciénaga, oasis); menguan cerca de la frontera
                pv = L(pool)
                inner, outer, lim = POOLS[REGIONS[ri][2]]
                lim -= max(0.0, (60 - bd) / 60) * 0.1 + max(0.0, (90 - land) / 90) * 0.1
                if pv < lim:
                    t = inner if pv < lim - 0.02 else outer
                    b = biome[idx] = REGIONS[ri][2]
            if t == BIOMES[b]['ground'] and b == B_PLAINS and ri == 8:
                # Solmeria: losas doradas alrededor del centro
                if ds < SOL_R0 * 0.45 and (int(tx) // 3 + int(ty) // 3) % 7:
                    t = T_FLOOR
            tiles[idx] = t
            # decoración
            if t in (T_ROAD, T_BRIDGE, T_DEEP, T_SHALLOW, T_ROCK, T_FLOOR, T_LAVA, T_ICE) or rd < 4:
                continue
            dec = BIOMES[b].get('decor')
            if b == B_BEACH:
                dec = [(D_PALM, 0.012), (D_ROCK, 0.01), (D_TUFT, 0.02)]
            if not dec:
                continue
            rv = _h(tx, ty, 9)
            dens = 0.6 + 0.8 * L(ridge)
            gv = L(grove)
            if gv > 0.545:
                dens *= min(2.4, 1 + (gv - 0.545) * 30)
                if b == B_PLAINS:
                    dec = BIOMES[B_FOREST]['decor'] if gv > 0.6 else [(D_TREE, 0.05), (D_BUSH, 0.04), (D_FLOWERS, 0.03)]
            elif gv < 0.4:
                dens *= 0.4
            mv = L(mass)
            if 0.685 < mv <= 0.72 and rv < 0.08 and ri != 8:
                decor[idx] = D_BOULDER if rv < 0.03 else D_ROCK
                continue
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
        planos.stamp(bp, sx, sy, X0, Y0, N, tiles, decor, biome)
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
    got = (bytes(tiles), bytes(decor), bytes(biome), bytes(region))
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
        return WORLD * WORLD


class BigMap(GameMap):
    big = True

    def __init__(self, mods=None):
        super().__init__(1, 1)
        self.w = self.h = self.ih = WORLD
        self.seed = SEED
        self.mods = dict(mods or {})
        self.over = {}          # casillas cambiadas por la historia (la casa del jugador): (gx, gy) -> [(x, y, casilla, decor)]
        self.chunks = OrderedDict()
        self.max_chunks = 160
        self.epoch = 0
        self.tiles, self.decor, self.biome, self.solid = _Layer(self, 0), _Layer(self, 1), _Layer(self, 2), _Layer(self, 3)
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
        if not (0 <= gx < NGC and 0 <= gy < NGC):
            c = [bytearray([T_DEEP]) * (GCH * GCH), bytearray(GCH * GCH), bytearray(GCH * GCH), bytearray([1]) * (GCH * GCH), bytearray(GCH * GCH)]
        else:
            t, d, b, r = gen_chunk(gx, gy)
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
            c = [t, d, b, s, r]
        self.chunks[k] = c
        if len(self.chunks) > self.max_chunks:
            self.chunks.popitem(last=False)
            self.epoch += 1
        return c

    def has_chunk(self, gx, gy):
        return (gx, gy) in self.chunks

    def tile(self, tx, ty):
        if 0 <= tx < WORLD and 0 <= ty < WORLD:
            return self.chunk(tx >> 6, ty >> 6)[0][((ty & 63) << 6) | (tx & 63)]
        return T_DEEP

    def is_solid(self, tx, ty):
        if 0 <= tx < WORLD and 0 <= ty < WORLD:
            return self.chunk(tx >> 6, ty >> 6)[3][((ty & 63) << 6) | (tx & 63)]
        return 1

    def biome_at(self, x, y):
        tx, ty = int(x // TILE), int(y // TILE)
        if 0 <= tx < WORLD and 0 <= ty < WORLD:
            return self.chunk(tx >> 6, ty >> 6)[2][((ty & 63) << 6) | (tx & 63)]
        return B_OCEAN

    def region_at(self, x, y):
        tx, ty = int(x // TILE), int(y // TILE)
        if 0 <= tx < WORLD and 0 <= ty < WORLD:
            return self.chunk(tx >> 6, ty >> 6)[4][((ty & 63) << 6) | (tx & 63)]
        return 0

    def region_name(self, x, y):
        tx, ty = x / TILE, y / TILE
        for p in PLACES:
            bp = planos.PLANOS[p['plan']]
            if abs(tx - p['x']) < len(bp[0]) / 2 + 6 and abs(ty - p['y']) < len(bp) / 2 + 6:
                return p['name']
        if self.biome_at(x, y) == B_BEACH:
            return 'Costa de ' + REGIONS[self.region_at(x, y)][1].split(' de ')[-1].split(',')[0]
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
                ri, bd = P.region(x + (fbm(x, y, 220, 11, 2) - 0.5) * 120, y + (fbm(x, y, 220, 23, 2) - 0.5) * 120)
                b = REGIONS[ri][2]
                if land < 18 and b not in (B_SWAMP, B_VOLCANO):
                    b = B_BEACH
                c = TILE_COLORS[BIOMES[b]['ground']]
                ds = math.hypot(x - SOL_C[0], y - SOL_C[1])
                if SOL_R0 < ds < SOL_R1 + 12:
                    c = TILE_COLORS[T_ROCK]
                elif ri != 8 and bd < 40 and fbm(x, y, 90, 31, 2) > 0.52:
                    c = (110, 104, 98)
                elif ri == 8:
                    c = (186, 166, 110)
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
