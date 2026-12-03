"""Fase D (D13): bestiario. Bajas por tipo → guardado, páginas completas → ecos, y capturas del diario."""
import os, sys
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from contenido_d import *
import meta, copy
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
def shot(n): pygame.image.save(screen, f'{OUT}/B_{n}.png')
# guardado: una página completa y otra a medias
sv = copy.deepcopy(meta.load())
sv['best'] = {}; sv['bpages'] = []
pages = bestiary_pages()
rs = {'kk': {k: 12 for k in pages[0][1]}}
rs['kk'].update({k: 3 for k in pages[1][1][:3]})
rs['kk']['arana'] = 15
e = meta.bestiary_update(sv, rs)
print('ecos por página:', e, '· páginas:', sv['bpages'], '· registrados:', len(sv['best']))
print('repetir no da más:', meta.bestiary_update(sv, {'kk': {'lobo': 1}}))
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
g.save['best'] = sv['best']; g.save['bpages'] = sv['bpages']
def run(n, evs=()):
    for i in range(n):
        g.frame(1 / 30, list(evs) if i == 0 else [])
run(40); g.cine = None
g.journal = {'scroll': 0}; run(10); g.cine = None
K = lambda k: pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
run(4, [K(pygame.K_TAB)]); shot('praderas')
run(4, [K(pygame.K_DOWN)]); shot('bosque')
run(4, [K(pygame.K_TAB)]); shot('gestas')
# debilidades en el servidor
srv.start_game(); w = srv.world; p = w.players[1]
x = w.spawn_enemy('yeti', p.x + 100, p.y, 3); hp = x.hp
w.hurt_ent(x, 100, 'fuego', p); a = hp - x.hp; hp = x.hp
w.hurt_ent(x, 100, 'hielo', p); b = hp - x.hp
print('yeti: fuego', round(a), '· hielo', round(b))
