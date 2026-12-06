"""Sonido: banco de efectos, música y ambiente según la situación, sonido posicional y formas de onda (S_ondas.png)."""
import os, sys, math, array, time
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx, SFX_VARIANTS
from server import Server
import musica
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
print('efectos:', len(sfx.sounds), '/', len(SFX_VARIANTS), '· variantes:', sum(len(v) for v in sfx.sounds.values()))
if sfx.proc is not None:
    sfx.proc.join(180)
print('música y ambientes en caché:', sum(sfx.ready(k) for k in musica.keys()), '/', len(musica.keys()))
# formas de onda
names = list(SFX_VARIANTS)
cols, cw, ch = 6, 210, 70
img = pygame.Surface((cols * cw, (len(names) // cols + 1) * ch)); img.fill((16, 14, 18))
for i, n in enumerate(names):
    a = array.array('h'); a.frombytes(open(os.path.join(sfx.dir, f'sfx_{n}_0.pcm'), 'rb').read())
    x0, y0 = (i % cols) * cw, (i // cols) * ch
    pygame.draw.rect(img, (40, 36, 44), (x0 + 2, y0 + 2, cw - 4, ch - 4), 1)
    step = max(1, len(a) // (cw - 10))
    for j in range(0, cw - 10):
        seg = a[j * step:(j + 1) * step]
        if not seg: break
        m = max(abs(min(seg)), abs(max(seg))) / 32000
        pygame.draw.line(img, (120, 200, 255), (x0 + 5 + j, y0 + 40 - m * 26), (x0 + 5 + j, y0 + 40 + m * 26))
    F.blit(img, 'tiny', f'{n} {len(a) / sfx.rate:.2f}s', x0 + 6, y0 + 4, (230, 220, 200))
pygame.image.save(img, f'{OUT}/S_ondas.png')
# juego
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
def run(n):
    for i in range(n):
        g.frame(1 / 30, []); sfx.update(1 / 30)
run(40)
print('Bastión:', sfx.lstate['mus']['key'], sfx.lstate['amb']['key'])
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
run(150); p.dropping = False; g.cine = None; run(30)
print('expedición:', sfx.lstate['mus']['key'], sfx.lstate['amb']['key'], sfx.lstate['wx']['key'], '· bioma', w.gm.biome_at(p.x, p.y))
print('fase', w.phase_name, g.storm[9], '· clima cliente', g.wx)
w.wx = 'tormenta'; w.wx_t = 60; run(40)
print('fase', w.phase_name, '· clima cliente', g.wx, g.d_wx_local())
run(30); print('con tormenta:', sfx.lstate['amb']['key'], sfx.lstate['wx']['key'])
b = w.spawn_boss('rey_ceniza' if 'rey_ceniza' in __import__('data').BOSSES else list(__import__('data').BOSSES)[0], p.x + 300, p.y)
b.dormant = False; w.hurt_ent(b, 1, '', p); run(120); g.cine = None; run(20)
v = g.ents.get(b.id); print('jefe en cliente', v.d[1] if v else None, v.d[8] if v else None)
print('jefe cerca:', sfx.lstate['mus']['key'])
# posicional: lejos no suena, cerca sí
sfx.listener = (0, 0); sfx.last.clear()
sfx.play('boom', 1.0, 5000, 0); far = 'boom' in sfx.last
sfx.play('hit', 1.0, 200, 0); near = 'hit' in sfx.last
print('posicional: lejos suena', far, '· cerca suena', near)
