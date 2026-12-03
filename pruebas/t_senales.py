"""Fase D (D19): señales (G/T/Z) y marca del mapa compartida entre dos jugadores en cooperativo."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False)
c1 = srv.add_local(); c1.send({'t': 'hello', 'name': 'Ana', 'char': 'vanguardia'})
for _ in range(5): srv.update(0.02)
c2 = srv.add_local(); c2.send({'t': 'hello', 'name': 'Bruno', 'char': 'cazadora'})
for _ in range(10): srv.update(0.02)
srv.start_game()
def mk(c, n):
    msgs = c.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
    return GameClient(screen, c, msgs[wi], srv, sfx, F, n, msgs[wi + 1:])
g1 = mk(c1, 'Ana'); g2 = mk(c2, 'Bruno')
w = srv.world; p1, p2 = w.players[1], w.players[2]
def run(n):
    for i in range(n):
        p1.hp = p1.mhp; p2.hp = p2.mhp
        g1.frame(1 / 30, []); g2.frame(1 / 30, [])
run(150); p1.dropping = p2.dropping = False; g1.cine = g2.cine = None
p2.x, p2.y = w.free_spot_near(p1.x + 150, p1.y, 14, 40)
run(30)
K = lambda k: pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
# G en un punto vacío, T y Z
g1.mouse_world = (p1.x + 120, p1.y - 80); g1.handle_event(K(pygame.K_g)); run(8)
g2.handle_event(K(pygame.K_t)); run(8)
g2.handle_event(K(pygame.K_z)); run(4)
print('pings de Ana:', [(q[0], q[1]) for q in g1.pings], ' de Bruno:', [(q[0], q[1]) for q in g2.pings])
# marca del mapa compartida
g1.map_mark = (p1.x + 1500, p1.y + 300); g1.d_share_mark(); run(8)
print('Bruno ve la marca de Ana:', [q[1] for q in g2.pings if q[0] == 1])
g1.frame(1 / 30, []); pygame.image.save(screen, f'{OUT}/S_ana.png')
g2.frame(1 / 30, []); pygame.image.save(screen, f'{OUT}/S_bruno.png')
g1.map_mark = None; g1.d_share_mark(); run(8)
print('quitada:', [q[1] for q in g2.pings if q[0] == 1 and q[1] == 'marca'])
# señal sobre un enemigo
e = w.spawn_enemy('lobo', p1.x - 140, p1.y, 1); e.active = True; run(6)
v = next(v for v in g1.ents.values() if v.d[0] == e.id)
g1.mouse_world = (v.x + 10, v.y); g1.handle_event(K(pygame.K_g)); run(5)
print('señal enemigo:', [q[1] for q in g2.pings if q[0] == 1])
