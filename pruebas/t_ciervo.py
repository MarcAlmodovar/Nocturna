"""H4e: el Ciervo de Musgo en la linde del Bosque Umbrío: el claro, la gracia, la pelea (cornadas, embestidas, raíces), su alma, Mirla, el Diario y lo que dicen en Brezal.
Guarda U_*.png en capturas."""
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
SLOT = 9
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
run(30); g.cine = None; g.banners = []
os.path.exists(f'{OUT}/.u_rs') and os.remove(f'{OUT}/.u_rs')
a = J.ARENAS['claro']
D = J.DEFS['ciervo']
# --- el claro está en el bosque, con el camino cruzándolo y sin árboles dentro
P_ = mundo.plan()
assert mundo.REGIONS[P_.region(a['tx'], a['ty'])[0]][0] == 'umbrio'
gi = P_.grace_names.index('Linde del Bosque Umbrío')
gx, gy = P_.graces[gi]
assert math.hypot(gx - a['x'], gy - a['y']) > a['r'] + 200, 'la gracia está dentro de la arena'
w.tp(p, a['x'], a['y'] + a['r'] + 60); run(40)
solid = [(dx, dy) for dx in range(-9, 10) for dy in range(-9, 10) if dx * dx + dy * dy < 81 and w.gm.is_solid(a['tx'] + dx, a['ty'] + dy)]
assert len(solid) <= 12, ('el claro tiene cosas sólidas dentro', solid)
# --- el Diario antes de Corvina: el perro del Rey es un rumor; después, misión con objetivo en el claro
w.cg = 'vuelta'; run(10)
assert g.qs_status(MS.QUEST_BY_KEY['perrera']) == 'rumor'
assert g.vc_beat() == 'vuelta'
w.j_done.add('gaspar'); w.j_done.add('corvina'); run(20)
assert g.qs_status(MS.QUEST_BY_KEY['perrera']) == 'active'
assert g.vc_beat() == 'corvina'
goal = g.qs_tracked_goal()
assert goal and goal[0].startswith('Entra en el Bosque'), goal
# --- delante del claro
w.tp(p, goal[1][0], goal[1][1]); run(40)
shot('U_linde')
b = w.j_get('claro')
assert b is not None and b.kind == 'ciervo', 'el Ciervo no aparece'
w.tp(p, a['x'], a['y'] + a['r'] - 120); run(10)      # se entra andando: las raíces cierran el claro
assert 'claro' in w.j_fight
# sin cinemática (2026-12-10): la pelea empieza ya, y el Ciervo no dice nada (ni frases ni acotaciones)
assert not g.jf_intro and not J.SCENES.get('ciervo') and J.DEFS['ciervo']['say'] == {} and not J.first_lines('ciervo')
run(60)
assert not g.jf_sub
shot('U_presenta')
p.mhp = p.hp = 99999
moves = collections.Counter(); last = None
roots = 0
for i in range(30 * 30):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    assert not g.jf_sub, ('el Ciervo habla', g.jf_sub)
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if any(h[0] == 'c' and h[7] == 7 for h in g.hz):
        roots += 1
        if roots == 8:
            shot('U_raices')
    if i in (60, 200, 420):
        shot(f'U_pelea{i}')
    if not os.path.exists(f'{OUT}/.u_rs') and any(f[0] == 'roots' and 0.1 < f[6] < 0.3 for f in g.jf_fx):
        shot('U_raices_salen'); open(f'{OUT}/.u_rs', 'w').close()
print('ciervo ataques', dict(moves), 'raíces', roots)
assert len([m for m in moves if m]) >= 3, moves
assert roots > 0
# poses
b.gen = None; b.freeze = True
for pose in ('idle', 'walk', 'stab_w', 'side_s', 'thr_s', 'over_h', 'jump_a', 'summon', 'kneel'):
    for f_, tag in ((math.pi / 2, ''), (0.0, '_lado'), (-math.pi / 2, '_espalda')):
        b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - (0.2 if pose == 'jump_a' else 2), 0.5
        b.face = f_; b.x, b.y = p.x, p.y - 150
        run(10)
        bx_, by_ = g.world_to_screen(b.x, b.y)
        r_ = pygame.Rect(int(bx_) - 90, int(by_) - 170, 180, 190).clip(screen.get_rect())
        pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/U_pose_{pose}{tag}.png')
b.freeze = False; b.idle_t = 0.5
# fase 2
w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
b.status.pop('stun', None)
run(80)
assert b.p2
moves = collections.Counter(); last = None
for i in range(30 * 30):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if i == 150:
        shot('U_fase2')
print('ciervo fase 2', dict(moves))
assert moves['bound'] + moves['thicket'] > 0, moves
for _ in range(60):
    if 'ciervo' in w.j_done:
        break
    b.invuln = False
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(3)
assert 'ciervo' in w.j_done
run(40)
shot('U_cae')
for i in range(80):
    g.frame(1 / 30, [])
assert 'ciervo' in p.souls
run(60)
assert g.jf_epi
shot('U_epitafio')
run(30)
assert g.qs_goal_of(MS.QUEST_BY_KEY['perrera'])[0] in ('Entra en la Perrera Real', 'Busca la llave del foso: la lleva el montero')
# Mirla reconoce el alma
g.mg_met = True
g.mg_open_mirla()
assert g.mg_mirla['line'] == 'ciervo', g.mg_mirla
g.mg_mirla = None
# el hechizo de raíces (lo que deja)
import magia
assert magia.SOULS['ciervo']['opts'] == [('w', 'u_asta'), ('s', 'raices')]
g.show_quest = False
g.qs_toggle(); g.qs_sel = [q['k'] for _, q in g.qs_list()].index('perrera'); run(20)
shot('U_diario')
g.show_quest = False
print('t_ciervo OK')
