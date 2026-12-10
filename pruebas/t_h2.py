"""H2 (personaje): personaje creado con origen y aspecto, gracias que se encienden, subir atributos, viaje rápido,
ranuras de guardado. Guarda H2_*.png en capturas."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import mundo, heroe, personaje as pj
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 3
hg.delete(SLOT)
look = heroe.random_look(__import__('random').Random(7))
SC = {'origin': 'mercenario', 'name': 'Brunilda', 'look': look, 'memento': 'afilar'}
hg.new_slot(SLOT, pj.clean_sc(SC))
assert hg.list_slots()[SLOT - 1]['name'] == 'Brunilda'


def conectar():
    srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
    conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
    for _ in range(10): srv.update(0.02)
    msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
    g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
    return srv, g


srv, g = conectar()
w = srv.world; p = list(w.players.values())[0]


def run(n):
    for _ in range(n):
        g.frame(1 / 30, [])


run(40); g.cine = None; g.banners = []
assert p.name == 'Brunilda' and p.char == 'berserker', (p.name, p.char)
assert p.lvl == pj.level_of(pj.ORIGINS['mercenario']['attrs']) == 8, p.lvl
wp = p.weapons[0]
print('arma inicial', wp['n'], wp['c'], wp.get('up'))
assert wp['c'] == 'h_hacha_sinbandera' and wp.get('up') == 1
assert g.st_looks.get(p.id), 'el cliente no recibe el aspecto'
mhp0 = p.mhp
run(2); pygame.image.save(screen, f'{OUT}/H2_juego.png')
# gracia inicial descubierta
print('gracias encendidas', sorted(p.st_graces))
P = mundo.plan()
g0 = min(range(len(P.graces)), key=lambda i: math.hypot(P.graces[i][0] - p.x, P.graces[i][1] - p.y))
w.tp(p, P.graces[g0][0], P.graces[g0][1] + 40); run(40)
assert g0 in p.st_graces
# otra gracia descubierta para viajar
g1 = P.grace_names.index('Castillo Gris')
w.tp(p, P.graces[g1][0], P.graces[g1][1] + 40); run(40)
assert g1 in p.st_graces
w.tp(p, P.graces[g0][0], P.graces[g0][1] + 40); run(5)
g.banners = []
# descansar: abre el menú de la historia
p.runes = 5000
w.interact(p); run(8)
assert g.grace_menu and g.st_g['tab'] == 'menu'
pygame.image.save(screen, f'{OUT}/H2_gracia.png')
# (mundo lineal, paso 3) en la gracia ya no se sube de nivel: se sube con Ébano, en Brezal
from client_story import GRACE_OPTS
assert 'lvl' not in [a for _, a in GRACE_OPTS] and 'brezal' in [a for _, a in GRACE_OPTS]
w.story_lvlup(p, {'vig': 1}); assert p.lvl == 8          # lejos de Ébano, el servidor no deja
g.story_grace_do('exit'); run(2)
import ebano as EB
ex_, ey_ = EB.pos_px()
w.tp(p, ex_, ey_ + 40); run(4)
g.eb_open(); run(2)
assert g.grace_menu and g.st_g['tab'] == 'lvl' and g.st_g['who'] == 'ebano'
for _ in range(3): g.story_grace_do(('+', 'vig'))
g.story_grace_do(('+', 'fue'))
run(14); pygame.image.save(screen, f'{OUT}/H2_nivel.png')
ru0 = p.runes
cost = sum(pj.level_cost(8 + i) for i in range(4))
g.story_grace_do('ok'); run(6)
print('nivel', p.lvl, 'runas', ru0, '->', p.runes, 'coste', cost, 'vida', round(mhp0), '->', round(p.mhp))
assert p.lvl == 12 and p.runes == ru0 - cost and p.sc['attrs']['vig'] == 17 and p.mhp > mhp0
# demasiados puntos sin runas: el servidor no deja
w.story_lvlup(p, {'vig': 50}); assert p.lvl == 12
g.story_grace_do('back'); run(2)
assert not g.grace_menu                                    # con Ébano, «volver» cierra del todo
w.tp(p, P.graces[g0][0], P.graces[g0][1] + 40); run(5)
w.interact(p); run(8)
assert g.grace_menu and g.st_g['tab'] == 'menu'
g.story_grace_do('travel'); run(14)
pygame.image.save(screen, f'{OUT}/H2_viaje.png')
lst = g.story_grace_list(); assert g1 in lst, lst
g.story_grace_do(('go', g1)); run(45)
print('viaje a', P.grace_names[g1], 'distancia', round(math.hypot(p.x - P.graces[g1][0], p.y - P.graces[g1][1])))
assert math.hypot(p.x - P.graces[g1][0], p.y - P.graces[g1][1]) < 200
assert not g.grace_menu
# viajar a una no descubierta: no
far = P.grace_names.index('Solmeria')
w.story_travel(p, far); run(2)
assert math.hypot(p.x - P.graces[g1][0], p.y - P.graces[g1][1]) < 200
# armadura: la del origen puesta, voltereta según la carga
import armaduras as ar
print('armadura', {k: v and v['n'] for k, v in p.armor.items()}, 'carga', ar.load(p.armor), '/', ar.capacity(p.sc['attrs']['agu']), p.st_roll)
assert all(p.armor[sl] and p.armor[sl]['set'] == 'mercenario' for sl in ar.SLOTS)
assert g.st_looks[p.id][2].get('torso') == 'mercenario'
dr0 = p.stats['dr']
w.story_equip(p, 'unequip', 'torso'); run(4)
assert p.armor['torso'] is None and len(p.arm_bag) == 1 and p.stats['dr'] < dr0
w.story_equip(p, 'equip', 0); run(4)
assert p.armor['torso'] and not p.arm_bag
# comprar la armadura del Bastión (pesada) en su pueblo
P_ = mundo.PLACE_BY_KEY['bastion_norte']
m = min(w.merchants, key=lambda m: (m['x'] - P_['x'] * 32) ** 2 + (m['y'] - P_['y'] * 32) ** 2)
print('mercader del Bastión vende', [st['it']['n'] for st in m['stock'][:4]])
assert m['stock'][0]['it']['set'] == 'bastion'
w.tp(p, *w.free_spot_near(m['x'], m['y'] + 60, 16, 80)); run(30)
p.runes = 99999
for i in range(4):
    w.shop_action(p, ['buy', m['id'], i])
run(6)
assert len(p.arm_bag) == 4, len(p.arm_bag)
assert len(g.st_cards) >= 1
g.shop = None; run(2)
pygame.image.save(screen, f'{OUT}/H2_fichas.png')
for _ in range(4):
    w.story_equip(p, 'equip', next(i for i, it in enumerate(p.arm_bag) if it['set'] == 'bastion'))
run(4)
print('con el Bastión: carga', ar.load(p.armor), 'voltereta', p.st_roll, 'reducción', round(p.stats['dr'], 3))
assert p.st_roll == ar.roll_class(p.armor, p.sc['attrs']['agu']) and ar.load(p.armor) == 24 and p.stats['dr'] > dr0
assert g.st_looks[p.id][2].get('cabeza') == 'bastion'
g.show_inv = True; run(14); pygame.image.save(screen, f'{OUT}/H2_inventario.png'); g.show_inv = False
g.banners = []; run(20); pygame.image.save(screen, f'{OUT}/H2_bastion.png')
# objeto en el suelo: brillo blanco (no se ve qué es)
lid = w.add_loot(p.x + 40, p.y, ar.make_piece('forja', 'cabeza'))
run(4); pygame.image.save(screen, f'{OUT}/H2_suelo.png')
# morir: mancha de runas que se guarda
p.runes = 777
w.kill_player(p) if hasattr(w, 'kill_player') else None
run(3)
manchas = [l for l in w.loot.values() if l['k'] == 's' and l['owner'] == p.id]
print('mancha', manchas and manchas[0]['amount'])
assert manchas and manchas[0]['amount'] == 777 and p.runes == 0
w.revive_player(p, 1.0, True); run(3)
# guardar y volver a cargar la ranura
srv.close()
info = hg.list_slots()[SLOT - 1]
print('ranura', info['name'], info['origin'], 'nivel', info['lvl'], info['place'])
assert info['lvl'] == 12
srv2, g2 = conectar()
p2 = list(srv2.world.players.values())[0]
print('restaurado', p2.name, p2.lvl, p2.sc['attrs']['vig'], sorted(p2.st_graces))
assert p2.lvl == 12 and p2.sc['attrs']['vig'] == 17 and g1 in p2.st_graces and p2.weapons[0].get('up') == 1
assert p2.armor['cabeza'] and p2.armor['cabeza']['set'] == 'bastion' and len(p2.arm_bag) == 4
m2 = [l for l in srv2.world.loot.values() if l['k'] == 's' and l['owner'] == p2.id]
assert m2 and m2[0]['amount'] == 777, 'la mancha de runas no se guarda'
srv2.close()
hg.delete(SLOT)
print('ok')
