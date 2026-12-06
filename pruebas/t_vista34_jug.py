"""H0 (vista 3/4): el Bastión, el jugador a caballo, caído y transformado; todos los personajes de pie. Guarda V_*.png."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE, CHARACTERS
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
def run(n):
    for i in range(n):
        g.frame(1 / 30, [])
run(60); g.cine = None; run(2)
pygame.image.save(screen, f'{OUT}/V_bastion.png')
p = srv.world.players[1]
g.px, g.py = p.x, p.y - 160; p.x, p.y = g.px, g.py; run(20)
pygame.image.save(screen, f'{OUT}/V_bastion2.png')
srv.start_game()
w = srv.world; p = w.players[1]
def runp(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
runp(200); p.dropping = False; g.cine = None; runp(30)
p.mounted = True; runp(20)
pygame.image.save(screen, f'{OUT}/V_caballo.png')
p.mounted = False; runp(5)
p.wcat_backup = None
for form in ('f_bestia', 'f_dragon', 'f_espectro'):
    try:
        orig = g.draw_body
        def db(s_, sx, sy, aim, char, skin, wcat, t, scale, wang, moving, glowc, x, y, lights, glows, _f=form):
            return orig(s_, sx, sy, aim, char, skin, _f, t, scale, wang, moving, glowc, x, y, lights, glows)
        g.draw_body = db; runp(3)
        pygame.image.save(screen, f'{OUT}/V_forma_{form}.png')
    finally:
        g.draw_body = orig
p.hp = 0; p.downed = True
for i in range(3): g.frame(1 / 30, [])
pygame.image.save(screen, f'{OUT}/V_caido.png')
print('ok')
