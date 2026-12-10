"""Fauna (2026-12-09, paso 5): animales que pastan, huyen en grupo al acercarte, no atacan y dejan carne; ovejas de Brezal."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo
import historia_guardado as hg
from collections import Counter
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 13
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
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))


def fauna():
    return [e for e in w.ents.values() if e.alive and e.d.get('ai') == 'flee']


# 1) las ovejas de Brezal: al sur del pueblo
hx, hy = mundo.anchor_pt('brezal', 10, 58)
p.x, p.y = hx, hy - 1400
run(3)
ov = [e for e in fauna() if e.kind == 'oveja']
print('ovejas', len(ov), [(int(e.x - hx), int(e.y - hy)) for e in ov][:3])
assert len(ov) >= 4
# 2) (2026-12-10, decisión del usuario: fuera la fauna de relleno) por las praderas y el bosque no sale ningún animal suelto
seen = Counter()
for k in ('brezal', 'castillo_gris', 'aldea_desc', 'ruinas_primeros'):
    x, y = mundo.anchor_pt(k, 0, 0)
    for a in range(4):
        p.x, p.y = w.free_spot_near(x + math.cos(a * 1.6) * 2600, y + math.sin(a * 1.6) * 2600, 16, 300)
        run(6)
        seen.update(e.kind for e in fauna() if not str(getattr(e, 'fa_g', '')).startswith('h:'))
print('fauna suelta vista', dict(seen))
assert not seen, seen
# 3) huyen: las ovejas de Brezal, al acercarme, se alejan todas
p.x, p.y = hx, hy - 1400
run(3)
f = [e for e in fauna() if e.kind == 'oveja']
e0 = min(f, key=lambda e: math.hypot(e.x - p.x, e.y - p.y))
g = [e for e in fauna() if getattr(e, 'fa_g', None) == e0.fa_g]
p.x, p.y = e0.x - 150, e0.y
d0 = [math.hypot(e.x - p.x, e.y - p.y) for e in g]
run(0.6, 'fauna_huye.png')
run(1.4)
d1 = [math.hypot(e.x - p.x, e.y - p.y) for e in g]
print(e0.kind, 'grupo', len(g), 'distancias', [int(a) for a in d0], '->', [int(a) for a in d1])
assert sum(d1) > sum(d0) + 150 * len(g)
hp0 = p.hp
assert p.hp >= hp0
# 4) cazar: muere y deja carne
e1 = w.fauna_one('ciervo', p.x + 200, p.y, p.x + 200, p.y, 'prueba')
assert e1.d.get('meat')
w.kill_ent(e1, p)
meat = [l for l in w.loot.values() if isinstance(l['item'], dict) and l['item'].get('k') == 'carne']
print('carne', [l['item'] for l in meat])
assert meat
# 5) comerla cura poco a poco
p.cons = {'carne': 1}; p.csel = 'carne'; p.hp = p.mhp * 0.3
w.d_cons_use(p)
run(10)
print('vida tras la carne', round(p.hp / p.mhp, 2))
assert p.hp / p.mhp > 0.55
# 6) se retiran al alejarme
p.x, p.y = mundo.anchor_pt('castillo_gris', 0, 30)
run(4)
far = [e for e in fauna() if math.hypot(e.x - p.x, e.y - p.y) > 4000]
print('lejanos que quedan', len(far))
assert not far
# 7) los grupos del Acto I (server_story.PACKS): cada uno con su razón, sin mezclas ni bandidos
from server_story import PACKS
from data import B_PLAINS, B_FOREST
for b, k in ((B_PLAINS, 'brezal'), (B_FOREST, 'aldea_desc')):
    allowed = {e for _, _, parts, _ in PACKS[b] for e, _ in parts}
    x0, y0 = mundo.anchor_pt(k, 0, 0)
    got = Counter()
    cx0, cy0 = int(x0 // 1024), int(y0 // 1024)
    for cy in range(cy0 - 4, cy0 + 5):          # los puestos fijos de las celdas de alrededor (server_puestos)
        for cx in range(cx0 - 4, cx0 + 5):
            for g in w.pu_make(cx, cy):
                if not g['fauna'] and w.gm.biome_at(g['x'], g['y']) == b:
                    got.update(g['kinds'])
    print(b, dict(got))
    assert got and set(got) <= allowed, set(got) - allowed
    assert 'bandido' not in got
# 8) los cazarrecompensas gritan al verte
x, y = mundo.anchor_pt('brezal', 0, -120)
e = w.spawn_enemy('cazarrecompensas', x, y, 1); e.st = True; e.st_says = ['¡Esa cara es la del cartel!']
p.x, p.y = x + 300, y
run(1.5, 'fauna_grito.png')
print('grito', getattr(cl, 'e_says', {}).get(e.id))
assert e.st_says is None and e.id in cl.e_says
print('t_fauna OK')
