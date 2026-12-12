"""Mundo lineal, paso 2 (2026-12-10): las cancelas de los pasos (atajos.py). La del Espinazo está cerrada hasta que el
Hermano Odo te da su llave (Acto II, 'palafitos'); la de las Puertas de la Necrópolis, hasta que cae Osric (II-d). Se miran
y se abren con [E], la apertura se guarda y el cliente la ve. Y las gracias del mundo lineal: pocas y con nombre."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo, zonas
import historia_guardado as hg
import atajos as AT
import llama as LL
import misiones as MS
from data import TILE
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 22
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
        p.hp = max(p.hp, p.mhp)
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


def solid(gm, k):
    return [gm.is_solid(x, y) for (x, y) in AT.tiles(k)]


def ante(k):
    """Un píxel delante de la cancela k, del lado de donde se llega."""
    x, y = AT.center(k)
    return (x, y + 40) if 'row' in AT.GATES[k] else (x - 40, y)


# 1) las gracias del mundo lineal: ninguna «Camino de A a B», y las nuevas con su nombre, dentro de su zona
P = mundo.plan()
assert not [n for n in P.grace_names if n.startswith('Camino de ')]
for n, z in (('Hoguera de Aldren', 'limhaven'), ('Farol del Espinazo', 'cienaga'), ('Banco de los Dolientes', 'necropolis')):
    g = P.graces[P.grace_names.index(n)]
    assert zonas.zone_at(g[0] / TILE, g[1] / TILE) == z, n
# (las de los actos I y II; las de la mitad este del anillo, mapa nuevo 2026-12-11, irán con su acto)
ACT12 = ('limhaven', 'umbrio', 'cienaga', 'necropolis', 'paso:espinazo', 'paso:puertas_necropolis')
inz = [n for g, n in zip(P.graces, P.grace_names) if g[1] < mundo.WORLD * TILE and zonas.zone_at(g[0] / TILE, g[1] / TILE) in ACT12]
print('gracias en las zonas:', len(inz), inz)
assert len(inz) <= 18             # (+ las de dentro de la Catedral grande, 2026-12-11, y las tres de la Ciudad hundida, II-g)
# 2) al empezar, todas las cancelas cerradas (servidor y cliente)
assert w.at_open == set()
for k in AT.GATES:
    assert AT.tiles(k) and all(solid(w.gm, k)), k
x, y = ante('espinazo')
w.tp(p, x, y); run(1.5, 'atajo_espinazo_cerrado.png')
assert all(solid(cl.gm, 'espinazo'))
assert cl.at_prompt(p.x, p.y) == '[E] Mirar la cancela', cl.at_prompt(p.x, p.y)
# 3) sin la llave de Odo, [E] solo la mira
w.interact(p); run(0.5)
assert 'espinazo' not in w.at_open
assert cl.vc_dlg and cl.vc_dlg['n']['name'] == 'La cancela del Espinazo', cl.vc_dlg
# 4) Odo te da la llave al aceptar ir a los Palafitos: ya se abre
assert any('llave de la cancela del Espinazo' in t for _, t in LL.ACEPTA_ODO)
w.a2 = 'palafitos'; run(0.5)
assert cl.at_prompt(p.x, p.y) == '[E] Abrir la cancela'
w.interact(p); run(1.0, 'atajo_espinazo_abierto.png')
assert w.at_open == {'espinazo'}
BASE = mundo.BigMap()          # sin capas: lo que había debajo (algún árbol, que se tala)
assert solid(w.gm, 'espinazo') == solid(BASE, 'espinazo') == solid(cl.gm, 'espinazo')
assert sum(solid(BASE, 'espinazo')) < len(AT.tiles('espinazo')) // 2
assert cl.at_prompt(p.x, p.y) is None
# el Diario lo cuenta
q = next(q for q in MS.QUESTS if q['k'] == 'garza')
assert any('cancela del Espinazo' in t for c, t in q['entries'] if c == 'a2>=palafitos')
# 5) la de la Necrópolis sigue cerrada hasta que caiga Osric
x, y = ante('necropolis')
w.tp(p, x, y); run(1.5, 'atajo_necropolis.png')
assert cl.at_prompt(p.x, p.y) == '[E] Mirar la cancela'
w.interact(p); run(0.3)
assert 'necropolis' not in w.at_open and all(solid(w.gm, 'necropolis'))
w.j_done.add('osric')
w.interact(p); run(0.5)
assert 'necropolis' in w.at_open and solid(w.gm, 'necropolis') == solid(BASE, 'necropolis')
w.j_done.discard('osric')
# 7) (paso 2 del mapa nuevo) los atajos de un solo lado (side 'n'): desde fuera solo se miran, atrancados; desde dentro
# se abren sin pedir nada, y abiertos se pasan por los dos lados
for k in ('trocha_lobos', 'senda_raices', 'coro'):
    g = AT.GATES[k]
    assert g['side'] == 'n' and not g.get('need') and g.get('back')
    x, y = AT.center(k)
    w.tp(p, x, y + 40); run(0.8)
    assert cl.at_prompt(p.x, p.y) == '[E] Mirar ' + g['what'], cl.at_prompt(p.x, p.y)
    w.interact(p); run(0.4)
    assert k not in w.at_open and all(solid(w.gm, k)), k
    assert cl.vc_dlg and cl.vc_dlg['text'] == g['back'][1], cl.vc_dlg
    w.tp(p, x, y - 40); run(0.8, f'atajo_{k}.png')
    assert cl.at_prompt(p.x, p.y) == '[E] Abrir ' + g['what'], cl.at_prompt(p.x, p.y)
    w.interact(p); run(0.5)
    assert k in w.at_open and solid(w.gm, k) == solid(BASE, k) and solid(cl.gm, k) == solid(BASE, k), k
    assert cl.at_prompt(p.x, p.y) is None
    w.at_open.discard(k); w.at_apply()
# 6) se guarda: al volver a cargar, la del Espinazo sigue abierta
w.at_open = {'espinazo'}; w.at_apply()
w.story_save()
assert hg.load().get('atajos') == ['espinazo'], hg.load().get('atajos')
srv2 = Server('t', lan=False, story=SLOT)
assert srv2.world.at_open == {'espinazo'}
assert solid(srv2.world.gm, 'espinazo') == solid(BASE, 'espinazo') and all(solid(srv2.world.gm, 'necropolis'))
print('t_atajos OK')
