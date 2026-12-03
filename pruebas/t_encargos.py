"""Fase D (D18): personajes y encargos. Hablar, aceptar, cumplir, entregar y guardar que te conocen."""
import os, sys, math
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import TILE
import meta
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
g = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world; p = w.players[1]
def run(n):
    for i in range(n):
        p.hp = p.mhp; g.frame(1 / 30, [])
K = lambda k: pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
def click(act):
    r = next(r for r, a in g.npc_rects if a == act)
    g.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pygame.Rect(r).center))
run(150); p.dropping = False; g.cine = None
Q = w.d_quests()
print('personajes:', [(n['k'], Q[n['id']]['type'] if n['id'] in Q else None) for n in w.gm.npcs])
done = 0
for npc in w.gm.npcs:
    q = Q.get(npc['id'])
    if not q: continue
    for e in list(w.ents.values()):
        if not e.boss and math.hypot(e.x - npc['x'], e.y - npc['y']) < 600: e.alive = False
    p.x, p.y = npc['x'], npc['y'] + 50; g.px, g.py = p.x, p.y
    run(10)
    g.handle_event(K(pygame.K_e)); run(6)
    if done == 0: pygame.image.save(screen, f'{OUT}/N_dialogo.png')
    click('accept'); run(6)
    print(npc['k'], q['type'], '→ estado', q['st'], '·', q['desc'])
    # cumplirlo
    if q['type'] == 'caza':
        for i in range(q['n']):
            e = w.spawn_enemy(q['target'], p.x + 200, p.y, 1); w.hurt_ent(e, 1e7, '', p)
    elif q['type'] == 'elite':
        for i in range(q['n']):
            e = w.spawn_enemy('bandido', p.x + 200, p.y, 1); w.d_make_elite(e, 1); w.hurt_ent(e, 1e7, '', p)
    elif q['type'] == 'cofres':
        for cid in list(w.gm.chests)[:q['n']]:
            if cid not in w.opened: w.open_chest(cid, p)
    elif q['type'] == 'zona':
        z = w.gm.zones[q['target']]; w.d_zone_reward(z, w.d_zone_state()[z['id']])
    elif q['type'] == 'entrega':
        p.x, p.y = q['spot']; g.px, g.py = p.x, p.y; run(20)
        if done == 0: pygame.image.save(screen, f'{OUT}/N_objeto.png')
    run(10)
    pygame.image.save(screen, f'{OUT}/N_hud_{done}.png')
    print('   cumplido:', q['st'] == 2)
    p.x, p.y = npc['x'], npc['y'] + 50; g.px, g.py = p.x, p.y; run(10)
    g.npc_dlg = None
    g.handle_event(K(pygame.K_e)); run(6)
    click('claim'); run(8)
    if done == 0: pygame.image.save(screen, f'{OUT}/N_entrega.png')
    print('   entregado:', q['st'] == 3, '· quests en rs', p.rs.get('quests'), p.rs.get('npcq'))
    g.npc_dlg = None
    done += 1
sv = {'tot': {'runs': 0}, 'uniq': [], 'npcs': {}}
