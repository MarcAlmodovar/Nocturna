"""Fase D (D5): herrera. Fundir, reforjar e infundir elemento; capturas de la fragua y del panel."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import random
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def shot(n): pygame.image.save(screen, f'{OUT}/H_{n}.png')
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None
print('herreras:', len(w.smiths))
sm = w.smiths[0]
p.x, p.y = sm['x'] + 40, sm['y'] + 30
for e in list(w.ents.values()):
    if not e.boss and math.hypot(e.x - p.x, e.y - p.y) < 1200: e.alive = False
run(40); shot('fragua')
rnd = random.Random(3)
p.weapons = [make_weapon(rnd, 2, 'espada'), make_weapon(rnd, 2, 'espada'), make_weapon(rnd, 1, 'hacha')]
p.runes = 20000
w.interact(p); run(10)
print('panel abierto:', bool(g.smith), 'costes', g.smith and g.smith['c'])
_c = (W // 2, H // 2); pygame.mouse.get_pos = lambda: _c
run(3); shot('panel')
d0 = max(p.weapons[0]['d'], p.weapons[1]['d'])
w.d_smith_action(p, ['smith', sm['id'], 'fuse', 0, 1])
print('fundida:', p.weapons[0]['n'], RARITY_NAMES[p.weapons[0]['r']], p.weapons[0]['d'], '>=', d0, '· ranura 2:', p.weapons[1])
a0 = list(p.weapons[2]['a'])
w.d_smith_action(p, ['smith', sm['id'], 'reforge', 2])
print('reforjada:', a0, '->', p.weapons[2]['a'])
w.d_smith_action(p, ['smith', sm['id'], 'infuse', 2, 'rayo'])
w.d_smith_action(p, ['smith', sm['id'], 'infuse', 2, 'fuego'])
print('infundida:', p.weapons[2]['n'], p.weapons[2]['e'])
run(10); shot('panel_despues')
# clic real con el ratón sobre el botón de infundir
g.smith['sel'] = 2; run(2)
act = [r for r, a in g.smith_rects if a != 'close' and a[0] == 'infuse' and a[2] == 'hielo']
g.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pygame.Rect(act[0]).center)); run(6)
print('clic hielo:', p.weapons[2]['e'], p.weapons[2]['n'])
g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode='', scancode=0)); run(2)
print('cerrado:', g.smith is None)
