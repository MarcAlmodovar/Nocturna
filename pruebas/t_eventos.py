"""Fase D (D1): eventos del mundo. Fuerza cada evento, lo resuelve en el servidor y guarda capturas."""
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
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def shot(n): pygame.image.save(screen, f'{OUT}/E_{n}.png')
def run(n, god=True):
    for i in range(n):
        if god: p.hp = p.mhp
        g.frame(1 / 30, [])
run(150); p.dropping = False; g.cine = None; run(30)
w.wev_next = 9999
errs = 0
def go_to(x, y):
    p.x, p.y = w.free_spot_near(x, y, 14, 40)
for k in ('luna', 'meteoro', 'caravana', 'grieta', 'errante'):
    try:
        ev = w.d_start_event(k)
        assert ev, k
        run(12)
        if k == 'luna':
            r0 = p.runes; w.give_runes(p, 100, p.x, p.y); print('luna runas', p.runes - r0); shot('luna')
        elif k == 'meteoro':
            go_to(ev['x'] + 260, ev['y']); run(20); shot('meteoro_aviso')
            ev['end'] = w.time + 1.0; run(22); shot('meteoro_cae'); run(20); shot('meteoro_impacto')
            print('meteoro st', ev['st'], 'botín cerca', sum(1 for l in w.loot.values() if math.hypot(l['x'] - ev['x'], l['y'] - ev['y']) < 80))
        elif k in ('caravana', 'grieta'):
            go_to(ev['x'] + 120, ev['y'] + 60); run(30); shot(k)
            for wave in range(3):
                for e in list(w.ents.values()):
                    if getattr(e, 'd_ev', None) == ev['id']: w.hurt_ent(e, e.hp + 999, '', p)
                run(8)
            print(k, 'st', ev['st'], 'oleada', ev['wave'], 'desc', w.d_price_mult())
            run(5); shot(k + '_fin')
        elif k == 'errante':
            b = w.ents[ev['boss']]; x0 = (b.x, b.y)
            for i in range(300): w.step(1 / 30)
            print('errante se movió', int(math.hypot(b.x - x0[0], b.y - x0[1])))
            go_to(b.x + 300, b.y); run(10); g.show_map = True; run(3); shot('mapa'); g.show_map = False
            w.hurt_ent(b, b.hp + 1, '', p); run(10)
            print('errante st', ev['st'])
    except Exception:
        import traceback; traceback.print_exc(); errs += 1
run(30); shot('hud')
# fin por tiempo y aparición automática
w.wev_next = 0.1
for i in range(60): w.step(1 / 30)
print('eventos activos', [x['k'] for x in w.wevs])
print('ERRORES', errs)
