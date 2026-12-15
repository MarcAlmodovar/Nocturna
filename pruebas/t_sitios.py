"""Sitios pequeños del Acto I (2026-12-09, paso 5c): planos, historia al descubrirlos, [E] para mirar y sus enemigos con razón."""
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
SLOT = 15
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
w.j_done.add('osric')          # II-d: en la explanada del Sepulturero se lee después de vencerle (si no, su niebla)
p.inv = 9999


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))

import sitios as SI
from worldgen import blocked
from data import TILE
P = mundo.plan()
sts = {st['k']: st for st in P.sites if st['k'] in SI.SITES}
print('sitios', len(sts))
assert len(sts) == len(SI.SITES) == 26          # los 10 del Acto I, el embarcadero (II-b), 5 de la Ciénaga (II-c), 4 de II-d y 6 del Desierto (III-a)
import planos as _pl
for k in SI.LOOKS:
    for c in SI.LOOKS[k]:
        assert _pl.find(k, c), (k, c, 'sin marca en el plano')
for k, st in sts.items():
    cx, cy = st['x'] * TILE + 16, st['y'] * TILE + 16
    w.tp(p, cx, cy + 40)
    for _ in range(30):
        mundo.prefetch(st['x'], st['y'], 2)
    run(1.5)
    # sus enemigos, los suyos (y no salen sueltos encima)
    want = sorted(SI.SITES[k]['kinds'])
    got = sorted(w.ents[j].kind for j in w.st_site_live.get(st['id'], ()))
    print(k, 'enemigos', got)
    assert got == want, (k, got, want)
    for j in list(w.st_site_live.get(st['id'], ())):
        w.kill_ent(w.ents[j], p)
    run(0.5)
    assert st['id'] in w.st_site_clear or not want
    # cada cosa que se mira está a mano (no dentro de algo sólido) y se lee con [E]
    pts = [q for q in cl.si_pts() if abs(q[0] - cx) < 900 and abs(q[1] - cy) < 600]
    assert pts and len(pts) == sum(len(planos_find) for planos_find in [__import__('planos').find(st['plan'], c) for c in SI.LOOKS[k]]), k
    for (x, y, title, text, _sk, _mk) in pts:
        assert not blocked(w.gm, x, y, 10), (k, title)
        cl.vc_dlg = None
        for dy in (20, -20, 0):
            w.tp(p, x, y + dy)
            run(0.3)
            if cl.si_near(cl.px, cl.py):
                break
        ok = cl.si_key_e()
        assert ok and cl.vc_dlg["n"]["name"] == title, (k, title, ok, cl.px - x, cl.py - y, p.x - x, p.y - y, cl.vc_dlg and cl.vc_dlg["n"]["name"])
    # su historia se cuenta al descubrirlo
    assert st['id'] in cl.st_sites, k
cl.vc_dlg = None
x, y = sts['ermita_llama']['x'] * TILE, sts['ermita_llama']['y'] * TILE
print('t_sitios OK')
