"""H4c: el Castillo Gris y el diezmo de Brezal (castillo.py): la noche del diezmo, Brezal, el rastrillo, la guarnición, el carcelero, la celda, el atajo y la vuelta.
Guarda G_*.png en capturas."""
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
SLOT = 6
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
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)])
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYUP, key=k, mod=0, unicode='', scancode=0)])


import collections
import castillo as CG
import jefes as J
from data import TILE

run(30); g.cine = None; g.banners = []
p.mhp = p.hp = 99999


def vecino(k):
    return next(n for n in g.vc_all() if n['k'] == k)


def ir(x, y, n=25):
    w.tp(p, x, y); run(n)


# --- el castillo: la gracia de la encrucijada, el rastrillo bajado y Gaspar delante
gi = mundo.plan().grace_names.index('Encrucijada del Heraldo')
gx, gy = mundo.plan().graces[gi]
ir(gx, gy + 30, 40)
shot('G_encrucijada')
R = CG.px('R')
ir(R[1][0], R[1][1] + 40, 30)
assert 'rastrillo' in (g.cg_prompt(p.x, p.y) or ''), g.cg_prompt(p.x, p.y)
w.interact(p); run(5)
assert g.vc_dlg and 'Gaspar' in g.vc_dlg['text'], g.vc_dlg
shot('G_rastrillo')
g.vc_dlg = None
# el rastrillo no deja pasar
solid = lambda pt: w.gm.is_solid(int(pt[0] // TILE), int(pt[1] // TILE))
assert all(solid(q) for q in R), 'el rastrillo no es macizo'
# --- todavía no ha pasado nada: los niños están en Brezal, la celda vacía
assert g.cg_stage() == 'antes'
assert any(n['k'] == 'nico' for n in g.vc_all()) and not any(n['k'] == 'nico_celda' for n in g.vc_all())
# --- se vence a la Bestia y se descansa: esa noche baja la Guardia
w.j_done.add('bestia')
w.story_rest(p, (gx, gy)); run(10)
assert w.cg == 'diezmo' and g.cg_stage() == 'diezmo', w.cg
assert not any(n['k'] in ('nico', 'liebre') for n in g.vc_all()), 'los niños siguen en Brezal'
shot('G_noche')
# ...y el rastrillo se sube cuando cae Gaspar
w.j_done.add('gaspar'); run(20)
assert 'rastrillo' in g.cg_opened()
assert not any(solid(q) for q in R), 'el rastrillo sigue cerrado después de Gaspar'
assert not any(g.gm.is_solid(int(q[0] // TILE), int(q[1] // TILE)) for q in R), 'en el cliente sigue cerrado'
# --- Brezal: te lo cuentan
b = mundo.PLACE_BY_KEY['brezal']
ir(b['x'] * TILE, (b['y'] + 6) * TILE, 30)
assert w.cg == 'castillo' and g.pr_dlg, (w.cg, g.pr_dlg)
assert g.pr_dlg[0][0] == 'casilda'
run(20)
shot('G_diezmo')
g.pr_dlg = []
n = vecino('remedios')
assert g.mol_lines(n) == n['by']['castillo']
# --- el patio de armas y la guarnición
cx, cy = w.cg_center()
ir(cx, cy + 300, 60)
gris = [e for e in w.ents.values() if getattr(e, 'cg', None) is not None]
assert 0 < len(gris) < len(CG.garrison()), len(gris)        # sólo los de cerca
salen = {}
for (k_, x_, y_) in CG.garrison():                             # recorriendo el castillo (y sus plantas) salen todos
    w.tp(p, x_, y_ + 80); run(14)
    salen.update({e.cg: e.kind for e in w.ents.values() if getattr(e, 'cg', None) is not None})
print('guarnición', collections.Counter(salen.values()))
assert len(salen) == len(CG.garrison()), (len(salen), len(CG.garrison()))
ir(cx, cy + 300, 10)
assert g.cg_goal()[0] == CG.GOALS['castillo']
shot('G_patio')
Y = CG.px('Y')[0]
ir(Y[0] + 60, Y[1] + 90, 10)
shot('G_horca')
# la capilla (gracia) y el cementerio
G = CG.px('G')[0]
ir(G[0] + 80, G[1] + 40, 20)
shot('G_capilla')
# la reja del atajo, desde el patio: cerrada y sin alcanzar la palanca
Wg = CG.px('W')[0]
ir(Wg[0], Wg[1] + 40, 10)
assert g.cg_prompt(p.x, p.y) == '[E] Mirar la reja', g.cg_prompt(p.x, p.y)
w.interact(p); run(3)
assert 'reja' not in w.cg_opened()
shot('G_reja')
# --- los calabozos: los niños en la celda, cerrada hasta que cae Bodo
D = CG.px('D')[0]
assert all(solid(q) for q in CG.px('W')), 'la reja del atajo está abierta antes de tiempo'
ir(D[0], D[1] + 40, 30)
assert any(n['k'] == 'liebre_celda' for n in g.vc_all())
w.interact(p); run(3)
assert g.vc_dlg and 'Bodo' in g.vc_dlg['text'] and w.cg == 'castillo', g.vc_dlg
shot('G_celda')
g.vc_dlg = None
bodo = next(e for e in w.ents.values() if getattr(e, 'cg', None) is not None and e.kind == 'gris_carcelero')
w.hurt_ent(bodo, bodo.mhp * 5, '', p); run(10)
assert w.cg_jailer in w.cg_dead, 'Bodo no cuenta como muerto'
ir(D[0], D[1] + 40, 5)
assert g.cg_prompt(p.x, p.y) == '[E] Abrir la celda'
w.interact(p); run(10)
assert w.cg == 'libres' and 'celda' in g.cg_opened() and g.pr_dlg, w.cg
shot('G_libres')
g.pr_dlg = []
run(10)
assert not any(n['k'] == 'liebre_celda' for n in g.vc_all())
# la palanca, desde dentro: abre el atajo
v = CG.px('@')[0]
ir(v[0] + 6, v[1] + 4, 10)
assert g.cg_prompt(p.x, p.y) == '[E] Tirar de la palanca', g.cg_prompt(p.x, p.y)
w.interact(p); run(10)
assert 'reja' in g.cg_opened()
shot('G_palanca')
assert not any(solid(q) for q in CG.px('W')), 'la reja abierta no deja pasar'
assert all(solid(q) for q in CG.px('V')), 'las otras rejas se han abierto'
# al descansar vuelve la guarnición, pero las puertas siguen abiertas
w.story_rest(p, (gx, gy)); run(20)
assert w.cg_jailer not in w.cg_dead and 'reja' in w.cg_opened() and 'celda' in w.cg_opened()
# --- de vuelta en Brezal
r0 = p.runes
ir(b['x'] * TILE, (b['y'] + 6) * TILE, 30)
assert w.cg == 'vuelta' and p.runes == r0 + CG.REWARD, (w.cg, p.runes - r0)
run(30)
shot('G_vuelta')
g.pr_dlg = []
assert any(n['k'] == 'liebre' for n in g.vc_all())
assert g.mol_lines(vecino('casilda')) == vecino('casilda')['by']['vuelta']
# se guarda
w.story_save()
sv = hg.load()
assert sv['castillo']['s'] == 'vuelta' and set(sv['castillo']['open']) == {'reja', 'celda'}, sv.get('castillo')
# --- la poterna: desde fuera está atrancada; desde dentro se quita la tranca y queda abierta
import plantas
Q = CG.px('Q')
ir(Q[0][0] - 44, Q[0][1], 8)
assert g.cg_prompt(p.x, p.y) == '[E] Mirar la poterna', g.cg_prompt(p.x, p.y)
w.interact(p); run(3)
assert 'poterna' not in w.cg_opened() and all(solid(q) for q in Q)
ir(Q[0][0] + 44, Q[0][1], 8)
assert g.cg_prompt(p.x, p.y) == '[E] Quitar la tranca', g.cg_prompt(p.x, p.y)
w.interact(p); run(10)
assert 'poterna' in g.cg_opened() and not any(solid(q) for q in Q), 'la poterna sigue cerrada'
shot('G_poterna')
# --- lo que se lee con [E]: el carro de la tablilla, el Libro de la Cosecha, las cartas de la Castellana
for (k_, x_, y_) in CG.look_pts():
    ir(x_, y_ + 40, 6)
    assert g.cg_prompt(p.x, p.y) and g.cg_prompt(p.x, p.y).startswith('[E] '), (k_, g.cg_prompt(p.x, p.y))
    g.vc_dlg = None
    w.interact(p); run(4)
    assert g.vc_dlg and g.vc_dlg['text'] == CG.LOOK[k_][1], (k_, g.vc_dlg)
    shot('G_look_' + k_)
    g.vc_dlg = None
# --- las escaleras: del patio a los calabozos y de la torre, piso a piso, al Salón de los Cuervos
def bajar(ch, side):
    (x_, y_) = CG.tiles(ch)[0] if side == CG.SURFACE else [(plantas.origin(side)[0] + a_, plantas.origin(side)[1] + b_) for (a_, b_) in CG.find_in(side, ch)][0]
    w.tp(p, x_ * TILE + 16, y_ * TILE + 16); run(20)
    f = plantas.floor_at(p.x, p.y)
    return f['key'] if f else None
assert bajar('>', CG.SURFACE) == 'cg_calabozos'
assert bajar('^', CG.SURFACE) == 'cg_archivo'
assert bajar('<', 'cg_archivo') == 'cg_aposentos'
assert bajar('<', 'cg_aposentos') == 'cg_salon'
shot('G_salon')
a_ = J.ARENAS['torre']
assert plantas.floor_at(a_['x'], a_['y'])['key'] == 'cg_salon'
# el rombo, desde el patio, señala la escalera de la torre
w.tp(p, cx, cy); run(3)
rx, ry = plantas.route_pt((p.x, p.y), (a_['x'], a_['y']))
assert (int(rx // TILE), int(ry // TILE)) in [(x_, y_) for (x_, y_) in CG.tiles('^')] or abs(ry - CG.tiles('^')[0][1] * TILE) < 64, (rx, ry)
print('t_castillo OK')
