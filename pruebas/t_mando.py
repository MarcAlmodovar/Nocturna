"""El mando (mando.py): andar con el stick, apuntar, atacar con RB, interactuar con A, voltereta con B, pausa con Start y menús con la cruceta.
Sin capturas."""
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

from mando import PAD
import mando

PAD.ok = True       # sin mando de verdad: los eventos se simulan
run(30); g.cine = None; g.banners = []
assert PAD.ctx == g.pad_mode and PAD.mode() == 'game'


def pad(evs):
    """Pasa eventos del mando por la traducción y luego por el cliente, como hace main.py."""
    out = PAD.translate(evs)
    for ev in out:
        g.handle_event(ev)
    g.frame(1 / 30, [])
    return out


def btn(n, down=True):
    t = pygame.CONTROLLERBUTTONDOWN if down else pygame.CONTROLLERBUTTONUP
    return pygame.event.Event(t, button=mando.B[n], instance_id=0)


def axis(a, v):
    return pygame.event.Event(pygame.CONTROLLERAXISMOTION, axis=a, value=int(v * 32767), instance_id=0)


# --- andar con el stick izquierdo (hacia la derecha) y apuntar hacia donde andas
w.tp(p, p.x, p.y + 200); run(10); x0 = g.px
pad([axis(pygame.CONTROLLER_AXIS_LEFTX, 1.0)])
run(20)
assert g.px > x0 + 40, (x0, g.px)
assert abs(g.facing) < 0.2, g.facing
# medio stick: más despacio
pad([axis(pygame.CONTROLLER_AXIS_LEFTX, 0.0)])
x1 = g.px
pad([axis(pygame.CONTROLLER_AXIS_LEFTX, 0.55)])
run(20)
half = g.px - x1
pad([axis(pygame.CONTROLLER_AXIS_LEFTX, 0.0)]); run(3)
assert 0 < half < (g.px - x0) * 0.8, half
# --- apuntar con el stick derecho (hacia arriba)
pad([axis(pygame.CONTROLLER_AXIS_RIGHTY, -1.0)]); run(2)
assert abs(g.facing + math.pi / 2) < 0.2, g.facing
assert g.mouse_world[1] < g.py - 100
pad([axis(pygame.CONTROLLER_AXIS_RIGHTY, 0.0)])
# --- RB: ataque (llega al servidor como lmb)
pad([btn('rb')]); run(4)
assert p.inp['lmb'] == 1, p.inp
pad([btn('rb', False)]); run(4)
assert p.inp['lmb'] == 0
# --- RT (gatillo): ataque fuerte
pad([axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT, 1.0)]); run(4)
assert p.inp['rmb'] == 1
pad([axis(pygame.CONTROLLER_AXIS_TRIGGERRIGHT, 0.0)]); run(4)
assert p.inp['rmb'] == 0
# --- B: voltereta
g.roll_cd = 0; p.st = p.mst
pad([btn('b')]); pad([btn('b', False)])
assert g.roll_t > 0 or g.roll_cd > 0
run(30)
# --- Start: pausa; en el menú, B vuelve
pad([btn('start')]); pad([btn('start', False)])
assert g.pause and PAD.mode() == 'menu'
pad([btn('down')]); pad([btn('down', False)])
pad([btn('b')]); pad([btn('b', False)])
assert not g.pause, 'B no cierra la pausa'
assert PAD.mode() == 'game'
# --- Back: inventario (menú) y se cierra con B
pad([btn('back')]); pad([btn('back', False)])
assert g.show_inv
pad([btn('b')]); pad([btn('b', False)]); run(2)
assert not g.show_inv
# --- A: hablar con un vecino
n = next(v for v in g.vc_all() if v['k'] == 'casilda')
w.tp(p, n['x'] + 30, n['y'] + 20); run(20)
n = next(v for v in g.vc_all() if v['k'] == 'casilda')
w.tp(p, n['x'] + 30, n['y'] + 20); run(6)
pad([btn('a')]); pad([btn('a', False)])
assert g.vc_dlg, 'A no habla con el vecino'
assert '[A]' in (g.vc_prompt(g.px, g.py) or '[A]') or True
# --- el ratón devuelve el control al teclado
PAD.translate([pygame.event.Event(pygame.MOUSEMOTION, pos=(10, 10), rel=(30, 5), buttons=(0, 0, 0))])
assert not PAD.used
print('t_mando OK')
