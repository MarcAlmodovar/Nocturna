"""La Ciudad hundida, Aguaclara (II-g, hundida.py): el recorrido se anda con la marea baja (Calzada → Patio → Barrio de los
Tejados → Casa de las Mareas → Plaza → Puerto → Jardines → Palacio → Antesala → Trono) y también con la alta, por las
azoteas y los tablones; la marea sube y baja (arrastra a quien pilla en la calle y hunde a los ahogados, que vuelven al
bajar), y el cliente la ve; los dos atajos se abren solo desde su lado; las gracias de dentro; la guarnición (el capitán,
élite) y lo que se mira con [E]; al caer la reina, la marea se queda baja y el puerto se vacía. Guarda HU_*.png."""
import os, sys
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
SLOT = 28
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


import hundida as HU
from data import TILE, SOLID_TILES, SOLID_DECOR, ENEMIES, T_DEEP, T_SHALLOW
import armas_historia as AH

run(30); g.cine = None; g.banners = []
gm = w.gm
sx, sy = HU.origin()
M = HU.M


def P(x, y):
    """Casilla del mundo de una casilla de la ciudad (sin la roca de alrededor)."""
    return sx + M + x, sy + M + y


def px(x, y):
    a, b = P(x, y)
    return a * TILE + TILE // 2, b * TILE + TILE // 2


def cell(x, y, m=gm):
    c = m.chunk(x >> 6, y >> 6)
    e = ((y & 63) << 6) | (x & 63)
    return c[0][e], c[1][e]


def fill(x0, y0):
    box = (sx - 5, sy - 5, sx + HU.W + 5, sy + HU.H + 30)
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


ENTRADA = (sx + M + 162, sy + HU.H + 2)         # en el camino, al pie de la Calzada
SPOTS = dict(calzada=(162, 140), puerta=(162, 107), patio=(150, 97), azotea=(161, 78), calle=(167, 75),
             azotea_norte=(119, 16), mareas=(100, 15), cuesta=(100, 36), plaza=(93, 74), calle_puerto=(90, 92),
             muelle=(60, 103), lonja=(108, 116), embarcadero=(59, 132), jardines=(30, 92), corte=(36, 76),
             aposentos=(18, 20), antesala=(46, 55), trono=(46, 30), paseo=(70, 52), calle_mayor=(130, 95),
             mayor_oeste=(115, 95), puerto_fondo=(24, 138))
assert gm.is_solid(*P(*SPOTS['puerto_fondo'])), 'el puerto no es agua honda'
BAJA = fill(*ENTRADA)
for k in ('calzada', 'puerta', 'patio', 'azotea', 'calle', 'azotea_norte', 'mareas', 'cuesta', 'plaza', 'calle_puerto',
          'muelle', 'lonja', 'embarcadero', 'jardines', 'corte', 'aposentos', 'antesala', 'trono', 'paseo', 'calle_mayor',
          'mayor_oeste'):
    assert has(BAJA, *SPOTS[k]), ('marea baja: no se llega', k)
assert not has(BAJA, *SPOTS['puerto_fondo'], r=0)
print('marea baja: se llega a', len(BAJA), 'casillas')
# --- marea alta: se cruza por las azoteas y los tablones
w.tp(p, *px(*SPOTS['plaza'])); run(5)                 # (la marea solo corre con alguien dentro)
w.hu_tide = 2; w.hu_apply(); run(3)
assert gm.tile_at(*px(*SPOTS['calle'])) == T_DEEP, 'la calle no se cubre'
assert g.gm.tile_at(*px(*SPOTS['calle'])) == T_DEEP, 'el cliente no ve la marea alta'
ALTA = fill(*ENTRADA)
for k in ('calzada', 'patio', 'azotea', 'azotea_norte', 'mareas', 'plaza', 'muelle', 'lonja', 'jardines', 'antesala', 'trono'):
    assert has(ALTA, *SPOTS[k]), ('marea alta: no se llega por las azoteas', k)
for k in ('calle', 'paseo'):
    assert not has(ALTA, *SPOTS[k], r=0), ('marea alta: la calle se anda', k)
