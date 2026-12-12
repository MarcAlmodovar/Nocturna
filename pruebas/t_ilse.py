"""II-e3: Madre Ilse, la Santa de Cera, en el presbiterio de la Catedral: se llega por la escalera de la Santa desde el
Coro de Cera; la arena (llana, sin el altar ni las velas dentro), la cinemática con su música, la pelea (el abrazo que
sella, la cera que pega los pies, las velas que estallan, la nana con rabia), su caída (se derrite), su alma, el Don
«Nana de la Madre» en [Y], el Diario, y el rastrillo de atrás y la reja del presbiterio abiertos. Guarda I_*.png."""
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


import collections
import jefes as J
import misiones as MS
import magia
import dones as DN
import plantas
import catedral as CT
from data import TILE, D_ALTAR, D_CANDLES

run(30); g.cine = None; g.banners = []
a = J.ARENAS['presbiterio']
D = J.DEFS['ilse']
gm = w.gm
sx, sy = CT.origin()
# --- la arena: dentro del presbiterio, llana y sin nada macizo; el altar y las velas, fuera; la escalera, fuera
x0, y0, x1, y1 = [int(v // TILE) for v in a['box']]
pr = CT.PRESB
assert pr[0] < x0 - sx and x1 - sx <= pr[2] and pr[1] < y0 - sy and y1 - sy <= pr[3], ('la arena se sale', x0 - sx, y1 - sy)
for ty in range(y0, y1):
    for tx in range(x0, x1):
        assert not gm.is_solid(tx, ty), ('macizo en la arena', tx - sx, ty - sy)
(ax_, ay_), = CT.tiles('A', (CT.SURFACE,))[:1]
assert not J.inside(a, ax_ * TILE + 16, ay_ * TILE + 16), 'el altar está en la arena'
dec = lambda tx, ty: gm.chunk(tx >> 6, ty >> 6)[1][((ty & 63) << 6) | (tx & 63)]
assert dec(ax_, ay_) == D_ALTAR
for (x, y) in CT.tiles('v', (CT.SURFACE,)):
    assert not J.inside(a, x * TILE + 16, y * TILE + 16, -20), 'la escalera de la Santa está en la arena'
for (x, y) in CT.tiles('l', (CT.SURFACE,)):
    assert not J.inside(a, x * TILE + 16, y * TILE + 16), ('una vela en la arena', x - sx, y - sy)
# --- se llega por la escalera de la Santa, desde el Coro de Cera
w.j_done.update({'osric', 'bastian'})
w.ct_open.add('sacristia'); w.ct_apply()
ox, oy = plantas.origin('ct_coro')
(c_, d_) = CT.find_in('ct_coro', '^')[0]
p.fl_lock = None
w.tp(p, (ox + c_) * TILE + 16, (oy + d_) * TILE + 16); run(30)
assert plantas.floor_at(p.x, p.y) is None and J.inside(a, p.x, p.y, -260), ('no sale al presbiterio', p.x / TILE - sx, p.y / TILE - sy)
assert 'presbiterio' not in w.j_fight, 'la pelea empieza en la escalera'
b = w.j_get('presbiterio')
assert b is not None and b.kind == 'ilse', 'la Madre no está'
q = MS.QUEST_BY_KEY['laboratorio']
goal = g.qs_goal_of(q)
assert goal and 'Ilse' in goal[0], goal
shot('I_llegada')
# --- se entra andando: la cera tapa la escalera y el rastrillo, y la primera vez, su escena con música propia
w.tp(p, a['x'], a['box'][3] - 120); run(4)
assert 'presbiterio' in w.j_fight, 'la pelea no empieza'
assert g.jf_intro and g.jf_intro['kind'] == 'ilse', 'no hay escena'
total = g.jf_intro['lt']
assert J.CINE_MUS['ilse'] == 'santa'
import musica
assert 'mus_santa' in musica.keys()
shots = 0
t = 0.0
for i in range(int((total + 6) * 30)):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    t += 1 / 30
    bt = g.jf_beat()
    if bt is not None and i % 30 == 0 and shots < 12:
        if i % 90 == 0:
            shot(f'I_escena{shots:02d}'); shots += 1
assert not g.jf_intro, 'la escena no acaba'
assert not b.in_scene and not b.invuln
shot('I_cierre')
# --- la pelea
moves = collections.Counter(); last = None
p.mhp = p.hp = 99999
wax_max = 0; candles = 0; sealed = 0; slowed = 0
for i in range(30 * 70):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if i % 160 == 0:                  # a ratos se aleja: así planta velas y resbala hacia ti
        bx0, by0, bx1, by1 = a['box']             # (a la esquina más lejana de ella)
        far = max(((x_, y_) for x_ in (bx0, bx1) for y_ in (by0, by1)), key=lambda q_: (q_[0] - b.x) ** 2 + (q_[1] - b.y) ** 2)
        if (i // 160) % 2:
            w.tp(p, *J.clamp_in(a, far[0], far[1], 50))
        else:
            w.tp(p, *J.clamp_in(a, b.x - 380, b.y, 40))
    if i % 200 == 100:
        p.flask_cd = 1.0
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    nwax = sum(1 for h in w.hazards if h['k'] == 'field' and h.get('kind') == 'cera')
    wax_max = max(wax_max, nwax)
    nc = sum(1 for h in g.hz if h[0] == 'c' and h[7] == 8)
    candles = max(candles, nc)
    if g.me.get('ils'):
        sealed += 1
        if not os.path.exists(f'{OUT}/I_sello.png'):
            shot('I_sello')
    if 'slow' in p.status:
        slowed += 1
    if nc >= 3 and not os.path.exists(f'{OUT}/I_velas.png'):
        run(20); shot('I_velas')
    if nwax >= 4 and not os.path.exists(f'{OUT}/I_cera.png'):
        shot('I_cera')
    if i in (200, 900, 1700):
        shot(f'I_pelea{i}')
print('ilse ataques', dict(moves), 'charcos', wax_max, 'velas', candles, 'sellado', sealed, 'frenado', slowed)
assert len([m for m in moves if m]) >= 6, moves
assert 0 < wax_max <= 12 + 1, wax_max
assert candles >= 3, candles
assert slowed > 0, 'la cera no frena'
assert sealed > 0, 'no sella'
# quieto en un charco, sin rodar: la cera te pega los pies
p.il_seal = 0.0; p.il_wax = 0.0
b.freeze = True
w.il_wax(b, p.x, p.y, 90, 8.0)
p.iframe = 0
for _ in range(30 * 3):
    g.frame(1 / 30, []); p.hp = p.mhp; p.iframe = 0
    w.il_tick(b, 1 / 30)              # (congelada, j_update no lo llama)
assert getattr(p, 'il_seal', 0) > 0, 'quieto en la cera no se pega'
# poses (con el cirial, la toca y la corona de velas), de frente, de lado y de espaldas
b.gen = None
for pose in ('idle', 'cross_w', 'cross_s', 'summon', 'kneel', 'jump_w', 'stab_s', 'gold_w'):
    for f_, tag in ((math.pi / 2, ''), (0.0, '_lado'), (-math.pi / 2, '_espalda')):
        b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 2, 0.5
        b.face = f_; b.x, b.y = p.x, p.y - 170
        run(10)
        bx_, by_ = g.world_to_screen(b.x, b.y)
        r_ = pygame.Rect(int(bx_) - 110, int(by_) - 230, 220, 250).clip(screen.get_rect())
        pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/I_pose_{pose}{tag}.png')
b.freeze = False; b.idle_t = 0.5
# --- fase 2: se agrieta y canta la nana
w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
b.status.pop('stun', None)
run(90)
assert b.p2
shot('I_grietas')
moves = collections.Counter(); last = None
for i in range(30 * 100):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if b.last_mv == 'nana' and not os.path.exists(f'{OUT}/I_nana.png'):
        run(40); shot('I_nana')
    if moves['nana'] and i > 30 * 30:
        break
print('ilse fase 2', dict(moves))
assert moves['nana'] > 0, moves
# --- cae: se derrite; la cera se recoge, su alma, el Don, el epitafio, el Diario y las puertas
for _ in range(60):
    if 'ilse' in w.j_done:
        break
    b.invuln = False
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(3)
assert 'ilse' in w.j_done
run(25)
shot('I_cae')
assert not any(h['k'] == 'field' and h.get('kind') == 'cera' for h in w.hazards), 'la cera sigue'
assert not getattr(p, 'il_seal', 0) > w.time
for i in range(90):
    g.frame(1 / 30, []); p.hp = p.mhp
assert 'ilse' in p.souls
assert magia.SOULS['ilse']['opts'] == [('w', 'u_cirial'), ('s', 'cera')]
assert 'nana' in p.dones and p.don_eq[:2] == ['paso_alba', 'nana'] or p.don_eq == ['nana'], p.don_eq
for i in range(60):
    g.frame(1 / 30, []); p.hp = p.mhp
assert g.jf_epi
shot('I_epitafio')
assert g.qs_status(q) == 'done', g.qs_status(q)
solid = lambda pt: gm.is_solid(int(pt[0] // TILE), int(pt[1] // TILE))
op = w.ct_opened()
assert 'atras' in op and 'presbiterio' in op, op
assert not any(solid(q_) for q_ in CT.px('Q')), 'el rastrillo sigue bajado'
assert not any(solid(q_) for q_ in CT.px('V')), 'la reja del presbiterio sigue cerrada'
assert not any(g.gm.is_solid(int(q_[0] // TILE), int(q_[1] // TILE)) for q_ in CT.px('V')), 'en el cliente sigue cerrada'
vx, vy = CT.px('V')[len(CT.px('V')) // 2]
w.tp(p, vx - 40, vy); run(20)
assert g.ct_prompt(p.x, p.y) != '[E] Mirar la reja', g.ct_prompt(p.x, p.y)
shot('I_reja_abierta')
# el altar se mira
w.tp(p, ax_ * TILE + 16, ay_ * TILE + 16 + 40); run(15)
assert g.ct_prompt(p.x, p.y) == '[E] Mirar el altar', g.ct_prompt(p.x, p.y)
w.interact(p); run(10)
# --- el Don en [Y]: lo de alrededor se duerme y te curas un poco
w.dn_give(p, 'paso_alba'); w.dn_player(p)
if p.don_eq != ['paso_alba', 'nana']:
    p.don_eq = ['paso_alba', 'nana']
e = w.spawn_enemy('llama_hermano', p.x + 120, p.y, 5)
run(20)                               # (los enemigos se despiertan cada medio segundo)
p.hp = p.mhp * 0.5; hp0 = p.hp
g.pending_ev.append('don2'); run(3)
assert 'stun' in e.status, 'la nana no duerme'
assert p.hp > hp0, 'la nana no cura'
assert g.me.get('dcd2', 0) > 0 and not g.me.get('dcd', 0)
run(8); shot('I_don_nana')
w.story_save()
assert 'nana' in (hg.load().get('players', {}) and str(hg.load())), 'el Don no se guarda'
print('t_ilse OK')
