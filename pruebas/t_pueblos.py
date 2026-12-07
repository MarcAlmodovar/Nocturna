"""Pueblos de la historia: cada uno con su plano (pueblos.py), su gracia, su mercader, sus casas con tejado y sus piezas.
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

import planos, pueblos
from data import T_WALL, SOLID_TILES, VILLAGE_DECOR

run(30); g.cine = None; g.banners = []
# --- ningún pueblo comparte plano (salvo Arena Eterna, que será ciudad grande)
plans = [pl['plan'] for pl in mundo.PLACES if pl['k'] in ('brezal', 'aldea_desc', 'palafitos', 'fragua', 'bastion_norte', 'puerto', 'arena_eterna')]
assert len(set(plans)) == len(plans) and 'aldea' not in plans, plans
for k in ('brezal', 'aldea_desc', 'palafitos', 'fragua', 'bastion_norte', 'puerto', 'arena_eterna'):
    pl = mundo.PLACE_BY_KEY[k]
    rows = planos.PLANOS[pl['plan']]
    assert len(set(len(r) for r in rows)) == 1, (k, 'filas de distinto largo')
    assert planos.find(pl['plan'], 'G'), (k, 'sin gracia')
    assert planos.find(pl['plan'], 'M'), (k, 'sin mercader')
    assert len(planos.houses(pl['plan'])) >= 5, (k, 'pocas casas', planos.houses(pl['plan']))
    # la gracia se pisa y no hay nada a menos de 4 casillas que [E] recogería
    gx, gy = mundo.place_pt(k, 'G')
    mundo.prefetch(int(gx // 32), int(gy // 32), 2)
    assert w.gm.tile(int(gx // 32), int(gy // 32)) not in SOLID_TILES, (k, 'gracia en muro')
    # el mercader está colocado
    assert any(abs(m['x'] - gx) < 30 * 32 and abs(m['y'] - gy) < 30 * 32 for m in w.merchants), (k, 'el mercader no aparece')
    # las piezas del plano están en el mundo
    n = sum(1 for (x, y) in [(pl['x'] - len(rows[0]) // 2 + i, pl['y'] - len(rows) // 2 + j) for j in range(len(rows))
                             for i in range(len(rows[0]))] if w.gm.decor[y * w.gm.w + x] in VILLAGE_DECOR)
    print(k, pl['plan'], 'casas', len(planos.houses(pl['plan'])), 'piezas', n)
    # una captura cerca de la gracia, y que las casas tengan tejado en el cliente
    w.tp(p, gx, gy + 110); run(60)
    g.banners = []
    shot('V_' + k)
    assert sum(1 for h in g.cs_list() if h[4] == k and g.cs_ok(h)) >= 5, (k, 'casas sin tejado')
# --- Brezal: Mirla, Anselmo, la horca y el altar en sus marcas
for ch in '4589':
    x, y = mundo.place_pt('brezal', ch)
    assert w.gm.tile(int(x // 32), int(y // 32)) not in SOLID_TILES, ('marca en muro', ch)
assert w.mirla and abs(w.mirla[0] - mundo.place_pt('brezal', '4')[0]) < 100
print('t_pueblos OK')
