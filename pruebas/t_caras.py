"""Caras (2026-12-10): el retrato de quien habla junto al texto (vecinos, viajeros, prólogo, Mirla y jefes)."""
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
SLOT = 19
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


import caras, vecinos, prologo, jefes


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


# 1) todos los que hablan tienen su cara (y no se repite ninguna)
quien = [n['k'] for l in vecinos.VECINOS.values() for n in l] + [n['k'] for n in vecinos.VIAJEROS]
quien += [k for k, v in prologo.NAMES.items() if v] + list(jefes.DEFS) + ['mirla', 'anselmo']
sin = [k for k in quien if cl.cf_img(cl.cf_key(k), 60, 72) is None]
print('personajes', len(set(quien)), 'sin cara', sin)
assert not sin
vistas = {}
for k in set(quien):
    c = caras.cara(k)
    if c:
        vistas.setdefault(repr(sorted(c[0].items())) + repr(sorted(c[1].items())) + repr(c[2]), []).append(k)
rep = [v for v in vistas.values() if len({caras.ALIAS.get(k, k) for k in v}) > 1]     # (un alias es la misma persona)
print('caras repetidas', rep)
assert not rep
# 2) por el nombre que sale en el cuadro
assert cl.cf_key({'name': 'Mirla'}) == 'mirla' and cl.cf_key('Lady Corvina') == 'corvina'
assert cl.cf_key({'name': 'Estantería'}) is None and cl.cf_key({'name': 'Libro: El Libro de la Cosecha'}) is None
# 3) los cuadros, con la cara
import client_vecinos
n = next(v for v in client_vecinos.build() if v['k'] == 'remedios')
n['x'], n['y'] = cl.px, cl.py
cl.vc_dlg = {'n': n, 'text': vecinos.VECINOS['brezal'][0]['lines'][0], 't': 5.0, 'dur': 20.0, 'opt': None}
run(0.1, 'cara_vecino.png')
cl.ca_say('Mirla', 'Dice: «Aquí dormimos los que hicimos al que no duerme». Los Primeros hablan de Manolo como de algo que hicieron.')
cl.vc_dlg['t'] = 5.0
run(0.1, 'cara_mirla.png')
cl.vc_dlg = None
cl.pr_dlg = [['bertran', 'Esta noche no se defiende nadie. Haced lo que se os ha mandado y volved a casa.', 9.0]]
run(0.1, 'cara_prologo.png')
cl.pr_dlg = []
for k, txt in (('lisandro', 'Huelo el pozo de Espigal en tu sangre. Ven, cachorro.'), ('gaspar', 'El Rey no olvida a los desertores.')):
    cl.jf_sub = [jefes.DEFS[k]['n'].split(',')[0], txt, 6.0, k]
    run(0.1, f'cara_{k}.png')
print('t_caras OK')
