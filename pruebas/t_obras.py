"""Fase D (D16): obras del Bastión. Comprar con Ecos, verlas en el Bastión y sus efectos en la expedición."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE
from contenido_d import *
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def run(n):
    for i in range(n):
        g.frame(1 / 30, []); srv.update(1 / 30)
run(40); g.cine = None
saved = (g.save['ecos'], list(g.save.get('obras', [])))
g.save['ecos'] = 20000; g.save['obras'] = []
poi = next(q for q in srv.world.gm.pois if q['k'] == 'obras')
p.x, p.y = poi['x'] + 30, poi['y'] + 40; g.px, g.py = p.x, p.y
run(10)
g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, mod=0, unicode='', scancode=0)); run(8)
print('panel abierto:', g.obras_menu)
for k in OBRA_ORDER:
    r = next(r for r, a in g.obras_rects if a[1] == k)
    g.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pygame.Rect(r).center)); run(2)
print('construidas:', g.save['obras'], '· ecos', g.save['ecos'])
run(4); pygame.image.save(screen, f'{OUT}/O_panel.png')
g.obras_menu = False; run(4)
for k in ('jardin', 'establo', 'capilla', 'murallas', 'observatorio', 'biblioteca', 'taller'):
    tx, ty = OBRAS[k][3]
    p.x, p.y = srv.world.free_spot_near(tx * TILE + 16, ty * TILE + 120, 14, 40); g.px, g.py = p.x, p.y
    run(12); pygame.image.save(screen, f'{OUT}/O_{k}.png')
print('meta en el servidor:', {k: v for k, v in p.meta.items() if k.startswith('o_')})
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
w = srv.world; p = w.players[1]
print('expedición: consumibles', getattr(p, 'cons', {}), '· frasco', round(p.stats['flask'], 3), '· dr', round(p.stats['dr'], 3))
g.save['ecos'], g.save['obras'] = saved
import meta; meta.save(g.save)
