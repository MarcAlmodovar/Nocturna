"""Montañas (2026-12-09): caminos transitables, gracias y arenas en llano, se sube por las escaleras y el acantilado no se cruza."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, armas_historia as AH, mundo
import historia_guardado as hg
from data import ENEMIES, WEAPON_CATS, make_weapon
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 12
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)


def conectar():
    srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
    conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
    for _ in range(10): srv.update(0.02)
    msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
    return srv, GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])


srv, g = conectar()
w = srv.world; p = list(w.players.values())[0]


def run(n):
    for _ in range(n):
        g.frame(1 / 30, [])


def shot(name):
    run(1); pygame.image.save(screen, f'{OUT}/{name}.png')




def key(k):
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)])
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYUP, key=k, mod=0, unicode='', scancode=0)])


import collections
import castillo as CG
import jefes as J
from data import TILE


import misiones as MS
from data import T_CLIFF, T_STAIRS, TILE, SOLID_TILES
import jefes as J
held = set()


class Keys:
    def __getitem__(self, k):
        return k in held


pygame.key.get_pressed = lambda: Keys()
run(30); g.cine = None; g.banners = []; g.pr_dlg = []
gm = w.gm
P = mundo.plan()
# --- los caminos se pueden recorrer enteros (cruzan los escalones por escaleras)
bad = []
for (a, b, main), pts in zip(P.road_info, P.roads):
    for q0, q1 in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(q1[0] - q0[0], q1[1] - q0[1])))
        for s_ in range(n):
            x = q0[0] + (q1[0] - q0[0]) * s_ / n
            y = q0[1] + (q1[1] - q0[1]) * s_ / n
            tx, ty = int(round(x)), int(round(y))
            if any(sx - 3 <= tx < sx + w_ + 3 and sy - 3 <= ty < sy + h_ + 3 for (sx, sy, w_, h_, bp, key) in P.structs):
                continue                  # dentro de un plano: el pueblo tiene sus calles, puentes y pasarelas
            if mundo.zone_d(tx, ty) < __import__("zonas").WALL:
                continue                  # (mundo lineal, 2026-12-10) el tramo fuera de las zonas (o contra su muro) no se recorre
            if all(gm.is_solid(tx + ox, ty + oy) for ox in (-1, 0, 1) for oy in (-1, 0, 1)):
                bad.append((a, b, tx, ty, gm.tile(tx, ty)))
print('caminos', len(P.roads), 'cortados', len(bad), bad[:6])
assert not bad, bad[:6]
# --- gracias y arenas, en llano
for (gx, gy), name in zip(P.graces, P.grace_names):
    assert not gm.is_solid(int(gx // TILE), int(gy // TILE)), name
for k, a in J.ARENAS.items():
    lv0 = gm.hgt[a['ty'] * gm.w + a['tx']]
    rr = int(a['r'] / TILE) - 2
    if a.get('box'):              # arena con su caja (la nave de la Catedral): lo que se pisa dentro, en llano
        x0, y0, x1, y1 = [int(v // TILE) for v in a['box']]
        odd = [(x, y) for y in range(y0, y1) for x in range(x0, x1)
               if not gm.is_solid(x, y) and (gm.tile(x, y) == T_STAIRS or gm.hgt[y * gm.w + x] != lv0)]
    else:
        odd = [(x, y) for y in range(a['ty'] - rr, a['ty'] + rr + 1) for x in range(a['tx'] - rr, a['tx'] + rr + 1)
               if (x - a['tx']) ** 2 + (y - a['ty']) ** 2 <= rr * rr and (gm.tile(x, y) in (T_CLIFF, T_STAIRS) or gm.hgt[y * gm.w + x] != lv0)]
    assert not odd, (k, odd[:5])
print('gracias y arenas en llano')
# --- subir por unas escaleras y chocar con un acantilado
ox_, oy_ = 1000, 2100           # (mundo lineal) el Paso del Espinazo, entre riscos
stair = cliff = None
for gy in range(oy_ // 64 - 2, oy_ // 64 + 3):
    for gx in range(ox_ // 64 - 2, ox_ // 64 + 3):
        for j in range(64):
            for i in range(64):
                x, y = gx * 64 + i, gy * 64 + j
                if stair is None and gm.tile(x, y) == T_STAIRS and gm.tile(x - 1, y) == T_STAIRS \
                        and gm.tile(x, y + 1) not in (T_STAIRS, T_CLIFF) and not gm.is_solid(x, y + 1) and not gm.is_solid(x, y + 2):
                    top = y
                    while gm.tile(x, top - 1) == T_STAIRS:
                        top -= 1
                    if top < y and not gm.is_solid(x, top - 1) and not gm.is_solid(x, top - 2) and \
                            gm.hgt[(top - 1) * gm.w + x] > gm.hgt[(y + 1) * gm.w + x]:
                        stair = (x, y, top)
                if cliff is None and all(gm.tile(x + d, y) == T_CLIFF for d in range(-3, 4)) and \
                        not any(gm.is_solid(x + d, y + 1) for d in range(-1, 2)) and gm.hgt[(y - 1) * gm.w + x] == gm.hgt[y * gm.w + x] - 0 and \
                        gm.tile(x, y + 1) not in (T_CLIFF, T_STAIRS):
                    cliff = (x, y)
assert stair and cliff, (stair, cliff)
x, y, top = stair
lv0 = gm.hgt[(y + 1) * gm.w + x]
w.tp(p, x * TILE + 16, (y + 2) * TILE + 16); run(10)
shot('M_escalera_abajo')
held.add(pygame.K_w); run(90); held.clear(); run(5)
lv1 = gm.hgt[int(p.y // TILE) * gm.w + int(p.x // TILE)]
print('escaleras', stair, 'nivel', lv0, '->', lv1)
shot('M_escalera_arriba')
assert lv1 > lv0 and p.y < top * TILE, 'no se sube por las escaleras'
cx, cy = cliff
w.tp(p, cx * TILE + 16, (cy + 1) * TILE + 20); run(10)
y0 = p.y
held.add(pygame.K_w); run(60); held.clear(); run(5)
print('acantilado', cliff, 'y', round(y0), '->', round(p.y))
assert p.y > cy * TILE + TILE - 4, 'se ha atravesado el acantilado'
print('t_montanas OK')
