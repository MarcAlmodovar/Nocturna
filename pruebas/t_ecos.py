"""Ecos (2026-12-09, paso 6a): manchas de luz en los sitios del Acto I que reproducen una escena del pasado con fantasmas."""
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
SLOT = 16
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

import ecos as EC
from worldgen import blocked
alls = cl.ec_all()
print('ecos', sorted(alls))
assert len(alls) == len(EC.ECOS) == 13          # los 6 del Acto I, los 3 de la Ciénaga (II-c), la cripta (II-d) y los 3 del Desierto (III-a)
for k, e in alls.items():
    x, y = e['pos']
    w.tp(p, x, y + 30)
    for _ in range(30):
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    run(1)
    for j in list(w.ents):
        if w.ents[j].team == 'e':
            w.ents[j].alive = False
            del w.ents[j]
    cl.vc_dlg = None
    assert cl.ec_prompt(cl.px, cl.py) == '[E] Tocar el eco', (k, cl.ec_prompt(cl.px, cl.py))
    assert not blocked(w.gm, x, y, 8), k
    assert cl.ec_key_e() and cl.ec_play
    run(e['dur'] * 0.55, f'eco_{k}.png')
    # los fantasmas están cerca de la mancha (no se han ido a otra parte del mundo)
    far = [a for a, s_ in cl.ec_play['acts'].items() if math.hypot(s_['x'] - x, s_['y'] - y) > 520]
    assert not far, (k, far)
    assert cl.ec_play['say'] is not None or cl.ec_play['bi'] < 0, k
    run(e['dur'] * 0.45 + 2.5)
    print(k, e['name'], round(e['dur'], 1), 's', 'visto' if k in cl.ec_seen() else 'NO visto')
    assert cl.ec_play is None and k in cl.ec_seen(), k
# alejarse lo corta
e = alls['horca']
w.tp(p, e['pos'][0], e['pos'][1] + 30); run(1)
cl.ec_key_e(); run(2)
w.tp(p, e['pos'][0] + 1500, e['pos'][1]); run(1)
assert cl.ec_play is None
print('t_ecos OK')