print('marea alta: se llega a', len(ALTA), 'casillas (por las azoteas)')
shot('HU_alta_mapa')
w.hu_tide = 0; w.hu_apply(); run(3)
assert gm.tile_at(*px(*SPOTS['calle'])) == T_SHALLOW
# --- cada trozo de calle tiene una escalera (adonde arrastra la marea)
tops = set(HU.stair_tops())
assert len(tops) > 20, len(tops)
# --- las gracias: la Puerta del Lago (la del lugar), la Fuente de Aguaclara y la Antesala de la Reina
PL = mundo.plan()
for name, spot in (('Ciudad hundida', 'calzada'), ('La Fuente de Aguaclara', 'plaza'), ('La Antesala de la Reina', 'antesala')):
    gx, gy = PL.graces[PL.grace_names.index(name)]
    tx, ty = int(gx // TILE), int(gy // TILE)
    assert (tx, ty) in BAJA and (tx, ty) in ALTA, (name, tx - sx, ty - sy)
# --- la marea corre mientras hay alguien dentro: arrastra a quien pilla en la calle y hunde a los ahogados
p.mhp = p.hp = 1000
w.tp(p, *px(*SPOTS['calle'])); run(30)
gi = next(i for i, (k, x, y) in enumerate(w.hu_gar) if k == 'ahogado' and w.hu_gtide[i] and
          (x - p.x) ** 2 + (y - p.y) ** 2 < 1200 ** 2)
assert gi in w.hu_live, 'el ahogado de la calle no aparece'
w.hu_tt = HU.TIDE_T[0] - 0.05; run(3)
assert w.hu_tide == 1, w.hu_tide
shot('HU_sube')
w.hu_tt = HU.TIDE_T[1] - 0.05; run(4)
assert w.hu_tide == 2
assert not w.hu_in_tide(p.x, p.y), 'la marea no te saca de la calle'
assert (int(p.x // TILE), int(p.y // TILE)) in tops or min((a * TILE - p.x) ** 2 + (b * TILE - p.y) ** 2 for a, b in tops) < 64 ** 2
assert p.hp < 1000, 'el golpe de la marea'
assert gi not in w.hu_live and gi not in w.hu_dead, 'el ahogado no se hunde'
shot('HU_alta')
for _ in range(20):
    w.hu_tt = 99; run(2)
    if w.hu_tide == 0:
        break
assert w.hu_tide == 0
run(20)
assert gi in w.hu_live, 'el ahogado no se levanta al bajar la marea'
assert g.gm.tile_at(*px(*SPOTS['calle'])) == T_SHALLOW
# sin nadie dentro, la marea se queda baja
w.hu_tide, w.hu_tt = 2, 0.0
w.tp(p, ENTRADA[0] * TILE + 16, (ENTRADA[1] + 20) * TILE); run(10)
assert w.hu_tide == 0 and w.hu_tt == 0
# --- los atajos: la reja de la Calle Mayor (desde la Plaza) y la Puerta del Paseo (desde la Antesala)
for k, (ch, side) in HU.DOORS.items():
    qx, qy = HU.px(ch)[2]
    other, mine = (qx + 50, qy), (qx - 50, qy)
    w.tp(p, *other); run(5)
    assert g.hu_prompt(p.x, p.y).startswith('[E] Mirar'), (k, g.hu_prompt(p.x, p.y))
    g.vc_dlg = None
    w.interact(p); run(4)
    assert k not in w.hu_open and g.vc_dlg and g.vc_dlg['text'] == HU.LOOK[k][1], (k, g.vc_dlg)
    g.vc_dlg = None
    w.tp(p, *mine); run(5)
    assert not g.hu_prompt(p.x, p.y).startswith('[E] Mirar'), (k, g.hu_prompt(p.x, p.y))
    w.interact(p); run(8)
    assert k in w.hu_open and not gm.is_solid(int(qx // TILE), int(qy // TILE)), k
    assert not g.gm.is_solid(int(qx // TILE), int(qy // TILE)), ('el cliente no la ve abierta', k)
w.story_save()
assert sorted(w.hu_save()['hundida']['open']) == ['paseo', 'reja']
ABIERTO = fill(*ENTRADA)
assert has(ABIERTO, *SPOTS['mayor_oeste'])
# --- lo que se mira con [E]
for key, qx, qy in HU.look_pts():
    if key == 'primeros':
        continue                                    # (bajo el agua hasta que caiga la reina)
    best = min(((qx + dx, qy + dy) for dx in (-40, 0, 40) for dy in (-40, 0, 40)
                if (int((qx + dx) // TILE), int((qy + dy) // TILE)) in BAJA),
               key=lambda q: (q[0] - qx) ** 2 + (q[1] - qy) ** 2, default=None)
    assert best is not None, ('no se llega a mirar', key)
    w.tp(p, *best); run(4)
    g.vc_dlg = None
    w.interact(p); run(4)
    assert g.vc_dlg and g.vc_dlg['text'] == HU.LOOK[key][1], (key, g.vc_dlg)
    g.vc_dlg = None
print('[E]: lo que se mira', sorted({k for k, *_ in HU.look_pts()}))
# --- la guarnición: el capitán del puerto, élite, al final del muelle largo, y el ancla a su lado
gar = HU.garrison()
kinds = {k for k, _, _ in gar}
assert {'ahogado', 'ahogado_gris', 'buzo', 'buzo_ballestero', 'capitan_ahogado', 'golem_lodo', 'sanguijuela'} <= kinds, kinds
assert len(gar) >= 40, len(gar)
ci = next(i for i, (k, _, _) in enumerate(gar) if k == 'capitan_ahogado')
w.tp(p, *px(59, 112)); run(30)
assert ci in w.hu_live and ENEMIES['capitan_ahogado'].get('elite')
e = w.ents[w.hu_live[ci]]
shot('HU_capitan')
e.hp = 0; e.alive = False
w.story_enemy_died(e); run(10)
assert ci in w.hu_dead
w.story_reset(p, rest=True); run(20)
assert ci in w.hu_live, 'el capitán no vuelve al descansar'
ax, ay = mundo.place_pt('ciudad_hundida', *AH.WEAPONS['h_ancla_hundida']['at'][1:3])
assert (int(ax // TILE), int(ay // TILE)) in BAJA, 'el ancla no está en el muelle'
# --- el Diario: «La Reina de Aguaclara», de Marisma (desde que vuelve Pardal), con lo que has visto en la ciudad
import misiones as MS
q = MS.QUEST_BY_KEY['reina']
assert g.qs_status(q) != 'active'
w.a2_set('libro'); run(5)
assert g.qs_status(q) == 'active' and len(g.qs_entries(q)) == 2, (g.qs_status(q), g.qs_entries(q))
assert w.hu_save()['hundida']['visto']
tx, pt = g.qs_goal_of(q)
assert pt and g.hu_in_city(*pt), (tx, pt)
# --- al caer la reina: la marea se queda baja y el puerto se vacía hasta la Escalera de los Primeros
w.j_done.add('reina'); run(20)
assert g.qs_status(q) == 'done' and len(g.qs_entries(q)) == 3
assert w.hu_calm() and w.hu_tide == 0
CALMA = fill(*ENTRADA)
assert has(CALMA, *SPOTS['puerto_fondo']), 'el puerto no se vacía'
assert g.gm.tile_at(*px(*SPOTS['puerto_fondo'])) == T_SHALLOW
qx, qy = HU.px('X')[0]
w.tp(p, qx, qy + 32); run(5)
g.vc_dlg = None
w.interact(p); run(4)
assert g.vc_dlg and g.vc_dlg['text'] == HU.LOOK['primeros'][1]
g.vc_dlg = None
w.j_done.discard('reina'); run(5)
# --- capturas
p.mhp = p.hp = 99999
for name, (x, y) in (('HU_calzada', (162, 132)), ('HU_puerta', (162, 100)), ('HU_barrio', (150, 60)),
                     ('HU_azoteas', (125, 30)), ('HU_mareas', (100, 18)), ('HU_plaza', (93, 70)),
                     ('HU_puerto', (60, 108)), ('HU_lonja', (108, 114)), ('HU_jardines', (36, 92)),
                     ('HU_corte', (36, 72)), ('HU_aposentos', (18, 22)), ('HU_antesala', (46, 54)), ('HU_trono', (46, 30))):
    w.tp(p, *px(x, y)); run(45)
    shot(name)
print('t_hundida OK')
