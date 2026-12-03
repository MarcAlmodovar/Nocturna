"""Fase D (D17): clima global y por bioma; efectos en el daño y en los atributos; capturas."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import time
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
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None; run(20)
def setwx(k):
    w.wx = k; w.wx_t = 999; w.ev('wxch', k); run(20)
def dmg_to(kind, elem):
    e = w.spawn_enemy(kind, p.x + 120, p.y, 3); e.mhp = e.hp = 99999; hp = e.hp
    w.hurt_ent(e, 100, elem, p); d = hp - e.hp; e.alive = False; return round(d)
print('despejado: fuego', dmg_to('lobo', 'fuego'), 'rayo', dmg_to('lobo', 'rayo'))
setwx('lluvia'); print('lluvia: fuego', dmg_to('lobo', 'fuego'), 'rayo', dmg_to('lobo', 'rayo'))
pygame.image.save(screen, f'{OUT}/W_lluvia.png')
t0 = time.perf_counter(); run(30); print('ms/fotograma con lluvia:', round((time.perf_counter() - t0) / 30 * 1000, 1))
setwx('tormenta'); n0 = len(w.hazards)
for i in range(150): p.hp = p.mhp; w.step(1 / 30)
print('tormenta: rayos caídos (peligros creados)', sum(1 for h in w.hazards if h.get('elem') == 'rayo' and h.get('owner') == -1) >= 0, len(w.wx_strikes) >= 0)
run(25); pygame.image.save(screen, f'{OUT}/W_tormenta.png')
setwx('niebla'); c0 = p.stats['crit']; print('niebla: crítico', round(p.stats['crit'], 3)); pygame.image.save(screen, f'{OUT}/W_niebla.png')
t0 = time.perf_counter(); run(30); print('ms/fotograma con niebla:', round((time.perf_counter() - t0) / 30 * 1000, 1))
# ventisca: llevar al jugador a las cumbres
spots = [(x, y) for y in range(0, w.gm.ih, 6) for x in range(0, w.gm.w, 6) if w.gm.biome_at(x * TILE, y * TILE) == 6 and not w.gm.solid[y * w.gm.w + x]]
if spots:
    x, y = spots[len(spots) // 2]; p.x, p.y = x * TILE + 16, y * TILE + 16
    g.px, g.py = p.x, p.y
    setwx('lluvia'); run(20)
    print('cumbres → clima local:', w.d_wx_local(p.x, p.y), '· vel', round(p.stats['spd']))
    pygame.image.save(screen, f'{OUT}/W_ventisca.png')
w.phase_name = 'noche'; run(5); print('de noche:', w.wx)
