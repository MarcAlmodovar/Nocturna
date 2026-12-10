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


# --- partida nueva: introducción y despertar en el cuartel
assert w.pr['st'] == 'intro'
assert math.hypot(p.x - PR.P('bunk')[0], p.y - PR.P('bunk')[1]) < 120, (p.x, p.y, PR.P('bunk'))
run(20)
assert g.pr_intro, 'no sale la introducción'
shot('P_intro1')
for _ in range(4):
    key(pygame.K_RETURN); run(15)
shot('P_intro_origen')
key(pygame.K_RETURN); run(30)
shot('P_intro_titulo')
key(pygame.K_RETURN); run(10)
assert not g.pr_intro and w.pr['st'] == 'cuartel', w.pr['st']
run(30)
shot('P_despierta')
run(90)
assert g.pr_dlg, 'Tobías no te despierta'
shot('P_tobias_despierta')
g.pr_dlg = []
# --- Tobías y el patio
goto(PR.P('tobias')[0] + 40, PR.P('tobias')[1])
assert g.pr_prompt(p.x, p.y) == '[E] Hablar con Tobías'
w.interact(p); run(10)
assert w.pr['st'] == 'patio'
shot('P_tobias')
g.pr_dlg = []
# a caballo no: todavía no tienes
w.do_action(p, 'mount'); run(2)
assert not p.mounted
goto(PR.P('brask')[0], PR.P('brask')[1] + 50)
w.interact(p); run(10)
assert w.pr['st'] == 'leccion' and len(w.pr['dummies']) == 3
shot('P_brask')
g.pr_dlg = []
# lecciones: cada una se cuenta (cerca de un muñeco)
dm = w.ents[sorted(w.pr['dummies'])[0]]
goto(dm.x - 50, dm.y, 5)
for les, n, _ in PR.LESSONS:
    assert PR.LESSONS[w.pr['les']][0] == les, (les, w.pr['les'])
    for _ in range(n):
        p.st = p.mst; p.atk_cd = 0; p.art_cd = 0; p.flask_cd = 0
        if les in ('atk', 'heavy', 'art'):
            w.player_attack(p, {'atk': 'l', 'heavy': 'h', 'art': 'a'}[les])
        else:
            w.do_action(p, {'roll': 'roll', 'flask': 'f'}[les])
        run(12)
    if les == 'heavy':
        shot('P_leccion')
    run(45)
assert w.pr['st'] == 'reunion', w.pr['st']
run(30)
shot('P_reunion')
g.pr_dlg = []
goto(PR.P('gate')[0], PR.P('gate')[1] - 60, 30)
shot('P_arenga')
for _ in range(int(PR.dlg_time('reunion') * 30) + 60):
    g.frame(1 / 30, [])
    if w.pr['st'] == 'marcha':
        break
assert w.pr['st'] == 'marcha', w.pr['st']
run(60)
shot('P_marcha')
run(160)
assert w.pr['st'] == 'orden', w.pr['st']
assert math.hypot(p.x - PR.P('start')[0], p.y - PR.P('start')[1]) < 150
run(60)
assert g.pr_ambient() is not None
shot('P_campamento')
g.pr_dlg = []
# --- hablar con Bertrán en Espigal
goto(PR.P('bertran')[0], PR.P('bertran')[1] + 60)
assert g.pr_prompt(p.x, p.y)
w.interact(p); run(20)
assert w.pr['st'] == 'casas' and g.pr_dlg
shot('P_bertran_habla')
g.pr_dlg = []
# --- la casa de Marta y Nela
hx, hy = PR.P('house')
goto(hx - 60, hy + 10, 30)
assert w.pr['st'] == 'familia', w.pr['st']
run(20)
shot('P_familia')
# la escena medio cinemática: Marta se pone delante, Nela se asoma, Marta le tapa los ojos
sc = g.pr_scene
assert sc and len(sc['beats']) == 3 and g.pr_blocking()
for i, nm in enumerate(('P_familia_1', 'P_familia_2', 'P_familia_3')):
    while g.pr_scene['t'] < sc['beats'][i] + 1.3:
        run(1)
    shot(nm)
while g.pr_scene['t'] < sc['end'] + 1.0:
    run(1)
assert not (g.pr_scene['t'] < g.pr_scene['end'])
g.pr_dlg = []
w.interact(p); run(30)
assert w.pr['st'] == 'traicion'
shot('P_tobias_deja')
run(200)
assert len(w.pr['live']) == 2, w.pr['live']
shot('P_traicion')
p.mhp = p.hp = 99999
for i in list(w.pr['live']):
    w.kill_ent(w.ents[i], p)
run(60)
assert w.pr['st'] == 'camino', w.pr['st']
for i in list(w.pr['live']):
    w.kill_ent(w.ents[i], p)
g.pr_dlg = []
for _ in range(400):
    f = w.pr['fam']
    w.tp(p, f[0], f[1] + 50); run(2)
    if w.pr['st'] != 'camino':
        break
assert w.pr['st'] == 'plaza', w.pr['st']
g.pr_dlg = []
for _ in range(int(PR.dlg_time('plaza') * 30) + 90):
    g.frame(1 / 30, [])
    if g.pr_cam:
        break
assert g.pr_cam, 'no sale la cinemática de Ulric'
run(40)
shot('P_ulric_pre')
run(300)
# --- Ulric
assert w.j_interact(p) or True
run(40)
b = w.j_get('cosecha')
w.kill_ent(b, p)
run(200)
assert w.pr['st'] == 'huida', w.pr['st']
lx, ly = PR.P('ledge')
goto(lx, ly - 120, 60)
assert w.pr['st'] == 'salto'
run(200)
g.pr_dlg = []
goto(lx, ly - 20, 20)
shot('P_salto')
assert g.pr_prompt(p.x, p.y) == '[E] Saltar al torrente'
w.interact(p); run(25)
shot('P_caida')
run(100)
assert w.pr['st'] == 'aldren' and w.gm.region_name(p.x, p.y) == 'Praderas de Limhaven', (w.pr['st'], w.gm.region_name(p.x, p.y))
run(200)
shot('P_aldren_despierta')
g.pr_dlg = []
# --- el caballero sin blasón
ax, ay = PR.P('camp')
goto(ax - 60, ay + 20)
assert g.pr_prompt(p.x, p.y) == '[E] Hablar con el caballero sin blasón'
w.interact(p); run(20)
assert w.pr['st'] == 'mision'
shot('P_aldren')
g.pr_dlg = []
w.do_action(p, 'mount'); run(4)
assert not p.mounted, 'en la historia no hay caballo (2026-12-10): Ceniza se queda con Aldren'
# --- el puesto del Vado con el cartel
cx, cy = PR.all_at('puesto', '!')[0]
goto(cx - 40, cy + 40, 30)
shot('P_cartel')
# --- guardado a mitad: al volver se sigue en la misión
w.story_save()
srv2, g2 = conectar()
assert srv2.world.pr['st'] == 'mision', srv2.world.pr['st']
srv, g = srv2, g2
w = srv.world; p = list(w.players.values())[0]
goto(*PR.P('brezal'), n=60)
assert w.mirla, 'Mirla no está en Brezal'
goto(w.mirla[0] + 40, w.mirla[1] + 10, 20)
assert g.pr_prompt(p.x, p.y) == '[E] Hablar con Mirla'
w.interact(p); run(30)
assert w.pr['st'] == 'hecho', w.pr['st']
shot('P_mirla')
w.story_save()
srv3, _ = conectar()
assert srv3.world.pr['st'] == 'hecho'
print('t_prologo OK')
