"""La casa del jugador (casas.py): comprar el terreno de Brezal y el solar del Puerto, encargar módulos, usar los muebles y que se guarde.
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


# --- Brezal: Remedios vende el terreno
rem = vecino('remedios')
ir(rem['x'] + 30, rem['y'] + 30)
rem = vecino('remedios')
w.tp(p, rem['x'] + 30, rem['y'] + 20); run(10)
key(pygame.K_e); run(5)
assert g.vc_dlg and g.vc_dlg.get('opt') and g.vc_dlg['opt'][0] == 'buy', g.vc_dlg
shot('C_remedios')
key(pygame.K_1); run(20)
assert w.casas['brezal'] and g.ca_state and g.ca_state['brezal'], 'no se ha comprado'
assert p.runes == 30000 - CA.PLOTS['brezal']['price'], p.runes
ox, oy = CA.origin('brezal')
cx, cy = ox + CA.CASITA_AT[0], oy + CA.CASITA_AT[1]
assert w.gm.tile(cx, cy) == T_WALL and g.gm.tile(cx, cy) == T_WALL, 'la casita no está en el mapa'
assert w.gm.tile(cx + 3, cy) == T_FLOOR, 'la puerta'
bed = next(f for f in g.ca_furn if f[2] == D_BED)
ir(bed[0], bed[1] + 34, 60)
assert g.ca_prompt(g.px, g.py).startswith('[E] Dormir'), g.ca_prompt(g.px, g.py)
p.hp = 10
key(pygame.K_e); run(10)
assert p.hp == p.mhp and abs(p.st_grace[0] - p.x) < 40, (p.hp, p.st_grace)
ir(bed[0] - 40, bed[1] + 200, 60)
shot('C_casita')
# --- el Puerto: Ordóñez vende el solar, Ilduara construye
ordz = vecino('ordonez')
ir(ordz['x'] + 30, ordz['y'] + 30)
ordz = vecino('ordonez')
w.tp(p, ordz['x'] + 30, ordz['y'] + 20); run(10)
key(pygame.K_e); run(5)
assert g.vc_dlg['opt'][0] == 'buy'
key(pygame.K_1); run(20)
assert w.casas['puerto'] == {}, w.casas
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
assert w.casas['puerto'] == {'4': 'salon', '1': 'dormitorio', '3': 'biblioteca', '5': 'capilla', '0': 'jardin', '2': 'trofeos'}, w.casas
key(pygame.K_ESCAPE); run(5)
assert not g.ca_menu
# dentro: la capilla da un frasco más (una vez)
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
# vista de la casa grande desde la calle
ox, oy = CA.origin('puerto')
ir((ox + 19) * 32, (oy + 19) * 32, 90)
shot('C_puerto')
# --- se guarda
srv.world.story_save()
sv = historia_guardado.load()
assert CA.clean(sv.get('casas'))['puerto'] == w.casas['puerto'] and sv['casas']['brezal'], sv.get('casas')
print('t_casa OK')
