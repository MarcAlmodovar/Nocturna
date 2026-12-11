"""H1 (mundo grande): arranca el modo historia, recorre varias regiones, mide tiempos, abre el mapa y comprueba el guardado.
Guarda H_*.png en capturas."""
import os, sys, math, time
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE
import mundo
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
hg.delete()
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()


def conectar():
    srv = Server('t', lan=False, story=True); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
    for _ in range(10): srv.update(0.02)
    msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
    g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
    return srv, g


t0 = time.time()
srv, g = conectar()
print('arranque', round(time.time() - t0, 2), 's')
w = srv.world; p = w.players[1]
assert w.story and g.story
peor = [0.0, '']


def run(n, tag=''):
    for i in range(n):
        p.hp = p.mhp
        a = time.time()
        g.frame(1 / 30, [])
        d = time.time() - a
        if d > peor[0]:
            peor[0], peor[1] = d, tag


run(40, 'inicio'); g.cine = None; g.banners = []; run(2)
pygame.image.save(screen, f'{OUT}/H_inicio.png')
print('inicio en', g.gm.region_name(p.x, p.y), 'casilla', int(p.x // TILE), int(p.y // TILE))

# visitar lugares (cerca, sin caer encima de muros)
sitios = ['brezal', 'castillo_gris', 'aldea_desc', 'palafitos', 'catedral', 'coliseo', 'fragua', 'bastion_norte', 'torre_lentes', 'puerta_sol', 'solmeria']
for k in sitios:
    pl = mundo.PLACE_BY_KEY[k]
    x, y = w.free_spot_near(pl['x'] * TILE + 16, (pl['y'] + 4) * TILE, 16, 200)
    import jefes as _J
    if any(_J.inside(a_, x, y, -60) for a_ in _J.ARENAS.values()):
        # en medio de una arena (la nave de la Catedral): a su gracia, que si no empieza la pelea y te encierra
        x, y = mundo.plan().graces[mundo.plan().grace_names.index(pl['name'])]
        x, y = w.free_spot_near(x, y + 40, 16, 200)
    w.tp(p, x, y)
    run(30, k); g.banners = []; run(1)
    pygame.image.save(screen, f'{OUT}/H_{k}.png')
    ne = sum(1 for e in w.ents.values() if e.alive)
    print(f'{k:16s} {g.gm.region_name(p.x, p.y):34s} enemigos {ne}')

# regiones salvajes: centros de cada región
for i, r in enumerate(mundo.REGIONS):
    cx, cy = mundo.plan().centers[i]
    x, y = w.free_spot_near(cx * TILE, cy * TILE, 16, 600)
    w.tp(p, x, y)
    run(30, r[0]); run(90, r[0] + '_esp'); g.banners = []; run(1)
    pygame.image.save(screen, f'{OUT}/H_reg_{r[0]}.png')
    ne = sum(1 for e in w.ents.values() if e.alive and abs(e.x - p.x) < 1500 and abs(e.y - p.y) < 1500)
    print(f'region {r[0]:11s} -> {g.gm.region_name(p.x, p.y):34s} enemigos cerca {ne}')

# sitios pequeños: aparecen sus enemigos, se despejan, cofre y aviso de descubrimiento
P = mundo.plan()
print('sitios', len(P.sites), 'cofres', len(P.chests), 'mercaderes', len(w.merchants))
hechos = set()
orden = sorted(P.sites, key=lambda st: (st['region'] != 0, st['id']))
for st in orden:
    import jefes as _J
    _arena = any(abs(a_['tx'] - st['x']) < a_['r'] / 32 + 12 and abs(a_['ty'] - st['y']) < a_['r'] / 32 + 12 for a_ in _J.ARENAS.values())
    if st['k'] in hechos or st['region'] == 8 or _arena:     # las arenas de jefe, en sus pruebas (se entra andando y te encierra)
        continue
    hechos.add(st['k'])
    cx, cy = st['x'] * TILE + 16, st['y'] * TILE + 16
    x, y = w.free_spot_near(cx, cy + 5 * TILE, 16, 200)
    w.tp(p, x, y)
    run(45, st['k']); g.banners = []; run(1)
    pygame.image.save(screen, f'{OUT}/H_sitio_{st["k"]}.png')
    vivos = w.st_site_live.get(st['id'], set())
    n0 = len(vivos)
    for eid in list(vivos):
        e = w.ents.get(eid)
        if e:
            w.kill_ent(e, p)
    if 'chest' in st:
        w.tp(p, *w.free_spot_near(P.chests[st['chest']][0], P.chests[st['chest']][1] + 30, 14, 60))
        run(5)
        for _ in range(12):
            if st["chest"] in w.opened: break
            w.interact(p); run(2)
    run(10)
    print(f"  {st['k']:11s} {st['name']:24s} enemigos {n0}  despejado {st['id'] in w.st_site_clear}  cofre abierto {st.get('chest') in w.opened}"
          f"  descubierto {st['id'] in g.st_sites}")
assert len(g.st_sites) >= len(hechos)
g.show_map = True; g.map_z = 4.0; g.map_c = None; run(25); pygame.image.save(screen, f'{OUT}/H_mapa_sitios.png'); g.show_map = False; g.map_z = 1.0
abiertos = set(w.opened)

# cabalgar en línea recta 3000 casillas: tiempos de fotograma al cruzar trozos
pl = mundo.PLACE_BY_KEY['brezal']
x, y = w.free_spot_near(pl['x'] * TILE, (pl['y'] + 30) * TILE, 16, 200)
w.tp(p, x, y); run(10)
peor = [0.0, '']
tiempos = []
for i in range(600):
    p.x += 12 * TILE / 30 * 1.0   # ~12 casillas/s (a caballo)
    p.y -= 4 * TILE / 30
    g.px, g.py = p.x, p.y
    a = time.time(); g.frame(1 / 30, []); tiempos.append(time.time() - a)
tiempos.sort()
print('cabalgando: mediana %.1f ms, p95 %.1f ms, peor %.1f ms' % (tiempos[300] * 1000, tiempos[570] * 1000, tiempos[-1] * 1000))

# mapa
g.show_map = True; run(25); pygame.image.save(screen, f'{OUT}/H_mapa.png'); g.show_map = False
g.map_z = 3.0; g.show_map = True; run(25); pygame.image.save(screen, f'{OUT}/H_mapa_zoom.png'); g.show_map = False; g.map_z = 1.0

# romper un árbol y guardar
gm = w.gm
tx, ty = int(p.x // TILE), int(p.y // TILE)
hit = None
for r in range(1, 40):
    for yy in range(ty - r, ty + r + 1):
        for xx in range(tx - r, tx + r + 1):
            if gm.decor[yy * gm.w + xx] in (1, 2, 22, 23):
                hit = (xx, yy); break
        if hit: break
    if hit: break
if hit:
    gm.set_decor(hit[0], hit[1], 25)
p.sc['attrs']['vig'] += 2; p.lvl, p.runes = __import__('personaje').level_of(p.sc['attrs']), 1234
pos = (p.x, p.y)
g.story_save_map()
srv.close()
assert os.path.exists(hg.PATH)
srv2, g2 = conectar()
p2 = srv2.world.players[1]
print('restaurado: nivel', p2.lvl, 'runas', p2.runes, 'distancia', round(math.hypot(p2.x - pos[0], p2.y - pos[1])), 'tocón', hit and srv2.world.gm.decor[hit[1] * mundo.WORLD + hit[0]] == 25,
      'descubierto', len(g2.st_seen))
assert p2.lvl == p.lvl and p2.runes == 1234
assert abiertos <= srv2.world.opened, 'los cofres abiertos no se guardan'
print('cofres abiertos guardados', len(srv2.world.opened))
print('ok')
