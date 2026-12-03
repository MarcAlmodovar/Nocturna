"""Fase D (D2, D15): pactos y niveles de Noche en la mesa redonda y su efecto en la expedición."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
from contenido_d import *
import meta
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
def shot(n): pygame.image.save(screen, f'{OUT}/P_{n}.png')
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
g.save['noche_max'] = 4
def run(n):
    for i in range(n):
        g.frame(1 / 30, []); srv.update(1 / 30)
run(40); g.cine = None
g.table_menu = True; g.table_ro = False; run(10); g.cine = None; run(1)
# clic en el botón de pactos y en algunos pactos, y subir la Noche
def click(key):
    r = pygame.Rect(g.table_buttons()[key])
    g.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=r.center)); run(3)
click('pacts')
for k in ('p:fragil', 'p:fieras', 'p:ciego', 'nl+', 'nl+', 'nl+'):
    click(k)
_c = pygame.Rect(g.table_buttons()['p:hierro']).center; pygame.mouse.get_pos = lambda: _c
run(4); shot('sub')
print('servidor:', srv.pacts, srv.nl, '· cliente cfg:', g.cfg.get('pacts'), g.cfg.get('nl'))
click('ok'); run(4); shot('mesa')
# expedición
base_hp = CHARACTERS['vanguardia']['hp']
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def run2(n):
    for i in range(n):
        g.frame(1 / 30, [])
run2(150); p.dropping = False; g.cine = None; run2(40)
print('dm:', {k: round(v, 2) for k, v in w.dm.items() if v not in (0, 1.0)})
print('vida jugador', int(p.mhp), 'base', base_hp, '· frascos', p.mflasks, '· rs', p.rs.get('em'), p.rs.get('nl'), p.rs.get('pacts'))
e = w.spawn_enemy('lobo', p.x + 300, p.y, 1)
print('lobo vida', int(e.mhp), 'base', ENEMIES['lobo']['hp'], '· daño', round(e.dmg, 1), 'base', ENEMIES['lobo']['dmg'])
print('fase explora', w.phases()[0][1], '· ciego cliente', g.d_blind())
shot('partida')
rs = dict(p.rs); rs['win'] = 1
print('ecos sin/con mult:', meta.run_reward(dict(rs, em=1.0)), meta.run_reward(rs))
