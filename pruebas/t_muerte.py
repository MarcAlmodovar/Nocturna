"""La pantalla de muerte de la historia (muerte.py): quién te mata, la frase, las runas, dónde despiertas y el contador guardado.
Guarda M_*.png en capturas."""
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

import muerte
import historia_guardado
from data import ENEMIES

run(30); g.cine = None; g.banners = []
w.time = 0
# un lobo te mata en las Praderas (primera muerte: la frase de la primera vez)
p.runes = 1234
e = w.spawn_enemy('lobo', p.x + 40, p.y, 1)
p.iframe = 0; p.hp = 1
w.hurt_player(p, 50, '', e)
run(3)
assert p.dead and g.md, g.md
assert g.md['name'] == ENEMIES['lobo']['n'] and g.md['lost'] == 1234 and g.md['n'] == 1, g.md
assert g.md['ep'] == muerte.FIRST, g.md['ep']
assert g.md['wake'], g.md
for tt, nm in ((40, 'M_1'), (110, 'M_2'), (260, 'M_3')):
    run(tt - (0 if nm == 'M_1' else 0))
    shot(nm)
run(400)
assert not p.dead and g.md is None, (p.dead, g.md)
# la segunda: habla el lobo
e = w.spawn_enemy('lobo', p.x + 40, p.y, 1)
p.iframe = 0; p.hp = 1
w.hurt_player(p, 50, '', e)
run(3)
assert g.md['n'] == 2 and g.md['ep'] == muerte.FOE['lobo'], g.md
assert g.md['lost'] == 0
run(200); shot('M_4')
run(400)
# un enemigo sin frase: habla la región
e = w.spawn_enemy('limo', p.x + 40, p.y, 1)
p.iframe = 0; p.hp = 1
w.hurt_player(p, 50, '', e)
run(3)
reg = __import__('mundo').REGIONS[w.gm.region_at(p.x, p.y)][0]
assert g.md['ep'] in muerte.REGION[reg], (g.md['ep'], reg)
run(400)
# el contador se guarda
w.story_save()
sv = historia_guardado.load()
assert sv['players'][p.name]['st_deaths'] == 3, sv['players'][p.name].get('st_deaths')
print('t_muerte OK')
