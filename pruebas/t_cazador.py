"""Fase D (D12): cazadores de la noche. Aparición, persecución, frasco, botín y capturas."""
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
def run(n, god=True):
    for i in range(n):
        if god: p.hp = p.mhp
        g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None; run(20)
w.day = 2; w.hunt_t = 0.1; w.wev_next = 9999
run(10)
hs = [e for e in w.ents.values() if getattr(e, 'hunter', False)]
print('cazador aparece:', len(hs) == 1, hs and hs[0].kind, '· rasgos', hs and hs[0].affixes, '· en eventos', [x['k'] for x in w.wevs])
e = hs[0]; d0 = math.hypot(e.x - p.x, e.y - p.y)
run(150)
print('se acerca:', int(d0), '→', int(math.hypot(e.x - p.x, e.y - p.y)))
e.x, e.y = w.free_spot_near(p.x + 120, p.y, 14, 30); run(15)
pygame.image.save(screen, f'{OUT}/Z_cazador.png')
e.hp = e.mhp * 0.3; run(5); print('frasco:', round(e.hp / e.mhp, 2), '· le quedan', e.flasks)
nl = len(w.loot); w.hurt_ent(e, e.hp + 99999, '', p); run(10)
print('muerto → botín nuevo:', len(w.loot) - nl, '· evento', [(x['k'], x['st']) for x in w.wevs])
run(5); pygame.image.save(screen, f'{OUT}/Z_botin.png')
# otro que se retira por tiempo
e2 = w.d_spawn_hunter(); ev = next(x for x in w.wevs if x.get('boss') == e2.id); ev['end'] = w.time + 0.2
for i in range(30): w.step(1 / 30)
print('se retira:', not e2.alive)
