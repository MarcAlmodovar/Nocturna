"""Fase D (D14): reto diario. Misma semilla y pactos en el día; récord guardado; capturas de la mesa."""
import os, sys
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from contenido_d import *
import meta, copy
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
d = daily_today()
print('hoy', d, 'semilla', daily_seed(d), 'pactos', daily_pacts(d), '· mañana', daily_pacts('2099-01-01'))
def new_srv():
    srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
    for _ in range(10): srv.update(0.02)
    return srv, conn
srv, conn = new_srv()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
def run(n):
    for i in range(n):
        g.frame(1 / 30, []); srv.update(1 / 30)
run(40); g.cine = None
g.table_menu = True; g.table_ro = False; run(10)
r = pygame.Rect(g.table_buttons()['daily'])
g.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=r.center)); run(6)
print('servidor daily:', srv.daily, '· cfg cliente', g.cfg.get('daily'))
g.cine = None; run(2); pygame.image.save(screen, f'{OUT}/D14_mesa.png')
srv.start_game(); s1 = srv.gm.seed; p1 = srv.world.pacts
srv2, c2 = new_srv(); srv2.daily = True; srv2.start_game()
print('dos partidas del día: misma semilla', s1 == srv2.gm.seed, '· pactos', p1, srv2.world.pacts)
p = srv.world.players[1]
print('rs daily:', p.rs.get('daily'))
sv = copy.deepcopy(meta.load()); sv['daily'] = {}
rs = dict(p.rs); rs['kills'] = 50
meta.apply_run(sv, rs); print('récord:', sv['daily'], sv['last_daily'])
rs['kills'] = 20; meta.apply_run(sv, rs); print('peor partida no baja el récord:', sv['daily'], sv['last_daily'])
