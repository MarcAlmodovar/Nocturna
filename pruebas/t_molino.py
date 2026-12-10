"""H4b: Brezal y la Bestia del Molino (molino.py): Benita, la llave, la puerta del molino, el prado, la pelea y lo que dicen después.
Guarda B_*.png en capturas."""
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
SLOT = 5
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
    g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0))

import collections
import jefes as J
import molino as MO

run(30); g.cine = None; g.banners = []
a = J.ARENAS['molino']


def vecino(k):
    return next(n for n in g.vc_all() if n['k'] == k)


def hablar(k):
    n = vecino(k)
    w.tp(p, n['x'] + 30, n['y'] + 20); run(15)
    n = vecino(k)
    w.tp(p, n['x'] + 30, n['y'] + 20); run(6)
    key(pygame.K_e); run(3)
    return g.vc_dlg


# --- al principio: rumores; el prado está vacío (sin jefe ni niebla)
assert g.me.get('mol') == 'rumor', g.me.get('mol')
w.tp(p, a['x'], a['y'] + a['r'] + 60); run(40)
assert w.j_get('molino') is None and not any(k == 'molino' for k, _, _ in g.me.get('ja') or []), 'la Bestia está antes de tiempo'
assert w.j_near_fog(p.x, p.y + 0) is None
shot('B_prado_vacio')
# la puerta del molino está atrancada
dx, dy = w.mol_door()
w.tp(p, dx, dy + 10); run(20)
assert 'Llamar' in (g.mol_prompt(p.x, p.y) or ''), g.mol_prompt(p.x, p.y)
w.interact(p); run(5)
assert g.vc_dlg and 'atrancada' in g.vc_dlg['text'], g.vc_dlg
shot('B_puerta')
g.vc_dlg = None
# --- Benita: «Iré a ver a Ruperto»
d = hablar('benita')
assert d and d['opt'] == ('mol', 'acepto'), d
shot('B_benita')
key(pygame.K_1); run(10)
assert w.mol_stage() == 'llave' and g.me['mol'] == 'llave'
d = hablar('benita'); run(2)
assert d['text'] in vecino('benita')['by']['llave'], d['text']
# --- abrir el molino: la Bestia revienta la pared y huye al prado
w.tp(p, dx, dy + 10); run(20)
assert 'llave' in g.mol_prompt(p.x, p.y)
shot('B_objetivo')
w.interact(p); run(12)
assert w.mol_stage() == 'prado' and g.pr_cam, (w.mol_stage(), g.pr_cam)
run(40)
shot('B_rompe')
run(160)
# --- el prado: ahora sí hay jefe y niebla
w.tp(p, a['x'], a['y'] + a['r'] + 20); run(40)
b = w.j_get('molino')
assert b is not None and b.kind == 'bestia', 'la Bestia no aparece'
assert g.jf_prompt(p.x, p.y), 'no sale el aviso de la niebla'
shot('B_niebla')
w.interact(p); run(10)
# sin cinemática (2026-12-10): la pelea empieza ya y, la primera vez, Ruperto dice sus frases mientras pelea
assert not g.jf_intro and not J.SCENES.get('bestia')
heard = []
for _ in range(30 * 25):
    p.hp = p.mhp
    g.frame(1 / 30, [])
    if g.jf_sub and g.jf_sub[1] not in heard:
        heard.append(g.jf_sub[1])
        if len(heard) == 2:
            run(1); shot('B_presenta')
print('la Bestia dice:', heard)
assert [t for _k, t in J.first_lines('bestia')] == heard[:3], heard
p.mhp = p.hp = 99999
moves = collections.Counter(); last = None
for i in range(30 * 40):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if i in (60, 160, 300):
        shot(f'B_pelea{i}')
print('bestia ataques', dict(moves))
assert len([m for m in moves if m]) >= 3, moves
# poses una a una
b.gen = None; b.freeze = True
for pose in ('idle', 'side_w', 'side_s', 'stab_w', 'stab_s', 'over_h', 'over_s', 'summon', 'kneel', 'jump_a'):
    b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 2, 0.3
    b.face = math.pi / 2; b.x, b.y = p.x, p.y - 110
    run(8)
    bx_, by_ = g.world_to_screen(b.x, b.y)
    r_ = pygame.Rect(int(bx_) - 75, int(by_) - 135, 150, 150).clip(screen.get_rect())
    pygame.image.save(pygame.transform.scale(screen.subsurface(r_), (r_.w * 2, r_.h * 2)), f'{OUT}/B_pose_{pose}.png')
b.freeze = False; b.idle_t = 0.5
# fase 2: llora a veces, ruge
w.hurt_ent(b, b.mhp * (1 - J.DEFS['bestia']['p2']) + 5, '', p)
b.status.pop('stun', None)
run(80)
assert b.p2
moves = collections.Counter(); last = None
for i in range(30 * 30):
    g.frame(1 / 30, [])
    p.hp = p.mhp
    if b.last_mv != last:
        moves[b.last_mv] += 1; last = b.last_mv
    if i == 200:
        shot('B_fase2')
print('bestia fase 2', dict(moves))
assert moves['roar'] + moves['pounce'] + moves['weep'] > 0, moves
# a por ella
w.hurt_ent(b, b.mhp * 3, '', p)
run(1)
assert 'bestia' in w.j_done and w.mol_stage() == 'hecho'
for i in range(110):
    g.frame(1 / 30, [])
assert 'bestia' in p.souls
run(60)
assert g.jf_epi
shot('B_epitafio')
run(200)
assert g.me['mol'] == 'hecho'
d = hablar('benita'); run(2)
assert d['text'] in vecino('benita')['by']['hecho'], d['text']
shot('B_benita_despues')
d = hablar('remedios')
assert d['text'] in vecino('remedios')['by']['hecho']
# se guarda
w.story_save()
sv = hg.load()
assert sv.get('molino') == 'hecho' and 'bestia' in sv.get('bosses', []), (sv.get('molino'), sv.get('bosses'))
print('t_molino OK')
