"""El Diario (misiones.py, client_misiones.py): rumores, misiones nuevas, entradas, cumplidas, seguir una misión, [J] y el mando.
Guarda Q_*.png en capturas."""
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
SLOT = 7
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
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)])
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYUP, key=k, mod=0, unicode='', scancode=0)])


import collections
import castillo as CG
import jefes as J
from data import TILE


import misiones as MS
from data import TILE
run(30); g.cine = None; g.banners = []


def estado():
    return {q['k']: g.qs_status(q) for q in MS.QUESTS}


def jkey():
    g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_j, mod=0, unicode='j', scancode=0))


# --- sin prólogo: la Cosecha está cumplida; el molino y la casa son rumores
st = estado()
assert {k: st[k] for k in ('cosecha', 'molino', 'diezmo', 'raices', 'castellana', 'perrera')} == {'cosecha': 'done', 'molino': 'rumor', 'diezmo': None, 'raices': 'rumor', 'castellana': None, 'perrera': None}, st
jkey(); run(3)
assert g.show_quest and g.ui_blocking() and g.pad_mode() == 'menu'
shot('Q_rumores')
key(pygame.K_DOWN); run(2)
shot('Q_rumor_molino')
jkey(); run(2)
assert not g.show_quest
# --- Benita: la misión empieza (aviso) y su objetivo va arriba
g.banners = []
w.mol = 'llave'; run(5)
assert estado()['molino'] == 'active'
assert any(b[0] == 'MISIÓN NUEVA' for b in g.banners), g.banners
assert g.qs_tracked_goal()[0] == '' or g.qs_tracked_goal()[0].startswith('Abre el molino'), g.qs_tracked_goal()
# --- la Bestia cae: cumplida; esa noche, el diezmo
g.banners = []
w.j_done.add('bestia'); run(5)
assert estado()['molino'] == 'done' and any(b[0] == 'MISIÓN CUMPLIDA' for b in g.banners)
p.hp = p.mhp
gx, gy = mundo.plan().graces[0]
w.story_rest(p, (gx, gy)); run(5)
assert estado()['diezmo'] == 'active'
b = mundo.PLACE_BY_KEY['brezal']
w.tp(p, b['x'] * TILE, (b['y'] + 6) * TILE); run(30)
g.pr_dlg = []
assert w.cg == 'castillo'
assert len(g.qs_entries(MS.QUEST_BY_KEY['diezmo'])) == 2
w.j_done.add('gaspar'); run(10)
assert len(g.qs_entries(MS.QUEST_BY_KEY['diezmo'])) == 3
g.banners = []; g.notes = [] if hasattr(g, 'notes') else None
jkey(); run(3)
lst = [q['k'] for _, q in g.qs_list()]
assert lst[0] == 'diezmo', lst
shot('Q_diezmo')
# seguir otra misión: con la casa no se puede (es un rumor); el objetivo sigue siendo el del diezmo
assert g.qs_tracked_goal()[0] == 'Rescata a Nico y a Liebre del Castillo Gris'
# el ratón: clic en la segunda fila
r = g.qs_hits[1][1]
g.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=r.center)); run(2)
assert g.qs_sel == 1
shot('Q_cumplida')
key(pygame.K_ESCAPE); run(2)
assert not g.show_quest and not g.pause
# desde el mapa, con J (o Y en el mando) se pasa al Diario
key(pygame.K_m); run(2)
assert g.show_map
jkey(); run(2)
assert g.show_quest and not g.show_map, (g.show_quest, g.show_map)
jkey(); run(2)
# --- la casa: comprada, cumplida de golpe
w.casas['brezal'] = True
w.ca_changed(); run(10)
assert estado()['raices'] == 'done', estado()
# el objetivo de arriba, en el juego
run(10)
shot('Q_objetivo')
print('t_misiones OK')
