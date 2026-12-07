# -*- coding: utf-8 -*-
"""H2: el creador de personajes responde a ratón y teclado sin fallar, y lo que devuelve es válido."""
import os, sys, time
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'; os.environ['NOCTURNA_SIN_MUSICA'] = '1'
os.environ['HOME'] = '/tmp/nocturna_pruebas/home'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame
import main, creador, aspecto as A, personaje as pj, retrato
E = pygame.event.Event
app = main.App()
c = creador.Creator(app)
hit = c.draw(app.screen, 0.016)


def send(ev):
    global hit
    a = c.event(ev, hit)
    if a is not None:
        a = a if isinstance(a, tuple) else (a,)
        rows = c.rows()
        if a[0] == 'slider':
            c.sel = a[1]; c.save_undo(); c.drag = (a[1], a[2])
            c.set_look(rows[a[1]][1], c.slider_at(a[2], ev.pos[0]), False, False)
        elif a[0] == 'tab':
            c.set_tab(a[1])
        elif a[0] == 'random':
            c.randomize()
        elif a[0] == 'random_tab':
            c.randomize(creador.TABS[c.tab])
        elif a[0] == 'default':
            k = rows[a[1]][1]
            c.set_look(k, A.LOOK_BY_KEY[k][5])
    hit = c.draw(app.screen, 0.016)
    return a


def key(k, mod=0):
    pygame.key.set_mods(mod)
    r = send(E(pygame.KEYDOWN, key=k, mod=mod, unicode='', scancode=0))
    pygame.key.set_mods(0)
    return r


# pestaña Cuerpo y arrastrar la complexión
key(pygame.K_TAB)
assert creador.TABS[c.tab] == 'Cuerpo'
bar = [h for h in hit if h[1][0] == 'slider' and h[1][1] == 0][0][1][2]
send(E(pygame.MOUSEBUTTONDOWN, button=1, pos=(bar.x + 2, bar.centery)))
assert A.get(c.look, 'build') <= 2, A.get(c.look, 'build')
send(E(pygame.MOUSEMOTION, pos=(bar.right, bar.centery), rel=(1, 0), buttons=(1, 0, 0)))
assert A.get(c.look, 'build') == 100
send(E(pygame.MOUSEBUTTONUP, button=1, pos=(bar.right, bar.centery)))
assert c.drag is None
# clic derecho: por defecto
send(E(pygame.MOUSEBUTTONDOWN, button=3, pos=(bar.centerx, bar.centery)))
assert A.get(c.look, 'build') == A.DEFAULT_LOOK['build']
# teclado: ↓ y ← → (Mayús de 1 en 1)
key(pygame.K_DOWN)
v = A.get(c.look, 'muscle')
key(pygame.K_RIGHT)
assert A.get(c.look, 'muscle') == min(100, v + 5)
key(pygame.K_LEFT, pygame.KMOD_SHIFT)
assert A.get(c.look, 'muscle') == min(100, v + 5) - 1
# deshacer
key(pygame.K_z, pygame.KMOD_CTRL)
assert A.get(c.look, 'muscle') == min(100, v + 5)
# cada pestaña: azar de la pestaña, rueda y recorrer todas sus filas
for i in range(len(creador.TABS)):
    c.set_tab(i)
    hit = c.draw(app.screen, 0.016)
    if creador.TABS[i] in A.LOOK_TABS:
        before = {k: v for k, v in c.look.items() if A.LOOK_BY_KEY[k][4] != creador.TABS[i]}
        c.randomize(creador.TABS[i])
        assert all(c.look[k] == v for k, v in before.items()), 'el azar de una pestaña cambia otras'
    pygame.mouse.set_pos(creador.PANEL.center)
    send(E(pygame.MOUSEWHEEL, x=0, y=-3, flipped=False, precise_x=0.0, precise_y=-3.0))
    for _ in range(len(c.rows()) + 1):
        key(pygame.K_DOWN)
        key(pygame.K_RIGHT)
    pygame.image.save(app.screen, f'/tmp/nocturna_pruebas/capturas/H2_creador_tab{i}.png')
# todo al azar muchas veces: el retrato nunca falla y lo que sale es válido
import random
t0 = time.time()
for n in range(40):
    c.randomize()
    c.origin = pj.ORIGIN_ORDER[n % len(pj.ORIGIN_ORDER)]
    c.draw(app.screen, 0.016)
print('retrato al azar: %.0f ms' % ((time.time() - t0) * 1000 / 40))
sc = c.result()
assert sc and sc['look'] == A.clean(c.look), 'el aspecto no llega entero'
assert pj.clean_sc({'origin': 'ladron', 'look': {'hair': 'x', 'skin': 999, 'raro': 3}})['look']['skin'] == 999 % len(A.SKINS)
# nombre
c.set_tab(0)
hit = c.draw(app.screen, 0.016)
r = [h for h in hit if h[1][0] == 'name'][0][0]
c.name = ''
a = send(E(pygame.MOUSEBUTTONDOWN, button=1, pos=r.center))
c.name_on = True
send(E(pygame.TEXTINPUT, text='Íñigo'))
assert c.result()['name'] == 'Íñigo'
print('ok')
