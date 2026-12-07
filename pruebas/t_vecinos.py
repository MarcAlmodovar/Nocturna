"""Vecinos de los pueblos y ciudades (vecinos.py): las rutas se pueden andar, pasean, dicen frases sueltas y hablan con [E].
Guarda N_*.png en capturas."""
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

import math
import vecinos as VC
import client_vecinos as CV
from data import SOLID_TILES, SOLID_DECOR

run(30); g.cine = None; g.banners = []
gm = w.gm


def libre(x, y):
    tx, ty = int(x // 32), int(y // 32)
    return gm.tile(tx, ty) not in SOLID_TILES and gm.decor[ty * gm.w + tx] not in SOLID_DECOR


# --- todas las rutas se pueden andar: ni muros, ni agua honda, ni muebles en medio
malos = []
todos = CV.build()
for n in todos:
    pts = n['pts']
    for (x, y) in pts:
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if n.get('loop') else [])
    for (x, y) in pts:
        if not libre(x, y):
            malos.append((n['place'], n['k'], 'punto', int(x // 32), int(y // 32)))
    for (ax, ay), (bx, by) in segs:
        L = math.hypot(bx - ax, by - ay)
        for i in range(int(L // 8) + 1):
            t = i * 8 / max(1, L)
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if not libre(x, y):
                malos.append((n['place'], n['k'], 'tramo', int(x // 32), int(y // 32)))
                break
    assert n['lines'], n['k']
for m in malos:
    print('ruta mala', m)
assert not malos
print('vecinos', len(todos), 'en', len(VC.VECINOS), 'lugares')

# --- pasean: en 6 s los que tienen ruta se han movido
G = mundo.place_pt('brezal', 'G')
w.tp(p, G[0], G[1] + 70); run(40); g.banners = []
nico = next(n for n in g.vc_all() if n['k'] == 'nico')
x0 = (nico['x'], nico['y'])
run(180)
assert (nico['x'], nico['y']) != x0, 'Nico no se mueve'
# --- hablar: el más cercano se para y dice su saludo
cas = next(n for n in g.vc_all() if n['k'] == 'casilda')
w.tp(p, cas['x'] + 40, cas['y'] + 10); run(20)
assert g.vc_prompt(g.px, g.py) == '[E] Hablar con Casilda', g.vc_prompt(g.px, g.py)
key(pygame.K_e); run(60)
assert g.vc_dlg and g.vc_dlg['n'] is cas and g.vc_dlg['text'] == cas['lines'][0]
shot('N_brezal_casilda')
key(pygame.K_e); run(5)
assert g.vc_dlg['text'] == cas['lines'][1]
# --- frases sueltas: Ambrosio canta cuando pasas
amb = next(n for n in g.vc_all() if n['k'] == 'ambrosio')
amb['bub_t'] = 0
w.tp(p, amb['x'] + 90, amb['y'] + 30); run(30)
assert amb['bub'] is not None
shot('N_brezal_ambrosio')
# --- el Puerto con su gente
q = mundo.place_pt('puerto', 'q')
w.tp(p, q[0] + 40, q[1] + 170); run(120); g.banners = []
pr = next(n for n in g.vc_all() if n['k'] == 'pregonero')
pr['bub_t'] = 0
run(40)
shot('N_puerto_plaza')
e1 = next(n for n in g.vc_all() if n['k'] == 'estibador1')
w.tp(p, e1['x'] + 60, e1['y'] + 40); run(60)
shot('N_puerto_estibador')
print('t_vecinos OK')
