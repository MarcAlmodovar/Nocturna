"""La Catedral grande (2026-12-11, catedral.py): el recorrido entero se puede andar (Atrio → Cementerio → Claustro →
Cerería → Patio de las Campanas → Campanario, dos plantas → Galerías Altas → Coro Alto → Nártex → nave), la Puerta
Grande solo se abre desde dentro, el Quemadero y la Casa de la Inquisición quedan fuera del camino, el presbiterio y la
sacristía cerrados, las gracias de dentro, la guarnición (aparece al acercarse, vuelve al descansar; el Cerero Mayor es
élite) y lo que se mira con [E]. Guarda CT_*.png en capturas."""
import os, sys
from collections import deque
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo, plantas
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 26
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


import catedral as CT
import jefes as J
from data import TILE, SOLID_TILES, SOLID_DECOR, ENEMIES

run(30); g.cine = None; g.banners = []
gm = w.gm
sx, sy = CT.origin()


def P(x, y):
    return sx + x, sy + y


def px(x, y):
    return (sx + x) * TILE + TILE // 2, (sy + y) * TILE + TILE // 2


# --- a pie, por la superficie: lo que se alcanza desde la Escalinata y desde la salida del Campanario a las Galerías
def cell(x, y):
    c = gm.chunk(x >> 6, y >> 6)
    e = ((y & 63) << 6) | (x & 63)
    return c[0][e], c[1][e]


SHUT = set()
for ch in set(CT.DOORS.values()) | {'W'}:
    SHUT |= set(CT.tiles(ch, (CT.SURFACE,)))


def fill(x0, y0):
    box = (sx - 30, sy - 30, sx + CT.W + 30, sy + CT.H + 30)
    seen = {(x0, y0)}; q = deque([(x0, y0)])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) in seen or not (box[0] <= nx < box[2] and box[1] <= ny < box[3]):
                continue
            seen.add((nx, ny))
            t, d = cell(nx, ny)
            if t in SOLID_TILES or d in SOLID_DECOR or (nx, ny) in SHUT:
                continue
            q.append((nx, ny))
    return seen


def has(S, x, y, r=1):
    return any(P(x + dx, y + dy) in S for dx in range(-r, r + 1) for dy in range(-r, r + 1))


FUERA = fill(*P(4, 90))                     # desde el camino, al pie de la Escalinata
ARRIBA = fill(*P(97, 71))                   # desde la salida del Campanario, en las Galerías Altas
SPOTS = dict(atrio=(30, 90), cementerio=(30, 40), claustro=(75, 36), dormitorio=(60, 8), aula=(80, 10), celda=(95, 8),
             refectorio=(55, 40), cereria=(130, 25), patio=(190, 40), campanario=(204, 12), quemadero=(26, 145),
             tribunal=(75, 125), celdas=(75, 150), galeria=(80, 70), coro_alto=(50, 67), nartex=(50, 95), nave=(80, 90),
             pasillo_coro=(107, 150), sacristia=(107, 55), presbiterio=(128, 90), peregrinos=(190, 90))
for k in ('atrio', 'cementerio', 'claustro', 'dormitorio', 'aula', 'celda', 'refectorio', 'cereria', 'patio',
          'campanario', 'quemadero', 'tribunal', 'celdas'):
    assert has(FUERA, *SPOTS[k]), ('no se llega desde fuera', k)
for k in ('galeria', 'coro_alto', 'nartex', 'nave', 'pasillo_coro'):
    assert has(ARRIBA, *SPOTS[k]), ('no se llega desde las Galerías', k)
    assert not has(FUERA, *SPOTS[k]), ('se llega sin subir al Campanario (¿se rodea por fuera?)', k)
for k in ('sacristia', 'presbiterio', 'peregrinos'):
    assert not has(FUERA, *SPOTS[k]) and not has(ARRIBA, *SPOTS[k]), ('abierto', k)
print('a pie: desde fuera', len(FUERA), 'casillas; desde las Galerías', len(ARRIBA))


# --- las escaleras del Campanario: de abajo a la sala de las cuerdas, a las campanas y por el tejado a las Galerías
def pisar(ch, side):
    if side == CT.SURFACE:
        (x_, y_) = CT.tiles(ch, (CT.SURFACE,))[0]
    else:
        ox, oy = plantas.origin(side)
        (a_, b_) = CT.find_in(side, ch)[0]
        x_, y_ = ox + a_, oy + b_
    p.fl_lock = None                        # (como si se hubiera alejado de la escalera por la que llegó)
    w.tp(p, x_ * TILE + 16, y_ * TILE + 16); run(20)
    f = plantas.floor_at(p.x, p.y)
    return f['key'] if f else None


