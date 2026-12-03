"""Fase D (cliente): capturas de élites con rasgos, barra de postura, guardia rota y golpe crítico."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
from contenido_d import AFFIXES
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def shot(n): pygame.image.save(screen, f'{OUT}/D_{n}.png')
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None
for e in list(w.ents.values()):
    if not e.boss and math.hypot(e.x - p.x, e.y - p.y) < 1400: e.hp = 0; e.alive = False
run(5)
only = sys.argv[1:]
if not only or 'elites' in only:
    combos = [['veloz', 'vampirico'], ['gigante', 'escarcha'], ['ardiente', 'explosivo', 'espinoso']]
    for i, c in enumerate(combos):
        x = w.spawn_enemy(['capitan', 'yeti', 'bandido'][i], p.x - 180 + i * 180, p.y - 120, 3)
        w.d_make_elite(x, 1); x.affixes = c; x.acode = ''.join(AFFIXES[a][0] for a in c)
        if 'gigante' in c: x.r = int(x.r * 1.35)
        if 'escarcha' in c: x.shmax = x.shield = x.mhp * 0.35
        x.active = True
    pygame.mouse.get_pos = lambda: (W // 2, H // 2 - 200)
    run(10); w.hurt_ent(list(w.ents.values())[-1], 20, '', p); run(4); shot('elites')
if not only or 'guardia' in only:
    e = w.spawn_enemy('capitan', p.x + 90, p.y, 3); e.active = True
    for i in range(30):
        w.hurt_ent(e, e.mhp * 0.05, '', p); run(2)
        if getattr(e, 'broken', 0) > w.time: break
    run(3); shot('guardia_rota')
    w.hurt_ent(e, 15, '', p); run(3); shot('golpe_critico')
print('ok')
