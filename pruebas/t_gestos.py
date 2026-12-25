"""Los gestos (client_anim.gest_*, gfx34.ACT): el paso con rodillas, la capa con inercia, cada golpe con su carga y su vuelta
a la guardia, la voltereta entera y el enemigo que se echa atrás antes de pegar. Comprueba que la mano va con el arma sin
saltos, que nadie se queda con el gesto de otro y lo que cuesta dibujar. Guarda GE_*.png (tiras de fotogramas)."""
import os, sys, math, time
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H, View
from sfx import Sfx
from server import Server
import heroe, personaje as pj, gfx34, client_anim
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 31
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)
srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
cl = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
for _ in range(20): cl.frame(1 / 30, [])
look, origin = SC['look'], 'caballero'
CW, CH, N, Z = 80, 90, 14, 2


def tira(name, rows):
    """rows: [fn(superficie, i)] → una tira de N fotogramas por fila, al doble."""
    out = pygame.Surface((CW * N, CH * len(rows))); out.fill((92, 100, 84))
    for r, fn in enumerate(rows):
        for i in range(N):
            c = pygame.Surface((CW, CH), pygame.SRCALPHA)
            fn(c, i)
            out.blit(c, (i * CW, r * CH))
    pygame.image.save(pygame.transform.scale(out, (out.get_width() * Z, out.get_height() * Z)), f'{OUT}/{name}.png')


T0 = cl.t


def andar(face):
    def fn(c, i):
        cl.t = T0 + i * 0.045
        x, y = 1000 + math.cos(face) * 170 * i * 0.045, 1000 + math.sin(face) * 170 * i * 0.045
        wang = cl.gest_player(900 + int(face * 10), x, y, face, None, True, face)
        heroe.draw_hero(c, 40, 74, face, look, origin, cl.t, 1.3, 'espada', wang, True)
        gfx34.set_act()
    return fn


tira('GE_andar', [andar(0.0), andar(math.pi / 2), andar(math.pi * 0.75), andar(-math.pi / 2)])
saltos = {}


def golpe(kd, cat, face, dur=0.36):
    ant = []

    def fn(c, i):
        cl.t = T0 + 50 + i * (dur + client_anim.GEST_TAIL) / (N - 1)
        sw = dict(t0=T0 + 50, dur=dur, cat=cat, ang=face, anim=kd, dir=1, arc=2.4)
        wang = cl.gest_player(950, 1000, 1000, face, sw, True, face)
        a = dict(gfx34.ACT)
        assert 0 <= a['mix'] <= 1 and 0 <= a['up'] <= 1 and 0.3 < a['reach'] < 2.2, (kd, a)
        heroe.draw_hero(c, 40, 74, face, look, origin, cl.t, 1.3, cat, wang, False)
        gfx34.set_act()
        ant.append(wang)
        if i == N - 1:
            fin = face + 0.9
            assert abs((ant[-1] - fin + math.pi) % math.tau - math.pi) < 0.05, ('no vuelve a la guardia', kd, ant[-1], fin)
    return fn


tira('GE_golpes', [golpe('arc', 'espada', 0.0), golpe('thrust', 'lanza', 0.0), golpe('slam', 'martillo', 0.0),
                   golpe('spin', 'espada', math.pi / 2), golpe('arc', 'espada', math.pi / 2)])
# el enemigo: preparación, golpe, recogida
import gfx
from data import ENEMIES
D = ENEMIES['bandido'] if 'bandido' in ENEMIES else next(d for d in ENEMIES.values() if d['shape'] == 'humanoid' and d.get('wpn'))


def enemigo(face):
    v = View(1000, 1000, [0] * 20)

    def fn(c, i):
        cl.t = T0 + 90 + i * 0.07
        wang = cl.gest_enemy(777 + int(face * 9), v, 1 if 1 <= i < 7 else 0, face, D.get('wpn'), False, 0)
        gfx.draw_humanoid(c, 40, 74, face, D['col'], D.get('col2'), D.get('style', ''), cl.t, 1.3, D.get('wpn'), wang, False, False)
        if i == 6:
            assert gfx34.ACT['push'] < -2.5, 'no se echa atrás'
        if i == 8:
            assert gfx34.ACT['push'] > 1.5, 'no se echa encima'
        gfx34.set_act()
    return fn


tira('GE_enemigo', [enemigo(0.0), enemigo(math.pi / 2)])


# bestias y gigantes: el galope y el ataque
def bestia(kind, atk):
    D_ = ENEMIES[kind]; v = View(1000, 1000, [0] * 20)

    def fn(c, i):
        cl.t = T0 + 120 + i * (0.07 if atk else 0.045)
        cl.gest_enemy(len(kind) * 100 + atk, v, 1 if atk and 1 <= i < 7 else 0, 0.0, None, not atk, 0, D_['shape'])
        f = gfx.draw_quad if D_['shape'] == 'quad' else gfx.draw_big
        f(c, 36, 82, 0.0, D_['col'], D_.get('col2') or gfx.shade(D_['col'], 1.3), D_.get('style', ''), cl.t, 1.2 if D_['shape'] == 'quad' else 0.9, False, not atk)
        if atk and i == 6:
            assert gfx34.ACT['push'] < -3 and (gfx34.ACT['up'] > 0.8 or D_['shape'] == 'quad')
        if atk and i == 8:
            assert gfx34.ACT['push'] > 2, 'no se echa encima'
        gfx34.set_act()
    return fn


tira('GE_bestias', [bestia('lobo', 0), bestia('lobo', 1), bestia('jabali', 0), bestia('treant', 0), bestia('treant', 1)])


# la voltereta
def rueda(vx, vy):
    def fn(c, i):
        cl.roll_v, cl.roll_tot = (vx, vy), 0.42
        cl.roll_t = 0.42 * (1 - i / (N - 1)) + 1e-4
        cl._hero_lk = (look, origin)
        big = pygame.Surface((300, 300), pygame.SRCALPHA)
        cl._hero_lk = (origin, look)
        cl.draw_tumble(big, 150, 180, math.atan2(vy, vx), 'vanguardia', 0, 'espada', cl.t, 1.3, None, 1000, 1000, [], [])
        c.blit(big, (0, 0), (110, 106, CW, CH))
    return fn


tira('GE_voltereta', [rueda(420, 0), rueda(-300, 300), rueda(0, 420)])
assert not gfx34.ACT, 'se queda el gesto puesto'
# en el juego de verdad: rodar y pegar sin errores, y lo que cuesta
cl.t = T0
p = list(srv.world.players.values())[0]
for i in range(90):
    ev = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=' ', scancode=0)] if i % 30 == 5 else []
    cl.frame(1 / 30, ev)
assert not gfx34.ACT
s = pygame.Surface((200, 200), pygame.SRCALPHA)
t = time.perf_counter()
for i in range(400):
    heroe.draw_hero(s, 100, 150, i * 0.1, look, origin, i * 0.03, 1.0, 'espada', 0.3, True)
ms = (time.perf_counter() - t) / 400 * 1000
print('dibujar una persona: %.3f ms' % ms)
assert ms < 1.0
print('t_gestos OK')
