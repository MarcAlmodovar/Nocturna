"""Escritos (2026-12-09, paso 6b–6c): calcar inscripciones de los Primeros, que Mirla las traduzca, y guardar libros."""
import os, sys, math
os.environ['NOCTURNA_SIN_PROLOGO'] = '1'; os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
import heroe, personaje as pj, mundo
import historia_guardado as hg
from collections import Counter
OUT = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT, exist_ok=True)
screen = pygame.display.set_mode((W, H)); F = Fonts(); sfx = Sfx()
SLOT = 17
hg.delete(SLOT)
SC = pj.clean_sc({'origin': 'caballero', 'name': 'Bruno', 'look': heroe.random_look(__import__('random').Random(7)), 'memento': 'nada'})
hg.new_slot(SLOT, SC)
srv = Server('t', lan=False, story=SLOT); conn = srv.add_local()
conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia', 'sc': SC})
for _ in range(10): srv.update(0.02)
msgs = conn.recv(); wi = [i for i, m in enumerate(msgs) if m.get('t') == 'welcome'][-1]
cl = GameClient(screen, conn, msgs[wi], srv, sfx, F, 'T', msgs[wi + 1:])
w = srv.world
p = list(w.players.values())[0]
w.j_done.add('osric')          # II-d: en la explanada del Sepulturero se lee después de vencerle (si no, su niebla)
p.inv = 9999


def run(sec, cap=None):
    for i in range(int(sec * 30)):
        cl.frame(1 / 30, [])
    if cap:
        pygame.image.save(screen, os.path.join(OUT, cap))

import escritos as ES
import historia_guardado as hg_
pts = {(q[4], q[5]): q for q in cl.si_pts()}


def leer(site, mark):
    x, y = pts[(site, mark)][:2]
    w.tp(p, x, y + 20)
    for _ in range(20):
        mundo.prefetch(int(x // 32), int(y // 32), 2)
    run(0.6)
    for j in list(w.ents):
        if w.ents[j].team == 'e':
            w.ents[j].alive = False
            del w.ents[j]
    cl.vc_dlg = None
    assert cl.si_key_e(), (site, mark)


# 1) las inscripciones se calcan al leerlas
for k, (site, mark, name, _) in ES.MURALES.items():
    leer(site, mark)
    assert cl.es_state().get(k) == 'c', k
print('calcadas', cl.es_state())
# 2) Mirla las traduce (frase a frase, con [E]) en vez de abrir su menú
assert cl.es_mirla()
n = 1 + len(cl.es_queue)
assert n == sum(len(v[3]) for v in ES.MURALES.values()), n
said = [cl.vc_dlg['text']]
while cl.es_key_e() and cl.vc_dlg:
    said.append(cl.vc_dlg['text'])
print('Mirla dice', len(said), 'frases; la primera:', said[0][:60])
assert len(said) == n and all(v == 't' for v in cl.es_state().values())
assert not cl.es_mirla()                      # ya no queda nada: se abre su menú de siempre
# 3) los libros se guardan al leerlos (en los sitios y en el castillo)
leer('atalaya_brezo', '1'); leer('cabana_monteros', '1')
leer('garita_diezmo', '1'); leer('choza_bruja', '1')          # II-c
leer('explanada_sepulturero', '3'); leer('osario_lazaro', '1')          # II-d
leer('fielato_oro', '2'); leer('caravana_enterrada', '3')          # III-a
cl.es_cg_text('libro'); cl.es_cg_text('cartas'); cl.es_cg_text('carro')
cl.es_cg_text('cuaderno'); cl.es_cg_text('granero')          # el castillo entero (2026-12-12)
print('libros', cl.es_books())
assert sorted(cl.es_books()) == sorted(ES.LIBROS)
for k in ES.LIBROS:
    name, text = cl.es_book_text(k)
    assert name and len(text) > 40, k
# 4) se guarda con el mapa de la ranura
cl.story_save_map()
m = hg_.load_map()
assert m.get('murales') == cl.es_state() and m.get('libros') == cl.es_books()
print('t_escritos OK')
