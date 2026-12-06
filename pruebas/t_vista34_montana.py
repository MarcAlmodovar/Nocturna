"""H0: captura junto a una montaña (acantilados). Guarda V_montana.png."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'cazadora'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]; gm = w.gm
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
run(200); p.dropping = False
for k in range(400000):
    tx, ty = (k * 7919) % gm.w, (k * 104729) % gm.ih
    if gm.tile(tx, ty) == T_ROCK and gm.tile(tx, ty + 3) not in SOLID_TILES and sum(gm.tile(tx + o, ty - 2) == T_ROCK for o in range(-6, 7)) > 10 and sum(gm.tile(tx + o, ty + 4) != T_ROCK for o in range(-6, 7)) > 10:
        spot = (tx * TILE + 16, ty * TILE + 16 + 5 * TILE); break
for e in list(w.ents.values()):
    if not e.boss and math.hypot(e.x - spot[0], e.y - spot[1]) < 900: e.hp = 0
w.tp(p, *spot); g.px, g.py = spot; g.camx, g.camy = spot
run(60)
pygame.image.save(screen, '/tmp/nocturna_pruebas/capturas/V_montana.png')
