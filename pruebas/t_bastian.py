"""II-e1: la Catedral de la Llama Velada y el Hermano Bastian, el Inquisidor, en la nave: el plano (atrio, nave, rejas,
puerta del coro, rastrillo de atrás), el Diario, la pelea (mangual, hogueras, la marca del hereje y el castigo si te
curas, el auto de fe), su alma, la reja de la sacristía y lo que se mira con [E]. Guarda B_*.png en capturas."""
import os, sys, math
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
SLOT = 25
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
import catedral as CT
from data import TILE, D_WAX, D_CANDLES, D_BARS, D_PORTCULLIS

run(30); g.cine = None; g.banners = []
a = J.ARENAS['nave']
D = J.DEFS['bastian']
gm = w.gm
solid = lambda pt: gm.is_solid(int(pt[0] // TILE), int(pt[1] // TILE))
# --- el plano: la Catedral usa el suyo, con su gracia en el atrio (fuera de la arena)
assert mundo.PLACE_BY_KEY['catedral']['plan'] == 'catedral'
P_ = mundo.plan()
gx, gy = P_.graces[P_.grace_names.index('Catedral de la Llama Velada')]
assert not J.inside(a, gx, gy, -200), 'la gracia está en la arena'
assert gx < a['box'][0]
# las rejas y el rastrillo cerrados; santos de cera y cirios donde dice el plano
for ch in 'DVQ':
    assert all(solid(q) for q in CT.px(ch)), ch
dec = lambda tx, ty: gm.chunk(tx >> 6, ty >> 6)[1][((ty & 63) << 6) | (tx & 63)]
assert all(dec(x, y) == D_WAX for (x, y) in CT.tiles('Z'))
assert all(dec(x, y) == D_CANDLES for (x, y) in CT.tiles('l'))
# la puerta del coro da al Camino del Coro (zonas.LINKS 'coro'), y el pasillo, a la arena
import zonas
coro = [(x, y) for (x, y) in CT.find('/') if y == CT.H - 1]
assert coro, 'no hay puerta del coro'
sx, sy = CT.origin()
for (x, y) in coro:
    assert zonas.zone_at(sx + x, sy + y + 2) == 'necropolis', ('la puerta del coro no da a la Necrópolis', x, y)
# --- el Diario: hasta caer Osric, nada; luego, la misión con objetivo en el atrio
q = MS.QUEST_BY_KEY['catedral']
run(10)
assert g.qs_status(q) in (None, 'none', 'hidden', 'rumor'), g.qs_status(q)
w.j_done.add('osric'); run(10)
assert g.qs_status(q) == 'active', g.qs_status(q)
goal = g.qs_goal_of(q)
assert goal and 'Catedral' in goal[0], goal
w.tp(p, goal[1][0], goal[1][1]); run(40)
b = w.j_get('nave')
assert b is not None and b.kind == 'bastian', 'Bastian no aparece'
assert 'nave' not in w.j_fight, 'la pelea empieza en el atrio'
shot('B_atrio')
# [E] en los santos fundadores del atrio
sx0, sy0 = CT.px('S')[0]
w.tp(p, sx0 + 34, sy0 + 10); run(10)
assert g.ct_prompt(p.x, p.y) == '[E] Mirar las estatuas', g.ct_prompt(p.x, p.y)
# --- se entra andando por la puerta grande: la nave se cierra con hogueras
w.tp(p, a['box'][0] - 40, a['y']); run(10)
assert 'nave' not in w.j_fight
w.tp(p, a['box'][0] + 140, a['y']); run(20)
assert 'nave' in w.j_fight, 'la pelea no empieza'
assert 'bastian' not in J.CINE and not g.jf_intro
shot('B_cierre')
heard = []
moves = collections.Counter(); last = None
for _ in range(30 * 25):
    p.hp = p.mhp
    g.frame(1 / 30, [])
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if g.jf_sub and g.jf_sub[1] not in heard:
        heard.append(g.jf_sub[1])
print('bastian dice:', heard)
assert [t for _k, t in J.first_lines('bastian')] == heard[:len(J.first_lines('bastian'))], heard
# --- la pelea: mangual, hogueras, la marca y el castigo si te curas con la marca
p.mhp = p.hp = 99999
fires = 0; marked = 0; castigos = 0
for i in range(30 * 60):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if i % 150 == 0:                  # a ratos se aleja: así también enciende hogueras
        w.tp(p, b.x - 340, b.y)
    if i % 45 == 0:
        p.flask_cd = 1.0              # se cura (como al beber del frasco)
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
        if last == 'castigo':
            castigos += 1
    fires = max(fires, sum(1 for h in w.hazards if h['k'] == 'field' and h.get('owner') == b.id))
    if w.bs_marked(p):
        marked += 1
        if g.me.get('bsm') and not os.path.exists(f'{OUT}/B_marca.png'):
            run(3); shot('B_marca')
    if fires >= 2 and not os.path.exists(f'{OUT}/B_hogueras.png'):
        shot('B_hogueras')
    if i in (120, 600, 1200):
        shot(f'B_pelea{i}')
print('bastian ataques', dict(moves), 'hogueras a la vez', fires, 'marcado', marked, 'castigos', castigos)
assert len([m for m in moves if m]) >= 5, moves
assert moves['marca'] > 0 and marked > 0
assert castigos > 0, 'no castiga al curarse con la marca'
assert 0 < fires <= 7, fires
# poses (con el mangual y la antorcha), de frente, de lado y de espaldas
b.gen = None; b.freeze = True
for pose in ('idle', 'over_h', 'side_s', 'spin_s', 'summon', 'taunt', 'kneel'):
    for f_, tag in ((math.pi / 2, ''), (0.0, '_lado'), (-math.pi / 2, '_espalda')):
        b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 2, 0.5
        b.face = f_; b.x, b.y = p.x, p.y - 150
        run(10)
        bx_, by_ = g.world_to_screen(b.x, b.y)
        r_ = pygame.Rect(int(bx_) - 100, int(by_) - 190, 200, 210).clip(screen.get_rect())
        pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/B_pose_{pose}{tag}.png')
b.freeze = False; b.idle_t = 0.5
# --- fase 2: el auto de fe
w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
b.status.pop('stun', None)
run(80)
assert b.p2
moves = collections.Counter(); last = None
if os.path.exists(f'{OUT}/B_autodefe.png'):
    os.remove(f'{OUT}/B_autodefe.png')
for i in range(30 * 90):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if b.last_mv == 'autodefe' and not os.path.exists(f'{OUT}/B_autodefe.png'):
        run(30); shot('B_autodefe')
    if moves['autodefe'] and i > 30 * 30:
        break
print('bastian fase 2', dict(moves))
assert moves['autodefe'] > 0, moves
# --- cae: la marca se borra, su alma, el epitafio, el Diario y la reja de la sacristía
p.bs_mark = w.time + 30
for _ in range(60):
    if 'bastian' in w.j_done:
        break
    b.invuln = False
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(3)
assert 'bastian' in w.j_done
run(40)
assert not w.bs_marked(p), 'la marca sigue'
shot('B_cae')
for i in range(80):
    g.frame(1 / 30, [])
assert 'bastian' in p.souls
assert magia.SOULS['bastian']['opts'] == [('w', 'u_mangual'), ('s', 'hoguera')]
run(60)
assert g.jf_epi
shot('B_epitafio')
assert g.qs_status(q) == 'done', g.qs_status(q)
# el presbiterio no se abre desde la nave
vx, vy = CT.px('V')[len(CT.px('V')) // 2]
w.tp(p, vx - 40, vy); run(20)
assert g.ct_prompt(p.x, p.y) == '[E] Mirar la reja', g.ct_prompt(p.x, p.y)
w.interact(p); run(5)
assert all(solid(q_) for q_ in CT.px('V'))
shot('B_presbiterio')
# la llave de Bastian abre la sacristía
dx_, dy_ = CT.px('D')[1]
w.tp(p, dx_, dy_ + 40); run(30)
assert g.ct_prompt(p.x, p.y) == '[E] Abrir la sacristía con la llave de Bastian', g.ct_prompt(p.x, p.y)
w.interact(p); run(30)
assert 'sacristia' in w.ct_open
assert not any(solid(q_) for q_ in CT.px('D'))
assert not any(g.gm.is_solid(int(q_[0] // TILE), int(q_[1] // TILE)) for q_ in CT.px('D')), 'en el cliente sigue cerrada'
w.tp(p, *CT.px('J')[0]); w.tp(p, p.x, p.y + 40); run(20)
assert g.ct_prompt(p.x, p.y) == '[E] Leer el libro', g.ct_prompt(p.x, p.y)
shot('B_sacristia')
# se guarda: la reja sigue abierta al volver a cargar
w.story_save()
assert hg.load().get('catedral', {}).get('open') == ['sacristia']
print('t_bastian OK')
