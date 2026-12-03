"""Fase D (D3): catacumbas con trampas. Pinchos, flechas y llamas hacen daño; cofre al fondo; capturas."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
print('catacumbas:', len(w.gm.catas), '· trampas:', len(w.gm.traps), '· en el cliente:', len(g.gm.traps))
def run(n, god=True):
    for i in range(n):
        if god: p.hp = p.mhp
        g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None
c = w.gm.catas[0]
for e in list(w.ents.values()):
    if not e.boss and math.hypot(e.x - c['x'], e.y - c['y']) < 600: e.alive = False
p.x, p.y = c['door']; g.px, g.py = p.x, p.y
run(30); pygame.image.save(screen, f'{OUT}/K_entrada.png')
# en un pincho durante 3 s
tr = next(t for t in w.gm.traps if t['cata'] == c['id'] and t['k'] == 'pinchos')
p.x, p.y = tr['x'], tr['y']; g.px, g.py = p.x, p.y
hp0 = p.hp; p.iframe = 0
for i in range(90): p.iframe = 0; g.frame(1 / 30, [])
print('pinchos: vida', int(hp0), '→', int(p.hp))
p.hp = p.mhp
# en el pasillo de las flechas
tf = next(t for t in w.gm.traps if t['cata'] == c['id'] and t['k'] == 'flechas')
p.x, p.y = tf['x'] + 160, tf['y']; g.px, g.py = p.x, p.y; hp0 = p.hp
for i in range(90): p.iframe = 0; g.frame(1 / 30, [])
print('flechas: vida', int(hp0), '→', int(p.hp))
p.hp = p.mhp
tl = next(t for t in w.gm.traps if t['cata'] == c['id'] and t['k'] == 'llamas')
p.x, p.y = tl['x'], tl['y'] + 50; g.px, g.py = p.x, p.y; hp0 = p.hp
for i in range(120): p.iframe = 0; g.frame(1 / 30, [])
print('llamas: vida', int(hp0), '→', int(p.hp))
p.hp = p.mhp
p.x, p.y = c['x'], c['y']; g.px, g.py = p.x, p.y; run(20); pygame.image.save(screen, f'{OUT}/K_dentro.png')
cid = next(k for k, v in w.gm.chests.items() if abs(v[0] - c['x']) < 20 and abs(v[1] - (c['y'] - 5 * TILE)) < 20)
print('cofre al fondo:', cid, w.gm.chests[cid][2])
