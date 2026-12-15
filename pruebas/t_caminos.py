"""Caminos (2026-12-09, paso 5b): patrullas de la Guardia Gris en formación y viajeros amistosos por los caminos del Acto I."""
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
SLOT = 14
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


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


import server_caminos as SC_
w.pt_init()
print('patrullas', [(pa['name'], int(pa['L'])) for pa in w.pt_list])
assert len(w.pt_list) == 3
# 1) su sitio depende del reloj: avanzan aunque nadie las vea, y no entran en los pueblos
pa = w.pt_list[0]
a = w.pt_pos(pa)
w.time += 10
b = w.pt_pos(pa)
print('avanza', int(math.dist(a[:2], b[:2])))
assert 500 < math.dist(a[:2], b[:2]) < 700
for k in range(200):
    w.time += 37
    x, y, _ = w.pt_pos(pa)
    assert not any(abs(x / 32 - q['x']) < 60 and abs(y / 32 - q['y']) < 50 for q in mundo.PLACES), (x, y)
# 2) aparecen al acercarte, en formación, y marchan
x, y, h = w.pt_pos(pa)
p.x, p.y = x + math.cos(h) * 1500, y + math.sin(h) * 1500
p.inv = 0
run(2)
ms = [w.ents[j] for j in pa['ids']]
print('soldados', [m.kind for m in ms])
assert len(ms) == 3
p.x, p.y = x - math.sin(h) * 1300, y + math.cos(h) * 1300     # a un lado del camino, lejos
pos0 = [(m.x, m.y) for m in ms]
run(4)
moved = [math.dist(a, (m.x, m.y)) for a, m in zip(pos0, ms)]
print('marchan', [int(d) for d in moved], 'luchan', [m.pt_fight for m in ms])
assert all(150 < d < 400 for d in moved) and not any(m.pt_fight for m in ms)
lead = ms[0]
gap = [int(math.dist((lead.x, lead.y), (m.x, m.y))) for m in ms[1:]]
print('formación', gap)
assert all(d < 90 for d in gap)
# 3) te ven: rompen la formación, gritan y pelean
p.x, p.y = lead.x + math.cos(lead.face) * 300, lead.y + math.sin(lead.face) * 300
p.hp = p.mhp; p.inv = 0
run(0.4)

run(1.6, 'caminos_patrulla.png')
print('luchan', [m.pt_fight for m in ms], 'grito', getattr(cl, 'e_says', {}).get(lead.id))
assert all(m.pt_fight for m in ms)
assert lead.id in cl.e_says
# 4) si te alejas, te pierden y vuelven a formar
p.inv = 9999
p.x, p.y = lead.x - math.sin(h) * 1600, lead.y + math.cos(h) * 1600
run(3)
print('tras perderte', [m.pt_fight for m in ms])
assert not any(m.pt_fight for m in ms)
# 5) si los matas, la patrulla tarda en volver
for m in ms:
    m.pt_fight = True
    w.kill_ent(m, p)
run(2)
print('vuelve en', int(pa['back'] - w.time), 's')
assert pa['ids'] == [] and pa['back'] - w.time > 300
# 6) se retiran sin cuerpo si te vas lejos
pb = w.pt_list[1]
x, y, h = w.pt_pos(pb)
p.x, p.y = x + 1500, y
run(2)
assert pb['ids']
p.x, p.y = mundo.anchor_pt('brezal', 0, 0)
run(2)
print('retirada', pb['ids'])
assert not pb['ids']
# 7) los viajeros del cliente: andan por su camino aunque estén lejos, y se puede hablar con ellos
vs = {n['k']: n for n in cl.vc_all() if n.get('road')}
print('viajeros', sorted(vs))
assert len(vs) == 9          # los 6 del Acto I, Casta y Cirilo en la Ciénaga (II-c) y Bernarda (III-a)
assert vs['casta']['x'] and vs['cirilo']['x']
n = vs['fermin']
a = (n['x'], n['y'])
run(3)
print('fermín anda', int(math.dist(a, (n['x'], n['y']))))
assert math.dist(a, (n['x'], n['y'])) > 60
p.x, p.y = n['x'] + 40, n['y']
run(0.3)
assert cl.vc_talk()
print('dice', cl.vc_dlg['text'][:60])
run(0.6, 'caminos_viajero.png')
print('t_caminos OK')
