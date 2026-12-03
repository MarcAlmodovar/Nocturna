"""Fase D (D6, D8): consumibles con ranura rápida e invocaciones."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from contenido_d import *
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def shot(n): pygame.image.save(screen, f'{OUT}/C_{n}.png')
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None
for e in list(w.ents.values()):
    if not e.boss and math.hypot(e.x - p.x, e.y - p.y) < 1400: e.alive = False
run(20)
# suelo → recoger
for i, k in enumerate(CONS_ORDER):
    lid = w.add_loot(p.x - 200 + i * 40, p.y + 80, w.d_cons_item(k, 2))
run(15); shot('suelo')
for lid in list(w.loot):
    l = w.loot[lid]
    if l['item'].get('t') == 'c': w.pickup(p, lid)
run(5)
print('inventario:', p.cons, '· seleccionado', p.csel)
K = lambda k: pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
def use(k):
    p.csel = k; g.handle_event(K(pygame.K_4)); run(3)
e = w.spawn_enemy('capitan', p.x + 200, p.y, 3); e.active = True
p.ax, p.ay = e.x, e.y; g.mouse_world = (e.x, e.y)
pygame.mouse.get_pos = lambda: (W // 2 + 200, H // 2)
nh = len(w.hazards); use('bomba'); print('bomba → peligro', len(w.hazards) > nh, '· quedan', p.cons.get('bomba'))
run(8); shot('bomba')
np_ = len(w.projs); use('cuchillos'); print('cuchillos → proyectiles', len(w.projs) - np_)
use('aceite_hielo'); print('aceite:', w.d_oil(p, ''))
use('furia'); use('piedra'); use('viento'); run(2)
print('buffs:', sorted(p.buffs), '· dr', round(p.stats['dr'], 2))
na = sum(1 for x in w.ents.values() if x.team == 'p')
use('ceniza_lobos'); run(2)
print('invocados:', sum(1 for x in w.ents.values() if x.team == 'p') - na, '· recarga', round(p.ccd['ceniza_lobos'] - w.time), '· sigue en el inventario', 'ceniza_lobos' in p.cons)
use('ceniza_lobos'); print('segunda vez (en recarga):', sum(1 for x in w.ents.values() if x.team == 'p') - na)
run(20); shot('invocacion')
g.handle_event(K(pygame.K_5)); run(3); print('cambiar →', p.csel)
print('item_lines:', __import__('data').item_lines(w.d_cons_item('bomba', 2)))