assert pisar('^', CT.SURFACE) == 'ct_cuerdas'
shot('CT_cuerdas')
assert pisar('<', 'ct_cuerdas') == 'ct_campanas'
shot('CT_campanas')
assert pisar('{', 'ct_campanas') is None
assert abs(p.y / TILE - (sy + 70.5)) < 3 and abs(p.x / TILE - (sx + 98)) < 3, (p.x / TILE - sx, p.y / TILE - sy)
shot('CT_galerias')
# --- las gracias: la del Atrio (la del lugar), la del Claustro y la del Nártex
P_ = mundo.plan()
for name, spot in (('Catedral de la Llama Velada', 'atrio'), ('Claustro de los Cantores', 'claustro'),
                   ('Nártex de la Catedral', 'nartex')):
    gx, gy = P_.graces[P_.grace_names.index(name)]
    tx, ty = int(gx // TILE), int(gy // TILE)
    assert (tx, ty) in (FUERA if spot != 'nartex' else ARRIBA), (name, tx - sx, ty - sy)
    assert not J.inside(J.ARENAS['nave'], gx, gy, -64), ('gracia en la arena', name)
# --- la Puerta Grande: desde el Atrio está atrancada; desde el Nártex se quita la tranca y queda abierta (y se guarda)
rx, ry = CT.px('R', (CT.SURFACE,))[4]
w.tp(p, rx - 40, ry); run(5)
assert g.ct_prompt(p.x, p.y) == '[E] Mirar la puerta', g.ct_prompt(p.x, p.y)
w.interact(p); run(4)
assert 'puerta' not in w.ct_open and gm.is_solid(int(rx // TILE), int(ry // TILE))
assert g.vc_dlg and g.vc_dlg['text'] == CT.LOOK['puerta'][1], g.vc_dlg
g.vc_dlg = None
w.tp(p, rx + 40, ry); run(5)
assert g.ct_prompt(p.x, p.y) == '[E] Quitar la tranca', g.ct_prompt(p.x, p.y)
w.interact(p); run(10)
assert 'puerta' in w.ct_open and not gm.is_solid(int(rx // TILE), int(ry // TILE))
assert not g.gm.is_solid(int(rx // TILE), int(ry // TILE)), 'el cliente no ve la puerta abierta'
shot('CT_puerta')
w.story_save()
assert w.ct_save()['catedral']['open'] == ['puerta']
P_ = mundo.plan()
# --- el laboratorio de santos (II-e2): de la sacristía a los Baños, al Coro de Cera y de allí al presbiterio y al Osario
assert pisar('>', CT.SURFACE) == 'ct_banos'
shot('CT_banos')
assert pisar('>', 'ct_banos') == 'ct_coro'
shot('CT_coro')
assert pisar('^', 'ct_coro') is None
pr = CT.PRESB
assert pr[0] < p.x / TILE - sx < pr[2] and pr[1] < p.y / TILE - sy < pr[3], 'no sale al presbiterio'
assert pisar('{', 'ct_coro') is None
ox, oy = plantas.origin(CT.OSARIO)
assert abs(p.x / TILE - ox) < 20 and abs(p.y / TILE - oy) < 12, ('no sale al Osario', p.x / TILE - ox, p.y / TILE - oy)
shot('CT_osario')
assert mundo.SITE_BY_KEY[CT.OSARIO]
# (del Osario se baja al pasadizo, pero la reja está cerrada por el otro lado; desde el laboratorio se abre)
lx, ly = plantas.origin('ct_coro')
assert pisar('>', CT.OSARIO) == 'ct_coro' and p.x / TILE - lx < 10, p.x / TILE - lx
xq, yq = CT.px('X', ('ct_coro',))[2]
assert gm.is_solid(int(xq // TILE), int(yq // TILE))
w.tp(p, xq - 40, yq); run(4)
assert g.ct_prompt(p.x, p.y) == '[E] Mirar la reja', g.ct_prompt(p.x, p.y)
g.vc_dlg = None
w.interact(p); run(4)
assert 'osario' not in w.ct_open and g.vc_dlg and g.vc_dlg['text'] == CT.LOOK['osario'][1]
g.vc_dlg = None
w.tp(p, xq + 40, yq); run(4)
assert g.ct_prompt(p.x, p.y) == '[E] Descorrer el pasador', g.ct_prompt(p.x, p.y)
w.interact(p); run(6)
assert 'osario' in w.ct_open and not gm.is_solid(int(xq // TILE), int(yq // TILE))
assert not g.gm.is_solid(int(xq // TILE), int(yq // TILE))
# la portezuela de servicio de los Baños: se abre desde el pasadizo (abajo), no desde el rellano
xs_, ys_ = CT.px('$', ('ct_banos',))[1]
w.tp(p, xs_, ys_ - 40); run(4)
assert g.ct_prompt(p.x, p.y) == '[E] Mirar la portezuela'
w.interact(p); run(4)
assert 'servicio' not in w.ct_open
g.vc_dlg = None
w.tp(p, xs_, ys_ + 40); run(4)
w.interact(p); run(6)
assert 'servicio' in w.ct_open
assert set(w.ct_save()['catedral']['open']) == {'puerta', 'osario', 'servicio'}
# la gracia del Coro de Cera
assert 'Bajo el Altar de la Santa' in P_.grace_names
# a pie por el laboratorio: de la escalera de la sacristía a la de la Santa y a la reja del osario
def fill_floor(sec, ch):
    ox, oy = plantas.origin(sec)
    rows = CT.FLOOR_PLANS[sec]
    (a, b) = CT.find_in(sec, ch)[0]
    start = (ox + a, oy + b + (1 if b == 0 or rows[b - 1][a] == '#' else -1))
    seen = {start}; q = deque([start])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) in seen:
                continue
            seen.add((nx, ny))
            t, d = cell(nx, ny)
            if t in SOLID_TILES or d in SOLID_DECOR:
                continue
            q.append((nx, ny))
    return seen
B = fill_floor('ct_banos', '<')
for ch in ('>', 'q', 'j', 'p', 'y', '8'):
    (a, b) = CT.find_in('ct_banos', ch)[0]
    ox, oy = plantas.origin('ct_banos')
    assert any((ox + a + dx, oy + b + dy) in B for dx in (-1, 0, 1) for dy in (-1, 0, 1)), ('Baños: no se llega', ch)
Cc = fill_floor('ct_coro', '<')
for ch in ('^', 'r', 'e', 'G', 'X', 'A'):
    (a, b) = CT.find_in('ct_coro', ch)[0]
    ox, oy = plantas.origin('ct_coro')
    assert any((ox + a + dx, oy + b + dy) in Cc for dx in (-1, 0, 1) for dy in (-1, 0, 1)), ('Coro: no se llega', ch)
# la Hermana Clemencia, en los Baños
assert 'banera' in {k for k, _, _ in CT.garrison()}
bi = next(i for i, (k, _, _) in enumerate(CT.garrison()) if k == 'banera')
w.tp(p, *CT.garrison()[bi][1:]); p.x += 200; run(20)
assert bi in w.ct_live and w.ents[w.ct_live[bi]].kind == 'banera'
shot('CT_clemencia')
ox, oy = plantas.origin('ct_coro')
for name, (a, b) in (('CT_coro_sala', (36, 14)), ('CT_tilo', (32, 11))):
    w.tp(p, (ox + a) * TILE + 16, (oy + b) * TILE + 16); run(40)
    shot(name)
# --- lo que se mira con [E] (arriba y en las plantas)
for key, qx, qy in CT.look_pts():
    w.tp(p, qx, qy + 30); run(4)
    g.vc_dlg = None
    w.interact(p); run(4)
    assert g.vc_dlg and g.vc_dlg['text'] == CT.LOOK[key][1], (key, g.vc_dlg)
    g.vc_dlg = None
print('[E]: lo que se mira', sorted({k for k, *_ in CT.look_pts()}))
# --- la guarnición: aparece al acercarse; el Cerero Mayor, élite, en la Cerería; los muertos vuelven al descansar
gar = CT.garrison()
kinds = {k for k, _, _ in gar}
assert {'llama_hermano', 'llama_penitente', 'llama_ballestero', 'templario', 'inquisidor', 'banshee', 'cerero_mayor'} <= kinds
assert len(gar) >= 40, len(gar)
assert not any(J.inside(J.ARENAS['nave'], x, y) for _, x, y in gar), 'guarnición en la arena'
ci = next(i for i, (k, _, _) in enumerate(gar) if k == 'cerero_mayor')
cx, cy = gar[ci][1:]
w.tp(p, *px(110, 30)); run(30)
assert ci in w.ct_live, 'el Cerero Mayor no aparece'
e = w.ents[w.ct_live[ci]]
assert ENEMIES['cerero_mayor'].get('elite') and e.kind == 'cerero_mayor'
shot('CT_cereria')
e.hp = 0; e.alive = False
w.story_enemy_died(e); run(20)
assert ci in w.ct_dead and ci not in w.ct_live
w.story_reset(p, rest=True); run(20)
assert ci in w.ct_live, 'el Cerero Mayor no vuelve al descansar'
# capturas de las zonas
p.mhp = p.hp = 99999
for name, (x, y) in (('CT_escalinata', (8, 90)), ('CT_atrio', (26, 90)), ('CT_claustro', (75, 38)), ('CT_dormitorio', (60, 8)), ('CT_patio', (190, 36)),
                     ('CT_coro_alto', (50, 68)), ('CT_quemadero', (26, 138)), ('CT_tribunal', (75, 120)),
                     ('CT_nave', (70, 90))):       # (la nave, la última: al entrar empieza la pelea con Bastian)
    w.tp(p, *px(x, y)); run(45)
    shot(name)
print('t_catedral OK')
