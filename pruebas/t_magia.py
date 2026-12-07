"""Magia de la historia: catalizadores, hechizos y PM, frasco azul, memorizar y repartir frascos en la gracia, objetos con
historia repartidos por el mundo, Mirla y las almas de los jefes, armas de alma con los ataques del jefe.
Guarda M_*.png en capturas."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, magia as M, mundo, jefes as J
import historia_guardado as hg
from data import ENEMIES, make_unique
from server_magia import make_catalyst
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 3
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'hechicero', 'name': 'Ilsa', 'look': heroe.random_look(__import__('random').Random(5)), 'memento': 'nada'})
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


run(30); g.cine = None; g.banners = []
# --- equipo inicial del hechicero
assert p.weapons[0]['c'] == 'm_baston_aprendiz', p.weapons[0]
assert p.spells == ['saeta'] and p.att == ['saeta'] and p.fl_blue == 1 and p.bflasks == 1
assert g.me['mfp'] == M.max_fp(pj.ORIGINS['hechicero']['attrs']['men'])
# --- lanzar: gasta PM, sale la saeta
from data import TILE
x0_, y0_ = p.x, p.y
run(20)
ok_ = False
for rr in range(0, 1600, 64):          # un sitio despejado a la derecha (que la saeta no choque con un árbol o una pared)
    for dx0, dy0 in ((0, rr), (0, -rr), (rr, 0), (-rr, 0), (rr, rr), (-rr, -rr), (rr, -rr), (-rr, rr)):
        if not any(w.gm.is_solid(int((x0_ + dx0 + dx) // TILE), int((y0_ + dy0 + oy) // TILE)) for dx in range(-40, 260, 8) for oy in (-20, 0, 20)):
            w.tp(p, x0_ + dx0, y0_ + dy0)
            ok_ = True
            break
    if ok_:
        break
assert ok_
run(4)
e = w.spawn_enemy(list(ENEMIES)[0], p.x + 160, p.y, 1); e.hp = e.mhp = 5000; e.spd = 0; e.cd = 9999; e.active = True; p.mhp = p.hp = 99999
run(2)
for q in list(w.ents.values()):
    if q is not e and q.team == 'e':
        q.alive = False          # que no se cruce nadie entre la saeta y el blanco
run(2)
e.x, e.y = p.x + 160, p.y
fp0 = p.fp
p.aim = 0; p.ax, p.ay = e.x, e.y
w.player_attack(p, 'l'); run(3)
assert p.fp == fp0 - M.SPELLS['saeta']['fp'], (fp0, p.fp)
shot('M_saeta')
run(20)
assert e.hp < e.mhp, 'la saeta no hace daño'
# sin PM no sale; el frasco azul los devuelve (tecla B)
p.fp = 2; p.atk_cd = 0
w.player_attack(p, 'l'); run(2)
assert p.fp == 2
key(pygame.K_b); run(4)
assert p.fp > 2 and p.bflasks == 0, (p.fp, p.bflasks)
shot('M_hud')
# --- todos los hechizos con su catalizador
p.sc['attrs'].update(int=40, fe=40, men=40, fue=20); p.stats = w.calc_stats(p)
_gp = pygame.mouse.get_pos
pygame.mouse.get_pos = lambda: (W // 2 + 150, H // 2 - 20)     # apuntar al enemigo (el ratón de prueba no se mueve)
for k_, sp in M.SPELLS.items():
    p.weapons[0] = make_catalyst('m_baston_lentes' if sp['school'] == 'h' else 'm_sello_guardia'); p.slot = 0
    p.spells = list(M.SPELLS); p.att = [k_]; p.spi = 0
    p.fp = p.mfp; p.atk_cd = 0; p.st = p.mst
    e.x, e.y = p.x + 150, p.y; p.ax, p.ay = e.x, e.y
    n0 = len(w.events)
    w.player_attack(p, 'l')
    assert p.fp == p.mfp - sp['fp'], (k_, p.fp, p.mfp, p.pev[-2:])
    assert any(v[0] == 'mgfx' and v[1] == 'cast' for v in w.events[n0:]), k_
    run(4 if k_ not in ('dagas_heraldo', 'juicio', 'diezmo') else 16)
    shot(f'M_hechizo_{k_}')
    run(45)
pygame.mouse.get_pos = _gp
# un milagro con un bastón no sale
p.weapons[0] = make_catalyst('m_baston_lentes'); p.att = ['curar']; p.fp = p.mfp; p.atk_cd = 0
w.player_attack(p, 'l')
assert p.fp == p.mfp
# --- armas de alma: los ataques del jefe
for cat in ('u_hoces', 'u_martillo_heraldo'):
    p.weapons[0] = make_unique(w.rnd, cat, 0.55); p.slot = 0
    for i, wh in enumerate(('l', 'l', 'l', 'h', 'a')):
        p.atk_cd = 0; p.art_cd = 0; p.st = p.mst; p.aim = 0
        e.x, e.y = p.x + 80, p.y
        w.player_attack(p, wh)
        run(8)
        shot(f'M_{cat}_{i}_{wh}')
        run(14)
# --- Brezal: objetos con historia y Mirla
b = mundo.PLACE_BY_KEY['brezal']
w.tp(p, b['x'] * 32 + 16, b['y'] * 32 + 100); run(60)
assert w.mirla is not None
live = dict(w.mg_live)
assert 'brezal_altar' in live, live
p.spells = ['saeta']; p.att = ['saeta']
w.pickup(p, live['brezal_altar']); run(4)
assert 'curar' in p.spells and 'brezal_altar' in w.mg_picked
shot('M_ficha_hechizo')
# Mirla con dos almas
w.mg_give_soul(p, 'ulric'); w.mg_give_soul(p, 'gaspar'); run(3)
w.tp(p, w.mirla[0], w.mirla[1] + 50); run(10)
assert g.mg_prompt(p.x, p.y), 'no sale el aviso de Mirla'
shot('M_mirla_npc')
w.interact(p); run(3)
assert g.mg_mirla, 'no se abre Mirla'
run(10); shot('M_mirla_menu')
key(pygame.K_DOWN); key(pygame.K_RIGHT); run(3); shot('M_mirla_menu2')
key(pygame.K_LEFT); key(pygame.K_RETURN); key(pygame.K_RETURN); run(6)
assert 'gaspar' not in p.souls and any(x and x['c'] == 'u_martillo_heraldo' for x in p.weapons + p.w_bag), (p.souls, p.weapons)
shot('M_mirla_hecho')
key(pygame.K_ESCAPE); run(3)
assert not g.mg_mirla
# --- gracia: memorizar y repartir frascos
gi = min(range(len(w.gm.graces)), key=lambda i: math.hypot(w.gm.graces[i][0] - p.x, w.gm.graces[i][1] - p.y))
gx, gy = w.gm.graces[gi]
w.tp(p, gx, gy + 40); run(10)
w.interact(p); run(5)
assert g.grace_menu
shot('M_gracia_menu')
g.story_grace_do('mem'); run(3); shot('M_gracia_memorizar')
g.story_grace_do(('att', 'saeta')); run(4)
assert 'saeta' not in p.att, p.att
g.story_grace_do(('att', 'saeta')); run(4)
g.story_grace_do('back'); g.story_grace_do('fl'); run(3)
g.story_grace_do(('blue', 1)); shot('M_gracia_frascos')
g.story_grace_do('fl_ok'); run(4)
assert p.fl_blue == 2 and p.bflasks == 2 and p.flasks == p.mflasks - 2, (p.fl_blue, p.bflasks, p.flasks, p.mflasks)
g.grace_menu = False
# --- inventario con la bolsa de armas
p.w_bag.append(make_catalyst('m_sello_peregrino')); run(3)
g.show_inv = True; run(8); shot('M_inventario')
g.show_inv = False
# --- guardado
w.story_save(); srv2, g2 = conectar(); p2 = list(srv2.world.players.values())[0]
assert set(p2.spells) == set(p.spells) and p2.fl_blue == 2 and 'brezal_altar' in srv2.world.mg_picked, (p2.spells, p2.fl_blue)
print('t_magia OK')
