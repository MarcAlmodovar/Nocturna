"""H0 (vista 3/4): todos los enemigos y jefes de pie en filas, para revisar cómo se ven. Guarda V_enemigos_N.png."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE, ENEMIES, BOSSES
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None
from data import B_DESERT, B_BEACH, B_PLAINS
gm = w.gm
from gfx34 import TALL_DECOR as TALL
spot = None
for kk in range(400000):
    tx, ty = (kk * 7919) % gm.w, (kk * 104729) % gm.ih
    if all(gm.biome[min(gm.ih - 1, max(0, ty + oy)) * gm.w + min(gm.w - 1, max(0, tx + ox))] in (B_DESERT, B_PLAINS) for ox in range(-14, 15, 7) for oy in range(-9, 13, 5)):
        spot = (tx * TILE + 16, ty * TILE + 16); break
# despejar la zona en el mapa del cliente para ver bien a los enemigos
cgm = g.gm
for oy in range(-12, 16):
    for ox in range(-22, 23):
        i = (ty + oy) * cgm.w + tx + ox
        if 0 <= i < len(cgm.decor) and cgm.decor[i] in TALL:
            cgm.decor[i] = 0
g.terrain.cache.clear(); g.terrain.meta.clear()
print('sitio', spot)
w.tp(p, *spot); g.px, g.py = spot
run(200)
want = sys.argv[1] if len(sys.argv) > 1 else 'enemigos'
kinds = [k for k in ENEMIES if ENEMIES[k].get('shape') not in ('dummy',)] if want == 'enemigos' else list(BOSSES)
cx, cy = spot
per = 24 if want == 'enemigos' else 6
for page in range((len(kinds) + per - 1) // per):
    for e in list(w.ents.values()):
        e.alive = False
    run(2)
    es = []
    chunk = kinds[page * per:(page + 1) * per]
    cols = 8 if want == 'enemigos' else 3
    dx_, dy_ = (150, 170) if want == 'enemigos' else (400, 300)
    for i, k in enumerate(chunk):
        x = cx - dx_ * (cols - 1) / 2 + (i % cols) * dx_; y = cy - 200 + (i // cols) * dy_ + 40
        e = w.spawn_boss(k, x, y) if want != 'enemigos' else w.spawn_enemy(k, x, y, 3)
        e.active = False; e.stuck = True; es.append((e, x, y))
    p.x, p.y = cx, cy + 400; g.px, g.py = p.x, p.y; g.camx, g.camy = cx, cy
    for i in range(25):
        for e, x, y in es:
            e.x, e.y = x, y; e.cd = 9; e.face = math.pi / 2 + (0.6 if i > 10 else 0)
        g.frame(1 / 30, []); g.camx, g.camy = cx, cy
    for e, x, y in es:
        g.F.blit(screen, 'tiny', e.kind, x - g.ox, y - g.oy + 14, (255, 255, 255), 'tc')
    pygame.image.save(screen, f'{OUT}/V_{want}_{page}.png')
print('ok', len(kinds))
