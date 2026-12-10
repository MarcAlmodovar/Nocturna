"""Mundo lineal, paso 3 (2026-12-10): Ébano, la Dama de Cera, en su casa de Brezal (ebano.py). Se sube de nivel solo con
ella; habla según la historia; tiene cara; y desde cualquier gracia se vuelve a Brezal."""
import os, sys, math
from collections import deque
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo, planos, caras
import historia_guardado as hg
import ebano as EB
from data import TILE
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 23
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


P = mundo.plan()
ex, ey = EB.pos_px()
# 1) su casa está en el plano de Brezal y se llega andando desde la gracia de la plaza
rows = planos.PLANOS['brezal']
x0, y0, x1, y1 = EB.HOUSE
assert rows[y0][x0] == '#' and rows[y1][x1] == '#' and rows[EB.DOOR[1]][EB.DOOR[0]] == '.' and rows[EB.AT[1]][EB.AT[0]] == '.'
gb = P.graces[P.grace_names.index('Brezal')]
for _ in range(60):
    mundo.prefetch(int(ex // TILE), int(ey // TILE), 1)
s0, goal = (int(gb[0] // TILE), int(gb[1] // TILE)), (int(ex // TILE), int(ey // TILE))
seen, q = {s0}, deque([s0])
while q:
    c = q.popleft()
    if c == goal:
        break
    for n in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)):
        if n not in seen and abs(n[0] - s0[0]) < 60 and abs(n[1] - s0[1]) < 60 and not w.gm.is_solid(*n):
            seen.add(n)
            q.append(n)
assert goal in seen, 'no se llega a la casa de las velas'
# 2) está ahí, habla y ofrece cantar; tiene cara (velo y máscara de cera)
assert caras.cara('ebano') and caras.cara('ebano')[1].get('veil')
w.tp(p, gb[0], gb[1] + 40); run(3)             # pasa por la plaza: se enciende la gracia de Brezal
w.tp(p, ex, ey + 50); run(3, 'ebano_casa.png')
n = cl.eb_npc()
assert n and math.hypot(n['x'] - ex, n['y'] - ey) < 40
assert cl.vc_talk()
d = cl.vc_dlg
print('Ébano:', d['text'])
assert d['n']['k'] == 'ebano' and d['opt'] == ('ebano',)
assert d['text'] == EB.VECINO['lines'][0]
run(1.5, 'ebano_habla.png')
# 3) [1] «Canta para mí»: el panel de subir de nivel con su cara; sube de nivel
p.runes = 5000
lv0 = p.lvl
cl.ca_choose(d['opt']); run(1)
assert cl.grace_menu and cl.st_g['tab'] == 'lvl' and cl.st_g['who'] == 'ebano' and cl.st_g['line'] in EB.SING
for _ in range(2):
    cl.story_grace_do(('+', 'vig'))
run(1, 'ebano_canta.png')
cl.story_grace_do('ok'); run(3)
print('nivel', lv0, '->', p.lvl)
assert p.lvl == lv0 + 2 and cl.st_g['line'] in EB.DONE
cl.story_grace_do('back'); run(1)
assert not cl.grace_menu
# 4) en una gracia que no es de Brezal no se sube de nivel; desde ahí se vuelve a Brezal
gc = P.grace_names.index('Encrucijada del Heraldo')
w.tp(p, P.graces[gc][0], P.graces[gc][1] + 40); run(30)
assert gc in p.st_graces
w.story_lvlup(p, {'vig': 1}); assert p.lvl == lv0 + 2
w.interact(p); run(6)
assert cl.grace_menu and cl.st_g['tab'] == 'menu'
cl.story_grace_do('brezal'); run(40)
print('vuelta a Brezal', round(math.hypot(p.x - gb[0], p.y - gb[1])))
assert math.hypot(p.x - gb[0], p.y - gb[1]) < 200 and not cl.grace_menu
# 5) lo que dice cambia con la historia (Acto II: Odo; y sabe lo de los niños de la cera)
w.a2 = 'palafitos'; run(1)
assert cl.mol_lines(n) == EB.VECINO['by']['palafitos']
w.a2 = 'nada'; run(1)
# 6) la ayuda ya no manda a subir de nivel en las gracias
import prologo as PR
assert not any('nivel en un Lugar de Gracia' in t for _, _, t in PR.HINTS)
print('t_ebano OK')
