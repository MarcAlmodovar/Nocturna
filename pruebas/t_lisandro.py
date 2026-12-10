"""H4f: la Perrera Real y Lisandro, el Lobo de la Corona: el sitio, la guarnición, la llave del montero, el foso, la pelea (encadenado y suelto), su alma, el primer Don divino (Paso del Alba), el Diario, Brezal y Mirla.
Guarda L_*.png en capturas."""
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
from data import ENEMIES, WEAPON_CATS, make_weapon, T_ROAD, T_STAIRS
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 10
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




def key(k):
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)])
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYUP, key=k, mod=0, unicode='', scancode=0)])


import collections
import castillo as CG
import jefes as J
from data import TILE


import misiones as MS
import perrera as PE
import json


def run(n):
    for _ in range(n):
        p.hp = max(p.hp, p.mhp)         # que no caiga: aquí se mira la historia, no la pelea
        g.frame(1 / 30, [])
run(30); g.cine = None; g.banners = []
a = J.ARENAS['foso']
D = J.DEFS['lisandro']
P_ = mundo.plan()
assert mundo.REGIONS[P_.region(*PE.foso_tile())[0]][0] == 'umbrio'
gi = P_.grace_names.index('Puerta de la Perrera Real')
gx, gy = P_.graces[gi]
# --- el sendero de la puerta al camino
w.tp(p, gx, gy); run(30)
from data import T_ROAD
px_, py_ = mundo.anchor('perrera')
road = sum(1 for x in range(px_ + 25, px_ + 50) for y in range(py_ - 4, py_ + 10) if w.gm.tile(x, y) in (T_ROAD, T_STAIRS))
assert road > 10, ('no hay sendero a la Perrera', road)
assert not w.gm.is_solid(int(gx // TILE), int(gy // TILE))
# --- la historia hasta aquí
w.cg = 'vuelta'
for k in ('gaspar', 'corvina', 'ciervo'):
    w.j_done.add(k)
run(20)
assert g.qs_status(MS.QUEST_BY_KEY['perrera']) == 'active'
goal = g.qs_tracked_goal()
assert goal and goal[0] in ('Entra en la Perrera Real', 'Busca la llave del foso: la lleva el montero'), goal
p.mhp = p.hp = 99999
shot('L_puerta')
# --- la guarnición
run(30)
kinds = collections.Counter(w.ents[i].kind for i in w.pe_live.values())
print('guarnición', dict(kinds))
assert kinds['sabueso_rey'] >= 3 and kinds['gris_montero'] == 1, kinds
# --- lo que se mira
for ch, kk in (('c', 'carro'), ('L', 'libro'), ('Z', 'jaula')):
    x, y = PE.px(ch)[0]
    w.tp(p, x, y + 40); run(4)
    assert g.pe_prompt(p.x, p.y), ch
    w.interact(p); run(6)
shot('L_libro')
R = PE.px('R')[1]
w.tp(p, R[0] + 50, R[1]); run(4)
assert g.pe_prompt(p.x, p.y) == '[E] Mirar el rastrillo', g.pe_prompt(p.x, p.y)
assert w.j_get('foso') is None, 'Lisandro está antes de abrir el foso'
# --- el montero cae: la llave
m = w.ents[w.pe_live[w.pe_montero]]
assert g.qs_tracked_goal()[0].startswith('Busca la llave'), g.qs_tracked_goal()
w.hurt_ent(m, 99999, '', p); run(20)
assert w.pe_montero in w.pe_dead
assert g.pe_prompt(p.x, p.y).startswith('[E] Abrir el foso'), g.pe_prompt(p.x, p.y)
w.interact(p); run(20)
assert 'foso' in w.pe_open
assert not any(w.gm.is_solid(*t) for t in PE.tiles('R')), 'el rastrillo sigue cerrado'
assert g.qs_tracked_goal()[0] == 'Baja al foso de la Perrera'
# el foso se queda abierto al descansar
w.pe_rest(p); assert 'foso' in w.pe_open
for e in list(w.ents.values()):
    if getattr(e, 'pe', None) is not None:
        e.alive = False
w.pe_live.clear(); w.pe_dead = set(range(len(w.pe_gar)))
run(10)
# --- el foso
w.tp(p, a['x'] + a['r'] + 30, a['y']); run(40)
b = w.j_get('foso')
assert b is not None and b.kind == 'lisandro'
shot('L_foso')
w.tp(p, a['x'] + a['r'] - 120, a['y']); run(10)      # se entra andando: cae la reja
assert 'foso' in w.j_fight
# sin cinemática (2026-12-10): la pelea empieza ya y, la primera vez, dice sus frases mientras pelea
assert not g.jf_intro and not J.SCENES.get('lisandro')
heard = []
for _ in range(30 * 25):
    p.hp = p.mhp
    g.frame(1 / 30, [])
    if g.jf_sub and g.jf_sub[1] not in heard:
        heard.append(g.jf_sub[1])
    if len(heard) == 1 and _ % 30 == 0:
        pygame.image.save(screen, f'{OUT}/L_presenta.png')
print('lisandro dice:', heard)
assert [t for _k, t in J.first_lines('lisandro')] == heard[:len(J.first_lines('lisandro'))], heard
moves = collections.Counter(); last = None; far = 0.0
for i in range(30 * 30):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    far = max(far, math.hypot(b.x - a['x'], b.y - a['y']))
    if i in (60, 250):
        shot(f'L_pelea{i}')
print('lisandro ataques', dict(moves), 'lejos', round(far))
assert len([m_ for m_ in moves if m_]) >= 3, moves
assert far <= D['chain'] + 40, ('se suelta de la cadena', far)
# poses
b.gen = None; b.freeze = True
for pose in ('idle', 'side_w', 'stab_s', 'over_w', 'over_s', 'summon', 'jump_a', 'kneel', 'flurry_s'):
    b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - (0.2 if pose == 'jump_a' else 2), 0.5
    b.face = math.pi / 2; b.x, b.y = a['x'] + 60, a['y'] + 40
    w.tp(p, b.x, b.y + 140)
    run(10)
    bx_, by_ = g.world_to_screen(b.x, b.y)
    r_ = pygame.Rect(int(bx_) - 90, int(by_) - 150, 180, 180).clip(screen.get_rect())
    pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/L_pose_{pose}.png')
b.freeze = False; b.idle_t = 0.5
# fase 2: arranca la cadena
w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
b.status.pop('stun', None)
run(80)
assert b.p2
moves = collections.Counter(); last = None; far = 0.0
slowed = 0
for i in range(40 * 30):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    far = max(far, math.hypot(b.x - a['x'], b.y - a['y']))
    slowed += 'slow' in p.status
    if i == 200:
        shot('L_fase2')
print('lisandro fase 2', dict(moves), 'lejos', round(far), 'frenado', slowed)
assert moves['beg'] + moves['frenzy'] > 0, moves
for _ in range(60):
    if 'lisandro' in w.j_done:
        break
    b.invuln = False
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(3)
assert 'lisandro' in w.j_done
run(120)
assert 'lisandro' in p.souls
assert p.dones == ['paso_alba'] and p.don_eq == ['paso_alba'], (p.dones, p.don_eq)
run(10)
assert g.me.get('dq') == ['paso_alba']
shot('L_don')
run(150)
shot('L_epitafio')
# --- el Don: [G]
g.banners = []; g.pr_dlg = []
run(40)
sx_, sy_ = PE.origin()
w.tp(p, (sx_ + 41) * TILE + 16, (sy_ + 27) * TILE + 16)      # en el patio de la Perrera, que está despejado
run(10)
wolves = [w.spawn_enemy('lobo', p.x + 1000, p.y + 1000 + i * 40, 3) for i in range(3)]
for e in wolves:
    e.st = True
run(18)                         # los enemigos se activan cada medio segundo
for i, e in enumerate(wolves):
    e.x, e.y = p.x + math.cos(p.aim) * (110 + 70 * i), p.y + math.sin(p.aim) * (110 + 70 * i)
    e.status['stun'] = [3.0, 1]
hp0 = [e.hp for e in wolves]
x0, y0 = p.x, p.y
key(pygame.K_g); run(2)
shot('L_alba')
run(12)
moved = math.hypot(p.x - x0, p.y - y0)
print('alba', round(moved), 'aim', round(p.aim, 2), 'lobos', [round(h) for h in hp0], '->', [round(e.hp) for e in wolves])
assert p.don_cd > 0
assert any(e.hp < h or not e.alive for e, h in zip(wolves, hp0)), 'el Paso del Alba no ha hecho daño'
assert moved > 150, 'el Paso del Alba no te ha movido'
cd0 = p.don_cd
key(pygame.K_g); run(2)
assert p.don_cd <= cd0, 'se ha usado otra vez sin esperar'
run(30)
shot('L_hud')
# --- el Diario, Brezal y Mirla
assert g.qs_status(MS.QUEST_BY_KEY['perrera']) == 'done'
assert g.vc_beat() == 'odo'          # al caer Lisandro empieza el Acto II: Odo llega a Brezal (llama.py)
g.mg_met = True
g.mg_open_mirla()
assert g.mg_mirla['line'] == 'don', g.mg_mirla
g.mg_mirla = None
# --- el guardado
w.story_save()
sv = json.load(open(hg.slot_paths(SLOT)[0], encoding='utf-8'))
pe_ = list(sv['players'].values())[0]
assert pe_.get('dones') == ['paso_alba'], pe_.get('dones')
assert sv.get('perrera', {}).get('open') == ['foso'], sv.get('perrera')
g.show_quest = False
g.qs_toggle(); g.qs_sel = [q['k'] for _, q in g.qs_list()].index('perrera'); run(20)
shot('L_diario')
g.show_quest = False
print('t_lisandro OK')
