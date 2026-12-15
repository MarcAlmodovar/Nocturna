"""Puestos fijos (2026-12-10): enemigos y animales siempre en su sitio; los muertos vuelven solo al descansar o morir."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo
import historia_guardado as hg
from collections import Counter
from data import TILE, ENEMIES
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 18
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)
srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
cl = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world
p = list(w.players.values())[0]
p.inv = 9999


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


def fauna():
    return [e for e in w.ents.values() if e.alive and e.d.get('ai') == 'flee']

import server_puestos as PU


def grupos(k, fauna):
    x0, y0 = mundo.anchor_pt(k, 0, 0)
    cx0, cy0 = int(x0 // 1024), int(y0 // 1024)
    out = []
    for cy in range(cy0 - 8, cy0 + 9):
        for cx in range(cx0 - 8, cx0 + 9):
            out += [g for g in w.pu_cell(cx, cy) if g['fauna'] == fauna]
    return out


def de(g):
    return [e for e in w.ents.values() if e.alive and getattr(e, 'st_key', '').startswith(g['key'] + ':')]


def ir(x, y):
    w.tp(p, x, y)
    for _ in range(30):
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    run(2.2)


# 1) siempre lo mismo en cada celda (también en otro mundo)
G = grupos('brezal', False)
assert len(G) >= 2, len(G)
w.pu_cache.clear()
assert [(g['key'], g['kinds'], round(g['x'])) for g in grupos('brezal', False)] == [(g['key'], g['kinds'], round(g['x'])) for g in G]
print('grupos de enemigos alrededor de Brezal', len(G), G[0]['kinds'])
# 2) aparecen en su sitio
g = max(G, key=lambda g: len(g['kinds']))
ir(g['x'] + 500, g['y'])
es = de(g)
print('grupo', g['key'], [e.kind for e in es])
assert len(es) == len(g['kinds']) and all(math.hypot(e.x - g['x'], e.y - g['y']) < 300 for e in es)
pos0 = sorted((round(e.x), round(e.y)) for e in es)
# 3) mato a uno, me voy lejos y vuelvo: ese sigue muerto, los demás vuelven a su sitio
dead = es[0].st_key
w.kill_ent(es[0], p)
assert dead in w.st_dead
ir(g['x'] + 6000, g['y'])
assert not de(g)
ir(g['x'] + 500, g['y'])
es2 = de(g)
print('al volver', len(es2), 'de', len(g['kinds']))
assert len(es2) == len(g['kinds']) - 1 and dead not in [e.st_key for e in es2]
# 4) (2026-12-10, decisión del usuario) ya no hay animales sueltos en las celdas; y los enemigos, solo dentro de las zonas
assert not grupos('brezal', True)
assert all(mundo.zone_d(q['x'] / TILE, q['y'] / TILE) >= 8 for q in grupos('brezal', False))
# 4b) (mundo lineal, paso 2) todos los grupos colocados a mano tienen sitio, en su zona, lejos de pueblos, gracias y sitios
import grupos as GR, zonas
from collections import Counter
ZK = {'l': 'limhaven', 'u': 'umbrio', 'c': 'cienaga', 'n': 'necropolis', 'd': 'desierto'}
spots = []
for (key, gx, gy, parts, elite, says) in GR.GROUPS:
    for _ in range(40):
        mundo.prefetch(gx, gy, 1)
    at = w.pu_place(gx, gy)
    assert at, ('sin sitio', key, gx, gy)
    z = zonas.zone_at(at[0] / TILE, at[1] / TILE)
    assert z == ZK[key[0]], (key, z)
    assert not w.story_safe(*at), key
    assert all(k in ENEMIES for k, _ in parts), key
    for (k2, x2, y2) in spots:
        assert math.hypot(at[0] - x2, at[1] - y2) > 40 * TILE, ('demasiado juntos', key, k2)
    spots.append((key, at[0], at[1]))
assert len({g[0] for g in GR.GROUPS}) == len(GR.GROUPS)
print('grupos a mano', dict(Counter(ZK[g[0][0]] for g in GR.GROUPS)))
# 5) se guarda: al salir y entrar, siguen muertos
w.story_save()
sv = hg.load()
assert dead in sv.get('muertos', []), sv.get('muertos')
srv2 = Server('t', lan=False, story=SLOT)
assert dead in srv2.world.st_dead
print('guardados', len(sv['muertos']), 'muertos')
# 6) un enemigo no te persigue lejos de su sitio
ir(g['x'] + 500, g['y'])
p.inv = 0; p.hp = p.mhp = 99999
e = de(g)[0]
e.target = p.id
for i in range(int(25 * 30)):
    w.tp(p, g['x'] + 300 + i * 4.0, g['y'])
    cl.frame(1 / 30, [])
    if math.hypot(e.x - g['x'], e.y - g['y']) > PU.LEASH + 250:
        break
print('lejos de su sitio', int(math.hypot(e.x - g['x'], e.y - g['y'])), 'objetivo', e.target)
assert math.hypot(e.x - g['x'], e.y - g['y']) < PU.LEASH + 250
p.inv = 9999
# 7) descansar en una gracia: vuelven todos
gr = min(w.gm.graces, key=lambda q: math.hypot(q[0] - g['x'], q[1] - g['y']))
w.story_rest(p, gr)
assert not w.st_dead
ir(g['x'] + 500, g['y'])
assert len(de(g)) == len(g['kinds'])
# 8) morir también los trae de vuelta
w.kill_ent(de(g)[0], p)
assert w.st_dead
w.revive_player(p, 1.0, True)
assert not w.st_dead
print('t_puestos OK')
