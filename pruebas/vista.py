"""Capturas del modo historia (V_*.png en capturas): un lugar o sitio por nombre, o una casilla «x,y».
Uso: .venv/bin/python pruebas/vista.py castillo brezal 1184,3808"""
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
SLOT = 11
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
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode='', scancode=0)])
    g.frame(1 / 30, [pygame.event.Event(pygame.KEYUP, key=k, mod=0, unicode='', scancode=0)])


import collections
import castillo as CG
import jefes as J
from data import TILE


import misiones as MS
import sys
run(30); g.cine = None; g.banners = []; g.pr_dlg = []
pts = {'bosque': mundo.anchor_pt('claro_ciervo', -40, -60), 'brezal': mundo.anchor_pt('brezal', 0, 40),
       'puerto': mundo.anchor_pt('puerto', 0, 0), 'espigal': mundo.anchor_pt('espigal', 0, 0),
       'pradera': mundo.anchor_pt('brezal', -200, -150), 'umbrio': mundo.anchor_pt('aldea_desc', 120, 200),
       'perrera': mundo.anchor_pt('perrera', 0, 0), 'castillo': mundo.anchor_pt('castillo_gris', 0, 90)}
for k in (sys.argv[1:] or pts):
    if ',' in k:
        a_, b_ = k.split(',')
        x, y = int(a_) * 32 + 16, int(b_) * 32 + 16
        k = k.replace(',', '_')
    elif k in pts:
        x, y = pts[k]
    else:
        x, y = mundo.anchor_pt(k, 0, 0)       # cualquier lugar o sitio por su clave
    w.tp(p, x, y)
    for _ in range(40):
        mundo.prefetch(x // 32, y // 32, 2)
    run(50)
    g.banners = []
    run(5)
    shot('V_' + k)
print('ok')
