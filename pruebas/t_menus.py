"""Capturas de todos los menús (título, santuario y partida)."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
def shot(name): pygame.image.save(screen, f'{OUT}/M_{name}.png')
only = sys.argv[1:]
# título (main.App sin bucle)
import main
app = main.App.__new__(main.App)
app.screen = screen; app.F = F; app.sfx = sfx; app.bg = main.Backdrop(); app.cfg = {}; app.name = 'T'
app.clock = pygame.time.Clock(); app.portraits = {}
class _Stop(Exception):
    pass
def title_shots(seq):
    """seq: lista de (fotogramas, eventos, nombre_captura|None)."""
    it = iter(seq)
    st = {'n': 0, 'cur': next(it)}
    def frame():
        n, evs, name = st['cur']
        st['n'] += 1
        if st['n'] >= n:
            if name:
                shot(name)
            st['n'] = 0
            try:
                st['cur'] = next(it)
            except StopIteration:
                raise _Stop()
            return 1 / 60, list(st['cur'][1])
        return 1 / 60, []
    app.frame = frame
    try:
        app.title()
    except _Stop:
        pass
app.first_title = True
K = lambda k: pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
if not only or 'titulo' in only:
    title_shots([(150, [], 'titulo'), (2, [K(pygame.K_DOWN), K(pygame.K_DOWN), K(pygame.K_DOWN), K(pygame.K_DOWN)], None),
                 (2, [K(pygame.K_RETURN)], None), (30, [], 'titulo_opciones'), (2, [K(pygame.K_ESCAPE)], None),
                 (2, [K(pygame.K_DOWN), K(pygame.K_RETURN)], None), (30, [], 'titulo_controles')])
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
def run(n, evs=()):
    for i in range(n):
        g.frame(1 / 30, list(evs) if i == 0 else [])
def key(k): return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
run(40)
def openclose(name, setup, close):
    if only and name not in only: return
    g.cine = None; setup(); run(8); g.cine = None; run(1); shot(name); close(); run(2)
openclose('hub_mesa', lambda: setattr(g, 'table_menu', True), lambda: setattr(g, 'table_menu', False))
if not only or 'hub_teclado' in only:
    g.cine = None; g.table_menu = True; run(5)
    run(1, [key(pygame.K_DOWN)]); run(1, [key(pygame.K_RIGHT)]); run(1, [key(pygame.K_RIGHT)]); run(4)
    assert g.kb_sel is not None
    shot('hub_teclado')
    run(1, [key(pygame.K_RETURN)]); run(3)
    g.table_menu = False; run(2)
openclose('hub_tienda', lambda: setattr(g, 'metashop', {'open': True}), lambda: setattr(g, 'metashop', None))
openclose('hub_diario', lambda: setattr(g, 'journal', {'scroll': 0}), lambda: setattr(g, 'journal', None))
openclose('hub_pausa', lambda: g.set_pause(True), lambda: g.set_pause(False))
# partida
srv.start_game()
for _ in range(5): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
run(150); p.dropping = False; run(20)
openclose('inventario', lambda: setattr(g, 'show_inv', True), lambda: setattr(g, 'show_inv', False))
openclose('mapa', lambda: setattr(g, 'show_map', True), lambda: setattr(g, 'show_map', False))
if not only or 'mapa_zoom' in only:
    g.cine = None; g.show_map = True; run(3)
    M = lambda b, pos: pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=b, pos=pos)
    run(1, [M(4, (W // 2 + 60, H // 2 - 40))]); run(1, [M(4, (W // 2 + 60, H // 2 - 40))]); run(1, [M(4, (W // 2 + 60, H // 2 - 40))])
    run(1, [M(1, (W // 2 + 150, H // 2 + 100))]); run(5)
    assert g.map_mark is not None and g.map_z > 1.5, (g.map_mark, g.map_z)
    shot('mapa_zoom')
    g.show_map = False; run(5); shot('marca_mundo')
if not only or 'comparar' in only:
    import random as _r
    rr = _r.Random(3)
    g.cine = None
    p.weapons = [make_weapon(rr, 1, 'espada'), make_weapon(rr, 2, 'hacha'), make_weapon(rr, 0, 'arco')]
    p.slot = 0
    w.add_loot(p.x + 20, p.y, make_weapon(rr, 3, 'lanza'))
    run(15); shot('comparar')
openclose('ayuda', lambda: setattr(g, 'show_help', True), lambda: setattr(g, 'show_help', False))
openclose('gracia', lambda: setattr(g, 'grace_menu', True), lambda: setattr(g, 'grace_menu', False))
openclose('pausa', lambda: g.set_pause(True), lambda: g.set_pause(False))
# navegación de la pausa con teclado
if not only or 'pausa_nav' in only:
    g.cine = None
    g.set_pause(True); run(3)
    run(1, [key(pygame.K_DOWN)]); run(1, [key(pygame.K_RETURN)]); run(20)
    assert g.pmenu == 'opts', g.pmenu
    shot('pausa_opciones')
    run(1, [key(pygame.K_ESCAPE)]); run(2)
    assert g.pmenu == 'main' and g.pause
    run(1, [key(pygame.K_DOWN)]); run(1, [key(pygame.K_RETURN)]); run(10)
    assert g.pmenu == 'help', g.pmenu
    run(1, [key(pygame.K_ESCAPE)]); run(1, [key(pygame.K_ESCAPE)]); run(2)
    assert not g.pause
    print('pausa_nav ok')
if not only or 'fin' in only:
    w.end_game('victoria') if hasattr(w, 'end_game') else None
    run(90); g.cine = None; run(1); shot('fin')
print('ok')
