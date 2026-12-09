"""Plantas (2026-12-09): interiores bajo el mundo unidos por escaleras: se generan, se baja y se sube, su luz, su nombre, sin lluvia ni enemigos al azar."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, armas_historia as AH, mundo
import historia_guardado as hg
from data import ENEMIES, WEAPON_CATS, make_weapon
import plantas, planos
from data import T_VOID, T_FLOOR, T_WALL, D_STAIR_DN, D_STAIR_UP, TILE
# dos plantas de prueba: un sótano con una escalera que sube y una sala con una que baja
planos.PLANOS['_t_sala'] = ['#' * 21] + ['#' + '.' * 19 + '#' for _ in range(13)] + ['#' * 21]
planos.PLANOS['_t_sala'][1] = '#' + '.' * 9 + '>' + '.' * 9 + '#'
planos.PLANOS['_t_sotano'] = ['#' * 31] + ['#' + '.' * 29 + '#' for _ in range(9)] + ['#' * 31]
planos.PLANOS['_t_sotano'][1] = '#' + '.' * 14 + '<' + '.' * 14 + '#'
plantas.floor('_t_sala', 'Sala de prueba', '_t_sala', amb=(120, 100, 80), above='brezal')
plantas.floor('_t_sotano', 'Sótano de prueba', '_t_sotano', amb=(60, 60, 90), above='brezal')
plantas.stairs('_t_sala', '>', 'dn', (0, 1))
plantas.stairs('_t_sotano', '<', 'up', (0, 1))
plantas.link('_t_sala', '>', '_t_sotano', '<')
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 12
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)


def conectar():
    srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
    conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
    for _ in range(10): srv.update(0.02)
    msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
    return srv, GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])


srv, g = conectar()
w = srv.world; p = list(w.players.values())[0]


def run(n):
    for _ in range(n):
        g.frame(1 / 30, [])


def shot(name):
    run(1); pygame.image.save(screen, f'{OUT}/{name}.png')


run(30); g.cine = None; g.banners = []; g.pr_dlg = []
gm = w.gm
F_ = plantas.layout()
a, b = F_['_t_sala'], F_['_t_sotano']
print('solid fila 1:', [gm.is_solid(a['x0'] + i, a['y0'] + 1) for i in (5, 10, 15)], 'cliente', [g.gm.is_solid(a['x0'] + i, a['y0'] + 1) for i in (5, 10, 15)], g.gm.tile(a['x0'] + 5, a['y0'] + 1), g.gm.decor[(a['y0'] + 1) * gm.w + a['x0'] + 10])
from worldgen import move_circle, blocked
X, Y = (a['x0'] + 10.5) * TILE, (a['y0'] + 2.5) * TILE
print('mover', move_circle(gm, X, Y, 0, -30, 12), [(tx, ty - a['y0'], gm.is_solid(tx, ty)) for ty in range(a['y0'], a['y0'] + 3) for tx in (a['x0'] + 10,)])
print('sala', a['x0'], a['y0'], a['w'], a['h'], 'sotano', b['x0'], b['y0'])
assert a['y0'] >= mundo.WORLD and b['x0'] >= a['x0'] + a['w'] + plantas.GAP
# se generan: muros, suelo, la escalera y nada alrededor
assert gm.tile(a['x0'], a['y0']) == T_WALL and gm.tile(a['x0'] + 5, a['y0'] + 5) == T_FLOOR
assert gm.tile(a['x0'] - 3, a['y0'] - 3) == T_VOID and gm.is_solid(a['x0'] - 3, a['y0'] - 3)
assert gm.decor[(a['y0'] + 1) * gm.w + a['x0'] + 10] == D_STAIR_DN
assert gm.decor[(b['y0'] + 1) * gm.w + b['x0'] + 15] == D_STAIR_UP
assert gm.region_name((a['x0'] + 5) * TILE, (a['y0'] + 5) * TILE) == 'Sala de prueba'
# entrar en la sala y bajar por la escalera
w.tp(p, (a['x0'] + 10) * TILE + 16, (a['y0'] + 6) * TILE + 16); run(20)
assert g.gm.floor_at(g.px, g.py) is not None
assert g.ambient_color() == (120, 100, 80) if hasattr(g, 'ambient_color') else True
shot('P_sala')
held = set()
class Keys:
    def __getitem__(self, k): return k in held
pygame.key.get_pressed = lambda: Keys()
def subir_hasta(key, n=90):
    for i in range(n):
        held.add(pygame.K_w); run(1)
        f = gm.floor_at(p.x, p.y)
        if f and f['key'] == key:
            break
    held.clear(); run(20)


subir_hasta('_t_sotano')
f = gm.floor_at(p.x, p.y)
print('tras subir a la escalera:', f and f['key'], round(p.x / TILE - b['x0'], 1), round(p.y / TILE - b['y0'], 1))
assert f and f['key'] == '_t_sotano', 'la escalera no baja al sótano'
assert abs(p.x / TILE - (b['x0'] + 15.5)) < 1.5 and p.y / TILE > b['y0'] + 1.9, 'no apareces delante de la escalera'
shot('P_sotano')
# no te devuelve en bucle: aunque sigas andando hacia la escalera por la que has llegado, sigues en el sótano
held.add(pygame.K_w); run(30); held.clear(); run(10)
assert gm.floor_at(p.x, p.y)['key'] == '_t_sotano', 'rebota en la escalera'
# volver a subir: alejarse y volver a pisarla
held.add(pygame.K_s); run(25); held.clear(); run(5)
subir_hasta('_t_sala')
assert gm.floor_at(p.x, p.y)['key'] == '_t_sala', 'la escalera no sube'
# dentro: ni lluvia, ni enemigos al azar
for _ in range(200):
    g.update_weather(1 / 30)
assert not [w_ for w_ in g.weather if w_[6] in ('r', 'n', 'l', 'p')], g.weather[:3]
n0 = sum(1 for e in w.ents.values() if e.team == 'e')
for _ in range(300):
    srv.update(1 / 30)
n1 = sum(1 for e in w.ents.values() if e.team == 'e' and gm.floor_at(e.x, e.y))
print('enemigos dentro', n1)
assert n1 == 0
# al morir dentro, la gracia más cercana es la de su lugar de arriba
gg = w.story_respawn_point(p)
bz = mundo.anchor_pt('brezal', 0, 0)
print('gracia', gg, 'brezal', bz)
assert abs(gg[0] - bz[0]) + abs(gg[1] - bz[1]) < 4000
print('t_plantas OK')
