"""Fase D (D7): familias de talismanes y bonificación por pareja."""
import os, sys, math, random
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
from contenido_d import *
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
print('talismanes:', len(TALISMANS), '· familias:', {f: sum(1 for k in TALISMANS if TAL_FAMILY.get(k) == f) for f in TAL_FAMILIES})
assert all(k in TAL_FAMILY for k in TALISMANS)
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
rnd = random.Random(2)
p.tals = [make_talisman(rnd, 1, 'garra'), make_talisman(rnd, 1, 'pluma')]; run(3)
d0 = p.stats['dmg']; l0 = p.stats['ls']
p.tals = [make_talisman(rnd, 1, 'garra'), make_talisman(rnd, 1, 'lobo')]; run(3)
print('sin pareja → con pareja Bestias: daño', round(d0, 3), '→', round(p.stats['dmg'], 3), '· robo', round(l0, 3), '→', round(p.stats['ls'], 3))
w.add_loot(p.x + 40, p.y + 10, make_talisman(rnd, 3, 'mascara'))
p.x += 0; run(20)
g.show_inv = True; run(4); pygame.image.save(screen, f'{OUT}/T_inventario.png'); g.show_inv = False; run(4)
pygame.image.save(screen, f'{OUT}/T_hud.png')
