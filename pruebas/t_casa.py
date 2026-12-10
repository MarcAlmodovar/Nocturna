"""La casa del jugador (casas.py): en Arena Eterna (2026-12-10), comprarle el solar a Casiano (lacre de brezo), encargar módulos a Ilduara, usar los muebles y que se guarde; Brezal y el Puerto ya no venden.
Guarda C_*.png en capturas."""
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

import casas as CA
import historia_guardado
from data import T_WALL, T_FLOOR, D_BED, D_ALTAR, D_HERBS, D_SHELF

run(30); g.cine = None; g.banners = []
p.runes = 30000


def ir(x, y, n=40):
    w.tp(p, x, y)
    run(n)
    g.banners = []


def vecino(k):
    return next(n for n in g.vc_all() if n['k'] == k)


# --- Brezal y el Puerto ya no venden casa (2026-12-10: la casa va en Arena Eterna, una ciudad de mitad del juego)
for k in ('remedios', 'ordonez'):
    n = vecino(k)
    ir(n['x'] + 30, n['y'] + 30)
    n = vecino(k)
    w.tp(p, n['x'] + 30, n['y'] + 20); run(10)
    key(pygame.K_e); run(5)
    assert g.vc_dlg and g.vc_dlg['n']['k'] == k and not g.vc_dlg.get('opt'), (k, g.vc_dlg)
    g.vc_dlg = None; run(3)
assert list(CA.PLOTS) == ['arena'] and not CA.owned(w.casas)
# --- Arena Eterna: Casiano, el mayordomo del Patrono, vende el solar; la escritura lleva el lacre de brezo
cas = vecino('mayordomo')
ir(cas['x'] + 30, cas['y'] + 30)
cas = vecino('mayordomo')
w.tp(p, cas['x'] + 30, cas['y'] + 20); run(10)
key(pygame.K_e); run(5)
assert g.vc_dlg['opt'][0] == 'buy' and g.vc_dlg['opt'][1] == 'arena', g.vc_dlg
shot('C_casiano')
key(pygame.K_1); run(20)
assert w.casas['arena'] == {}, w.casas
assert p.runes == 30000 - CA.PLOTS['arena']['price'], p.runes
assert g.vc_dlg and g.vc_dlg['n']['name'] == 'La escritura' and 'brezo' in g.vc_dlg['text'], g.vc_dlg
run(30); shot('C_escritura')
g.vc_dlg = None
ild = vecino('ilduara')
ir(ild['x'] + 30, ild['y'] + 30)
ild = vecino('ilduara')
w.tp(p, ild['x'] + 30, ild['y'] + 20); run(10)
key(pygame.K_e); run(5)
assert g.vc_dlg['opt'] == ('menu',)
key(pygame.K_1); run(5)
assert g.ca_menu
for slot, mk in ((4, 'salon'), (1, 'dormitorio'), (3, 'biblioteca'), (5, 'capilla'), (0, 'jardin'), (2, 'trofeos')):
    g.ca_menu['slot'] = slot
    g.ca_menu['sel'] = CA.MOD_ORDER.index(mk)
    key(pygame.K_RETURN); run(8)
shot('C_menu')
assert w.casas['arena'] == {'4': 'salon', '1': 'dormitorio', '3': 'biblioteca', '5': 'capilla', '0': 'jardin', '2': 'trofeos'}, w.casas
key(pygame.K_ESCAPE); run(5)
assert not g.ca_menu
# dentro: la cama (despiertas aquí al morir)
bed = next(f for f in g.ca_furn if f[2] == D_BED)
ir(bed[0], bed[1] + 34, 60)
assert g.ca_prompt(g.px, g.py).startswith('[E] Dormir'), g.ca_prompt(g.px, g.py)
p.hp = 10
key(pygame.K_e); run(10)
assert p.hp == p.mhp and abs(p.st_grace[0] - p.x) < 40, (p.hp, p.st_grace)
# la capilla da un frasco más (una vez)
alt = next(f for f in g.ca_furn if f[2] == D_ALTAR)
ir(alt[0], alt[1] + 40, 60)
mf = p.mflasks
key(pygame.K_e); run(10)
assert p.mflasks == mf + 1 and w.casas['bless']
key(pygame.K_e); run(10)
assert p.mflasks == mf + 1
shot('C_capilla')
# la biblioteca (sin jefes vencidos: los estantes esperan)
sh = next(f for f in g.ca_furn if f[2] == D_SHELF)
ir(sh[0], sh[1] + 40, 30)
key(pygame.K_e); run(20)
assert g.vc_dlg and 'estantes' in g.vc_dlg['text'].lower()
# el jardín da un frasco si falta
hb = next(f for f in g.ca_furn if f[2] == D_HERBS)
ir(hb[0], hb[1] + 40, 30)
p.flasks = 0
key(pygame.K_e); run(10)
assert p.flasks == 1, p.flasks
# vista de la casa desde la calle
(cx, cy), (sx, sy) = CA.center()
ir(cx * 32, (sy + 3) * 32, 90)
shot('C_arena')
# --- se guarda
srv.world.story_save()
sv = historia_guardado.load()
assert CA.clean(sv.get('casas'))['arena'] == w.casas['arena'] and sv['casas']['bless'], sv.get('casas')
print('t_casa OK')
