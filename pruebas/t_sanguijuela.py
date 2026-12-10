"""Acto II, II-b (2026-12-10): el embarcadero y los Hermanos Sanguijuela (pelean en pareja: el garfio sujeta, la
lanceta sangra, si cae uno el otro se enfurece; al perder vuelven los dos), la barca blanca (Pardal y el libro de
cargas), la misión «Las barcas blancas» y lo que dicen después."""
import os, sys, math, collections
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo
import historia_guardado as hg
import jefes as J
import misiones as MS
import magia as M
from data import TILE, T_BRIDGE, T_DEEP, D_BOAT, D_STAKE, WEAPON_CATS, make_weapon
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 21
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)
srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
cl = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world
p = list(w.players.values())[0]
p.inv = 9999
VIVO = [True]


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        if VIVO[0]:
            p.hp = max(p.hp, p.mhp)
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


def ir(x, y, t=1.5):
    w.tp(p, x, y)
    for _ in range(60):
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    run(t)


a = J.ARENAS['embarcadero']
ax, ay = mundo.anchor('embarcadero')
# 0) el sitio: tablas, agua honda alrededor, la barca y las estacas
P_ = mundo.plan()
st = next(s for s in P_.sites if s['k'] == 'embarcadero')
assert mundo.REGIONS[P_.region(ax, ay)[0]][0] == 'cienaga', mundo.REGIONS[P_.region(ax, ay)[0]][0]
ir(*mundo.anchor_pt('embarcadero', 0, -14))
gm = w.gm
assert gm.tile(ax, ay) == T_BRIDGE and not gm.is_solid(ax, ay)
assert gm.tile(ax - 14, ay) == T_DEEP and gm.is_solid(ax - 14, ay)
# antes de Marisma no hay hermanos
w.a2 = 'palafitos'
run(1.0)
assert w.j_get('embarcadero') is None
# 1) Marisma te manda al camino: aparecen los dos
w.a2 = 'camino'
for k in ('lisandro', 'gaspar', 'corvina', 'ciervo', 'bestia'):
    w.j_done.add(k)
run(1.0, 'sg_embarcadero.png')
b, b2 = w.j_get('embarcadero'), w.j_get_pair('embarcadero')
assert b is not None and b.kind == 'abdon' and b2 is not None and b2.kind == 'senen', (b, b2)
q = MS.QUEST_BY_KEY['barcas']
assert cl.qs_status(q) == 'active'
print('objetivo', cl.qs_goal_of(q)[0], cl.qs_goal_of(q)[1])
# 2) se entra andando por la pasarela: se cierra con estacas y se presentan
ir(a['x'], a['y'] - 120, 0.4)
assert 'embarcadero' in w.j_fight
assert not cl.jf_intro and not J.SCENES.get('abdon')       # sin cinemática (2026-12-10)
heard = []
for _ in range(30 * 16):
    run(1 / 30)
    if cl.jf_sub and (cl.jf_sub[3], cl.jf_sub[1]) not in heard:
        heard.append((cl.jf_sub[3], cl.jf_sub[1]))
        if len(heard) == 1:
            run(0.5, 'sg_presenta.png')
print('se presentan:', [k for k, _ in heard])
assert heard[:2] == J.first_lines('abdon'), heard           # primero Senén, luego Abdón
assert b.awake and b2.awake and not b.invuln and not b2.invuln
# 3) pelean: los movimientos de cada uno
moves = collections.Counter()
for i in range(30 * 25):
    run(1 / 30)
    for e in (b, b2):
        if e.alive and e.gen is not None and e.last_mv:
            moves[(e.kind, e.last_mv)] += 0
    if i % 15 == 0:
        for e in (b, b2):
            moves[(e.kind, e.last_mv)] += 1
print('movimientos', dict(moves))
assert any(k == 'abdon' for k, _ in moves) and any(k == 'senen' for k, _ in moves)
# 4) el garfio: te engancha, no te puedes mover y Senén te sangra (y se cura)
w.tp(p, b.x + 90, b.y); run(0.1)
b.face = 0.0
b2.hp = b2.mhp * 0.5
hp_s = b2.hp
b.gen, b.wait = w.jm_gancho(b), 0.0
b.rolls = 0
grabbed = False
was = False
for i in range(30 * 4):
    p.iframe = 0
    run(1 / 30)
    if cl.sg_locked() and not was:          # cada enganche (puede volver a engancharte antes de acabar): desde dónde
        grabbed = True
        x0, y0 = cl.px, cl.py
    was = cl.sg_locked()
    if grabbed and i % 10 == 0 and cl.sg_locked():
        assert math.hypot(cl.px - x0, cl.py - y0) < 2, 'se mueve enganchado'
    if grabbed and cl.sg_locked() and math.hypot(b2.x - p.x, b2.y - p.y) < 70:
        pygame.image.save(screen, os.path.join(OUT, 'sg_enganche.png'))
    if grabbed and cl.sg_locked():
        assert cl.sg_grabs, 'no se ve la cuerda del garfio'
