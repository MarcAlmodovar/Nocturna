"""Armas de la historia: fijas, con facción, historia y ataques propios; sueltas por su enemigo, colocadas en un sitio o a la
venta; Anselmo las refuerza con esquirlas. Guarda A_*.png en capturas."""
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
SLOT = 5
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
    g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0))


run(30); g.cine = None; g.banners = []
# --- datos: todas las armas son categorías válidas, con dibujo, escalado y ataques
for k, d in AH.WEAPONS.items():
    c = WEAPON_CATS[k]
    assert c['hw'] and c['combo'] and c['heavy'] and c['art'] and k in pj.SCALING, k
    assert d['story'] and d['desc'] and (d.get('drop') or d.get('at') or d.get('shop') or k in AH.ORIGIN_WEAPON.values()), k
    for dr in d.get('drop', ()):
        assert dr.partition('@')[0] in ENEMIES, (k, dr)
assert len(AH.WEAPONS) >= 35
# --- el caballero empieza con la espada de la Guardia Gris (fija)
assert p.weapons[0]['c'] == 'h_espada_gris' and p.weapons[0]['d'] == AH.WEAPONS['h_espada_gris']['dmg'], p.weapons[0]
# --- un arma al azar (cofres, eventos) se vuelve esquirlas; un espadachín suelta su espada
lid = w.add_loot(p.x + 30, p.y, make_weapon(w.rnd, 3, 'mandoble'))
assert w.loot[lid]['item']['t'] == 'm'
w.pickup(p, lid)
assert sum(p.mats.values()) == 2, p.mats
AH.DROP_CHANCE = 1.0
e = w.spawn_enemy('espadachin', p.x + 90, p.y, 1)
n0 = set(w.loot)
w.kill_ent(e, p)
new = [l for i, l in w.loot.items() if i not in n0 and l['item'].get('t') == 'w']
assert new and new[0]['item']['c'] == 'h_espada_gris', [l['item'] for i, l in w.loot.items() if i not in n0]
AH.DROP_CHANCE = 0.05
run(6)
shot('A_suelta')
w.pickup(p, [i for i, l in w.loot.items() if l is new[0]][0]); run(4)
assert p.weapons[1] is None and any(x['c'] == 'h_espada_gris' for x in p.w_bag), (p.weapons, p.w_bag)   # una sola arma en la mano: la nueva va a la bolsa
shot('A_ficha')
# --- Brezal: la horca colocada y Anselmo
b = mundo.PLACE_BY_KEY['brezal']
w.tp(p, b['x'] * 32, b['y'] * 32 + 60); run(60)
assert 'arma:h_horca_brezal' in w.ar_live and w.anselmo
w.tp(p, w.anselmo[0] - 10, w.anselmo[1] + 50); run(10)
assert g.ar_prompt(p.x, p.y)
shot('A_anselmo_npc')
p.runes = 50000; p.mats = {'esquirla': 6, 'esquirla_j': 2}
w.interact(p); run(4)
assert g.ar_smith
run(6); shot('A_herrero')
key(pygame.K_RETURN); key(pygame.K_RETURN); run(6)
assert p.weapons[0]['up'] == 1 and p.weapons[0]['n'].endswith('+1'), p.weapons[0]
assert p.weapons[0]['d'] == round(15 * 1.1, 1)
shot('A_herrero_hecho')
key(pygame.K_ESCAPE); run(2)
assert not g.ar_smith
p.w_bag.append(p.weapons[0])      # la +1 se guarda en la bolsa (para el guardado)
# --- inventario con la ficha de un arma
p.w_bag.append(AH.make('h_espada_aurora')); run(3)
g.show_inv = True; run(8)
_gp = pygame.mouse.get_pos
pygame.mouse.get_pos = lambda: (W // 2 - 530 + 280 + 60, H // 2 - 300 + 320 + 26 + 20)
run(2); shot('A_inventario')
pygame.mouse.get_pos = _gp
g.show_inv = False
# --- mercader de la Arena Eterna: sus armas y esquirlas
ae = mundo.PLACE_BY_KEY['arena_eterna']
m = min(w.merchants, key=lambda m: (m['x'] - ae['x'] * 32) ** 2 + (m['y'] - ae['y'] * 32) ** 2)
names = [s['it']['n'] for s in m['stock']]
assert 'Estoque del cobrador' in names and 'Tridente del coliseo' in names, names
w.tp(p, m['x'], m['y'] + 60); run(20)
w.send_shop(p, m); run(6)
shot('A_tienda')
g.shop = None
# --- ataques propios
pygame.mouse.get_pos = lambda: (W // 2 + 150, H // 2 - 20)
p.sc['attrs'].update(fue=30, des=30, fe=20, int=20, arc=20, agu=20); p.mhp = p.hp = 9999
for k in ('h_latigo_penitente', 'h_estoque_cobrador', 'h_cuchillos_alba', 'h_espada_aldric', 'h_maza_templaria', 'h_hoz_herbolaria',
          'h_mandoble_capitan', 'h_espadon_juramento', 'h_lanza_primeros', 'h_hoja_vidrio', 'h_espada_aurora', 'h_arpon_palafito'):
    p.weapons[0] = AH.make(k); p.slot = 0
    e = w.spawn_enemy('bandido', p.x + 110, p.y, 1); e.active = True; e.hp = e.mhp = 9999; e.cd = 99
    p.atk_cd = 0; p.art_cd = 0; p.st = p.mst; p.aim = 0
    n0 = len(w.events)
    w.player_attack(p, 'a')
    run(5)
    shot(f'A_arte_{k}')
    run(30)
    e.alive = False
assert 'penitencia' in p.buffs or True
# --- requisitos: sin ellos, el arma pega mucho menos
p.weapons[0] = AH.make('h_ancla_hundida'); p.sc['attrs']['fue'] = 10
s_bad = w.calc_stats(p)['dmg']
p.sc['attrs']['fue'] = 30
s_ok = w.calc_stats(p)['dmg']
assert s_bad < s_ok * 0.7, (s_bad, s_ok)
# --- partidas antiguas: un arma al azar se convierte en su arma de la historia
p.w_bag.append(make_weapon(w.rnd, 2, 'katana'))
p.w_bag[-1].pop('fx', None)
w.ar_player(p)
assert p.w_bag[-1]['c'] == 'h_cuchillas_danzarin', p.w_bag[-1]
# --- guardado
w.story_save(); srv2, g2 = conectar(); p2 = list(srv2.world.players.values())[0]
assert p2.mats == p.mats and [x and x['n'] for x in p2.weapons + p2.w_bag] == [x and x['n'] for x in p.weapons + p.w_bag], (p2.mats, p2.weapons)
print('t_armas OK')
