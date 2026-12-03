"""Fase D (D11): enemigos nuevos por bioma. Aparecen en las tablas, se dibujan y sus rasgos funcionan."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE, BIOMES, ENEMIES
from contenido_d import ENEMIES_D
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
print('en tablas de bioma:', sum(1 for k in ENEMIES_D if any(k in b['enemies'] for b in BIOMES.values())), '/', len(ENEMIES_D))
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
run(150); p.dropping = False; g.cine = None
for e in list(w.ents.values()):
    if not e.boss: e.alive = False
cx, cy = w.free_spot_near(p.x, p.y, 40, 300)
p.x, p.y = cx, cy + 200; g.px, g.py = p.x, p.y
ks = list(ENEMIES_D)
es = []
for i, k in enumerate(ks):
    x = cx - 540 + (i % 9) * 135; y = cy - 150 + (i // 9) * 150
    e = w.spawn_enemy(k, x, y, 3); e.active = False; e.stuck = True; es.append(e)
for i in range(20):
    for e in es: e.x, e.y = cx - 540 + (es.index(e) % 9) * 135, cy - 150 + (es.index(e) // 9) * 150; e.cd = 9
    g.frame(1 / 30, [])
pygame.image.save(screen, f'{OUT}/E_fila.png')
for e in es: e.alive = False
run(5)
# caparazón: de frente vs por detrás
e = w.spawn_enemy('cangrejo', p.x + 60, p.y, 3); e.face = math.pi
h0 = e.hp; w.hurt_ent(e, 50, '', p); d_front = h0 - e.hp
e.face = 0; h0 = e.hp; w.hurt_ent(e, 50, '', p); d_back = h0 - e.hp
print('caparazón: de frente', round(d_front), '· por detrás', round(d_back)); e.alive = False
# drenar
e = w.spawn_enemy('gul', p.x + 40, p.y, 3); e.hp = e.mhp * 0.5; h0 = e.hp
w.hurt_player(p, 30, '', e); print('drenar: vida del gul', round(h0), '→', round(e.hp)); e.alive = False
# ralentiza
p.status.pop('slow', None); e = w.spawn_enemy('banshee', p.x + 40, p.y, 3); p.iframe = 0
w.hurt_player(p, 10, '', e); print('ralentiza:', p.status.get('slow')); e.alive = False
# furia
e = w.spawn_enemy('oso', p.x + 200, p.y, 3); s0 = e.spd; w.hurt_ent(e, e.mhp * 0.7, '', p); run(2)
print('furia: velocidad', round(s0), '→', round(e.spd), getattr(e, 'enraged', False)); e.alive = False
# rastro
x_, y_ = w.free_spot_near(p.x + 220, p.y, 26, 200); e = w.spawn_enemy('golem_lodo', x_, y_, 3); e.active = True
run(90); print('rastro: charcos nuevos', sum(1 for h in w.hazards if h.get('k') == 'field' and h.get('owner') == -1)); e.alive = False
# estallido
e = w.spawn_enemy('perro_infernal', p.x + 30, p.y, 3); w.hurt_ent(e, 1e6, '', p); run(3)
print('estallido:', any(h.get('k') == 'circle' and h.get('owner') == -1 for h in w.hazards) or 'ya explotó')
run(30, god=False)
# bestiario con la página de la costa y praderas
g.journal = {'tab': 'best', 'page': 0} if hasattr(g, 'journal') else None
# retratos de todos los enemigos nuevos (como en el bestiario)
s = pygame.Surface((W, H)); s.fill((24, 20, 26))
for i, k in enumerate(ks):
    x, y = 90 + (i % 6) * 200, 90 + (i // 6) * 220
    pygame.draw.rect(s, (40, 34, 40), (x - 80, y - 70, 160, 190))
    g._bestiary_portrait(s, k, x, y, True)
    F.blit(s, 'tiny', ENEMIES[k]['n'], x, y + 90, (230, 220, 200), 'tc')
pygame.image.save(s, f'{OUT}/E_retratos.png')
