"""El mundo podrido (corrupcion.py, 2026-12-11): a peor por zonas (Brezal, el refugio; Limhaven enferma; el Umbrío
podrido; la Ciénaga y la Necrópolis reventadas), carne donde cayó un Resquicio y en la Catedral, y que el suelo, los
árboles, la luz y los mapas lo dibujan sin romperse."""
import os, sys
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
import corrupcion as CO, mundo, zonas
from data import *


def media(zone, n=400):
    """Lo podrido medio de una zona, en casillas al azar de dentro."""
    import random
    r = random.Random(5)
    vs = []
    for _ in range(40000):
        x, y = r.uniform(0, mundo.WORLD), r.uniform(0, mundo.WORLD)
        if zonas.zone_at(x, y) == zone:
            vs.append(CO.at(x, y))
            if len(vs) >= n:
                break
    assert vs, zone
    return sum(vs) / len(vs)


bx, by = mundo.anchor('brezal')
m = {z: media(z) for z in ('limhaven', 'umbrio', 'cienaga', 'necropolis')}
m['brezal'] = CO.at(bx, by)
print('podrido:', {k: round(v, 2) for k, v in m.items()})
# a peor según avanzas, y Brezal el refugio
assert m['brezal'] < 0.2 < m['limhaven'] < m['umbrio'] < m['cienaga'] < m['necropolis'], m
cx, cy = mundo.anchor('catedral')
assert CO.at(cx, cy) > 0.95
assert CO.bucket(bx, by) == 0 and CO.bucket(cx, cy) == 3
# la luz de cada zona: en la Necrópolis más apagada que en Brezal
g0, g1 = CO.grade((255, 255, 255), bx, by), CO.grade((255, 255, 255), cx, cy)
assert sum(g1) < sum(g0) - 120, (g0, g1)
# el color podrido: más gris y más oscuro
c = CO.rot_color((60, 140, 50), 1.0, 'umbrio')
assert c[1] - c[0] < 40 and sum(c) < 250, c
from server import Server
srv = Server(story=46)
gm = srv.world.gm
# carne: alrededor de la Catedral sí, en Brezal no (se genera con el mundo)
def contar(x0, y0, r):
    n = 0
    for gy in range((y0 - r) // mundo.GCH, (y0 + r) // mundo.GCH + 1):
        for gx in range((x0 - r) // mundo.GCH, (x0 + r) // mundo.GCH + 1):
            n += gm.chunk(gx, gy)[1].count(D_FLESH)
    return n
nc, nb = contar(3300, 860, 90), contar(bx, by, 90)      # (en la Necrópolis, delante de la Catedral: dentro es su plano)
print('carne cerca de la Catedral:', nc, ' en Brezal:', nb)
assert nc > 20 and nb == 0, (nc, nb)
# los mapas: el general y los trozos del minimapa se pintan (y la Necrópolis sale más oscura que Brezal)
ov = mundo.overview(96)
k = mundo.WORLD / 96
def verde(x, y):
    # lo verde (g − (r+b)/2) medio de un cuadro de 5×5 píxeles del mapa general
    t = 0
    for oy in range(-2, 3):
        for ox in range(-2, 3):
            i = ((int(y / k) + oy) * 96 + int(x / k) + ox) * 3
            t += ov[i + 1] - (ov[i] + ov[i + 2]) / 2
    return t / 25
nx, ny = mundo.anchor('explanada_sepulturero')
print('verde en el mapa: Brezal', round(verde(bx, by), 1), ' Necrópolis', round(verde(3020, 930), 1))
assert verde(3020, 930) < verde(bx, by) - 8
# el dibujo: un trozo de la Necrópolis con árboles muertos y uno de Brezal, sin romperse
import gfx
pygame.display.set_mode((64, 64))
tr = gfx.Terrain(gm)
for (x, y) in ((nx, ny), (bx, by), (cx, cy)):
    tr.get(int(x) // CHUNK, int(y) // CHUNK)
print('t_corrupcion OK')
