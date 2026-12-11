"""Mundo lineal (2026-12-10): desde Brezal, andando, no se sale de las zonas (zonas.py); el prólogo (Espigal) está cerrado.

Relleno por inundación sobre las casillas que se pueden pisar (las que no son sólidas; los árboles cuentan como pisables,
que se pueden talar). Ninguna casilla alcanzada puede estar a más de FUERA casillas por fuera del borde de las zonas.
"""
import os, sys, time
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mundo, zonas
from data import SOLID_TILES

FUERA = 0.01
N = mundo.GCH
_ch = {}


def tile(x, y):
    k = (x // N, y // N)
    c = _ch.get(k)
    if c is None:
        c = _ch[k] = mundo.gen_chunk(*k)[0]
    return c[(y - k[1] * N) * N + x - k[0] * N]


def fill(x0, y0, limit=12_000_000):
    seen = {(x0, y0)}
    q = deque([(x0, y0)])
    worst = (0, None)
    zon = set()
    while q:
        x, y = q.popleft()
        d = mundo.zone_d(x, y)
        if d < worst[0]:
            worst = (d, (x, y))
        z = zonas.zone_at(x, y)
        if z:
            zon.add(z)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) in seen or not (0 <= nx < mundo.WORLD and 0 <= ny < mundo.WORLD):
                continue
            seen.add((nx, ny))
            if tile(nx, ny) in SOLID_TILES or (nx, ny) in SHUT:
                continue
            q.append((nx, ny))
        if len(seen) > limit:
            raise SystemExit(f'demasiado grande: {len(seen)} (¿fuga?) cerca de {x},{y}')
    FILL.append(seen)
    return len(seen), worst, zon


FILL = []
SHUT = set()          # casillas de las cancelas cerradas (atajos.py)


def reach(x, y, r=4, k=0):
    return any((x + dx, y + dy) in FILL[k] for dx in range(-r, r + 1) for dy in range(-r, r + 1))


t = time.time()
bx, by = mundo.anchor('brezal')
n, worst, zon = fill(bx, by + 30)
print('desde Brezal, todo abierto:', n, 'casillas; lo más fuera:', worst, 'zonas:', sorted(zon), round(time.time() - t), 's')
assert worst[0] > -FUERA, worst
for k, *_ in zonas.ZONES:
    if k != 'espigal':
        assert k in zon, k
assert 'espigal' not in zon
# (paso 2) las cancelas de los pasos cierran de verdad: con la del Espinazo cerrada no se llega a la Ciénaga, y con la de
# las Puertas cerrada no se llega a la Necrópolis
import atajos
# (mapa nuevo: es un anillo; la Cancela del Alba, que no se abre hasta el Acto IV, cierra la vuelta por el otro lado)
ALBA = set(atajos.tiles('alba'))
SHUT.update(atajos.tiles('espinazo')); SHUT.update(ALBA)
n_, w_, zon_ = fill(bx, by + 30)
print('con la cancela del Espinazo cerrada:', n_, sorted(zon_))
assert 'cienaga' not in zon_ and 'necropolis' not in zon_ and 'umbrio' in zon_, zon_
SHUT.clear()
SHUT.update(atajos.tiles('necropolis')); SHUT.update(ALBA)
n_, w_, zon_ = fill(bx, by + 30)
print('con la de la Necrópolis cerrada:', n_, sorted(zon_))
assert 'cienaga' in zon_ and 'necropolis' not in zon_, zon_
SHUT.clear()
# (mapa nuevo, 2026-12-11) la mitad este del anillo: con la Puerta de los Peregrinos y la Cancela del Alba cerradas no se
# llega a ninguna zona de los actos III a V, y con la Puerta de Solmeria cerrada no se sube a Solmeria
ESTE = {'desierto', 'volcan', 'cumbres', 'cristal', 'solmeria'}
SHUT.update(atajos.tiles('peregrinos')); SHUT.update(atajos.tiles('alba')); SHUT.update(atajos.tiles('puerta_sol'))
n_, w_, zon_ = fill(bx, by + 30)
print('con las del este cerradas:', n_, sorted(zon_))
assert not (ESTE & zon_), zon_
SHUT.clear()
# cada cancela del este, sola, corta su tramo
for g, antes, despues in (('caravanas', 'desierto', 'volcan'), ('carros', 'volcan', 'cumbres'), ('falda', 'cumbres', 'cristal')):
    SHUT.update(atajos.tiles('peregrinos')); SHUT.update(atajos.tiles('puerta_sol')); SHUT.update(atajos.tiles(g))
    # entrando por el Alba (desde el sur), lo de antes de la cancela en el orden de los actos queda cortado
    n_, w_, zon_ = fill(bx, by + 30)
    print('con', g, 'cerrada (y Peregrinos):', sorted(z for z in zon_ if z in ESTE))
    assert antes not in zon_ and despues in zon_, (g, zon_)
    SHUT.clear()
FILL[1:] = []
# todo lo que está dentro de las zonas se alcanza andando: gracias, lugares, sitios y arenas de jefe
import jefes
from data import TILE
P = mundo.plan()
pts = [('gracia ' + n, g[0] // TILE, g[1] // TILE) for g, n in zip(P.graces, P.grace_names)]
pts += [('lugar ' + q['k'], q['x'] + q.get('road', (0, 0))[0], q['y'] + q.get('road', (0, 0))[1]) for q in mundo.PLACES]
pts += [('sitio ' + q['k'], q['x'], q['y']) for q in P.sites]
pts += [('arena ' + k, a['tx'], a['ty']) for k, a in jefes.ARENAS.items()]
falta = []
for name, x, y in pts:
    if y < mundo.WORLD and mundo.zone_d(x, y) > 0 and zonas.zone_at(x, y) != 'espigal' and not reach(int(x), int(y), 6):
        falta.append((name, x, y))
assert not falta, falta
ex, ey = mundo.anchor('espigal')
n2, worst2, zon2 = fill(ex, ey + 20)
print('desde Espigal:', n2, worst2, sorted(zon2))
assert worst2[0] > -FUERA and zon2 == {'espigal'}, (worst2, zon2)
for k in ('cuartel', 'espigal', 'arena_cosecha', 'salto'):
    assert reach(*mundo.anchor(k), r=8, k=1), k
print('OK t_zonas_fuga')
