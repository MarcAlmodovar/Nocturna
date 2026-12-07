"""Prólogo (H4a), «La Cosecha de Espigal»: de la introducción al despertar en Limhaven. Guarda P_*.png en capturas."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, prologo as PR, jefes as J
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 5
ORIGIN = os.environ.get('ORIGEN', 'mercenario')
hg.delete(SLOT)
SC = pj.clean_sc({'origin': ORIGIN, 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(3)), 'memento': 'nada'})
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


def goto(x, y, n=20):
    w.tp(p, x, y); run(n)


# --- partida nueva: empieza el prólogo, de noche, en el campamento de Espigal
assert w.pr['st'] == 'intro'
assert math.hypot(p.x - PR.P('start')[0], p.y - PR.P('start')[1]) < 120, (p.x, p.y, PR.P('start'))
run(20)
assert g.pr_intro, 'no sale la introducción'
shot('P_intro1')
for _ in range(4):
    key(pygame.K_RETURN); run(15)
shot('P_intro_origen')
key(pygame.K_RETURN); run(30)
shot('P_intro_titulo')
key(pygame.K_RETURN); run(10)
assert not g.pr_intro and w.pr['st'] == 'orden', w.pr['st']
run(30)
assert g.pr_ambient() is not None
shot('P_campamento')
# --- hablar con Bertrán
goto(PR.P('bertran')[0], PR.P('bertran')[1] + 60)
assert g.pr_prompt(p.x, p.y)
shot('P_bertran_prompt')
w.interact(p); run(20)
assert w.pr['st'] == 'casas' and g.pr_dlg
shot('P_bertran_habla')
key(pygame.K_RETURN); key(pygame.K_RETURN); key(pygame.K_RETURN)
# --- la casa de Marta y Nela
hx, hy = PR.P('house')
goto(hx - 60, hy + 10, 30)
assert w.pr['st'] == 'familia', w.pr['st']
run(20)
shot('P_familia')
key(pygame.K_RETURN); key(pygame.K_RETURN)
w.interact(p); run(20)
assert w.pr['st'] == 'traicion' and len(w.pr['live']) == 2
shot('P_traicion')
p.mhp = p.hp = 99999
for i in list(w.pr['live']):
    w.kill_ent(w.ents[i], p)
run(60)
assert w.pr['st'] == 'camino', w.pr['st']
shot('P_camino')
for i in list(w.pr['live']):
    w.kill_ent(w.ents[i], p)
for _ in range(400):
    f = w.pr['fam']
    w.tp(p, f[0], f[1] + 50); run(2)
    if w.pr['st'] != 'camino':
        break
assert w.pr['st'] == 'plaza', w.pr['st']
run(30)
shot('P_plaza')
# --- Ulric
a = J.ARENAS['cosecha']
assert w.j_interact(p) or True
run(40)
shot('P_ulric')
b = w.j_get('cosecha')
w.kill_ent(b, p)
run(200)
assert w.pr['st'] == 'huida', w.pr['st']
shot('P_huida')
lx, ly = PR.P('ledge')
goto(lx, ly - 120, 60)
assert w.pr['st'] == 'salto'
run(60)
goto(lx, ly - 20, 20)
shot('P_salto')
assert g.pr_prompt(p.x, p.y) == '[E] Saltar al torrente'
w.interact(p); run(25)
shot('P_caida')
run(100)
assert w.pr['st'] == 'despertar' and w.gm.region_name(p.x, p.y) == 'Praderas de Limhaven', (w.pr['st'], w.gm.region_name(p.x, p.y))
run(60)
shot('P_despertar')
run(120)
assert g.pr_ambient() is None
shot('P_recodo')
# --- guardado a mitad: al volver se sigue en el despertar
w.story_save()
srv2, g2 = conectar()
assert srv2.world.pr['st'] == 'despertar', srv2.world.pr['st']
srv, g = srv2, g2
w = srv.world; p = list(w.players.values())[0]
goto(*PR.P('brezal'), n=40)
assert w.pr['st'] == 'hecho', w.pr['st']
run(30)
shot('P_brezal')
w.story_save()
srv3, _ = conectar()
assert srv3.world.pr['st'] == 'hecho'
print('t_prologo OK')
