"""Acto II, II-f (2026-12-12): la decisión de Odo, Ébano y Tilo, y el origen que te cuenta Aldren. Tras caer la Madre Ilse, Odo duda en la Oveja Negra (dos opciones,
[1] y [2]). Si huye: con los Descendientes, y Garza con su abuela. Si lo lee en el Atrio: los peregrinos, la lectura, la
emboscada de los Hermanos de la Inquisición (se deshace si te vas o caes), y su muerte. El Diario. Guarda O_*.png."""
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
SLOT = 27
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

import misiones as MS
import llama as LL
from data import TILE


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        p.hp = p.mhp
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


def key(k):
    cl.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)])


def ir(x, y):
    p.fl_lock = None
    w.tp(p, x, y)
    for _ in range(60):
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    run(1.5)


def vecino(k):
    return next(v for v in cl.vc if v['k'] == k)


def hablar(k, veces, lado=-1):
    n = vecino(k)
    ir(n['x'] + 30 * lado, n['y'] + 10)
    n = vecino(k)
    for _ in range(veces):
        cl.vc_dlg = None
        assert cl.vc_talk(), k
        assert cl.vc_dlg['n']['k'] == k, cl.vc_dlg['n']['k']
    return cl.vc_dlg


def oir():
    said = [cl.vc_dlg['text']]
    while cl.es_key_e() and cl.vc_dlg:
        said.append(cl.vc_dlg['text'])
    return said


def shown(k):
    return any(v['k'] == k and cl.vc_shown(v) for v in cl.vc)


