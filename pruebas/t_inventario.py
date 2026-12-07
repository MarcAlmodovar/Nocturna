"""HUD de la historia (barras con la luna, cruz abajo, runas) e inventario por categorías con una sola arma en la mano.
Guarda I_*.png en capturas."""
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



def click(pos):
    g.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    run(4)


def rect_of(act):
    for r, a in g.st_inv_hit:
        if tuple(a) == tuple(act):
            return pygame.Rect(r).center
    raise AssertionError(('no hay botón', act, [a for _, a in g.st_inv_hit]))


run(30); g.cine = None; g.banners = []
shot('I_hud')
# --- armas: solo una en la mano; las nuevas van a la bolsa
w0 = p.weapons[0]
for k in ('h_hacha_sinbandera', 'h_lanza_gris'):
    w.mg_store_weapon(p, AH.make(k, 0))
assert p.weapons[0] is w0 and len(p.w_bag) == 2 and p.weapons[1] is None
# una partida vieja con tres armas se arregla sola
p.weapons[2] = AH.make('h_espada_gris', 0); p.slot = 2
run(40)
assert p.slot == 0 and p.weapons[1] is None and p.weapons[2] is None and len(p.w_bag) == 3, (p.slot, p.weapons, len(p.w_bag))
# las teclas 1-2-3 ya no cambian de arma
key(pygame.K_2); run(4)
assert p.slot == 0
# --- objetos y armaduras para llenar las categorías
p.cons = {'bomba': 3, 'cuchillos': 5}; p.csel = 'bomba'
import armaduras as ar
p.arm_bag = [ar.make_piece(sk, sl) for sk in list(ar.SETS)[:3] for sl in ('cabeza', 'torso')]
p.mats = {'esquirla': 4}
run(10)
key(pygame.K_TAB); run(6)
assert g.show_inv
shot('I_inv')
click(rect_of(('cat', 'arma')))
assert g.inv_cat == 'arma'
shot('I_inv_arma')
old = p.weapons[0]
click(rect_of(('wbag', 0)))
run(6)
assert p.weapons[0] is not old and old in p.w_bag, 'no cambia el arma'
g.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=rect_of(('wbag', 1)), rel=(0, 0), buttons=(0, 0, 0)))
pygame.mouse.set_pos(rect_of(('wbag', 1)))
shot('I_inv_arma_ficha')
# --- armadura
key(pygame.K_ESCAPE); run(3)
assert g.show_inv and g.inv_cat is None, 'Esc debe cerrar primero la categoría'
click(rect_of(('cat', 'a:torso')))
shot('I_inv_torso')
n_bag = len(p.arm_bag)
idx = next(i for i, it in enumerate(p.arm_bag) if it['sl'] == 'torso')
click(rect_of(('equip', idx)))
run(6)
assert p.armor['torso'] is not None
# --- objetos
key(pygame.K_ESCAPE); run(3)
click(rect_of(('cat', 'obj')))
click(rect_of(('csel', 'cuchillos')))
run(6)
assert p.csel == 'cuchillos'
shot('I_inv_obj')
key(pygame.K_ESCAPE); run(3)
click(rect_of(('cat', 'clave')))
shot('I_inv_clave')
key(pygame.K_ESCAPE); run(3)
key(pygame.K_ESCAPE); run(3)
assert not g.show_inv
# --- teclado: flechas + Intro abren una casilla
key(pygame.K_TAB); run(4)
key(pygame.K_DOWN); run(2)
key(pygame.K_RETURN); run(4)
assert g.inv_cat is not None, 'el teclado no abre la casilla'
key(pygame.K_TAB); run(4)
shot('I_hud_obj')
print('t_inventario OK')
