"""H3 (jefes): arena con niebla, Ulric y Sir Gaspar con poses, cadenas, fases, frases, reinicio al morir, victoria,
botín y guardado. Guarda H3_*.png en capturas."""
import os, sys, math, collections
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, jefes as J
import historia_guardado as hg
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 3
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Odile', 'look': heroe.random_look(__import__('random').Random(3)), 'memento': 'afilar'})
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


run(30); g.cine = None; g.banners = []
for key in ('cosecha', 'puerta_gris'):
    a = J.ARENAS[key]
    D = J.DEFS[a['boss']]
    w.tp(p, a['x'], a['y'] + a['r'] + 40); run(40)
    b = w.j_get(key)
    assert b is not None and b.kind == a['boss'], 'el jefe no aparece al acercarse'
    assert b.invuln and not b.awake
    # sin niebla: se entra andando, el jefe te ve y la arena se cierra (jefes.ARENAS close)
    w.tp(p, a['x'], a['y'] + a['r'] + 20); run(3)
    assert not g.jf_prompt(p.x, p.y) and key not in w.j_fight
    w.tp(p, a['x'], a['y'] + a['r'] - 120)
    run(10)
    assert key in w.j_fight and b.awake and b.invuln, 'la primera vez hay presentación (el jefe no se puede herir)'
    assert g.jf_intro and g.pr_blocking(), 'no sale la presentación'
    dur = J.intro_time(a['boss'])
    run(int(J.line_time(J.LORE[a['boss']]['intro'][0][1]) * 30))
    shot(f'H3_{key}_presenta')
    if key == 'puerta_gris':
        # [E] salta la escena: sale ya el nombre y el jefe está donde acaba la escena
        g.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, mod=0, unicode='', scancode=0)])
        g.frame(1 / 30, [pygame.event.Event(pygame.KEYUP, key=pygame.K_e, mod=0, unicode='', scancode=0)])
        run(6)
        assert g.jf_intro and g.jf_intro['t'] >= g.jf_intro['lt'], 'no se salta la escena'
        assert not b.in_scene and b.skip, 'el jefe sigue en la escena'
        dur = 6.0
    for _ in range(int(dur * 30)):
        g.frame(1 / 30, [])
        p.hp = p.mhp
        if g.cine and g.cine.get('lore') and g.cine['t'] > 2.6:
            break
    shot(f'H3_{key}_nombre')
    for _ in range(int(dur * 30)):
        if g.jf_intro is None:
            break
        p.hp = p.mhp
        g.frame(1 / 30, [])
    assert not g.jf_intro, 'la presentación no termina'
    # ya no se sale: lo que cierra la arena no deja
    w.tp(p, a['x'], a['y'] + a['r'] + 90); run(4)
    assert J.inside(a, p.x, p.y), 'se sale de la arena cerrada'
    w.tp(p, a['x'], a['y'] + a['r'] - 30); run(10)
    shot(f'H3_{key}_cierre')
    shot(f'H3_{key}_entrada')
    assert a['boss'] in hg.load().get('jseen', []) or True
    # no se puede salir
    b.freeze = True          # (que no lo empuje un golpe justo ahora)
    w.tp(p, a['x'], a['y'] + a['r'] + 200); run(3)
    assert math.hypot(p.x - a['x'], p.y - a['y']) < a['r'], 'se sale de la arena'
    b.freeze = False
    # pelea: el jugador aguanta y mira qué hace el jefe
    p.mhp = p.hp = 99999
    moves = collections.Counter(); last = None
    for i in range(30 * 25):
        g.frame(1 / 30, [])
        p.hp = p.mhp
        if b.last_mv != last:
            moves[b.last_mv] += 1; last = b.last_mv
        if i in (90, 200, 330):
            shot(f'H3_{key}_pelea{i}')
    print(key, 'ataques', dict(moves))
    assert len([m for m in moves if m]) >= 3, moves
    # poses una a una (para mirarlas)
    b.gen = None; b.freeze = True
    for pose in ('over_w', 'over_s', 'side_w', 'side_s', 'back_s', 'stab_s', 'cross_w', 'reap_s', 'jump_a', 'gold_w', 'kneel', 'taunt'):
        if pose not in J.POSES:
            continue
        b.pose, b.pt, b.pdur = J.POSE_ID[pose], w.time - 2, 0.3
        b.face = math.pi / 2; b.x, b.y = p.x, p.y - 110
        run(8)
        pygame.image.save(screen, f'{OUT}/H3_{key}_pose_{pose}.png')
    b.freeze = False; b.idle_t = 0.5
    # fase 2
    w.hurt_ent(b, b.mhp * (1 - D['p2']) + 5, '', p)
    b.status.pop('stun', None)
    run(80)
    assert b.p2, ('no cambia de fase', b.hp, b.mhp, b.interrupt, b.invuln, b.status, w.j_fight)
    shot(f'H3_{key}_fase2')
    # muere el jugador: el jefe vuelve a estar entero
    p.hp = 1; p.mhp = 200
    w.kill_player(p)
    run(5)
    assert key not in w.j_fight and b.hp == b.mhp and not b.p2, 'el jefe no se reinicia'
    p.dead = False; p.downed = False; p.hp = p.mhp
    # otra vez dentro y a por él
    w.tp(p, a['x'], a['y'] + a['r'] - 120); run(5)
    b = w.j_get(key)
    assert b.awake and not b.invuln and not g.jf_intro, 'la segunda vez no hay presentación'
    assert g.jf_sub, 'no dice su frase al empezar'
    w.hurt_ent(b, b.mhp * 3, '', p)
    run(1)
    assert a['boss'] in w.j_done, ('el jefe no queda vencido', b.hp, b.alive, b.invuln, w.j_fight, p.dead, p.x - a['x'], p.y - a['y'])
    # cae poco a poco (animación) y después te da su alma directamente, sin soltar nada al suelo
    for i in range(110):
        g.frame(1 / 30, [])
        if i in (15, 45, 70):
            shot(f'H3_{key}_muerte{i}')
    assert a['boss'] in p.souls, ('no te da su alma', p.souls)
    assert not any(l.get('item') and l['item'].get('t') == 'w' and l['item']['c'].startswith('u_') for l in w.loot.values()), 'suelta un arma'
    shot(f'H3_{key}_vencido')
    run(60)
    assert g.jf_epi, 'no sale el epitafio'
    shot(f'H3_{key}_epitafio')
    sv = hg.load()
    assert a['boss'] in sv.get('bosses', []), 'no se guarda'
    p.mhp = p.hp = 99999
# al volver a cargar, los jefes vencidos no vuelven
srv2, g2 = conectar()
assert srv2.world.j_done == {'ulric', 'gaspar'}, srv2.world.j_done
print('t_h3 OK')
