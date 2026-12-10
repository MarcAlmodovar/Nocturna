"""Acto II, II-a (2026-12-10): tras Lisandro, Odo y Garza en Brezal; aceptar; Marisma en los Palafitos; el Diario."""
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
from collections import Counter
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 20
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

import misiones as MS


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


def ir(x, y):
    w.tp(p, x, y)
    for _ in range(60):
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    run(1.5)


def hablar(k, veces, lado=-1):
    n = next(v for v in cl.vc if v['k'] == k)
    ir(n['x'] + 30 * lado, n['y'] + 10)
    n = next(v for v in cl.vc if v['k'] == k)
    for _ in range(veces):
        cl.vc_dlg = None
        assert cl.vc_talk(), k
        assert cl.vc_dlg['n']['k'] == k, cl.vc_dlg['n']['k']
    return cl.vc_dlg


assert w.a2_stage() == 'nada'
run(0.5)
assert not any(v['k'] == 'odo' and cl.vc_shown(v) for v in (cl.vc or []))
# 1) cae Lisandro: Odo y Garza llegan a Brezal, y la misión aparece
w.j_done.add('lisandro')
run(1.0)
assert cl.a2_stage() == 'odo', cl.a2_stage()
q = MS.QUEST_BY_KEY['garza']
assert cl.qs_status(q) == 'active'
print('objetivo', cl.qs_goal_of(q)[0])
d = hablar('odo', 1)
assert d['opt'] is None                       # primero cuenta su historia
d = hablar('odo', 5)
print('Odo:', d['text'][:70], '| opción', d['opt'])
assert d['opt'] and d['opt'][0] == 'a2'
d['t'] = 9.0
run(0.05, 'a2_odo.png')
cl.ca_choose(d['opt'])
run(0.5)
assert w.a2_stage() == 'palafitos', w.a2_stage()
said = [cl.vc_dlg['text']]
while cl.es_key_e() and cl.vc_dlg:
    said.append(cl.vc_dlg['text'])
print('Odo responde', len(said), 'frases')
print('objetivo', cl.qs_goal_of(q)[0])
# 2) en los Palafitos: Marisma
d = hablar('marisma', 1)
assert d['opt'] and d['opt'][1] == 'marisma', d['opt']
d['t'] = 9.0
run(0.05, 'a2_marisma.png')
cl.ca_choose(d['opt'])
run(0.5)
assert w.a2_stage() == 'camino'
said = [cl.vc_dlg['text']]
while cl.es_key_e() and cl.vc_dlg:
    said.append(cl.vc_dlg['text'])
print('Marisma cuenta', len(said), 'frases')
run(0.3)
assert cl.qs_status(q) == 'done' and len(cl.qs_entries(q)) == 3
# 3) Garza ya habla
d = hablar('garza', 1, 1)
print('Garza:', d['text'])
# 4) se guarda
w.story_save()
assert hg.load().get('acto2') == 'camino'
print('t_llama OK')
