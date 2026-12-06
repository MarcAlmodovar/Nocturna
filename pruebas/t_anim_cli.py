"""Capturas de animaciones: andar con huellas (nieve/arena), golpes, críticos y muertes."""
import os, sys, math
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
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': sys.argv[1] if len(sys.argv) > 1 else 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]; gm = w.gm
held = set()
class Keys:
    def __getitem__(self, k): return k in held
real = pygame.key.get_pressed
pygame.key.get_pressed = lambda: Keys()
def run(n, lmb=False):
    for i in range(n):
        p.hp = p.mhp; g.lmb = lmb; g.frame(1 / 30, [])
run(150); p.dropping = False
for tile, name in ((T_SNOW, 'nieve'), (T_DESERT, 'arena')):
    spot = None
    for k in range(300000):
        tx, ty = (k * 7919) % gm.w, (k * 104729) % gm.ih
        if all(gm.tile(tx + ox, ty + oy) == tile for ox in range(-5, 6, 2) for oy in range(-3, 4, 3)):
            spot = (tx * TILE + 16, ty * TILE + 16); break
    if spot is None:
        print('sin zona de', name, 'en esta isla (se omite)')
        continue
    for e in list(w.ents.values()):
        if not getattr(e, 'boss', False) and math.hypot(e.x - spot[0], e.y - spot[1]) < 1600:
            e.hp = 0
    run(5)
    w.tp(p, *spot); g.px, g.py = spot; g.camx, g.camy = spot
    g.land_t = 0; run(40)
    held.add(pygame.K_d); run(25); held.discard(pygame.K_d); held.add(pygame.K_s); run(12); held.clear()
    held.add(pygame.K_a); run(6); held.clear()
    pygame.image.save(screen, f'{OUT}/N_andar_{name}.png')
    z = pygame.transform.scale(screen.subsurface((W // 2 - 160, H // 2 - 90, 320, 180)), (640, 360))
    pygame.image.save(z, f'{OUT}/N_zoom_{name}.png')
# combate
for i in range(5):
    w.spawn_enemy(['lobo', 'esqueleto', 'bandido', 'lobo', 'esqueleto'][i] if 'esqueleto' in ENEMIES else 'lobo', p.x + 60 + i * 12, p.y - 30 + i * 18, 1)
for e in w.ents.values():
    if math.hypot(e.x - p.x, e.y - p.y) < 200:
        e.hp = min(e.hp, 30)
g.mx = W / 2 + 80
pygame.mouse.get_pos = lambda: (W // 2 + 80, H // 2)
shots = 0
for i in range(70):
    p.hp = p.mhp; g.lmb = True; g.frame(1 / 30, [])
    if g.impacts and shots < 2 and i > 4:
        pygame.image.save(screen, f'{OUT}/N_golpe{shots}.png'); shots += 1
    if g.corpses and i % 6 == 0:
        pygame.image.save(screen, f'{OUT}/N_muerte{i}.png')
g.lmb = False; run(20)
pygame.image.save(screen, f'{OUT}/N_manchas.png')
print('ok', len(g.stains), 'manchas', len(g.prints), 'huellas')
