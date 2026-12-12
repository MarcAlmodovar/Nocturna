"""H4c: el Castillo Gris y el diezmo de Brezal (castillo.py), escenario entero desde el 2026-12-12 (CASTILLO.md).
A pie: desde fuera solo se llega al real de los carreteros, la obra, el adarve del oeste y la azotea de la Cuervera; cada
patio queda aparte hasta que se abre su paso. La noche del diezmo, Brezal, el rastrillo (trabado tras Gaspar), la
Cuervera, la poterna, las bodegas y la barricada, la guarnición, el carcelero, la celda, el atajo de la reja, la vuelta
(se abren el rastrillo, la reja del cuervo y la torre) y lo que se lee. Guarda G_*.png en capturas."""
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
SLOT = 6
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


import collections
import castillo as CG
import jefes as J
from data import TILE, SOLID_TILES, SOLID_DECOR, ENEMIES

run(30); g.cine = None; g.banners = []
p.mhp = p.hp = 99999
gm = w.gm
sx, sy = CG.origin()
solid = lambda pt: gm.is_solid(int(pt[0] // TILE), int(pt[1] // TILE))


def vecino(k):
    return next(n for n in g.vc_all() if n['k'] == k)


def ir(x, y, n=25):
    w.tp(p, x, y); run(n)


def P(x, y):
    return sx + x, sy + y


def cell(x, y):
    c = gm.chunk(x >> 6, y >> 6)
    e = ((y & 63) << 6) | (x & 63)
    return c[0][e], c[1][e]


# --- a pie, por arriba: lo que se alcanza desde fuera y desde cada patio con las puertas cerradas
def fill(x0, y0):
    box = (sx - 40, sy - 40, sx + CG.W + 40, sy + CG.H + 60)
    seen = {(x0, y0)}; q = deque([(x0, y0)])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) in seen or not (box[0] <= nx < box[2] and box[1] <= ny < box[3]):
                continue
            seen.add((nx, ny))
            t, d = cell(nx, ny)
            if t in SOLID_TILES or d in SOLID_DECOR:
                continue
            q.append((nx, ny))
    return seen


def has(S, x, y, r=1):
    return any(P(x + dx, y + dy) in S for dx in range(-r, r + 1) for dy in range(-r, r + 1))


SPOTS = dict(frente=(110, 195), cuesta=(60, 193), real=(24, 140), obra=(20, 100), rampa=(41, 107), adarve=(47, 120),
             azotea=(48, 146), carros=(110, 160), cocina=(76, 166), despensa=(138, 166), cuadras=(190, 150),
             armas=(116, 100), capilla=(66, 84), guardia=(150, 110), cantina=(190, 110), dormitorio=(170, 84),
             alto=(100, 55), salon=(93, 30), jardin=(190, 45), torre=(154, 20))
ZONAS = dict(fuera=('frente', 'cuesta', 'real', 'obra', 'rampa', 'adarve', 'azotea'),
             carros=('carros', 'cocina', 'despensa', 'cuadras'),
             armas=('armas', 'capilla', 'guardia', 'cantina', 'dormitorio'),
             alto=('alto', 'salon', 'jardin'))
R = {k: fill(*P(*SPOTS[v[0]])) for k, v in ZONAS.items()}
for k, S in R.items():
    got = {n for n, v in SPOTS.items() if has(S, *v)}
    assert got == set(ZONAS[k]), (k, sorted(got ^ set(ZONAS[k])))
print('a pie:', {k: len(S) for k, S in R.items()})
# las gracias: la Encrucijada, fuera; la del lugar, en la capilla del Patio de Armas
P_ = mundo.plan()
for name, zona in (('Encrucijada del Heraldo', 'fuera'), ('Castillo Gris', 'armas')):
    gx_, gy_ = P_.graces[P_.grace_names.index(name)]
    assert (int(gx_ // TILE), int(gy_ // TILE)) in R[zona], (name, zona)
assert 'Antesala de la Castellana' in P_.grace_names
gi = P_.grace_names.index('Encrucijada del Heraldo')
gx, gy = P_.graces[gi]
# el Patio del Heraldo sigue delante de la Puerta Mayor, fuera del castillo
a_h = J.ARENAS['puerta_gris']
assert (int(a_h['x'] // TILE), int(a_h['y'] // TILE)) in R['fuera'] and a_h['y'] / TILE > sy + CG.H, (a_h['x'], a_h['y'])
assert abs(a_h['x'] / TILE - (sx + CG.GATE_X)) < 2

# --- el castillo: la gracia de la encrucijada, el rastrillo bajado y Gaspar delante
ir(gx, gy + 30, 40)
shot('G_encrucijada')
Rr = CG.px('R')
ir(Rr[2][0], Rr[2][1] + 40, 30)
assert 'rastrillo' in (g.cg_prompt(p.x, p.y) or ''), g.cg_prompt(p.x, p.y)
w.interact(p); run(5)
assert g.vc_dlg and 'Gaspar' in g.vc_dlg['text'], g.vc_dlg
shot('G_rastrillo')
g.vc_dlg = None
assert all(solid(q) for q in Rr), 'el rastrillo no es macizo'
# --- todavía no ha pasado nada: los niños están en Brezal, la celda vacía
assert g.cg_stage() == 'antes'
assert any(n['k'] == 'nico' for n in g.vc_all()) and not any(n['k'] == 'nico_celda' for n in g.vc_all())
# --- se vence a la Bestia y se descansa: esa noche baja la Guardia
w.j_done.add('bestia')
w.story_rest(p, (gx, gy)); run(10)
assert w.cg == 'diezmo' and g.cg_stage() == 'diezmo', w.cg
assert not any(n['k'] in ('nico', 'liebre') for n in g.vc_all()), 'los niños siguen en Brezal'
shot('G_noche')
# ...y cuando cae Gaspar el rastrillo sigue trabado: hay que rodear la muralla
w.j_done.add('gaspar'); run(20)
assert 'rastrillo' not in g.cg_opened() and all(solid(q) for q in Rr), 'el rastrillo se abre al caer Gaspar'
ir(Rr[2][0], Rr[2][1] + 40, 10)
w.interact(p); run(5)
assert g.vc_dlg and g.vc_dlg['text'] == CG.LOOK['trabado'][1], g.vc_dlg
g.vc_dlg = None
# --- Brezal: te lo cuentan
bz = mundo.PLACE_BY_KEY['brezal']
ir(bz['x'] * TILE, (bz['y'] + 6) * TILE, 30)
assert w.cg == 'castillo' and g.pr_dlg, (w.cg, g.pr_dlg)
assert g.pr_dlg[0][0] == 'casilda'
run(20)
shot('G_diezmo')
g.pr_dlg = []
n = vecino('remedios')
assert g.mol_lines(n) == n['by']['castillo']
# el rombo, desde la Encrucijada: a la rampa de la obra
ir(gx, gy + 30, 10)
txt, pt = g.cg_goal()
assert txt == CG.GOAL_RODEO and pt == CG.plan_pt(CG.RAMPA[0], (CG.RAMPA[1] + CG.RAMPA[3]) // 2), (txt, pt)
# capturas de fuera
for name, (x, y) in (('G_cuesta', (70, 193)), ('G_real', (24, 146)), ('G_tablon', (30, 141)), ('G_obra', (22, 102)),
                     ('G_rampa', (36, 107)), ('G_adarve', (47, 124)), ('G_azotea', (48, 148))):
    ir(*CG.plan_pt(x, y), 40)
    shot(name)


# --- las escaleras: de la azotea de la Cuervera a la casa del cuervero y de allí al Patio de los Carros
def pisar(ch, side):
    if side == CG.SURFACE:
        (x_, y_) = CG.tiles(ch, (CG.SURFACE,))[0]
    else:
        ox, oy = plantas.origin(side)
        (a_, b_) = CG.find_in(side, ch)[0]
        x_, y_ = ox + a_, oy + b_
    p.fl_lock = None                        # (como si se hubiera alejado de la escalera por la que llegó)
    w.tp(p, x_ * TILE + 16, y_ * TILE + 16); run(20)
    f = plantas.floor_at(p.x, p.y)
    return f['key'] if f else None


def en(zona):
    return (int(p.x // TILE), int(p.y // TILE)) in R[zona]


assert pisar('(', CG.SURFACE) == 'cg_cuervera'
shot('G_cuervera')
assert pisar('>', 'cg_cuervera') is None and en('carros'), (p.x / TILE - sx, p.y / TILE - sy)
assert CG.inside(p.x, p.y) and g.cg_goal()[0] == CG.GOALS['castillo']
assert pisar('<', 'cg_cuervera') is None and en('fuera')
# de la cocina, por las bodegas, a la cantina del Patio de Armas
assert pisar('>', CG.SURFACE) == 'cg_bodegas'
shot('G_bodegas')
assert pisar('^', 'cg_bodegas') is None and en('armas'), (p.x / TILE - sx, p.y / TILE - sy)
assert pisar('<', 'cg_bodegas') is None and en('carros')
# del cuerpo de guardia a los calabozos, y de la torre, piso a piso, al Salón de los Cuervos
assert pisar(']', CG.SURFACE) == 'cg_calabozos'
assert pisar('<', 'cg_calabozos') is None and en('armas')
assert pisar('^', CG.SURFACE) == 'cg_archivo'
assert pisar('<', 'cg_archivo') == 'cg_aposentos'
assert pisar('<', 'cg_aposentos') == 'cg_salon'
shot('G_salon')
a_ = J.ARENAS['torre']
assert plantas.floor_at(a_['x'], a_['y'])['key'] == 'cg_salon'


# a pie por las plantas: de una escalera a la otra y a lo que hay dentro
def fill_floor(sec, ch):
    ox, oy = plantas.origin(sec)
    rows = CG.FLOOR_PLANS[sec]
    (a, b) = CG.find_in(sec, ch)[0]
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


for sec, start, marks in (('cg_cuervera', '<', '>Iy'), ('cg_bodegas', '<', '^d'), ('cg_calabozos', '<', '!4eD')):
    S = fill_floor(sec, start)
    ox, oy = plantas.origin(sec)
    for ch in marks:
        (a, b) = CG.find_in(sec, ch)[0]
        assert any((ox + a + dx, oy + b + dy) in S for dx in (-1, 0, 1) for dy in (-1, 0, 1)), (sec, 'no se llega', ch)

# --- la poterna: desde fuera está atrancada; desde dentro se quita la tranca y queda abierta (el atajo a la Encrucijada)
Q = CG.px('Q')
ir(Q[0][0] - 44, Q[0][1], 8)
assert g.cg_prompt(p.x, p.y) == '[E] Mirar la poterna', g.cg_prompt(p.x, p.y)
w.interact(p); run(3)
assert 'poterna' not in w.cg_opened() and all(solid(q) for q in Q)
g.vc_dlg = None
ir(Q[0][0] + 44, Q[0][1], 8)
assert g.cg_prompt(p.x, p.y) == '[E] Quitar la tranca', g.cg_prompt(p.x, p.y)
w.interact(p); run(10)
assert 'poterna' in g.cg_opened() and not any(solid(q) for q in Q), 'la poterna sigue cerrada'
shot('G_poterna')
assert ((int(Q[0][0] // TILE) - 2, int(Q[0][1] // TILE)) in R['fuera'])
ir(gx, gy + 30, 10)
assert g.cg_goal()[0] == CG.GOAL_POTERNA
# --- la barricada de la escalinata: desde el Patio de los Carros no se mueve; desde el de Armas se echa abajo
Z = CG.px('Z')
zx, zy = Z[5]
ir(zx, zy + 48, 8)
assert g.cg_prompt(p.x, p.y) == '[E] Mirar la barricada', g.cg_prompt(p.x, p.y)
w.interact(p); run(3)
assert 'barricada' not in w.cg_opened() and g.vc_dlg and g.vc_dlg['text'] == CG.LOOK['barricada'][1]
g.vc_dlg = None
shot('G_barricada')
ir(zx, zy - 40, 8)
assert g.cg_prompt(p.x, p.y) == '[E] Echar abajo la barricada', g.cg_prompt(p.x, p.y)
w.interact(p); run(10)
assert 'barricada' in g.cg_opened() and not any(solid(q) for q in Z)
assert not any(g.gm.is_solid(int(q[0] // TILE), int(q[1] // TILE)) for q in Z), 'en el cliente sigue cerrada'
# la reja del cuervo, cerrada hasta la vuelta
U = CG.px('U')
ir(U[2][0], U[2][1] + 44, 8)
assert g.cg_prompt(p.x, p.y) == '[E] Mirar la reja', g.cg_prompt(p.x, p.y)
w.interact(p); run(3)
assert g.vc_dlg and g.vc_dlg['text'] == CG.LOOK['alto'][1] and all(solid(q) for q in U)
g.vc_dlg = None

# --- la guarnición: aparece al acercarse, en todas las partes del castillo
gar = CG.garrison()
kinds = collections.Counter(k for k, _, _ in gar)
print('guarnición', len(gar), dict(kinds))
assert {'gris_carretero', 'sabueso_rey', 'cuervo', 'gris_sargento', 'gris_cuervero', 'gris_caballero', 'gris_carcelero'} <= set(kinds)
for k in ('gris_sargento', 'gris_cuervero', 'gris_carcelero'):
    assert kinds[k] == 1 and ENEMIES[k].get('elite'), k
cx, cy = CG.plan_pt(116, 100)
ir(cx, cy, 60)
gris = [e for e in w.ents.values() if getattr(e, 'cg', None) is not None]
assert 0 < len(gris) < len(gar), len(gris)        # sólo los de cerca
salen = {}
for (k_, x_, y_) in gar:                         # recorriendo el castillo (y sus plantas) salen todos
    w.tp(p, x_, y_ + 80); run(14)
    salen.update({e.cg: e.kind for e in w.ents.values() if getattr(e, 'cg', None) is not None})
assert len(salen) == len(gar), (len(salen), len(gar))
for k in ('gris_sargento', 'gris_cuervero', 'gris_caballero', 'gris_carretero'):
    i = next(i for i, (kk, _, _) in enumerate(gar) if kk == k)
    ir(gar[i][1] + 90, gar[i][2] + 40, 20)
    shot('G_' + k)
# capturas de dentro
for name, (x, y) in (('G_carros', (110, 150)), ('G_carro_ivo', (98, 143)), ('G_cocina', (76, 166)), ('G_patio', (116, 100)),
                     ('G_horca', (118, 93)), ('G_capilla', (70, 82)), ('G_cantina', (190, 110))):
    ir(*CG.plan_pt(x, y), 30)
    shot(name)
ir(cx, cy, 10)
assert g.cg_goal()[0] == CG.GOALS['castillo']
# la reja del atajo, desde el patio: cerrada y sin alcanzar la palanca
Wg = CG.px('W')[0]
D = CG.px('D')[0]
assert all(solid(q) for q in CG.px('W')), 'la reja del atajo está abierta antes de tiempo'
# --- los calabozos: los niños en la celda, cerrada hasta que cae Bodo
ir(D[0], D[1] + 40, 30)
assert any(n['k'] == 'liebre_celda' for n in g.vc_all())
w.interact(p); run(3)
assert g.vc_dlg and 'Bodo' in g.vc_dlg['text'] and w.cg == 'castillo', g.vc_dlg
shot('G_celda')
g.vc_dlg = None
bodo = next(e for e in w.ents.values() if getattr(e, 'cg', None) is not None and e.kind == 'gris_carcelero')
w.hurt_ent(bodo, bodo.mhp * 5, '', p); run(10)
assert w.cg_jailer in w.cg_dead, 'Bodo no cuenta como muerto'
ir(D[0], D[1] + 40, 5)
assert g.cg_prompt(p.x, p.y) == '[E] Abrir la celda'
w.interact(p); run(10)
assert w.cg == 'libres' and 'celda' in g.cg_opened() and g.pr_dlg, w.cg
shot('G_libres')
g.pr_dlg = []
run(10)
assert not any(n['k'] == 'liebre_celda' for n in g.vc_all())
# la palanca, desde dentro: abre el atajo
v = CG.px('!')[0]
ir(v[0] + 6, v[1] + 4, 10)
assert g.cg_prompt(p.x, p.y) == '[E] Tirar de la palanca', g.cg_prompt(p.x, p.y)
w.interact(p); run(10)
assert 'reja' in g.cg_opened()
shot('G_palanca')
assert not any(solid(q) for q in CG.px('W')), 'la reja abierta no deja pasar'
assert all(solid(q) for q in CG.px('V')), 'las otras rejas se han abierto'
assert pisar('{', 'cg_calabozos') is None and en('armas')
# al descansar vuelve la guarnición, pero las puertas siguen abiertas
w.story_rest(p, (gx, gy)); run(20)
assert w.cg_jailer not in w.cg_dead and {'reja', 'celda', 'poterna', 'barricada'} <= w.cg_opened()
# --- de vuelta en Brezal
r0 = p.runes
ir(bz['x'] * TILE, (bz['y'] + 6) * TILE, 30)
assert w.cg == 'vuelta' and p.runes == r0 + CG.REWARD, (w.cg, p.runes - r0)
run(30)
shot('G_vuelta')
g.pr_dlg = []
assert any(n['k'] == 'liebre' for n in g.vc_all())
assert g.mol_lines(vecino('casilda')) == vecino('casilda')['by']['vuelta']
# la castellana lo abre todo: el rastrillo, la reja del cuervo y la torre
run(20)
for ch in 'RUK':
    assert not any(solid(q) for q in CG.px(ch)), ('sigue cerrado', ch)
    assert not any(g.gm.is_solid(int(q[0] // TILE), int(q[1] // TILE)) for q in CG.px(ch)), ('en el cliente', ch)
F2 = fill(*P(*SPOTS['frente']))
for k in ('carros', 'armas', 'alto', 'salon', 'jardin', 'torre'):
    assert has(F2, *SPOTS[k]), ('tras la vuelta no se llega desde la Puerta', k)
# se guarda
w.story_save()
sv = hg.load()
assert sv['castillo']['s'] == 'vuelta' and set(sv['castillo']['open']) == {'reja', 'celda', 'poterna', 'barricada'}, sv.get('castillo')
# --- lo que se lee con [E]
for (k_, x_, y_) in CG.look_pts():
    ir(x_, y_ + 40, 6)
    assert g.cg_prompt(p.x, p.y) and g.cg_prompt(p.x, p.y).startswith('[E] '), (k_, g.cg_prompt(p.x, p.y))
    g.vc_dlg = None
    w.interact(p); run(4)
    assert g.vc_dlg and g.vc_dlg['text'] == CG.LOOK[k_][1], (k_, g.vc_dlg)
    shot('G_look_' + k_)
    g.vc_dlg = None
print('[E]:', sorted({k for k, *_ in CG.look_pts()}))
# el rombo, desde el patio, señala la escalera de la torre
for name, (x, y) in (('G_alto', (100, 56)), ('G_gran_salon', (93, 28)), ('G_jardin', (188, 42)), ('G_torre', (154, 42))):
    ir(*CG.plan_pt(x, y), 30)
    shot(name)
w.tp(p, cx, cy); run(3)
rx, ry = plantas.route_pt((p.x, p.y), (a_['x'], a_['y']))
assert (int(rx // TILE), int(ry // TILE)) in [(x_, y_) for (x_, y_) in CG.tiles('^')] or abs(ry - CG.tiles('^')[0][1] * TILE) < 64, (rx, ry)
print('t_castillo OK')
