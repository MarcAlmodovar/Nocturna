"""II-g2: la Reina Ahogada en el Salón del Trono de la Ciudad hundida: se baja por la escalera de la Antesala; la arena
(sin el trono ni la escalera dentro, con las seis columnas), sus frases de entrada, la pelea (el cántaro, la ola, el
remolino que tira, el agarre que ahoga, hundirse, la llamada a los ahogados, el barrido y, con rabia, la marea del salón,
de la que solo se salva quien se arrima a una columna), su caída, su alma, el Diario, la marea de la ciudad que se queda
baja y lo que dice Marisma después. Guarda R_*.png."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 29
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
import jefes as J
import misiones as MS
import magia
import caras
import hundida as HU
from data import TILE, T_SHALLOW, T_DEEP

run(30); g.cine = None; g.banners = []
a = J.ARENAS['trono']
D = J.DEFS['reina']
gm = w.gm
# --- la arena: dentro del Salón del Trono, sin nada macizo salvo las seis columnas; el trono y la escalera, fuera
x0, y0, x1, y1 = [int(v // TILE) for v in a['box']]
tr = HU.TRONO
sx, sy = HU.origin()
assert tr[0] <= x0 - sx and x1 - 1 - sx <= tr[2] and tr[1] <= y0 - sy and y1 - 1 - sy <= tr[3], ('la arena se sale', x0 - sx, y0 - sy)
solid = [(tx, ty) for ty in range(y0, y1) for tx in range(x0, x1) if gm.is_solid(tx, ty)]
pil = w.rn_pillars(type('B', (), {'arena': 'trono'})())
assert len(pil) == 6, pil
assert set(solid) == {(int(x // TILE), int(y // TILE)) for x, y in pil}, ('macizo en la arena', solid)
(ax_, ay_), = HU.tiles('A')
assert not J.inside(a, ax_ * TILE + 16, ay_ * TILE + 16), 'el trono está en la arena'
for (x, y) in HU.tiles('/'):
    if abs(x - a['tx']) < 20 and abs(y - a['ty']) < 20:
        assert not J.inside(a, x * TILE + 16, y * TILE + 16, -10), ('la escalera está en la arena', x - sx, y - sy)
assert gm.tile_at(a['x'], a['y']) == T_SHALLOW, 'el salón no tiene el agua por los tobillos'
# --- se baja desde la Antesala
gx, gy = HU.px('!')[0]
w.tp(p, gx, gy); run(20)
b = w.j_get('trono')
assert b is not None and b.kind == 'reina', 'la Reina no está'
q = MS.QUEST_BY_KEY['reina']
w.a2_set('libro'); run(5)
goal = g.qs_goal_of(q)
assert goal and 'Trono' in goal[0] and J.inside(a, *goal[1], 200), goal
assert 'trono' not in w.j_fight
shot('R_antesala')
# baja la escalera andando hacia el sur
for _ in range(90):
    p.x, p.y = p.x + (a['x'] - p.x) * 0.05, p.y + 7
    run(1)
    if 'trono' in w.j_fight:
        break
w.tp(p, a['x'], a['box'][3] - 140); run(4)
assert 'trono' in w.j_fight, 'la pelea no empieza'
assert 'reina' not in J.CINE, 'la Reina no lleva cinemática'
for _ in range(30 * 16):
    g.frame(1 / 30, []); p.hp = p.mhp
    if not b.in_scene and not getattr(b, 'first', None):
        break
shot('R_entrada')
# --- la pelea
moves = collections.Counter(); last = None
p.mhp = p.hp = 99999
pools = 0; held = 0; adds = 0; water = 0; pulled = 0
for i in range(30 * 80):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if i % 170 == 0:                   # a ratos se aleja: así echa olas y se hunde
        w.tp(p, *J.clamp_in(a, b.x - 400, b.y + 60, 50))
    if i % 230 == 120:
        p.flask_cd = 1.0
    if i % 400 == 399:                 # mata a los ahogados: así los vuelve a llamar
        for e in w.rn_adds('trono'):
            w.hurt_ent(e, e.mhp * 5, '', p)
    if i % 300 == 200:                 # y a ratos se le pone detrás
        w.tp(p, *J.clamp_in(a, b.x - math.cos(b.face) * 120, b.y - math.sin(b.face) * 120, 40))
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    np_ = sum(1 for h in w.hazards if h['k'] == 'field' and h.get('kind') == 'remolino')
    pools = max(pools, np_)
    pulled = getattr(b, 'rn_pulls', 0)
    water = max(water, sum(1 for h in g.hz if h[0] == 'c' and h[7] == 10))
    adds = max(adds, len(w.rn_adds('trono')))
    if g.me.get('rnh'):
        held += 1
        if not os.path.exists(f'{OUT}/R_agarre.png'):
            shot('R_agarre')
    if np_ and not os.path.exists(f'{OUT}/R_remolino.png'):
        run(15); shot('R_remolino')
    if b.last_mv == 'hundirse' and getattr(b, 'invuln', False) and not os.path.exists(f'{OUT}/R_hundida.png'):
        shot('R_hundida')
    if b.last_mv == 'ola' and water >= 6 and not os.path.exists(f'{OUT}/R_ola.png'):
        shot('R_ola')
    if adds >= 2 and not os.path.exists(f'{OUT}/R_ahogados.png'):
        shot('R_ahogados')
    if i in (300, 1300):
        shot(f'R_pelea{i}')
print('reina ataques', dict(moves), 'remolinos', pools, 'tira', pulled, 'agua', water, 'ahogados', adds, 'agarrado', held)
assert len([m for m in moves if m]) >= 6, moves
assert moves['llamada'] > 0, moves
assert pools > 0 and pulled > 0, 'el remolino no tira'
assert water >= 6, water
assert 0 < adds <= 4, adds
assert held > 0, 'no ahoga'
assert moves['hundirse'] > 0, moves
# el agarre te tiene quieto y te ahoga; luego te suelta de un empujón
p.mhp = p.hp = 2000
b.freeze = True
p.rn_hold = w.time + 1.0; p.rn_gulp = w.time
hp0 = p.hp
for _ in range(30 * 2):
    g.frame(1 / 30, []); w.rn_tick(b, 1 / 30)
assert p.hp < hp0, 'el agua no ahoga'
assert not p.rn_hold
p.mhp = p.hp = 99999
# poses (con el cántaro, el pelo que flota y la corona de olas), de frente, de lado y de espaldas
b.gen = None
for pose in ('idle', 'thr_w', 'thr_s', 'cross_w', 'cross_s', 'summon', 'gold_w', 'spin_s', 'vanish'):
    for f_, tag in ((math.pi / 2, ''), (0.0, '_lado'), (-math.pi / 2, '_espalda')):
        b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 2, 0.5
        b.face = f_; b.x, b.y = p.x, p.y - 170
        run(10)
        bx_, by_ = g.world_to_screen(b.x, b.y)
        r_ = pygame.Rect(int(bx_) - 110, int(by_) - 230, 220, 250).clip(screen.get_rect())
        pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/R_pose_{pose}{tag}.png')
b.freeze = False; b.idle_t = 0.5
b.x, b.y = a['x'], a['y']
# --- fase 2: la marea del salón; al lado de una columna no te cubre, en medio sí
w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
b.status.pop('stun', None)
run(90)
assert b.p2
shot('R_rabia')
moves = collections.Counter(); last = None
for i in range(30 * 120):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if b.last_mv == 'marea' and not os.path.exists(f'{OUT}/R_marea.png'):
        run(50); shot('R_marea')
    if moves['marea'] and i > 30 * 30:
        break
print('reina fase 2', dict(moves))
assert moves['marea'] > 0, moves
# la marea a mano: en medio del salón te cubre; arrimado a una columna, no
b.freeze = True
for near, want in ((False, True), (True, False)):
    b.gen = None
    if near:
        px_, py_ = pil[0]
        w.tp(p, px_ + 40, py_ + 10)
    else:
        w.tp(p, a['x'] + 30, a['y'] + 200)
    w.rn_clear('trono')                # (sin ahogados ni olas de antes)
    run(2)
    p.iframe = 0
    p.hp = p.mhp; hp0 = p.hp
    gen = w.jm_marea(b)
    tt = 0.0
    try:
        while True:
            wt = next(gen)
            for _ in range(int(wt * 30) + 1):
                g.frame(1 / 30, []); p.iframe = 0
                p.hp = max(p.hp, 1)
                if near:
                    p.x, p.y = px_ + 40, py_ + 10
    except StopIteration:
        pass
    assert (p.hp < hp0) == want, ('marea', 'columna' if near else 'en medio', hp0, p.hp)
b.freeze = False
p.mhp = p.hp = 99999
# --- cae: los ahogados vuelven al agua, su alma, el epitafio, el Diario, la marea de la ciudad y Marisma
for _ in range(60):
    if 'reina' in w.j_done:
        break
    b.invuln = False
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(3)
assert 'reina' in w.j_done
run(25)
shot('R_cae')
assert not w.rn_adds('trono'), 'los ahogados siguen'
assert not any(h['k'] == 'field' and h.get('kind') == 'remolino' for h in w.hazards), 'el remolino sigue'
for i in range(90):
    g.frame(1 / 30, []); p.hp = p.mhp
assert 'reina' in p.souls
assert magia.SOULS['reina']['opts'] == [('w', 'u_cantaro'), ('s', 'marea_reina')]
for i in range(60):
    g.frame(1 / 30, []); p.hp = p.mhp
assert g.jf_epi
shot('R_epitafio')
assert g.qs_status(q) == 'done', g.qs_status(q)
assert w.hu_calm()
run(10)
assert g.me.get('hu', [0, 0, 0, 0])[3] == 1, 'la marea no se calma'
import vecinos as VC
mar = next(v for v in VC.VECINOS['palafitos'] if v['k'] == 'marisma')
assert 'reina' in mar['by_jd']
g.me['jd'] = list(w.j_done)
lines = g.mol_lines(dict(mar))
assert lines == mar['by_jd']['reina'], lines
# la cara de la Reina para los diálogos
assert 'reina' in caras.DISENO and caras.cara('reina')
w.story_save()
print('t_reina OK')
