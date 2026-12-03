"""Fase D (D4): zonas especiales. Coliseo (3 oleadas), torre (sello), ciudad hundida (ahogados), bosque de setas (esporas, setas doradas)."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
Z = {z['k']: z for z in w.gm.zones}
print('zonas:', list(Z), '· en el cliente:', len(g.gm.zones))
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
def go(x, y):
    p.x, p.y = x, y; g.px, g.py = x, y
def clear_near(z):
    for e in list(w.ents.values()):
        if not e.boss and math.hypot(e.x - z['x'], e.y - z['y']) < z['r'] + 700: e.alive = False
run(150); p.dropping = False; g.cine = None
ST = w.d_zone_state()
# coliseo
z = Z['coliseo']; clear_near(z); go(z['x'], z['y'] + z['r'] * 0.6); run(10)
pygame.image.save(screen, f'{OUT}/Z_coliseo0.png')
go(z['x'], z['y']); run(20)
print('coliseo empieza:', ST[z['id']]['st'], 'enemigos', len(ST[z['id']]['ids']))
pygame.image.save(screen, f'{OUT}/Z_coliseo1.png')
for wave in range(3):
    for i in ST[z['id']]['ids']:
        e = w.ents.get(i)
        if e: w.hurt_ent(e, 1e7, '', p)
    run(10)
print('coliseo:', ST[z['id']]['st'], '· zonas en rs', p.rs.get('zones'))
# torre
z = Z['torre']; clear_near(z); go(z['x'], z['y'] + z['r'] + 200); run(20)
print('torre: estado', ST[z['id']]['st'], [w.ents[i].kind for i in ST[z['id']]['ids']])
go(z['x'], z['y'] + 150); run(10); pygame.image.save(screen, f'{OUT}/Z_torre.png')
for i in list(ST[z['id']]['ids']):
    e = w.ents.get(i)
    if e: w.hurt_ent(e, 1e7, '', p)
run(10); print('torre superada:', ST[z['id']]['st'])
# hundida
z = Z['hundida']; clear_near(z)
spot = next((x, y) for (x, y) in [(z['x'] + math.cos(a / 10) * z['r'] * 0.35, z['y'] + math.sin(a / 10) * z['r'] * 0.35) for a in range(63)]
            if w.gm.tile_at(x, y) == 5 or True)
go(z['x'], z['y']); run(400)
print('hundida: ahogados vivos', w.d_zone_alive(ST[z['id']]))
pygame.image.save(screen, f'{OUT}/Z_hundida.png')
# setas
z = Z['setas']; clear_near(z); gx, gy = z['giants'][0]; go(gx + 60, gy + 40)
hp0 = p.hp
for i in range(60): g.frame(1 / 30, [])
print('setas: vida', int(hp0), '→', int(p.hp), '· peligros', sum(1 for h in w.hazards if h.get('kind') == 'veneno'))
pygame.image.save(screen, f'{OUT}/Z_setas.png')
p.hp = p.mhp * 0.3; gx, gy = z['gold'][0]; go(gx, gy); run(0)
for i in range(5): g.frame(1 / 30, [])
print('seta dorada: vida', round(p.hp / p.mhp, 2), 'restantes', ST[z['id']]['gold'])
