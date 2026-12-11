"""II-d: Osric, el Sepulturero Mayor, en las Puertas de la Necrópolis: la explanada, la Barca Varada, el Diario, la pelea (pala, tierra, fosas, muertos y el ataúd), su alma y la verja.
Guarda O_*.png en capturas."""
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
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 24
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
import atajos as AT
from data import TILE

run(30); g.cine = None; g.banners = []
a = J.ARENAS['puertas']
D = J.DEFS['osric']
P_ = mundo.plan()
# --- la Barca Varada (la gracia de antes) está fuera de la arena, a este lado de la verja
gx, gy = P_.graces[P_.grace_names.index('La Barca Varada')]
assert math.hypot(gx - a['x'], gy - a['y']) > a['r'] + 300, 'la gracia está dentro de la arena'
assert gx < a['x'] < AT.GATES['necropolis']['col'][0] * TILE
# --- el Diario: hasta tener el libro de cargas, nada; luego, la misión con objetivo delante de la explanada
q = MS.QUEST_BY_KEY['sepulturero']
w.a2 = 'barcas'; run(10)
assert g.qs_status(q) in (None, 'none', 'hidden', 'rumor'), g.qs_status(q)
w.a2 = 'libro'; run(10)
assert g.qs_status(q) == 'active', g.qs_status(q)
goal = g.qs_goal_of(q)
assert goal and 'Puertas de la Necrópolis' in goal[0], goal
w.tp(p, goal[1][0], goal[1][1]); run(40)
b = w.j_get('puertas')
assert b is not None and b.kind == 'osric', 'Osric no aparece'
assert g.jf_prompt(p.x, p.y), 'no sale el aviso de la niebla'
shot('O_explanada')
w.interact(p); run(10)
assert 'puertas' in w.j_fight
# sin cinemática: la primera vez dice sus frases mientras pelea
assert not g.jf_intro and 'osric' not in J.CINE
heard = []
moves = collections.Counter(); last = None
for _ in range(30 * 25):
    p.hp = p.mhp
    g.frame(1 / 30, [])
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if g.jf_sub and g.jf_sub[1] not in heard:
        heard.append(g.jf_sub[1])
print('osric dice:', heard)
assert [t for _k, t in J.first_lines('osric')] == heard[:len(J.first_lines('osric'))], heard
# --- la pelea: pala, tierra, fosas y muertos
p.mhp = p.hp = 99999
graves = 0; adds = 0
for i in range(30 * 40):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if i % 150 == 0:                  # a ratos se aleja: así también echa tierra
        w.tp(p, b.x - 330, b.y)
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if any(h[0] == 'c' and h[7] == 7 for h in g.hz):
        graves += 1
    adds = max(adds, len(w.os_adds('puertas')))
    if i in (90, 300, 700):
        shot(f'O_pelea{i}')
    if graves == 6 and not os.path.exists(f'{OUT}/O_fosas.png'):
        shot('O_fosas')
print('osric ataques', dict(moves), 'fosas', graves, 'muertos a la vez', adds)
assert len([m for m in moves if m]) >= 4, moves
assert graves > 0
assert 0 < adds <= 4, adds
assert all(e.kind == 'esqueleto' and e.runes == 0 for e in w.os_adds('puertas'))
# poses (con la pala y el ataúd), de frente, de lado y de espaldas
b.gen = None; b.freeze = True
for pose in ('idle', 'over_h', 'side_s', 'thr_s', 'summon', 'flurry_s'):
    for f_, tag in ((math.pi / 2, ''), (0.0, '_lado'), (-math.pi / 2, '_espalda')):
        b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 2, 0.5
        b.face = f_; b.x, b.y = p.x, p.y - 150
        run(10)
        bx_, by_ = g.world_to_screen(b.x, b.y)
        r_ = pygame.Rect(int(bx_) - 100, int(by_) - 190, 200, 210).clip(screen.get_rect())
        pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/O_pose_{pose}{tag}.png')
b.freeze = False; b.idle_t = 0.5
# --- fase 2: el ataúd
w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
b.status.pop('stun', None)
run(80)
assert b.p2
moves = collections.Counter(); last = None
if os.path.exists(f'{OUT}/O_ataud.png'):
    os.remove(f'{OUT}/O_ataud.png')
for i in range(30 * 90):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if b.last_mv == 'ataud' and not os.path.exists(f'{OUT}/O_ataud.png'):
        run(12); shot('O_ataud')
    if moves['ataud'] and i > 30 * 30:
        break
print('osric fase 2', dict(moves))
assert moves['ataud'] > 0, moves
# --- cae: los muertos vuelven a la tierra, su alma, el epitafio y la verja
for _ in range(60):
    if 'osric' in w.j_done:
        break
    b.invuln = False
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(3)
assert 'osric' in w.j_done
run(40)
assert not w.os_adds('puertas'), 'los muertos siguen en pie'
shot('O_cae')
for i in range(80):
    g.frame(1 / 30, [])
assert 'osric' in p.souls
assert magia.SOULS['osric']['opts'] == [('w', 'u_pala'), ('s', 'fosas')]
run(60)
assert g.jf_epi
shot('O_epitafio')
assert g.qs_status(q) == 'done', g.qs_status(q)
# la llave del Sepulturero abre la verja
gx_, gy_ = AT.center('necropolis')
w.tp(p, gx_ - 40, gy_); run(30)
assert g.at_prompt(p.x, p.y) == '[E] Abrir la cancela', g.at_prompt(p.x, p.y)
w.interact(p); run(30)
assert 'necropolis' in w.at_open
shot('O_verja')
print('t_osric OK')
