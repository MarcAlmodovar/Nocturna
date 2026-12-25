"""III-b: Zahir, el Jinete del Simún, en la Garganta: el muro de tormenta que corta el paso, la pelea a caballo (carga, pasada,
jabalinas, encabritar, coces, mirar), la caída al romperle la postura, la cimitarra y la arena en los ojos, el silbido con
el que vuelve la yegua, y con rabia las rachas y el simún. Al caer se para el viento, se abre el paso, deja su alma y Hamid
tiene algo que oír. Guarda Z_*.png.
Con un argumento corre solo ese trozo: caballo, pie o rabia (cada uno empieza la partida de cero)."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
PARTE = sys.argv[1] if len(sys.argv) > 1 else ''
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 31
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)
srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = list(w.players.values())[0]
hechas = set()


def run(n):
    for _ in range(n):
        g.frame(1 / 30, [])


def shot(name):
    run(1); pygame.image.save(screen, f'{OUT}/{name}.png'); hechas.add(name)


def una(name):
    if name not in hechas:
        shot(name)


import collections
import atajos as AT
import jefes as J
import magia
import caras
import misiones as MS
from data import TILE

run(30); g.cine = None; g.banners = []
a = J.ARENAS['garganta']; D = J.DEFS['zahir']; gm = w.gm
# --- la arena está limpia y el muro corta el paso de verdad
mac = [(tx, ty) for ty in range(int((a['y'] - a['r']) // TILE), int((a['y'] + a['r']) // TILE) + 1)
       for tx in range(int((a['x'] - a['r']) // TILE), int((a['x'] + a['r']) // TILE) + 1)
       if J.inside(a, tx * TILE + 16, ty * TILE + 16, 20) and gm.is_solid(tx, ty)]
assert not mac, ('macizo en la arena', mac[:12], len(mac))
wall = AT.tiles('simun')
assert wall and all(gm.is_solid(x, y) for x, y in wall), 'el muro se atraviesa'
mx, my = AT.center('simun')
w.tp(p, mx, my - 150); run(40); shot('Z_muro')
w.tp(p, mx, my + 170); run(40); shot('Z_muro_sur')
# --- empieza la pelea
w.tp(p, a['x'], a['y'] - a['r'] + 160); run(10)
b = w.j_get('garganta')
assert b is not None and b.kind == 'zahir' and b.mount
for _ in range(30 * 20):
    run(1); p.hp = p.mhp
    if 'garganta' in w.j_fight and not b.in_scene and not getattr(b, 'first', None):
        break
assert 'garganta' in w.j_fight, 'la pelea no empieza'
shot('Z_entrada')
p.mhp = p.hp = 99999


def pelea(seg, fin=lambda: False, todos=None):
    """Pelea seg segundos (o hasta fin, o hasta haber visto todos los ataques) moviéndose; cuenta los ataques."""
    mv, last = collections.Counter(), None
    for i in range(int(30 * seg)):
        run(1); p.hp = p.mhp
        if i % 170 == 0:
            w.tp(p, *J.clamp_in(a, b.x - 420, b.y + 60, 60))
        if i % 110 == 60:
            w.tp(p, *J.clamp_in(a, b.x - math.cos(b.face) * 90, b.y - math.sin(b.face) * 90, 40))
        if b.last_mv != last:
            mv[b.last_mv] += 1; last = b.last_mv
        assert J.inside(a, b.x, b.y, -40), ('se sale de la arena', b.last_mv, b.x - a['x'], b.y - a['y'])
        if b.last_mv:
            if i % 7 == 3:
                una(f"Z_{'s' if b.mount else 'pie_'}{b.last_mv}")
        if fin() or (todos and todos <= set(mv) and sum(mv.values()) > 12):
            break
    return mv


CAB = {'carga', 'pasada', 'jabalinas', 'encabritar', 'coces', 'mirar'}
if PARTE in ('', 'caballo'):
    mv = pelea(100, todos=CAB)
    print('a caballo', dict(mv))
    assert CAB <= set(mv), ('faltan ataques', CAB - set(mv))
    assert g.me.get('zh') == 1
if PARTE in ('', 'pie'):
    # --- se le rompe la postura: cae, pelea a pie y vuelve a montar
    w.zh_fall(b); run(3)
    assert not b.mount and g.me.get('zh') == 0, 'no se cae'
    shot('Z_cae_caballo')
    mv = pelea(45, lambda: b.mount and b.last_mv != 'montar')
    print('a pie', dict(mv))
    assert mv['montar'] and b.mount, ('no vuelve a montar', mv)
    assert {'tajos', 'zarpazo', 'arena'} <= set(mv) or len(mv) >= 4, mv
    run(10); assert g.me.get('zh') == 1
    # de verdad por el camino del juego: a base de golpes se rompe la postura
    b.status.pop('stun', None)
    for _ in range(400):
        b.hp = b.mhp; b.invuln = False
        w.hurt_ent(b, 60, '', p, stun=40); run(1); p.hp = p.mhp
        if not b.mount:
            break
    print('postura rota a golpes:', not b.mount)
    assert not b.mount, 'los golpes no lo tiran del caballo'
    # la arena en los ojos, a mano
    b.freeze = True
    b.gen = None
    w.tp(p, *J.clamp_in(a, b.x + 110, b.y, 60)); run(2); p.iframe = 0
    b.face = math.atan2(p.y - b.y, p.x - b.x)
    gen = w.jm_zahir_arena(b); next(gen); b.face = math.atan2(p.y - b.y, p.x - b.x); p.iframe = 0; next(gen); run(2)
    assert getattr(g, 'zh_blind_t', -9) > g.t, 'la arena no ciega'
    run(8); shot('Z_ciego'); gen.close()
    # poses, a caballo y a pie
    for mount in (True, False):
        b.mount = mount
        for pose in (('idle', 'jump_w', 'back_s', 'side_s', 'stab_s', 'thr_w', 'taunt') if mount else ('idle', 'side_w', 'side_s', 'over_w', 'spin_s', 'stab_s')):
            tiles = []
            for f_ in (math.pi / 2, 0.0, math.pi, -math.pi / 2):
                b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 0.25, 0.5
                b.face = f_; b.x, b.y = p.x, p.y - 190
                run(6); b.pt = w.time - 0.25; run(1)
                bx_, by_ = g.world_to_screen(b.x, b.y)
                c = pygame.Surface((260, 240)); c.blit(screen, (0, 0), (int(bx_) - 130, int(by_) - 190, 260, 240)); tiles.append(c)
            sh = pygame.Surface((1040, 240))
            for i, c in enumerate(tiles): sh.blit(c, (i * 260, 0))
            pygame.image.save(sh, f"{OUT}/Z_pose_{'c' if mount else 'p'}_{pose}.png")
if PARTE in ('', 'rabia'):
    b.mount = True; b.freeze = False; b.idle_t = 0.5; b.gen = None
    b.x, b.y = a['x'], a['y']; b.status.pop('stun', None)
    # --- rabia: las rachas empujan y el simún cruza la arena
    b.invuln = False
    w.hurt_ent(b, b.hp - b.mhp * D['p2'] + 5, '', p)
    b.status.pop('stun', None); run(90)
    assert b.p2, 'no entra en rabia'
    shot('Z_rabia')
    rayas = [0]


    def fin():
        if getattr(g, 'zh_rayas', None):
            rayas[0] = max(rayas[0], len(g.zh_rayas)); una('Z_simun')
        if getattr(b, 'zh_wind', None): una('Z_racha')
        return rayas[0] and getattr(b, 'zh_pushes', 0) > 0 and mv_simun()


    def mv_simun():
        return b.last_mv not in ('simun', None) and b.zh_wind is None


    mv = pelea(150, fin)
    print('con rabia', dict(mv), 'empujones', getattr(b, 'zh_pushes', 0))
    assert mv['simun'] and rayas[0], mv
    assert b.zh_pushes > 0, 'las rachas no empujan'
    assert not b.invuln, 'se queda intocable después del simún'
    # --- cae
    p.x, p.y = J.clamp_in(a, b.x + 150, b.y + 60, 60)
    for _ in range(80):
        if 'zahir' in w.j_done:
            break
        b.invuln = False; w.hurt_ent(b, b.mhp * 3, '', p); run(3); p.hp = p.mhp
    assert 'zahir' in w.j_done
    run(45); shot('Z_muere')
    for _ in range(150):
        run(1); p.hp = p.mhp
    assert 'zahir' in p.souls
    assert magia.SOULS['zahir']['opts'] == [('w', 'u_lanza_guia'), ('s', 'simun')]
    # (debajo del muro hay algún cactus suelto: basta con que no quede tormenta y se pueda pasar casi por todas partes)
    from data import D_STORM
    assert 'simun' in w.at_open, 'la cancela no se abre'
    for gm_, de in ((w.gm, 'servidor'), (g.gm, 'cliente')):
        assert not any(gm_.decor[y * gm_.w + x] == D_STORM for x, y in wall), ('sigue la tormenta', de)
        libres = sum(not gm_.is_solid(x, y) for x, y in wall)
        assert libres > len(wall) * 0.8, ('el paso sigue cerrado', de, libres, len(wall))
    g.jf_epi = None
    w.tp(p, mx, my - 100); run(220); shot('Z_abierto')
    assert g.zh_level() == 0 and g.zh_cur < 0.03, 'la tormenta no se para'
    assert caras.cara('zahir')
    # Hamid oye que su padre ya no busca
    import desierto as DE
    place, r = DE.WHERE['ham']
    assert 'zahir' in g.me.get('jd', [])
    assert g.qs_cond('jd:zahir')
w.story_save()
print('t_zahir OK', PARTE)