assert grabbed, 'el garfio no engancha'
print('Senén se cura sangrando:', int(hp_s), '->', int(b2.hp))
assert b2.hp > hp_s
assert not cl.sg_locked()
# 5) las sanguijuelas y la red en el aire
w.tp(p, b2.x + 260, b2.y); run(0.2)
b2.face = 0.0
b2.gen, b2.wait = w.jm_sanguijuelas(b2), 0.0
b.face = math.atan2(p.y - b.y, p.x - b.x)
b.gen, b.wait = w.jm_red(b), 0.0
for i in range(40):
    run(1 / 30)
    if any(pr['kind'] == 'sanguijuela' for pr in w.projs) and any(pr['kind'] == 'red' for pr in w.projs):
        break
run(0.15, 'sg_sanguijuelas.png')
# 6) cae Senén: Abdón se arrodilla y se enfurece; la pelea sigue
w.hurt_ent(b2, 99999, '', p); run(4.5, 'sg_rabia.png')
assert 'embarcadero' in w.j_fight and 'senen' not in w.j_done
assert getattr(b, 'rage', False) and b.p2
# 7) pierdes: vuelven los dos, enteros
w.j_end('embarcadero', b, won=False)
run(1.0)
b, b2 = w.j_get('embarcadero'), w.j_get_pair('embarcadero')
assert b and b2 and b.hp == b.mhp and b2.hp == b2.mhp and not getattr(b, 'rage', False)
ir(a['x'], a['y'] - 120, 2.0)
assert 'embarcadero' in w.j_fight and not cl.jf_intro          # la segunda vez no se presentan
run(3.0)
# 8) caen los dos (ahora primero Abdón: Senén se bebe una tinaja)
w.hurt_ent(b, 99999, '', p); run(4.0)
assert getattr(b2, 'rage', False) and b2.hp > b2.mhp * 0.2
w.hurt_ent(b2, 99999, '', p); run(1.0, 'sg_caen.png')
run(J.DEATH_T + 1.0)
assert {'abdon', 'senen'} <= w.j_done and 'embarcadero' not in w.j_fight
assert w.a2_stage() == 'barcas', w.a2_stage()
assert 'abdon' in p.souls
it = M.item_soul('abdon')
print('alma:', it['n'], '| opciones', M.SOULS['abdon']['opts'])
import armas_historia as AH
wp = AH.make('u_garfio')
print('arma:', wp['n'], '| hechizo:', M.SPELLS['sanguijuelas']['n'])
run(1.0)
print('objetivo', cl.qs_goal_of(q)[0])
# 9) la barca blanca: Pardal y el libro de cargas
bx, by = cl.a2_boat()
ir(bx, by - 30)
assert cl.a2_prompt(cl.px, cl.py), cl.a2_prompt(cl.px, cl.py)
assert cl.a2_key_e()
run(0.5, 'sg_barca.png')
said = [cl.vc_dlg['text']]
while cl.es_key_e() and cl.vc_dlg:
    said.append(cl.vc_dlg['text'])
    if len(said) == 2:
        cl.vc_dlg['t'] = 9.0
        run(0.05, 'sg_pardal_barca.png')
print('la barca:', len(said), 'frases')
assert len(said) == 5
assert w.a2_stage() == 'libro'
run(0.5)
assert cl.qs_status(q) == 'done' and len(cl.qs_entries(q)) == 3
# 10) Pardal en los Palafitos, y lo que dicen
n = next(v for v in cl.vc if v['k'] == 'pardal')
assert cl.vc_shown(n)
ir(n['x'] - 30, n['y'] + 10)
n = next(v for v in cl.vc if v['k'] == 'pardal')
cl.vc_dlg = None
assert cl.vc_talk() and cl.vc_dlg['n']['k'] == 'pardal'
cl.vc_dlg['t'] = 9.0
run(0.05, 'sg_pardal.png')
print('Pardal:', cl.vc_dlg['text'][:80])
w.story_save()
assert hg.load().get('acto2') == 'libro'
print('t_sanguijuela OK')