w.j_done.update({'lisandro', 'abdon', 'osric', 'bastian'})
w.a2 = 'libro'
run(0.5)
assert cl.a2_stage() == 'libro'
# 1) cae Ilse: Odo tiene que decidir
w.j_done.add('ilse')
run(1.0)
assert cl.a2_stage() == 'santa', cl.a2_stage()
q = MS.QUEST_BY_KEY['odo']
assert cl.qs_status(q) == 'active', cl.qs_status(q)
print('objetivo:', cl.qs_goal_of(q)[0])
assert shown('odo') and shown('garza') and not shown('odo_atrio')
d = hablar('odo', 1)
assert d['opt'] is None
d = hablar('odo', 5)
print('Odo:', d['text'][:80])
assert d['opt'] and len(d['opt']) == 5, d['opt']
d['t'] = 9.0
run(0.05, 'O_opciones.png')
# 2) [2]: que huya
key(pygame.K_2)
run(0.5)
assert w.a2_stage() == 'huida', w.a2_stage()
said = oir()
print('Odo (huida):', len(said), 'frases')
run(0.5)
assert cl.qs_status(q) == 'done' and len(cl.qs_entries(q)) == 2, (cl.qs_status(q), len(cl.qs_entries(q)))
assert not shown('odo') and not shown('garza') and shown('odo_desc') and shown('garza_casa')
d = hablar('odo_desc', 1)
print('Odo, con los Descendientes:', d['text'][:70])
d['t'] = 3.0
run(0.05, 'O_descendientes.png')
d = hablar('marisma', 1)
print('Marisma:', d['text'][:70])
cl.vc_dlg = None
# 3) otra vez, y ahora [1]: que lo lea en el Atrio
w.a2_set('santa')
run(0.5)
d = hablar('odo', 6)
assert d['opt'] and d['opt'][1] == 'atrio'
key(pygame.K_1)
run(0.5)
assert w.a2_stage() == 'atrio', w.a2_stage()
oir()
run(0.3)
assert not shown('odo') and shown('odo_atrio') and shown('dorotea') and shown('garza_casa')
assert cl.qs_status(q) == 'active'
gx, gy = cl.a2_goal()[1]
print('objetivo:', cl.qs_goal_of(q)[0], '→', round(gx), round(gy))
# en el Atrio: Odo y los peregrinos, en sitios andables
n = vecino('odo_atrio')
assert math.hypot(n['x'] - gx, n['y'] - gy) < 40
for k in ('odo_atrio', 'dorotea', 'baldomero', 'rosalia', 'celso'):
    v = vecino(k)
    assert not w.gm.is_solid(int(v['x'] // TILE), int(v['y'] // TILE)), k
d = hablar('odo_atrio', 1, 1)
assert d['opt'] and d['opt'][1] == 'leer', d['opt']
d['t'] = 3.0
run(0.05, 'O_atrio.png')
cl.ca_choose(d['opt'])
run(0.2)
said = [cl.vc_dlg['text']]
for _ in range(4):
    cl.es_key_e(); said.append(cl.vc_dlg['text'])
cl.vc_dlg['t'] = 2.0
run(0.05, 'O_lectura.png')
while cl.es_key_e() and cl.vc_dlg:
    said.append(cl.vc_dlg['text'])
print('lectura:', len(said), 'frases')
run(0.5)
assert w.a2_wave and len(w.a2_wave) == len(LL.EMBOSCADA), w.a2_wave
ens = [w.ents[i] for i in w.a2_wave]
for e in ens:
    assert not w.gm.is_solid(int(e.x // TILE), int(e.y // TILE)), e.kind
assert cl.me.get('a2w')
d = hablar('odo_atrio', 1, 1)
assert d['opt'] is None                 # mientras dura, no se vuelve a leer
cl.vc_dlg = None
d0 = sum(math.hypot(e.x - p.x, e.y - p.y) for e in ens) / len(ens)
run(6.0, 'O_emboscada.png')
d1 = min(math.hypot(e.x - p.x, e.y - p.y) for e in ens if e.alive)
print('los Hermanos se acercan: de', int(d0), 'de media; el más cerca, a', int(d1))
assert d1 < 260                         # (los ballesteros y el inquisidor se quedan a distancia, a propósito)
# si te vas (o caes), la emboscada se deshace y Odo espera
ir(p.x + 3000, p.y)
run(0.5)
assert not w.a2_wave and w.a2_stage() == 'atrio'
assert not any(i in w.ents for i in [e.id for e in ens])
d = hablar('odo_atrio', 1, 1)
assert d['opt'] and d['opt'][1] == 'leer'
cl.ca_choose(d['opt'])
oir()
run(0.5)
assert w.a2_wave
# se vence a los Hermanos: Odo muere
for i in list(w.a2_wave):
    e = w.ents[i]
    e.hp = 0; e.alive = False
run(0.5)
assert w.a2_stage() == 'martir', w.a2_stage()
said = [cl.vc_dlg['text']]
cl.vc_dlg['t'] = 2.0
run(0.05, 'O_martir.png')
said += oir()
print('Odo muere:', len(said), 'frases')
assert said[0] == LL.MARTIR[0][1]
run(0.5)
assert cl.qs_status(q) == 'done' and len(cl.qs_entries(q)) == 3, len(cl.qs_entries(q))
assert not shown('odo_atrio') and shown('odo_martir') and shown('dorotea') and shown('celso')
d = hablar('dorotea', 1, 1)
print('Dorotea:', d['text'][:70])
cl.vc_dlg = None
w.story_save()
assert hg.load().get('acto2') == 'martir'
# ---------------------------------------------------------------- II-f2: Ébano y Tilo
import catedral as CT
d = hablar('ebano', 1)
assert d['opt'] and d['opt'][1] == 'tilo' and d['opt'][3] == 'ebano', d['opt']
d['t'] = 3.0
run(0.05, 'O_ebano.png')
key(pygame.K_2)                                  # [2]: que cante (subir de nivel), como siempre
assert cl.grace_menu and cl.st_g['who'] == 'ebano'
cl.grace_menu = False; cl.st_g = None
d = hablar('ebano', 1)
key(pygame.K_1)
run(0.5)
assert w.a2_tilo == 1, w.a2_tilo
said = oir()
print('Ébano:', len(said), 'frases;', said[-1][:60])
tx, ty = CT.px('r', ('ct_coro',))[0]
ir(tx + 40, ty + 20)
assert cl.a2_tilo_prompt(cl.px, cl.py) == LL.PROMPT_TILO
run(0.05, 'O_tilo_antes.png')
assert cl.a2_key_e()
cl.vc_dlg['t'] = 3.0
said = [cl.vc_dlg['text']] + oir()
run(0.5, 'O_tilo.png')
assert w.a2_tilo == 2, w.a2_tilo
assert not cl.a2_tilo_prompt(cl.px, cl.py)
from data import D_MOLD
ttx, tty = int(tx // TILE), int(ty // TILE)
for gm_ in (w.gm, cl.gm):
    assert gm_.chunk(ttx >> 6, tty >> 6)[1][((tty & 63) << 6) | (ttx & 63)] == D_MOLD, 'Tilo no se ha rajado'
cl.ct_pev(['ct', 'txt', 'tilo'])
assert cl.vc_dlg['n']['name'] == LL.TILO_VACIO[0]
cl.vc_dlg = None
d = hablar('ebano', 1)
assert d['opt'] and d['opt'][1] == 'tilo_cinta', d['opt']
cl.ca_choose(d['opt'])
run(0.5)
assert w.a2_tilo == 3
oir()
d = hablar('ebano', 1)
print('Ébano, con la cinta:', d['text'][:70])
assert d['text'] == __import__('ebano').VECINO['by_tilo'][0] and d['opt'] == ('ebano',)
w.story_save()
assert hg.load().get('tilo') == 3
# ---------------------------------------------------------------- II-f3: Aldren te cuenta tu origen
import prologo as PR
qo = MS.QUEST_BY_KEY['origen']
assert cl.qs_status(qo) == 'active', cl.qs_status(qo)
goal, pt = cl.a2_goal()
assert goal == LL.GOAL_ORIGEN and pt == PR.P('camp'), (goal, pt)
assert shown('aldren')
n = vecino('aldren')
assert math.hypot(n['x'] - pt[0], n['y'] - pt[1]) < 20
d = hablar('aldren', 1, 1)
assert d['opt'] and d['opt'][1] == 'origen', d['opt']
d['t'] = 3.0
run(0.05, 'O_aldren.png')
cl.ca_choose(d['opt'])
run(0.5)
assert w.a2_origen and cl.me.get('a2o')
assert cl.a2_relato is not None
said = [cl.vc_dlg['text']]
for _ in range(10):
    cl.es_key_e(); said.append(cl.vc_dlg['text'])
cl.vc_dlg['t'] = 3.0
run(0.05, 'O_origen.png')
said += oir()
run(0.2)
assert cl.a2_relato is None
print('Aldren cuenta', len(said), 'frases')
assert len(said) == len(LL.ORIGEN) + 1
run(0.3)
assert cl.qs_status(qo) == 'done' and len(cl.qs_entries(qo)) == 2
assert cl.a2_goal() is None
d = hablar('aldren', 1, 1)
print('Aldren, después:', d['text'][:70])
assert d['opt'] is None and vecino('aldren')['style'].get('helm') is None
d['t'] = 3.0
run(0.05, 'O_aldren_despues.png')
w.story_save()
assert hg.load().get('origen') is True
# en el prólogo, Aldren no sale como vecino (lo dibuja el prólogo)
cl.pr_stage = lambda: 'mision'
assert not shown('aldren')
print('t_odo OK')
