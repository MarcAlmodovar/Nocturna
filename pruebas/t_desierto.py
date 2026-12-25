"""Acto III, III-a (desierto.py): el Camino de los Peregrinos. Se anda desde la Puerta de los Peregrinos hasta la puerta de
Arena Eterna pasando por la Garganta (y la Gran Duna y las dos bandas de la Muela no lo cortan); los seis sitios del
desierto están a pie llano; los grupos de enemigos salen donde se pisa y no encima del camino; Alondra y Casta: la opción
«Tu madre te busca», lo que dan, quién está y quién no, y que se guarda; Bernarda; «El precio del oro». Guarda DE_*.png."""
import os, sys, math
from collections import deque
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 30
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)


def conectar():
    srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
    conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
    for _ in range(10): srv.update(0.02)
    msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
    return srv, GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])


srv, cl = conectar()
w = srv.world; p = list(w.players.values())[0]

import atajos as AT, desierto as DE, grupos as GR, misiones as MS, sitios, zonas
from data import TILE, SOLID_TILES, SOLID_DECOR


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        p.hp = p.mhp
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


def key(k):
    cl.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)])


def ir(x, y):
    p.fl_lock = None
    w.tp(p, x, y)
    for _ in range(60):
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    run(1.5)


def vecino(k):
    return next((v for v in cl.vc if v['k'] == k), None)


def shown(k):
    v = vecino(k)
    return bool(v and cl.vc_shown(v))


def hablar(k, veces, dx=-30):
    n = vecino(k)
    ir(n['x'] + dx, n['y'] + 10)
    for _ in range(veces):
        cl.vc_dlg = None
        assert cl.vc_talk(), k
        assert cl.vc_dlg['n']['k'] == k, cl.vc_dlg['n']['k']
    return cl.vc_dlg


# ---------------------------------------------------------------- 1) a pie desde la puerta hasta la ciudad
N = mundo.GCH
cache = {}


def cell(x, y):
    k = (x // N, y // N)
    if k not in cache:
        g = mundo.gen_chunk(*k)
        cache[k] = (g[0], g[1])
    e = (y % N) * N + x % N
    return cache[k][0][e], cache[k][1][e]


def ok(x, y):
    a, b = cell(x, y)
    return a not in SOLID_TILES and b not in SOLID_DECOR and mundo.zone_d(x, y) > 0


gx, gy = AT.center('peregrinos')
ax, ay = mundo.anchor('arena_eterna')
sx, sy = int(gx // TILE) + 3, int(gy // TILE)
BOX = (3950, 600, 5000, 1260)
seen = {(sx, sy)}; q = deque(seen)
assert ok(sx, sy), (sx, sy)
while q:
    x, y = q.popleft()
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if BOX[0] <= nx < BOX[2] and BOX[1] <= ny < BOX[3] and (nx, ny) not in seen and ok(nx, ny):
            seen.add((nx, ny)); q.append((nx, ny))
norte = [(x, y) for (x, y) in seen if abs(x - ax) < 60 and ay - 52 <= y <= ay - 44]
assert norte, 'no se llega a la puerta de Arena Eterna'
ancho = {y: sum((x, y) in seen for x in range(4560, 4760)) for y in range(1050, 1082, 6)}
assert max(ancho.values()) < 75, ancho
muela = [k for k in zonas.HOLES if k[1] == 'La Muela de los Nómadas']
assert muela and any((4545, y) in seen for y in range(780, 862)) and any((4545, y) in seen for y in range(900, 1000)), 'la Muela'
print('a pie: de la Puerta de los Peregrinos a Arena Eterna,', len(seen), 'casillas; la Garganta,', min(ancho.values()), 'de ancho')

SITIOS = ['fielato_oro', 'carro_santos', 'pozo_patrono', 'costillar', 'caravana_enterrada', 'puerta_reyes']
for k in SITIOS:
    x, y = mundo.anchor(k)
    assert any((x + i, y + j) in seen for i in range(-4, 5) for j in range(-4, 5)), k
print('los seis sitios, a pie llano')

# ---------------------------------------------------------------- 2) los grupos
gs = [g for g in GR.GROUPS if g[0].startswith('d_')]
assert len(gs) == 11, len(gs)
for g in gs:
    n = sum((int(g[1]) + i, int(g[2]) + j) in seen for i in range(-5, 6) for j in range(-5, 6))
    assert n > 50, (g[0], n)
print(len(gs), 'grupos de enemigos donde se pisa')

# ---------------------------------------------------------------- 3) «El precio del oro»
QO = MS.QUEST_BY_KEY['oro']
run(0.5)
assert cl.qs_status(QO) != 'active'
w.j_done.update({'lisandro', 'abdon', 'osric', 'bastian', 'ilse'})
w.a2 = 'huida'
w.a2_origen = True
run(0.5)
assert cl.qs_status(QO) == 'active', cl.qs_status(QO)
g = cl.qs_goal_of(QO)
assert g[0] == DE.GOAL_PUERTA, g
w.j_done.add('ilse'); w.at_open.add('peregrinos'); w.at_apply()
run(0.5)
import jefes as J_
ar = J_.ARENAS['garganta']
ir(ar['x'], ar['y'] - ar['r'] - 500)                 # pasadas las dunas: la tormenta de Zahir
run(0.3)
g = cl.qs_goal_of(QO)
assert g[0] == DE.GOAL_SIMUN, g
ir(gx + 120, gy)                                     # nada más cruzar la Puerta: las dunas
run(0.3)
g = cl.qs_goal_of(QO)
assert g[0] == DE.GOAL_DUNAS, g
assert len(cl.qs_entries(QO)) == 2
ir(gx + 120, gy)
run(0.3, 'DE_puerta.png')
print('objetivo:', g[0])

# ---------------------------------------------------------------- 4) Alondra
d = hablar('alondra', 1)
assert shown('eladio')
print('Alondra:', d['text'][:80])
vistas = [d['text']]
while not d['opt']:
    d = hablar('alondra', 1); vistas.append(d['text'])
    assert len(vistas) < 9
d['t'] = 9.0
run(0.05, 'DE_alondra.png')
r0 = p.runes
key(pygame.K_1)
run(0.3)
said = [cl.vc_dlg['text']]
while cl.es_key_e() and cl.vc_dlg:
    said.append(cl.vc_dlg['text'])
run(0.6)
assert len(said) == len(DE.DLG['alo']), said
assert w.de['alo'] == 1 and p.runes == r0 + DE.GIFT['alo'], (w.de, p.runes - r0)
assert not shown('alondra') and not shown('eladio')
w.do_action(p, ['de', 'alo'])
assert p.runes == r0 + DE.GIFT['alo'], 'solo una vez'
w.do_action(p, ['de', 'ham'])
assert not w.de['ham'], 'Hamid, solo tras Zahir y en la ciudad'
assert shown('alondra_casa') and shown('casta_casa') and not shown('casta')
for k in ('alondra_casa', 'casta_casa'):
    d = hablar(k, 1, 30 if k == 'alondra_casa' else -30)
    print(d['n']['name'] + ':', d['text'][:80])
run(0.2, 'DE_palafitos.png')
assert shown('bernarda')

# ---------------------------------------------------------------- 5) se guarda
w.story_save()
srv, cl = conectar()
w = srv.world; p = list(w.players.values())[0]
run(1.0)
assert w.de == {'alo': 1, 'ham': 0}, w.de
assert cl.me.get('de') == {'alo': 1, 'ham': 0}
print('t_desierto OK')
