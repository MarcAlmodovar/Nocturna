"""Capturas del escenario vivo en cada bioma y coste por fotograma."""
import os, sys, time, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
w = srv.world; p = w.players[1]; gm = w.gm
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
run(30); p.dropping = False
want = sys.argv[1:] or ['B_PLAINS', 'B_FOREST', 'B_SWAMP', 'B_DESERT', 'B_SNOW', 'B_VOLCANO', 'B_CRYSTAL', 'B_CURSED', 'B_BEACH']
for name in want:
    bid = globals()[name]
    spot = None
    for k in range(200000):
        tx, ty = (k * 7919) % gm.w, (k * 104729) % gm.ih
        if gm.biome[ty * gm.w + tx] == bid and gm.tile(tx, ty) not in (T_DEEP, T_ROCK) and \
                all(gm.biome[min(gm.ih - 1, max(0, ty + oy)) * gm.w + min(gm.w - 1, max(0, tx + ox))] == bid for ox in (-12, 12) for oy in (-8, 8)):
            spot = (tx * TILE + 16, ty * TILE + 16); break
    if not spot:
        print('sin sitio', name); continue
    for e in list(w.ents.values()):
        if not getattr(e, 'boss', False) and math.hypot(e.x - spot[0], e.y - spot[1]) < 900:
            e.hp = 0
    w.tp(p, *spot); g.px, g.py = spot; g.camx, g.camy = spot
    g.flock_cd = 0
    run(120)
    t0 = time.perf_counter(); run(60); ms = (time.perf_counter() - t0) / 60 * 1000
    pygame.image.save(screen, f'{OUT}/A_{name}.png')
    print(f'{name:10s} {ms:5.1f} ms/fotograma  bandadas={len(g.flocks)} nubes={len(g.clouds)} clima={len(g.weather)}')
