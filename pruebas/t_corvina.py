"""H4d: Lady Corvina en la torre del Castillo Gris: el rastrillo de la torre, el salón, la pelea (cuervos, desaparecer, estocadas), su alma y el Diario.
Guarda V_*.png en capturas."""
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
SLOT = 8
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
a = J.ARENAS['torre']
D = J.DEFS['corvina']
solid = lambda pt: w.gm.is_solid(int(pt[0] // TILE), int(pt[1] // TILE))
# --- antes de volver a Brezal: la torre cerrada y sin jefe
w.j_done.add('gaspar')
run(20)
assert all(solid(q) for q in CG.px('K')), 'la torre está abierta antes de tiempo'
w.tp(p, a['x'], a['y'] + a['r'] + 40); run(30)
assert w.j_get('torre') is None, 'Corvina está antes de tiempo'
# --- de vuelta en Brezal con los niños: la nota del cuervo; la torre se abre
w.cg = 'vuelta'; run(20)
assert not any(solid(q) for q in CG.px('K')), 'el rastrillo de la torre sigue bajado'
assert g.qs_status(MS.QUEST_BY_KEY['castellana']) == 'active'
assert g.qs_tracked_goal()[0].startswith('Sube a la torre'), g.qs_tracked_goal()
K = CG.px('K')[0]
w.tp(p, K[0] + 16, K[1] + 50); run(30)
shot('V_torre_abierta')
# --- el salón: niebla, presentación
w.tp(p, a['x'], a['y'] + a['r'] + 30); run(40)
b = w.j_get('torre')
assert b is not None and b.kind == 'corvina', 'Corvina no aparece'
w.tp(p, a['x'], a['y'] + 120); run(10)                # se entra andando: los cuervos tapan la escalera
assert 'torre' in w.j_fight
# sin cinemática (2026-12-10): la pelea empieza ya y, la primera vez, dice sus frases mientras pelea
assert not g.jf_intro and not J.SCENES.get('corvina')
heard = []
for _ in range(30 * 25):
    p.hp = p.mhp
    g.frame(1 / 30, [])
    if g.jf_sub and g.jf_sub[1] not in heard:
        heard.append(g.jf_sub[1])
    if len(heard) == 1 and _ % 30 == 0:
        pygame.image.save(screen, f'{OUT}/V_presenta.png')
print('corvina dice:', heard)
assert [t for _k, t in J.first_lines('corvina')] == heard[:len(J.first_lines('corvina'))], heard
p.mhp = p.hp = 99999
moves = collections.Counter(); last = None
for i in range(30 * 30):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if i in (50, 140, 260, 400):
        shot(f'V_pelea{i}')
    if J.POSES[b.pose] == 'gone' and not os.path.exists(f'{OUT}/V_cuervos.png.tmp'):
        shot('V_cuervos'); open(f'{OUT}/V_cuervos.png.tmp', 'w').close()
os.path.exists(f'{OUT}/V_cuervos.png.tmp') and os.remove(f'{OUT}/V_cuervos.png.tmp')
print('corvina ataques', dict(moves))
assert len([m for m in moves if m]) >= 3, moves
assert moves['vanish'] > 0, moves
# poses
b.gen = None; b.freeze = True
for pose in ('idle', 'side_w', 'side_s', 'stab_w', 'stab_s', 'summon', 'taunt', 'vanish', 'appear', 'flurry_s'):
    b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 2, 0.3
    b.face = math.pi / 2; b.x, b.y = p.x, p.y - 110
    run(8)
    bx_, by_ = g.world_to_screen(b.x, b.y)
    r_ = pygame.Rect(int(bx_) - 75, int(by_) - 135, 150, 150).clip(screen.get_rect())
    pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/V_pose_{pose}.png')
b.freeze = False; b.idle_t = 0.5
b.invuln = False
# fase 2
w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
b.status.pop('stun', None)
run(80)
assert b.p2
moves = collections.Counter(); last = None
for i in range(30 * 60):                  # hasta que salga uno de los de la fase 2 (se eligen al azar)
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if i == 200:
        shot('V_fase2')
    if i > 200 and moves['murder'] + moves['flurry'] + moves['tormenta'] > 0:
        break
print('corvina fase 2', dict(moves))
assert moves['murder'] + moves['flurry'] + moves['tormenta'] > 0, moves
# a por ella
b.invuln = False
w.hurt_ent(b, b.mhp * 3, '', p)
run(1)
for _ in range(60):
    if 'corvina' in w.j_done:
        break
    b.invuln = False
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(3)
assert 'corvina' in w.j_done
for i in range(110):
    g.frame(1 / 30, [])
assert 'corvina' in p.souls
run(60)
assert g.jf_epi
shot('V_epitafio')
run(30)
assert g.qs_status(MS.QUEST_BY_KEY['castellana']) == 'done'
g.show_quest = False
g.qs_toggle(); g.qs_sel = [q['k'] for _, q in g.qs_list()].index('castellana'); run(20)
shot('V_diario')
print('t_corvina OK')
