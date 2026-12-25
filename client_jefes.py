# -*- coding: utf-8 -*-
"""Modo historia (H3): jefes en el cliente (mixin de GameClient).

- Dibujo de los jefes con poses: el servidor dice qué pose y cuánto lleva; aquí se pasa suavemente de una pose a otra
  (preparación lenta, golpe rapidísimo, espera temblando) moviendo manos y armas del muñeco de gfx34.
- Muro de niebla de las arenas, aviso [E], frases de los jefes como subtítulos, tajos y dagas de luz.
"""
import math
import random
import pygame
import gfx
import gfx34
from gfx import shade, mix
import jefes as J
from data import BOSSES

W, H = 1280, 720
PY = gfx34.PROJ_Y

# fotograma clave: mano derecha y mano izquierda = (ángulo respecto a la mirada, distancia, altura, ángulo del arma,
# arma hacia arriba (+) o hacia abajo (-)); cuerpo = (inclinación, agacharse, salto, giro)
_I = {'gaspar': ((0.9, 11, -2, 0.7, -0.35), (-0.9, 10, 0, -0.3, 0.0)),
      'ulric': ((1.0, 12, 0, 0.5, -0.2), (-1.0, 12, 0, -0.5, -0.2)),
      'bestia': ((0.7, 14, -5, 0.5, -0.4), (-0.7, 14, -5, -0.5, -0.4)),     # encorvado, las zarpas colgando delante
      'corvina': ((0.55, 14, 2, 0.25, -0.1), (-2.5, 6, 4, -2.2, 0.0)),
      'lisandro': ((0.6, 16, -8, 0.4, -0.6), (-0.6, 16, -8, -0.4, -0.6))}     # agazapado, las manos casi en el suelo      # en guardia de esgrima: la otra mano a la espalda
KF = {
    'gaspar': {
        'over_w': ((0.25, 5, 24, 0.0, 1.0), (-0.9, 9, 2, -0.4, 0.0), (-3, 0, 0, 0)),
        'over_h': ((0.25, 4, 28, 0.0, 1.0), (-1.0, 9, 3, -0.4, 0.0), (-5, 0, 0, 0)),
        'over_s': ((0.05, 24, -6, 0.0, -0.75), (-1.2, 8, 0, -0.6, 0.0), (9, 5, 0, 0)),
        'over_r': ((0.15, 22, -8, 0.1, -0.8), (-1.1, 8, 0, -0.5, 0.0), (5, 3, 0, 0)),
        'side_w': ((2.3, 12, 6, 2.7, 0.1), (-0.6, 9, 2, -0.2, 0.0), (-2, 0, 0, -0.4)),
        'side_s': ((-1.5, 18, 4, -1.7, 0.0), (-1.9, 8, 0, -2.4, 0.0), (6, 2, 0, 0.5)),
        'back_w': ((-1.6, 14, 6, -2.2, 0.1), (-1.2, 8, 0, -1.0, 0.0), (0, 0, 0, 0.5)),
        'back_s': ((1.7, 18, 4, 2.0, 0.0), (-0.8, 8, 0, -0.6, 0.0), (5, 2, 0, -0.4)),
        'stab_w': ((1.0, 10, -2, 0.8, -0.4), (-1.5, 6, 4, -2.9, 0.0), (-3, 2, 0, -0.5)),
        'stab_s': ((1.2, 9, -2, 1.0, -0.4), (-0.05, 26, 4, 0.0, 0.0), (10, 3, 0, 0.4)),
        'thr_w': ((1.0, 10, -2, 0.8, -0.4), (-2.2, 9, 18, -2.6, 0.5), (-3, 0, 0, -0.4)),
        'thr_s': ((1.0, 10, -2, 0.8, -0.4), (-0.2, 22, 10, -0.1, 0.1), (5, 0, 0, 0.3)),
        'jump_w': ((0.2, 6, 22, 0.0, 1.0), (-1.0, 9, 2, -0.5, 0.0), (0, 8, 0, 0)),
        'jump_a': ((0.2, 6, 26, 0.0, 1.0), (-1.0, 9, 4, -0.5, 0.0), (0, 0, 38, 0)),
        'jump_s': ((0.05, 24, -8, 0.0, -0.8), (-1.2, 8, 0, -0.6, 0.0), (8, 8, 0, 0)),
        'stagger': ((1.2, 12, -6, 1.0, -0.8), (-1.2, 12, -6, -1.0, -0.8), (-5, 8, 0, 0)),
        'kneel': ((0.6, 16, -10, 0.4, -0.9), (-0.8, 8, -4, -0.4, -0.5), (3, 13, 0, 0)),
        'taunt': ((1.0, 10, -2, 0.9, -0.5), (-0.4, 10, 14, -0.8, 0.6), (-2, 0, 0, 0)),
        'summon': ((1.0, 10, -2, 0.9, -0.5), (-0.3, 8, 32, -0.2, 1.0), (-4, 0, 0, 0)),
        'gold_w': ((1.0, 10, -2, 0.9, -0.4), (-0.2, 5, 28, 0.0, 1.0), (-4, 0, 0, 0)),
        'gold_s': ((1.0, 10, -2, 0.9, -0.4), (-0.05, 26, -6, 0.0, -0.75), (9, 6, 0, 0)),
    },
    'ulric': {
        'cross_w': ((1.9, 14, 16, 2.0, 0.5), (-1.9, 14, 16, -2.0, 0.5), (-3, 0, 0, 0)),
        'cross_s': ((-0.5, 20, 2, -1.0, 0.0), (0.5, 20, 2, 1.0, 0.0), (8, 2, 0, 0)),
        'side_w': ((2.3, 12, 8, 2.6, 0.2), (-0.9, 10, 2, -0.7, 0.0), (-2, 0, 0, -0.4)),
        'side_s': ((-1.3, 19, 2, -1.6, 0.0), (-1.0, 10, 0, -0.9, 0.0), (6, 2, 0, 0.4)),
        'back_w': ((0.9, 10, 2, 0.7, 0.0), (-2.3, 12, 8, -2.6, 0.2), (-2, 0, 0, 0.4)),
        'back_s': ((1.0, 10, 0, 0.9, 0.0), (1.3, 19, 2, 1.6, 0.0), (6, 2, 0, -0.4)),
        'reap_w': ((1.6, 20, 0, 1.6, 0.0), (-1.6, 20, 0, -1.6, 0.0), (0, 9, 0, 0)),
        'reap_s': ((1.6, 21, 0, 1.6, 0.0), (-1.6, 21, 0, -1.6, 0.0), (0, 8, 0, 0)),
        'hook_w': ((2.0, 10, 10, 2.4, 0.3), (-2.0, 10, 10, -2.4, 0.3), (-4, 5, 0, 0)),
        'hook_s': ((0.3, 22, 4, 0.1, 0.0), (-0.3, 22, 4, -0.1, 0.0), (10, 2, 0, 0)),
        'jump_w': ((2.4, 10, 16, 2.7, 0.6), (-2.4, 10, 16, -2.7, 0.6), (0, 9, 0, 0)),
        'jump_a': ((2.4, 10, 20, 2.7, 0.7), (-2.4, 10, 20, -2.7, 0.7), (0, 0, 44, 0)),
        'jump_s': ((0.4, 22, -6, 0.2, -0.6), (-0.4, 22, -6, -0.2, -0.6), (8, 10, 0, 0)),
        'over_r': ((0.6, 16, -6, 0.3, -0.7), (-0.6, 16, -6, -0.3, -0.7), (4, 4, 0, 0)),
        'stagger': ((1.2, 12, -6, 1.0, -0.8), (-1.2, 12, -6, -1.0, -0.8), (-5, 8, 0, 0)),
        'kneel': ((0.6, 16, -10, 0.4, -0.9), (-0.6, 16, -10, -0.4, -0.9), (3, 13, 0, 0)),
        'taunt': ((0.6, 12, 16, 0.4, 0.7), (-1.0, 12, 0, -0.5, -0.2), (-2, 0, 0, 0)),
        'summon': ((1.2, 10, 30, 0.8, 1.0), (-1.2, 10, 30, -0.8, 1.0), (-4, 0, 0, 0)),
    },
}
KF['bestia'] = {
    # zarpazos: la zarpa sale de atrás y arriba y cruza por delante
    'side_w': ((2.2, 14, 14, 2.6, 0.3), (-0.6, 13, -2, -0.4, -0.2), (-3, 4, 0, -0.5)),
    'side_s': ((-1.2, 22, 2, -1.5, 0.0), (-0.8, 13, -4, -0.6, -0.3), (7, 6, 0, 0.5)),
    'back_w': ((0.6, 13, -2, 0.4, -0.2), (-2.2, 14, 14, -2.6, 0.3), (-3, 4, 0, 0.5)),
    'back_s': ((0.8, 13, -4, 0.6, -0.3), (1.2, 22, 2, 1.5, 0.0), (7, 6, 0, -0.5)),
    # a cuatro patas: rasca el suelo y embiste
    'stab_w': ((0.35, 16, -14, 0.2, -0.9), (-0.35, 16, -14, -0.2, -0.9), (-4, 14, 0, 0)),
    'stab_s': ((0.25, 22, -16, 0.1, -0.9), (-0.25, 22, -16, -0.1, -0.9), (12, 16, 0, 0)),
    # se levanta sobre las patas de atrás y cae con las dos zarpas
    'over_w': ((0.5, 8, 30, 0.3, 1.0), (-0.5, 8, 30, -0.3, 1.0), (-6, -3, 0, 0)),
    'over_h': ((0.5, 7, 34, 0.3, 1.0), (-0.5, 7, 34, -0.3, 1.0), (-8, -4, 0, 0)),
    'over_s': ((0.3, 24, -10, 0.1, -0.8), (-0.3, 24, -10, -0.1, -0.8), (11, 12, 0, 0)),
    'over_r': ((0.5, 18, -12, 0.3, -0.8), (-0.5, 18, -12, -0.3, -0.8), (5, 10, 0, 0)),
    'jump_w': ((0.4, 14, -12, 0.2, -0.8), (-0.4, 14, -12, -0.2, -0.8), (0, 15, 0, 0)),
    'jump_a': ((0.6, 12, 22, 0.4, 0.8), (-0.6, 12, 22, -0.4, 0.8), (0, 0, 46, 0)),
    'jump_s': ((0.3, 24, -12, 0.1, -0.8), (-0.3, 24, -12, -0.1, -0.8), (8, 14, 0, 0)),
    # el rugido: brazos abiertos, la cabeza atrás
    'summon': ((1.9, 16, 12, 2.2, 0.4), (-1.9, 16, 12, -2.2, 0.4), (-7, -2, 0, 0)),
    'taunt': ((1.6, 14, 6, 1.8, 0.2), (-1.6, 14, 6, -1.8, 0.2), (-4, 2, 0, 0)),
    # llora: de rodillas, con las zarpas tapándose la cara
    'kneel': ((0.4, 5, 26, 0.2, 0.9), (-0.4, 5, 26, -0.2, 0.9), (4, 15, 0, 0)),
    'stagger': ((1.3, 14, -6, 1.0, -0.8), (-1.3, 14, -6, -1.0, -0.8), (-6, 9, 0, 0)),
}
# Lisandro: se mueve como la Bestia (a medias a cuatro patas), pero gira con la cadena rota cuando tiene rabia
KF['lisandro'] = dict(KF['bestia'])
KF['lisandro'].update({
    'flurry_w': ((1.4, 10, 6, 1.6, 0.0), (-1.4, 10, 6, -1.6, 0.0), (0, 10, 0, 0)),
    'flurry_s': ((1.6, 22, 6, 1.6, 0.0), (-1.6, 20, 6, -1.6, 0.0), (0, 8, 0, 0)),
    'over_w': ((0.9, 10, 30, 0.6, 1.0), (-0.6, 13, -4, -0.4, -0.3), (-5, 2, 0, 0)),      # la cadena, como un látigo
    'over_s': ((0.1, 24, 2, 0.0, 0.0), (-0.6, 13, -4, -0.4, -0.3), (8, 6, 0, 0)),
    'idle': ((0.6, 16, -8, 0.4, -0.6), (-0.6, 16, -8, -0.4, -0.6), (2, 8, 0, 0)),
    'over_r': ((0.6, 16, -8, 0.4, -0.6), (-0.6, 16, -8, -0.4, -0.6), (3, 9, 0, 0)),
})
_CL = (-2.5, 6, 4, -2.2, 0.0)       # Corvina: la mano libre, a la espalda
KF['corvina'] = {
    'side_w': ((2.1, 12, 8, 2.5, 0.2), _CL, (-2, 1, 0, -0.4)),
    'side_s': ((-1.3, 20, 3, -1.5, 0.0), _CL, (7, 2, 0, 0.5)),
    'back_w': ((-1.4, 12, 6, -2.0, 0.1), _CL, (-1, 1, 0, 0.5)),
    'back_s': ((1.5, 20, 3, 1.8, 0.0), _CL, (7, 2, 0, -0.5)),
    'stab_w': ((0.35, 5, 4, 0.0, 0.0), (-2.0, 10, 10, -1.6, 0.3), (-5, 5, 0, -0.3)),
    'stab_s': ((0.05, 28, 3, 0.0, 0.0), (-2.6, 12, 8, -2.4, 0.2), (13, 7, 0, 0.2)),
    'over_r': ((0.5, 15, 0, 0.3, -0.2), _CL, (2, 1, 0, 0)),
    'vanish': ((1.8, 14, 22, 2.0, 0.6), (-1.8, 14, 22, -2.0, 0.6), (-4, 6, 0, 0)),
    'appear': ((0.3, 8, 2, 0.1, 0.0), (-1.9, 12, 8, -1.8, 0.2), (2, 12, 0, 0)),
    'summon': ((0.6, 14, -6, 0.4, -0.6), (-0.3, 8, 34, -0.2, 1.0), (-3, 0, 0, 0)),
    'taunt': ((0.15, 8, 16, 0.0, 1.0), _CL, (-2, 0, 0, 0)),             # el saludo de esgrima, la hoja delante de la cara
    'flurry_w': ((1.2, 8, 4, 1.6, 0.0), (-1.2, 8, 4, -1.6, 0.0), (0, 9, 0, 0)),
    'flurry_s': ((1.6, 22, 4, 1.6, 0.0), (-1.6, 18, 4, -1.6, 0.0), (0, 6, 0, 0)),
    'stagger': ((1.2, 12, -6, 1.0, -0.8), (-1.2, 12, -6, -1.0, -0.8), (-5, 8, 0, 0)),
    'kneel': ((0.6, 16, -10, 0.4, -0.9), (-0.6, 12, -4, -0.4, -0.5), (3, 13, 0, 0)),
    'rise': ((0.55, 14, 2, 0.25, -0.1), _CL, (0, 4, 0, 0)),
}
# II-b, los Hermanos Sanguijuela: Abdón lleva el garfio con las dos manos, como un barquero; Senén pincha como Corvina
_I['abdon'] = ((0.7, 13, 0, 0.5, -0.1), (-0.4, 12, 2, 0.3, 0.0))
_I['senen'] = ((0.6, 12, 0, 0.3, -0.2), (-0.9, 9, 2, -0.6, 0.0))
KF['abdon'] = dict(KF['gaspar'])
KF['abdon'].update({k_: KF['ulric'][k_] for k_ in ('hook_w', 'hook_s', 'summon', 'kneel', 'taunt')})
KF['abdon']['hook_s'] = ((0.05, 26, 4, 0.0, 0.0), (-0.2, 20, 4, -0.05, 0.0), (12, 2, 0, 0))     # el garfio, a fondo
KF['senen'] = dict(KF['corvina'])
KF['senen'].update({k_: KF['gaspar'][k_] for k_ in ('thr_w', 'thr_s', 'jump_w', 'jump_a', 'jump_s')})
KF['senen'].update({
    'stab_w': ((0.4, 6, 4, 0.1, 0.0), (-0.9, 9, 2, -0.6, 0.0), (-4, 5, 0, -0.3)),
    'stab_s': ((0.05, 24, 3, 0.0, 0.0), (-1.0, 9, 2, -0.7, 0.0), (11, 6, 0, 0.2)),
    'taunt': ((0.6, 12, 0, 0.3, -0.2), (-0.1, 10, 22, -0.1, 0.7), (-3, 0, 0, 0)),       # enseña el tarro
    'summon': ((0.4, 10, 24, 0.2, 0.8), (-0.4, 10, 26, -0.2, 0.9), (-6, 0, 0, 0)),      # se bebe la tinaja
})
# II-d, Osric: la pala con las dos manos, como Abdón el garfio; con rabia hace girar el ataúd como Lisandro la cadena
_I['osric'] = _I['abdon']
KF['osric'] = dict(KF['abdon'])
KF['osric'].update({k_: KF['lisandro'][k_] for k_ in ('flurry_w', 'flurry_s')})
# II-e1, Bastian: el mangual en la derecha, como Gaspar el martillo; la antorcha, en alto en la izquierda
_I['bastian'] = ((0.9, 11, -2, 0.7, -0.35), (-0.8, 10, 6, -0.4, 0.6))
KF['bastian'] = dict(KF['gaspar'])
KF['bastian'].update({
    'taunt': ((0.9, 11, -2, 0.7, -0.35), (-0.15, 22, 12, -0.05, 0.1), (-2, 0, 0, 0)),     # te señala con la antorcha
    'summon': ((0.9, 11, -2, 0.7, -0.35), (-0.3, 8, 34, -0.2, 1.0), (-4, 0, 0, 0)),       # levanta la antorcha
    'kneel': ((0.6, 14, -8, 0.4, -0.7), (-0.4, 10, 8, -0.3, 0.8), (3, 13, 0, 0)),         # reza con la antorcha en alto
    'gold_w': ((0.9, 11, -2, 0.7, -0.35), (-0.2, 6, 30, 0.0, 1.0), (-4, 0, 0, 0)),
    'gold_s': ((0.9, 11, -2, 0.7, -0.35), (-0.05, 24, 8, 0.0, 0.0), (8, 4, 0, 0)),
})
# II-e3, Madre Ilse: el cirial derecho en la derecha, como un báculo; la izquierda abierta, para bendecir y para coger
_I['ilse'] = ((0.9, 12, 4, 0.2, 0.9), (-0.9, 10, 2, -0.3, 0.0))
KF['ilse'] = dict(KF['gaspar'])
KF['ilse'].update({
    'cross_w': ((1.9, 17, 14, 2.0, 0.6), (-1.9, 17, 14, -2.0, 0.5), (-3, 0, 0, 0)),     # abre los brazos
    'cross_s': ((0.35, 18, 6, 0.6, 0.4), (-0.35, 18, 6, -0.6, 0.0), (8, 4, 0, 0)),       # ...y los cierra: el abrazo
    'side_w': ((2.3, 14, 8, 2.6, 0.3), (-0.6, 10, 2, -0.3, 0.0), (-2, 0, 0, -0.4)),
    'side_s': ((-1.4, 20, 4, -1.6, 0.0), (-1.9, 9, 0, -2.2, 0.0), (6, 2, 0, 0.5)),
    'jump_w': ((0.9, 12, 8, 0.2, 0.9), (-1.2, 12, 10, -0.6, 0.3), (-4, -2, 7, 0)),       # levanta el pie
    'jump_s': ((0.6, 14, -2, 0.2, 0.7), (-1.0, 12, -4, -0.5, -0.3), (4, 7, 0, 0)),
    'summon': ((0.4, 10, 30, 0.6, 0.3), (-0.8, 10, 8, -0.4, 0.2), (-4, 0, 0, 0)),        # inclina el cirial: gotea
    'kneel': ((0.7, 13, -4, 0.3, 0.8), (-0.7, 12, -4, -0.3, 0.0), (3, 14, 0, 0)),        # de rodillas, reza
    'stab_w': ((0.9, 10, 6, 0.3, 0.9), (-0.9, 10, 4, -0.3, 0.1), (-5, 0, 0, 0)),
    'stab_s': ((0.5, 18, 2, 0.2, 0.4), (-0.5, 18, 2, -0.2, 0.0), (12, 6, 0, 0)),         # se echa hacia delante y resbala
    'spin_w': ((1.6, 16, 6, 1.6, 0.0), (-1.6, 16, 6, -1.6, 0.0), (0, 4, 0, 0)),
    'spin_s': ((1.6, 17, 6, 1.6, 0.0), (-1.6, 17, 6, -1.6, 0.0), (0, 3, 0, 0)),
    'gold_w': ((0.4, 8, 30, 0.2, 1.0), (-0.4, 8, 30, -0.2, 1.0), (-4, 0, 0, 0)),         # los brazos en alto
    'taunt': ((0.9, 12, 4, 0.2, 0.9), (-0.2, 16, 14, -0.1, 0.3), (-2, 0, 0, 0)),         # te llama con la mano
    'rise': ((0.9, 12, 4, 0.2, 0.9), (-0.9, 10, 2, -0.3, 0.0), (0, 5, 0, 0)),
})
# II-g2, la Reina Ahogada: el cántaro en la derecha, cogido por el cuello; la izquierda abierta, como quien llama
_I['reina'] = ((0.8, 12, 2, 0.4, 0.2), (-0.9, 11, 4, -0.4, 0.2))
KF['reina'] = dict(KF['ilse'])
KF['reina'].update({k_: KF['corvina'][k_] for k_ in ('vanish', 'appear')})
KF['reina'].update({
    'thr_w': ((1.4, 10, 18, 1.2, 0.8), (-0.6, 10, 6, -0.3, 0.2), (-4, 0, 0, 0)),       # levanta el cántaro
    'thr_s': ((0.3, 20, 10, 0.2, -0.6), (-0.6, 12, 4, -0.3, 0.1), (6, 2, 0, 0)),        # ...y lo vuelca delante
    'summon': ((0.8, 12, 2, 0.4, 0.2), (-0.1, 20, -4, -0.1, -0.4), (2, 3, 0, 0)),       # señala el agua
    'gold_w': ((0.5, 8, 30, 0.3, 1.0), (-0.5, 8, 30, -0.3, 1.0), (-5, 0, 0, 0)),        # los brazos en alto: canta
    'rise': ((0.8, 12, 2, 0.4, 0.2), (-0.9, 11, 4, -0.4, 0.2), (0, 4, 0, 0)),
})
# III-b, Zahir: la lanza en la derecha (a pie, la cimitarra); la izquierda, en las riendas
_I['zahir'] = ((0.8, 12, 2, 0.35, 0.5), (-0.4, 11, -2, 0.0, 0.0))
KF['zahir'] = dict(KF['gaspar'])
KF['zahir'].update({
    'stab_w': ((0.6, 9, 6, 0.08, 0.1), (-0.4, 10, 0, 0.0, 0.0), (-4, 2, 0, -0.1)),      # baja la lanza
    'stab_s': ((0.3, 20, 3, 0.0, 0.0), (-0.4, 10, 0, 0.0, 0.0), (7, 5, 0, 0)),           # ...y echado sobre el cuello
    'side_w': ((2.1, 13, 10, 2.4, 0.2), (-0.4, 10, 0, 0.0, 0.0), (-3, 0, 0, -0.3)),
    'side_s': ((-1.2, 22, 2, -1.5, 0.0), (-0.9, 9, 0, -0.6, 0.0), (6, 3, 0, 0.4)),
    'thr_w': ((2.0, 10, 22, 0.1, 0.1), (-0.3, 14, 6, 0.0, 0.0), (-5, 0, 0, -0.3)),       # la jabalina, por encima del hombro
    'thr_s': ((0.1, 24, 10, 0.0, 0.0), (-1.2, 9, 0, -0.6, 0.0), (7, 2, 0, 0.3)),
    'taunt': ((1.1, 12, 4, 0.7, 0.7), (-0.15, 18, 2, 0.0, 0.0), (9, 6, 0, 0)),           # se agacha a mirarte la cara
    'summon': ((0.5, 10, 28, 0.2, 1.0), (-0.3, 8, 16, 0.0, 0.4), (-4, 0, 0, 0)),         # levanta la lanza (o silba)
    'jump_w': ((0.7, 12, 12, 0.3, 0.6), (-0.3, 12, 4, 0.0, 0.0), (4, 2, 0, 0)),          # agarrado a la yegua en alto
    'jump_a': ((0.9, 12, 16, 0.5, 0.5), (-0.9, 12, 16, -0.5, 0.5), (4, 0, 34, 0)),
    'jump_s': ((0.3, 20, -2, 0.0, -0.3), (-0.3, 11, 0, 0.0, 0.0), (4, 6, 0, 0)),
    'back_w': ((1.3, 12, 2, 1.2, 0.2), (-0.3, 12, 0, 0.0, 0.0), (4, 3, 0, 0)),
    'back_s': ((1.5, 19, 4, 1.8, 0.0), (-0.3, 12, 0, 0.0, 0.0), (6, 4, 0, -0.3)),
    'spin_w': ((1.6, 14, 2, 1.6, 0.0), (-1.2, 10, 2, -1.0, 0.0), (0, 7, 0, 0)),
    'spin_s': ((1.6, 20, 0, 1.6, 0.0), (-1.6, 12, 0, -1.6, 0.0), (0, 7, 0, 0)),
})
BODY0 = (0, 0, 0, 0)

# estilo del muñeco de cada jefe
STYLE = {
    'ulric': dict(helm='capucha', head=(36, 30, 34), skin=(196, 150, 120), bw=1.25, shw=1.3, armw=1.5, armc=(196, 150, 120),
                  handc=(64, 46, 36), legc=(50, 44, 40), bootc=(36, 30, 26), cape=None, sash=(120, 30, 26), eyes=(16, 12, 12)),
    # Ruperto: un oso de pie, enorme y encorvado, con los jirones del delantal de molinero todavía puestos
    'bestia': dict(helm='calvo', head=(88, 62, 42), skin=(88, 62, 42), eyes=(250, 210, 90), bw=1.75, shw=1.2, armw=2.4, armc=(96, 68, 46),
                   handc=(58, 42, 32), legc=(82, 58, 40), bootc=(52, 38, 28), cape=None, sash=(222, 214, 196)),
    # Lisandro: medio caballero, medio lobo; jubón de la Corona hecho jirones, pelo gris, collar de oro
    'lisandro': dict(helm='calvo', head=(110, 106, 112), skin=(110, 106, 112), eyes=(250, 200, 60), bw=1.35, shw=1.15, armw=1.7,
                     armc=(104, 100, 108), handc=(70, 66, 72), legc=(60, 58, 70), bootc=(40, 38, 44), cape=None,
                     sash=(210, 176, 80), robe=False),
    # Lady Corvina: vestido negro de corte, capa de plumas de cuervo, guantes, el pelo negro recogido y los ojos rojos
    'corvina': dict(head=(226, 212, 204), skin=(226, 212, 204), eyes=(170, 30, 60), bw=0.92, shw=1.05, armw=0.95,
                    armc=(38, 34, 46), handc=(26, 24, 30), legc=(34, 30, 42), bootc=(22, 20, 26), cape=(24, 20, 30),
                    pauldron=True, pauldc=(30, 26, 36), robe=True, sash=(150, 30, 60)),
    'gaspar': dict(helm='yelmo', head=(150, 152, 165), bw=1.15, shw=1.3, armw=1.3, armc=(112, 116, 128), handc=(150, 152, 165),
                   legc=(80, 84, 96), bootc=(60, 62, 72), cape=(64, 68, 86), pauldron=True, pauldc=(160, 164, 178), robe=True,
                   sash=(196, 160, 70)),
}
# Abdón: enorme, calvo y colorado, los brazos al aire, delantal de cuero y botas de pescador hasta la ingle.
# Senén: su gemelo, flaco, con la capucha granate de sangrador y el mandil blanco (manchado) hasta los pies.
STYLE['abdon'] = dict(helm='calvo', head=(196, 150, 128), skin=(196, 150, 128), eyes=(30, 24, 20), bw=1.6, shw=1.3, armw=1.9,
                      armc=(196, 150, 128), handc=(176, 132, 110), legc=(56, 64, 50), bootc=(40, 46, 36), cape=None,
                      sash=(110, 80, 52), robe=False)
STYLE['senen'] = dict(helm='capucha', head=(110, 40, 44), skin=(214, 190, 172), eyes=(30, 20, 20), bw=0.95, shw=1.0, armw=1.0,
                      armc=(110, 40, 44), handc=(214, 190, 172), legc=(80, 44, 44), bootc=(40, 30, 28), cape=None,
                      sash=(214, 200, 176), robe=True)
# Osric: un hombretón encorvado, con capucha de saco, la cara blanca de no ver el sol, el delantal de cuero hasta los pies
STYLE['osric'] = dict(helm='capucha', head=(74, 62, 50), skin=(206, 194, 180), eyes=(24, 20, 18), bw=1.7, shw=1.4, armw=2.0,
                      armc=(84, 74, 62), handc=(150, 130, 110), legc=(60, 52, 44), bootc=(40, 34, 28), cape=None,
                      sash=(120, 92, 62), robe=True)
# Bastian: un monje enorme con la capucha y la capa rojas de la Inquisición, hábito negro y un cordón de oro
STYLE['bastian'] = dict(helm='capucha', head=(150, 34, 28), skin=(220, 204, 190), eyes=(40, 44, 56), bw=1.5, shw=1.35,
                        armw=1.6, armc=(44, 38, 42), handc=(70, 52, 42), legc=(40, 34, 38), bootc=(30, 26, 28),
                        cape=(120, 28, 24), sash=(200, 170, 90), robe=True)
# Madre Ilse: enorme, de cera amarilla; el hábito y el manto blancos de la Iglesia, ya fundidos con la cera, y el cordón
# rojo de la Llama. Lleva la toca y la corona de velas (client_ilse.il_extra)
STYLE['ilse'] = dict(helm='calvo', head=(236, 222, 186), skin=(236, 222, 186), eyes=(196, 176, 134), bw=1.7, shw=1.35,
                     armw=1.7, armc=(232, 220, 190), handc=(236, 222, 186), legc=(218, 202, 162), bootc=(204, 186, 146),
                     cape=(240, 232, 210), sash=(180, 44, 34), robe=True)
# La Reina Ahogada: gris azulada y blanda de tanto tiempo en el agua; vestido de reina verde mar con algas, manto verde
# oscuro y cinturón de oro sin brillo. El pelo que flota y la corona de olas van en client_reina.rn_extra
STYLE['reina'] = dict(helm='calvo', head=(168, 186, 186), skin=(168, 186, 186), eyes=(226, 246, 250), bw=1.45, shw=1.2,
                      armw=1.3, armc=(62, 104, 104), handc=(168, 186, 186), legc=(52, 90, 92), bootc=(40, 66, 70),
                      cape=(34, 62, 66), sash=(170, 150, 96), robe=True)
# Zahir: la túnica de guía, desteñida de sol, con las mangas (para que se lean contra la arena), la faja y la capa añiles; el turbante, el velo y los ojos van en
# client_zahir.zh_extra
STYLE['zahir'] = dict(helm='calvo', head=(92, 60, 42), skin=(92, 60, 42), eyes=(255, 214, 120), bw=1.2, shw=1.25, armw=1.25,
                      armc=(66, 84, 136), handc=(110, 74, 52), legc=(120, 100, 76), bootc=(70, 48, 34), cape=(38, 50, 92),
                      sash=(44, 58, 104), robe=False)
GOLDL = (255, 222, 120)


def _ease_in_out(t):
    return t * t * (3 - 2 * t)


def _ease_out(t):
    return 1 - (1 - t) ** 3


def _lerp(a, b, t):
    return a + (b - a) * t


def _lerp_kf(a, b, t):
    return tuple(tuple(_lerp(x, y, t) for x, y in zip(pa, pb)) for pa, pb in zip(a, b))


class JefesUI:
    # ---------------------------------------------------------------- estado
    def jf_init(self):
        self.jf = {}            # id de jefe -> estado de la animación
        self.jf_sub = None      # [nombre, frase, tiempo]
        self.jf_intro = None    # presentación del jefe (la primera vez que cruzas su niebla)
        self.jf_epi = None      # su epitafio cuando cae: [texto, tiempo]
        self.jf_fx = []
        self.jf_fog = None
        self.jf_dead = []       # jefes cayendo (animación de muerte)
        self.jf_dead_n = 0

    def jf_kf(self, kind, pose):
        base = _I.get(kind, _I['gaspar'])
        k = KF.get(kind, {}).get(pose)
        if k is None:
            return (base[0], base[1], BODY0)
        return k

    def jf_state(self, v, kind, dt):
        """Fotograma clave actual del jefe v (pasa suavemente de la pose anterior a la nueva)."""
        d = v.d
        pose = J.POSES[d[14]] if len(d) > 16 and 0 <= d[14] < len(J.POSES) else 'idle'
        pp, pdur = (d[15], d[16]) if len(d) > 16 else (1.0, 1.0)
        st = self.jf.get(d[0])
        if st is None:
            kf = self.jf_kf(kind, pose)
            st = self.jf[d[0]] = {'pose': pose, 'pp': pp, 'pdur': pdur, 'from': kf, 'cur': kf, 'srv': pp, 'spin': 0.0}
        if pose != st['pose']:
            st['from'] = st['cur']
            st['pose'], st['pp'], st['pdur'], st['srv'] = pose, pp, max(0.05, pdur), pp
        elif abs(pp - st['srv']) > 1e-6:
            st['srv'] = pp
            st['pp'] = max(st['pp'], pp) if pp - st['pp'] < 0.25 else pp
        else:
            st['pp'] = min(1.0, st['pp'] + dt / st['pdur'])
        p = st['pp']
        if pose.endswith('_s') or pose in ('jump_s',):
            e = _ease_out(min(1.0, p / 0.35))        # el golpe cae de golpe
        elif pose.endswith('_w') or pose in ('summon', 'kneel', 'jump_a'):
            e = _ease_in_out(p)
        else:
            e = _ease_out(min(1.0, p * st['pdur'] / 0.3))
        target = self.jf_kf(kind, pose)
        st['cur'] = _lerp_kf(st['from'], target, e)
        st['spin'] = p * math.tau * 2 if pose in ('reap_s', 'flurry_s') else 0.0
        return st, pose, p

    # ---------------------------------------------------------------- dibujo del jefe
    def jf_draw(self, s, v, sx, sy, data, flash, lights, glows):
        d = v.d
        kind = d[1]
        fl = d[8]
        p2 = bool(fl & 1024)
        dt = getattr(self, 'jf_dt', 1 / 60)
        st, pose, pp = self.jf_state(v, kind, dt)
        if kind == 'ciervo':
            return self.jf_draw_deer(s, v, sx, sy, pose, pp, bool(fl & 1024), flash, lights, glows, dt)
        R, L, B = st['cur']
        lean, crouch, jump, spin = B
        face = v.face + spin + st['spin']
        k = J.DEFS.get(kind, {}).get('scale', 1.6)
        t = self.t
        if pose == 'over_h':
            sx += math.sin(t * 60) * 0.8           # tiembla con el martillo en alto
        if pose == 'jump_a':
            jump *= math.sin(min(1.0, pp) * math.pi) * 1.2 + 0.0
        x = sx + math.cos(face) * lean * k
        y = sy + math.sin(face) * lean * k * PY
        gfx34.shadow(s, sx, sy + 2 * k, 13 * k, 5 * k, 90)
        y -= jump * k
        col = data['col']
        col2 = data['col2']
        if kind == 'corvina' and pose in ('gone', 'vanish', 'appear'):
            self.jf_crow_swirl(s, sx, sy, k, pose, pp)
            if pose == 'gone':
                return                              # deshecha en cuervos: solo se ve la bandada
        if kind == 'reina' and pose in ('gone', 'vanish', 'appear'):
            self.rn_sink(s, sx, sy, k, pose, pp, v.x, v.y)
            if pose == 'gone':
                return                              # metida en el agua: solo se ven las ondas (client_reina.py)
        mounted = kind == 'zahir' and d[0] > 0 and self.zh_on()
        if kind == 'zahir' and pose in ('gone', 'vanish', 'appear'):
            self.zh_hide(s, v, sx, sy, k, pose, pp)
            if pose == 'gone':
                return                              # metido en la tormenta (client_zahir.py)
        sty = dict(STYLE.get(kind, {}))
        if kind == 'corvina' and 'hair_fn' not in sty:
            from client_prologo import _hair
            STYLE['corvina']['hair_fn'] = _hair((26, 22, 30), braids=False)
            sty = dict(STYLE['corvina'])
        sty['crouch'] = crouch + (5 if kind in ('bestia', 'lisandro') else 0)       # la Bestia nunca se pone del todo derecha
        if kind == 'lisandro':
            self.jf_lis_chain(s, v, sx, sy, x, y - 30 * k + sty['crouch'] * k, k, p2, face, behind=True)
        if kind == 'bestia':
            sty['extra'] = None
            beast_extra = lambda s_, x_, y_, hy, shy, dx, dy, kk, C: self.jf_beast_extra(s_, x_, hy, shy, dx, dy, kk, C, p2, v, glows)
        elif kind == 'ilse':                       # la toca, la corona de velas y la cera (client_ilse.py)
            beast_extra = lambda s_, x_, y_, hy, shy, dx, dy, kk, C: self.il_extra(s_, x_, y_, hy, shy, dx, dy, kk, C, p2,
                                                                                   glows, lights, v.x, v.y)
        elif kind == 'reina':                      # el pelo que flota, la corona de olas y las algas (client_reina.py)
            beast_extra = lambda s_, x_, y_, hy, shy, dx, dy, kk, C: self.rn_extra(s_, x_, y_, hy, shy, dx, dy, kk, C, p2,
                                                                                   glows, lights, v.x, v.y)
        elif kind == 'zahir':                      # el turbante, el velo y los ojos de arena (client_zahir.py)
            up_ = 96 if mounted else 52
            beast_extra = lambda s_, x_, y_, hy, shy, dx, dy, kk, C: self.zh_extra(s_, x_, y_, hy, shy, dx, dy, kk, C, p2,
                                                                                   glows, v.x, v.y, up_)
        else:
            beast_extra = None
        if mounted:
            x, y = self.zh_seat(s, v, x, y, sx, sy, k, pose, pp, jump, flash)      # la yegua, debajo de él
        if kind == 'ulric' and p2:
            sty['eyes'] = (255, 60, 50)       # con rabia, los ojos le brillan bajo la capucha
        if kind == 'gaspar' and v.mv > 0.4:
            y += abs(math.sin(t * 3.2)) * 2.5 * k        # cojea
        hands = {}

        def hand_pos(hx, shy, kk, f):
            out = []
            for h in (R, L):
                ha, hd, hz, wa, wup = h
                a = f + ha
                px = hx + math.cos(a) * hd * kk
                py = shy + math.sin(a) * hd * kk * PY + 5 * kk - hz * kk
                sa = gfx34.screen_ang(f + wa)
                if wup > 0:
                    sa = sa + _adelta(sa, -math.pi / 2) * wup
                elif wup < 0:
                    sa = sa + _adelta(sa, math.pi / 2) * (-wup)
                out.append(((px, py), sa))
            hands['r'], hands['l'] = out
            return out[0][0], out[1][0], out[0][1], out[1][1]
        sty['hands'] = hand_pos
        sty['wdraw'] = lambda s_, side, hand, a, kk, C: self.jf_weapon(s_, kind, side, hand, a, kk, C, pose, p2, glows)
        if kind == 'zahir':
            sty['wdraw'] = lambda s_, side, hand, a, kk, C: self.zh_weapon(s_, side, hand, a, kk, C, pose, p2, mounted)
        if p2:
            glows.append((v.x, v.y - 20, 70 * k / 1.6, (200, 160, 60) if kind == 'gaspar' else (230, 130, 40) if kind == 'ilse'
                          else (170, 30, 30)))
        lights.append((v.x, v.y, 300 if kind == 'ilse' else 220,
                       (255, 220, 160) if kind == 'gaspar' else (255, 206, 140) if kind == 'ilse' else (200, 120, 110)))
        Cw = (lambda c: (255, 255, 255)) if flash else (lambda c: c)
        coffin_back = kind == 'osric' and pose not in ('flurry_w', 'flurry_s') and math.sin(face) >= 0
        if coffin_back:                         # el ataúd de Osric, detrás de él cuando te mira (client_osric.py)
            self.os_coffin(s, x, y, face, k, Cw, pose, pp, hands)
        gfx34.draw_humanoid(s, x, y, face, col, col2, '_jefe', t, k, None, None, flash, v.mv > 0.4, None,
                            styles={'_jefe': sty}, extra=beast_extra)
        if kind == 'osric' and not coffin_back:
            self.os_coffin(s, x, y, face, k, Cw, pose, pp, hands)
        if kind == 'bestia':
            self.jf_beast_head(s, x, y - 35 * k + sty['crouch'] * k, face, k, p2, flash)
        if kind == 'lisandro':
            self.jf_wolf_head(s, x, y - 35 * k + sty['crouch'] * k, face, k, p2, flash)
            self.jf_lis_chain(s, v, sx, sy, x, y - 30 * k + sty['crouch'] * k, k, p2, face, behind=False)

    def jf_wolf_head(self, s, x, hy, face, k, p2, flash):
        """Lisandro: orejas de lobo, el hocico largo, ojos amarillos y el collar de oro con el sello del Rey."""
        dx, dy = math.cos(face), math.sin(face)
        fur = (255, 255, 255) if flash else (118, 112, 120)
        dark = (255, 255, 255) if flash else (72, 68, 76)
        hr = 7 * k
        for sd in (-1, 1):
            ex = x + sd * hr * 0.75 - dx * 1.5 * k
            pygame.draw.polygon(s, dark, [(ex - 2.4 * k, hy - hr * 0.5), (ex + 2.4 * k, hy - hr * 0.5), (ex + sd * 0.8 * k, hy - hr * 1.7)])
            pygame.draw.polygon(s, fur, [(ex - 1.4 * k, hy - hr * 0.6), (ex + 1.4 * k, hy - hr * 0.6), (ex + sd * 0.6 * k, hy - hr * 1.45)])
        # el collar
        pygame.draw.ellipse(s, (230, 190, 80) if not flash else fur, (x - 6 * k, hy + 5 * k, 12 * k, 4 * k), max(1, int(1.6 * k)))
        pygame.draw.circle(s, (250, 220, 120), (int(x + dx * 3 * k), int(hy + 8 * k)), max(1, int(1.3 * k)))
        if dy < -0.25:
            return
        sx, sy = x + dx * 6 * k, hy + 2.5 * k
        pygame.draw.polygon(s, fur, [(x - 3 * k, hy), (x + 3 * k, hy), (sx + dx * 4 * k + 1.5 * k, sy), (sx + dx * 4 * k - 1.5 * k, sy)])
        pygame.draw.circle(s, (20, 18, 20), (int(sx + dx * 4 * k), int(sy)), max(1, int(1.4 * k)))
        for sd in (-1, 1):
            if abs(dx) > 0.8 and sd * dx < 0:
                continue
            pygame.draw.circle(s, (255, 220, 80) if not p2 else (255, 120, 60), (int(x + sd * 2.6 * k + dx * 1.5 * k), int(hy - 1.2 * k)),
                               max(1, int(1.1 * k)))

    def jf_lis_chain(self, s, v, sx, sy, cx, cy, k, p2, face, behind):
        """La cadena: en la fase 1 va del collar al poste del foso; en la 2, rota, le cuelga del cuello."""
        a = J.ARENAS.get('foso')
        col, dk = (150, 150, 160), (80, 80, 90)
        if not p2 and a:
            px_, py_ = sx + (a['x'] - v.x), sy + (a['y'] - v.y) - 26
            if behind != (py_ < cy):
                return
            n = 12
            L = math.hypot(px_ - cx, py_ - cy)
            sag = max(0.0, 200 - L) * 0.25 + 8
            pts = [(cx + (px_ - cx) * i / n, cy + (py_ - cy) * i / n + math.sin(i / n * math.pi) * sag) for i in range(n + 1)]
            pygame.draw.lines(s, dk, False, pts, 3)
            for i, q in enumerate(pts[1:-1]):
                pygame.draw.circle(s, col, (int(q[0]), int(q[1])), 2, 1)
            return
        if behind:
            return
        sw = math.sin(self.t * 5 + v.x * 0.01) * 6
        pts = [(cx, cy + 4)] + [(cx - math.cos(face) * 4 * i + sw * i / 4, cy + 4 + i * 6) for i in range(1, 5)]
        pygame.draw.lines(s, dk, False, pts, 3)
        for q in pts[1:]:
            pygame.draw.circle(s, col, (int(q[0]), int(q[1])), 2, 1)

    # ---------------------------------------------------------------- el Ciervo de Musgo (cuadrúpedo, dibujo propio)
    DEER_POSE = {
        'stab_w': dict(hh=-30, hf=2, body=-5), 'stab_s': dict(hh=-26, hf=14, body=-2),
        'side_w': dict(turn=1.0, hh=-12), 'side_s': dict(turn=-1.1, hh=-12), 'back_w': dict(turn=-1.0, hh=-12),
        'back_s': dict(turn=1.1, hh=-12), 'thr_w': dict(lift=-10, hh=-10, kick=0.4), 'thr_s': dict(lift=-22, hh=-16, kick=1.0),
        'over_w': dict(lift=26, hh=8), 'over_h': dict(lift=32, hh=12), 'over_s': dict(lift=0, hh=-10, body=-4),
        'jump_w': dict(body=-9, hh=-6), 'jump_a': dict(lift=8), 'jump_s': dict(body=-7, hh=-6),
        'summon': dict(hh=28, hf=-6), 'kneel': dict(body=-24, legs=1.0, hh=-20, turn=0.3), 'stagger': dict(hh=-16, turn=0.5),
    }

    def jf_draw_deer(self, s, v, sx, sy, pose, pp, p2, flash, lights, glows, dt):
        """El Ciervo de Musgo: cuerpo, cuatro patas que trotan, cuello, cabeza y la cornamenta con musgo (y flores, con rabia).
        Con flechas viejas en el costado y un trozo de cadena enredado en la cornamenta."""
        t = self.t
        dd = getattr(self, 'jf_deer', None)
        if dd is None:
            dd = self.jf_deer = {}
        st = dd.setdefault(v.d[0], {k_: 0.0 for k_ in ('lift', 'hh', 'hf', 'turn', 'body', 'legs', 'kick')})
        tgt = self.DEER_POSE.get(pose, {})
        a_ = min(1.0, dt * 14)
        for k_ in st:
            st[k_] += (tgt.get(k_, 0.0) - st[k_]) * a_
        lift, hh, hf, turn, body, legs, kick = (st[k_] for k_ in ('lift', 'hh', 'hf', 'turn', 'body', 'legs', 'kick'))
        jump = math.sin(min(1.0, pp) * math.pi) * 64 if pose == 'jump_a' else 0.0
        C = (lambda c: (255, 255, 255)) if flash else (lambda c: c)
        f = v.face
        dx, dy = math.cos(f), math.sin(f)
        Lh = 30
        legH = 40 * (1 - 0.8 * legs)
        bh = legH + 6 + body
        gy = sy - jump
        gfx34.shadow(s, sx, sy + 2, 44, 16, 90)
        fyo, ryo = -max(0.0, lift), -max(0.0, -lift)
        F = (sx + dx * Lh, gy + dy * Lh * PY - bh + fyo)
        Rr = (sx - dx * Lh, gy - dy * Lh * PY - bh + ryo)
        moving = v.mv > 0.4 or pose in ('walk', 'stab_s')
        gallop = 2.2 if pose == 'stab_s' else 1.0
        fur, dark, belly = C((92, 78, 56)), C((52, 44, 34)), C((120, 104, 78))
        moss, moss2 = C((84, 120, 58)), C((120, 160, 80))
        bone = C((220, 206, 170))

        def leg(hx, hy, front, ph, near):
            ground = hy + (bh - (fyo if front else ryo))
            if legs > 0.5:
                # arrodillado: las patas dobladas debajo
                pygame.draw.line(s, dark, (hx, hy), (hx + dx * (8 if front else -8), hy + 6), 5)
                return
            sw_ = math.sin(t * 9 * gallop + ph) * 9 if moving else 0.0
            fx_, fy_ = hx + dx * sw_, ground + dy * sw_ * PY
            if front and lift > 4:
                fx_, fy_ = hx + dx * 14, hy + legH * 0.45        # manos en el aire
            if not front and kick > 0.2:
                fx_, fy_ = hx - dx * 30 * kick, hy + legH * (1 - 0.6 * kick) - 10 * kick    # coz
            kx, ky = (hx + fx_) / 2 + dx * (5 if front else -5), (hy + fy_) / 2
            col = dark if not near else C((70, 58, 42))
            pygame.draw.line(s, col, (hx, hy), (kx, ky), 6)
            pygame.draw.line(s, col, (kx, ky), (fx_, fy_), 4)
            pygame.draw.circle(s, C((24, 20, 18)), (int(fx_), int(fy_)), 3)

        px_, py_ = -dy * 9, dx * 9 * PY
        hips = []
        for (bx, by), front in ((F, True), (Rr, False)):
            for sd in (-1, 1):
                hx, hy = bx + px_ * sd - dx * (6 if front else -6), by + py_ * sd + 8
                near = py_ * sd > 0 or (abs(py_) < 2 and sd > 0)
                hips.append((hx, hy, front, (0 if front else math.pi) + (sd > 0) * math.pi * 0.5, near))
        head_back = dy < -0.2

        def head():
            hd = f + turn
            hdx, hdy = math.cos(hd), math.sin(hd)
            nb = (F[0] + dx * 4, F[1] - 4)
            hx = F[0] + math.cos(f + turn * 0.6) * (14 + hf)
            hy = F[1] + math.sin(f + turn * 0.6) * (14 + hf) * PY - 30 - hh
            pygame.draw.line(s, fur, nb, (hx, hy + 4), 13)
            pygame.draw.line(s, moss, (nb[0], nb[1] - 5), (hx, hy - 1), 4)
            snout = (hx + hdx * 15, hy + hdy * 15 * PY + 4)
            # cornamenta (detrás de la cabeza si mira hacia ti, delante si se va)
            spx = -hdy
            if abs(spx) < 0.45:
                spx = 0.45 if spx >= 0 else -0.45
            spy = hdx * PY * 0.5

            def antlers():
                for sd in (-1, 1):
                    ox, oy = spx * sd, spy * sd
                    b0 = (hx + ox * 4, hy - 7)
                    p1 = (b0[0] + ox * 14, b0[1] - 16 + oy * 6)
                    p2_ = (b0[0] + ox * 26, b0[1] - 36 + oy * 10)
                    p3 = (b0[0] + ox * 22, b0[1] - 58 + oy * 12)
                    pygame.draw.lines(s, bone, False, [b0, p1, p2_, p3], 4)
                    for (q, tx_, ty_) in ((p1, 4, -14), (p2_, 14, -10), (p2_, -4, -16), (p3, 8, -8)):
                        pygame.draw.line(s, bone, q, (q[0] + ox * tx_, q[1] + ty_), 3)
                    for q in (p1, p2_):
                        pygame.draw.circle(s, moss2, (int(q[0]), int(q[1])), 4)
                    if p2:
                        for j, q in enumerate((p1, p2_, p3)):
                            fc = C((240, 170, 200)) if j % 2 == 0 else C((250, 245, 230))
                            pygame.draw.circle(s, fc, (int(q[0] + ox * 4), int(q[1] - 3)), 3)
                        glows.append((v.x + ox * 20, v.y - 100 - hh, 26, (120, 200, 90)))
                # el trozo de cadena enredado en la cornamenta
                cx_, cy_ = hx + spx * 18, hy - 30
                for j in range(4):
                    pygame.draw.circle(s, C((120, 120, 128)), (int(cx_ + j * 2), int(cy_ + j * 5)), 2, 1)
            if not head_back:
                antlers()
            pygame.draw.circle(s, fur, (int(hx), int(hy)), 10)
            pygame.draw.line(s, fur, (hx, hy + 2), snout, 9)
            pygame.draw.circle(s, C((40, 32, 26)), (int(snout[0]), int(snout[1])), 3)
            for sd in (-1, 1):
                ex = hx + hdx * 4 - hdy * 5 * sd
                ey = hy + hdy * 4 * PY - 2 + hdx * 2 * sd
                if hdy > -0.3:
                    pygame.draw.circle(s, (150, 255, 120) if not p2 else (200, 255, 150), (int(ex), int(ey)), 2)
                # orejas
                pygame.draw.line(s, fur, (hx - hdy * 7 * sd, hy - 5), (hx - hdy * 14 * sd - hdx * 3, hy - 9), 4)
            glows.append((v.x + hdx * 20, v.y - 40 - bh - hh, 18, (120, 220, 100)))
            if head_back:
                antlers()

        if head_back:
            head()
        for h in hips:
            if not h[4]:
                leg(*h)
        # el cuerpo: cápsula con la panza más clara, el lomo cubierto de musgo y flechas viejas en el costado
        n = 8
        for i in range(n + 1):
            u = i / n
            cx_, cy_ = Rr[0] + (F[0] - Rr[0]) * u, Rr[1] + (F[1] - Rr[1]) * u
            r_ = 15 + 2 * math.sin(u * math.pi)
            pygame.draw.circle(s, belly, (int(cx_), int(cy_ + 3)), int(r_))
        for i in range(n + 1):
            u = i / n
            cx_, cy_ = Rr[0] + (F[0] - Rr[0]) * u, Rr[1] + (F[1] - Rr[1]) * u
            r_ = 13 + 2 * math.sin(u * math.pi)
            pygame.draw.circle(s, fur, (int(cx_), int(cy_ - 1)), int(r_))
        for i, u in enumerate((0.1, 0.3, 0.5, 0.7, 0.9)):
            cx_, cy_ = Rr[0] + (F[0] - Rr[0]) * u, Rr[1] + (F[1] - Rr[1]) * u
            pygame.draw.circle(s, moss if i % 2 else moss2, (int(cx_ + (i - 2) * 1.5), int(cy_ - 10)), 7)
            if p2 and i % 2 == 0:
                pygame.draw.circle(s, C((240, 170, 200)), (int(cx_), int(cy_ - 15)), 2)
        if not flash:
            for (u, ln, aa) in ((0.35, 16, -0.9), (0.55, 13, -1.3), (0.7, 15, -0.6)):
                cx_, cy_ = Rr[0] + (F[0] - Rr[0]) * u + px_ * 0.9, Rr[1] + (F[1] - Rr[1]) * u + max(2, py_) * 0.3
                ex_, ey_ = cx_ + math.cos(aa) * ln, cy_ + math.sin(aa) * ln
                pygame.draw.line(s, (60, 46, 34), (cx_, cy_), (ex_, ey_), 2)
                pygame.draw.line(s, (200, 196, 186), (ex_, ey_), (ex_ + math.cos(aa) * 4, ey_ + math.sin(aa) * 4), 3)
        for h in hips:
            if h[4]:
                leg(*h)
        if not head_back:
            head()
        lights.append((v.x, v.y - 30, 200, (150, 220, 120)))

    def jf_crow_swirl(self, s, sx, sy, k, pose, pp):
        """Los cuervos de Corvina: al deshacerse se abren en espiral; deshecha, giran en un remolino; al volver, se cierran."""
        n = 14
        spread = {'vanish': pp, 'gone': 1.0, 'appear': 1.0 - pp}.get(pose, 0.0)
        for i in range(n):
            a = self.t * (3.0 + (i % 3) * 0.7) + i * math.tau / n
            r = (8 + 30 * spread + (i % 4) * 5) * k / 1.6
            x = sx + math.cos(a) * r
            y = sy - 26 * k / 1.6 - 10 * spread * k + math.sin(a) * r * 0.55 - (i % 5) * 4
            flap = math.sin(self.t * 22 + i) * 3
            w = 5 + (i % 3)
            pygame.draw.lines(s, (18, 16, 22), False, [(x - w, y - flap), (x, y + 1), (x + w, y - flap)], 2)

    def jf_draw_crow(self, s, x, y, sx, sy, a, vx, vy, glows, lights):
        """Un cuervo de la bandada: aletea quieto mientras espera y sale disparado con las alas pegadas."""
        moving = abs(vx) + abs(vy) > 50
        ca, sa = math.cos(a), math.sin(a)
        if moving:
            for i in range(1, 4):
                pygame.draw.circle(s, (40, 34, 44), (int(sx - ca * 9 * i), int(sy - sa * 9 * i * PY)), max(1, 4 - i))
            body = [(sx + ca * 10, sy + sa * 10 * PY), (sx - sa * 5 - ca * 6, sy + ca * 5 * PY - sa * 6),
                    (sx - ca * 8, sy - sa * 8 * PY), (sx + sa * 5 - ca * 6, sy - ca * 5 * PY - sa * 6)]
            pygame.draw.polygon(s, (20, 18, 24), body)
        else:
            flap = math.sin(self.t * 24 + x * 0.1) * 5
            sy += math.sin(self.t * 6 + x) * 2
            pygame.draw.polygon(s, (20, 18, 24), [(sx - 11, sy - 3 - flap), (sx, sy + 2), (sx + 11, sy - 3 - flap), (sx, sy - 3)])
            pygame.draw.ellipse(s, (26, 22, 30), (sx - 4, sy - 4, 8, 8))
        pygame.draw.circle(s, (220, 40, 60), (int(sx + ca * 6), int(sy + sa * 6 * PY - 1)), 1)
        glows.append((x, y, 20, (120, 20, 40)))

    def jf_beast_extra(self, s, x, hy, shy, dx, dy, k, C, p2, v, glows):
        """La Bestia: el hocico (si mira hacia ti) y el Resquicio que le brilla en el pecho."""
        if dy < -0.25:
            return
        pulse = 0.5 + 0.5 * math.sin(self.t * (5 if p2 else 2.5))
        cx, cy = x + dx * 3 * k, shy + 7 * k
        r = (3.2 + 1.2 * pulse) * k
        pygame.draw.polygon(s, C((120 + int(100 * pulse), 20, 20)), [(cx, cy - r), (cx + r * 0.7, cy), (cx, cy + r), (cx - r * 0.7, cy)])
        pygame.draw.circle(s, (255, 190, 170), (int(cx), int(cy - r * 0.3)), max(1, int(k)))
        glows.append((v.x + dx * 3 * k, v.y - 20 * k, (14 + 10 * pulse) * k, (210, 40, 30)))

    def jf_beast_head(self, s, x, hy, face, k, p2, flash):
        """Encima de la cabeza del muñeco: orejas redondas de oso y, si mira hacia ti, el hocico y los ojos."""
        dx, dy = math.cos(face), math.sin(face)
        fur, dark = ((255, 255, 255), (255, 255, 255)) if flash else ((88, 62, 42), (60, 42, 30))
        hr = 7 * k
        for sd in (-1, 1):
            ex, ey = x + sd * hr * 0.8 - dx * 1.5 * k, hy - hr * 0.8
            pygame.draw.circle(s, dark, (int(ex), int(ey)), int(2.8 * k))
            pygame.draw.circle(s, fur, (int(ex), int(ey)), int(2.1 * k))
            pygame.draw.circle(s, (130, 92, 70), (int(ex), int(ey)), max(1, int(1.1 * k)))
        if dy < -0.25:
            return
        sx, sy = x + dx * 5 * k, hy + 3 * k
        pygame.draw.ellipse(s, (150, 114, 80) if not flash else fur, (sx - 4 * k, sy - 2.5 * k, 8 * k, 5.5 * k))
        pygame.draw.circle(s, (24, 18, 16), (int(sx + dx * 2.5 * k), int(sy - 0.5 * k)), max(1, int(1.6 * k)))
        if abs(dx) < 0.8:
            ec = (255, 70, 50) if p2 else (250, 210, 90)
            for sd in (-1, 1):
                pygame.draw.circle(s, ec, (int(x + sd * 2.8 * k + dx * 2 * k), int(hy - 1.5 * k)), max(1, int(1.1 * k)))

    # ---------------------------------------------------------------- muerte del jefe
    def jf_dead_update(self, dt):
        """El jefe se tambalea, cae de rodillas y se deshace en cenizas (o, si se retira, se va en un destello de luz).
        Si peleabas contra él, su alma vuela hacia ti."""
        keep = []
        P = self.parts
        for d in self.jf_dead:
            d['t'] += dt
            t = d['t']
            x, y = d['x'], d['y']
            k = J.DEFS.get(d['kind'], {}).get('scale', 1.6)
            gold = d['kind'] == 'gaspar'
            if d['retreat']:
                if t > 1.8 and not d['flash']:
                    d['flash'] = True
                    self.jf_fx.append(['pillar', x, y, 0.0, 0, 0, 0.0, 1.6, GOLDL])
                    P.burst(x, y - 40 * k, 50, (255, 230, 150), spd=220, life=1.0, size=4)
                    self.shake = max(self.shake, 6)
            elif d['kind'] == 'ilse':
                self.il_dead_fx(d, t, k)                    # la Madre se derrite (client_ilse.py)
            elif d['kind'] == 'reina':
                self.rn_dead_fx(d, t, k)                    # se le escurre el agua (client_reina.py)
            elif d['kind'] == 'zahir':
                self.zh_dead_fx(d, t, k)                    # el viento se lo lleva en arena (client_zahir.py)
            elif t > 1.4 and self.rng.random() < 0.95:
                # cenizas que suben del cuerpo
                for _ in range(3):
                    hy = self.rng.uniform(0, 60) * k * max(0.0, 1 - (t - 1.4) / 1.8)
                    if d['kind'] == 'ciervo':
                        P.add(x + self.rng.uniform(-40, 40), y - self.rng.uniform(0, 50), self.rng.uniform(-14, 14),
                              -self.rng.uniform(20, 60), 1.6, 3, (110, 160, 80) if self.rng.random() < 0.6 else (240, 170, 200), 1)
                        continue
                    P.add(x + self.rng.uniform(-12, 12) * k, y - hy, self.rng.uniform(-14, 14), -self.rng.uniform(40, 90), 1.4, 3,
                          (255, 140, 70) if self.rng.random() < 0.5 else (90, 84, 80), 1)
            if d['mine'] and 1.9 < t < J.DEATH_T:
                # su alma viene hacia ti
                for _ in range(2):
                    sx_, sy_ = x + self.rng.uniform(-8, 8), y - 36 * k + self.rng.uniform(-8, 8)
                    T = 0.7
                    P.add(sx_, sy_, (self.px - sx_) / T, (self.py - 20 - sy_) / T, T, 4,
                          (255, 230, 150) if gold else (255, 200, 170), 1)
            if t < J.DEATH_T + 0.4:
                keep.append(d)
        self.jf_dead = keep

    def jf_dead_items(self, ox, oy):
        out = []
        for d in self.jf_dead:
            if -200 < d['x'] - ox < W + 200 and -100 < d['y'] - oy < H + 260:
                out.append((d['y'], 4, (lambda s, ox_, oy_, li, gl, d=d: self.jf_draw_dead(s, d, ox_, oy_, li, gl))))
        return out

    def jf_draw_dead(self, s, d, ox, oy, lights, glows):
        t = d['t']
        if t < 0.6:
            pose, pp, pdur = 'stagger', t / 0.6, 0.6
        else:
            pose, pp, pdur = 'kneel', min(1.0, (t - 0.6) / 0.9), 0.9
        if d['retreat']:
            alpha = 255 if t < 1.8 else max(0, 255 * (1 - (t - 1.8) / 0.3))
        else:
            alpha = 255 if t < 1.4 else max(0, 255 * (1 - (t - 1.4) / 1.8))
        if alpha <= 0:
            return
        class _V:
            pass
        v = _V()
        v.face, v.mv, v.x, v.y = d['face'], 0, d['x'], d['y']
        v.d = [d['id'], d['kind'], d['x'], d['y'], 0, 1, d['face'], 0, 4 | (1024 if d['p2'] else 0), 0, 1, 0, 0, 0,
               J.POSE_ID[pose], round(pp, 2), pdur]
        data = BOSSES.get(d['kind'])
        if data is None:
            return
        lay = pygame.Surface((300, 280), pygame.SRCALPHA)
        sink = 0 if d['retreat'] else max(0.0, t - 1.4) * 6
        self.jf_draw(lay, v, 150, 230 + sink, data, False, lights, glows)
        lay.set_alpha(int(alpha))
        s.blit(lay, (d['x'] - ox - 150, d['y'] - oy - 230))

    def jf_weapon(self, s, kind, side, hand, a, k, C, pose, p2, glows):
        hx, hy = hand
        if kind in ('abdon', 'senen'):
            return self.sg_weapon(s, kind, side, hand, a, k, C, pose, p2)       # client_sanguijuela.py
        if kind == 'osric':
            return self.os_weapon(s, side, hand, a, k, C, pose, p2)              # client_osric.py
        if kind == 'bastian':
            return self.bs_weapon(s, side, hand, a, k, C, pose, p2)              # client_bastian.py
        if kind == 'ilse':
            return self.il_weapon(s, side, hand, a, k, C, pose, p2)              # client_ilse.py
        if kind == 'reina':
            return self.rn_weapon(s, side, hand, a, k, C, pose, p2)              # client_reina.py
        if kind == 'corvina':
            if side != 'r':
                return
            # el estoque: hoja larga y fina, cazoleta de lazo y una pluma en el pomo
            ca, sa = math.cos(a), math.sin(a)
            tip = (hx + ca * 30 * k, hy + sa * 30 * k)
            pygame.draw.line(s, C((200, 204, 214)), (hx + ca * 3 * k, hy + sa * 3 * k), tip, max(1, int(1.3 * k)))
            pygame.draw.line(s, C((246, 248, 252)), (hx + ca * 5 * k, hy + sa * 5 * k), (hx + ca * 22 * k, hy + sa * 22 * k), 1)
            pygame.draw.circle(s, C((40, 36, 48)), (int(hx + ca * 2 * k), int(hy + sa * 2 * k)), max(2, int(2.6 * k)), max(1, int(k)))
            pygame.draw.line(s, C((30, 26, 36)), (hx, hy), (hx - ca * 7 * k + sa * 3 * k, hy - sa * 7 * k - ca * 3 * k), max(1, int(1.5 * k)))
            if p2:
                pygame.draw.line(s, (220, 40, 70), (hx + ca * 18 * k, hy + sa * 18 * k), tip, max(1, int(k)))
            return
        if kind in ('bestia', 'lisandro'):
            # tres garras curvas por zarpa; con rabia, manchadas de rojo
            ca, sa = math.cos(a), math.sin(a)
            for sd in (-2.6, 0, 2.6):
                px, py = -sa * sd * k, ca * sd * k
                p0 = (hx + px + ca * 2 * k, hy + py + sa * 2 * k)
                p1 = (hx + px * 1.2 + ca * 8 * k, hy + py * 1.2 + sa * 8 * k - 1.5 * k)
                pygame.draw.line(s, C((236, 228, 210)), p0, p1, max(1, int(1.6 * k)))
                if p2:
                    pygame.draw.circle(s, (170, 30, 26), (int(p1[0]), int(p1[1])), max(1, int(k)))
            return
        if kind == 'ulric':
            self.jf_sickle(s, hx, hy, a, k, C, p2, side)
            return
        if side == 'r':
            gfx.draw_weapon(s, 'martillo', hx, hy, a, k * 1.05)
            return
        if p2 and pose in ('summon', 'gold_w', 'gold_s'):
            self.jf_gold_hammer(s, hx, hy, a, k, C, glows)
            return
        gfx.draw_weapon(s, 'daga', hx, hy, a, k * 0.75)
        if p2:
            ca, sa = math.cos(a), math.sin(a)
            pygame.draw.line(s, GOLDL, (hx + ca * 4 * k, hy + sa * 4 * k), (hx + ca * 18 * k, hy + sa * 18 * k), max(1, int(k)))

    def jf_sickle(self, s, x, y, a, k, C, p2, side):
        k *= 1.35
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
        pygame.draw.line(s, C((86, 60, 40)), P(-3), P(9), max(2, int(2.4 * k)))
        sg = 1 if side == 'r' else -1
        steel = (200, 196, 190) if not p2 else (220, 150, 140)
        pts = []
        for i in range(10):
            u = i / 9
            ang = -0.4 + 2.6 * u
            pts.append(P(9 + 9 * math.sin(ang) + 2, sg * (-1 + 9 * (1 - math.cos(ang)) * 0.9)))
        inner = [P(9 + 6 * math.sin(-0.4 + 2.4 * (i / 9)) + 2, sg * (1.2 + 5.6 * (1 - math.cos(-0.4 + 2.4 * (i / 9))) * 0.9)) for i in range(9, -1, -1)]
        pygame.draw.polygon(s, C(steel), pts + inner)
        pygame.draw.lines(s, C((255, 255, 255) if not p2 else (255, 120, 110)), False, pts, 1)
        if p2:
            pygame.draw.lines(s, C((150, 20, 20)), False, inner, max(1, int(k)))

    def jf_gold_hammer(self, s, x, y, a, k, C, glows):
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
        pygame.draw.line(s, C((255, 240, 190)), P(-6), P(34), max(2, int(2.6 * k)))
        head = [P(30, -9), P(42, -9), P(42, 9), P(30, 9)]
        pygame.draw.polygon(s, C((255, 214, 100)), head)
        pygame.draw.polygon(s, C((255, 250, 220)), [P(32, -6), P(40, -6), P(40, -1), P(32, -1)])
        hx, hy = P(36)
        R = int(16 * k)
        tw = pygame.Surface((2 * R, 2 * R), pygame.SRCALPHA)
        for i in range(6):
            pygame.draw.circle(tw, (255, 226, 140, 16), (R, R), int(R * (1 - i / 7)))
        s.blit(tw, (hx - R, hy - R))
        pygame.draw.polygon(s, C((255, 214, 100)), head)
        pygame.draw.polygon(s, C((255, 250, 220)), [P(32, -6), P(40, -6), P(40, -1), P(32, -1)])
        pygame.draw.lines(s, (255, 255, 235), True, head, 1)

    # ---------------------------------------------------------------- niebla
    def jf_fog_sprite(self, tint=None):
        """Columna de niebla blanquecina (varias, en círculo, hacen el muro)."""
        key = tint or 0
        cache = self.__dict__.setdefault('jf_fogc', {})
        if key not in cache:
            w, h = 46, 120
            sp = pygame.Surface((w, h), pygame.SRCALPHA)
            base = tint or (232, 230, 222)
            for y in range(h):
                v = y / (h - 1)
                vert = min(1.0, v / 0.55) ** 1.6 * min(1.0, (1 - v) / 0.12)
                for x in range(w):
                    u = (x - (w - 1) / 2) / ((w - 1) / 2)
                    hor = max(0.0, 1 - u * u) ** 1.4
                    streak = 0.85 + 0.15 * math.sin(x * 0.9 + y * 0.11)
                    al = 175 * vert * hor * streak
                    if al > 1:
                        c = mix(base, (255, 255, 255), 0.35 * hor * vert)
                        sp.set_at((x, y), (int(c[0]), int(c[1]), int(c[2]), int(al)))
            cache[key] = sp
        return cache[key]

    def jf_gates(self, k):
        """Los puntos del cierre de la arena k (jefes.gate_pts), calculados una vez."""
        c = self.__dict__.setdefault('jf_gatec', {})
        if k not in c:
            c[k] = J.gate_pts(J.ARENAS[k], self.gm.is_solid)
        return c[k]

    def jf_draw_fog(self, s, ox, oy, front):
        """El cierre de cada arena (jefes.ARENAS close): niebla de harina antes y durante la pelea, o lo que se levanta al
        empezar (carros, lanzas de luz, cuervos, raíces, reja), solo en los huecos del sitio."""
        ja = self.me.get('ja') or []
        closed = self.__dict__.setdefault('jf_closed', {})
        for k, state, inside in ja:
            if state == 2 or k not in J.ARENAS:
                closed.pop(k, None)
                continue
            a = J.ARENAS[k]
            kind = a.get('close', 'niebla')
            if state == 0:
                closed.pop(k, None)
                if kind != 'niebla':
                    continue
            R = a['r'] + 200
            if not (-R < a['x'] - ox < W + R and -R < a['y'] - oy < H + R):
                continue
            h = 1.0
            if state == 1 and kind != 'niebla':
                t0 = closed.setdefault(k, self.t - 9.0)
                h = max(0.0, min(1.0, (self.t - t0) / 0.9))
            for i, (wx, wy, ang) in enumerate(self.jf_gates(k)):
                if (math.sin(ang) > 0) != front:
                    continue
                sx, sy = wx - ox, wy - oy
                if not (-80 < sx < W + 80 and -140 < sy < H + 120):
                    continue
                hi = max(0.0, min(1.0, h * 1.6 - (i % 7) * 0.08))      # no todo a la vez
                self.jf_barrier(s, kind, sx, sy, ang, i, hi, state)

    def jf_barrier(self, s, kind, sx, sy, ang, i, h, state):
        """Una pieza del cierre en (sx, sy) de pantalla (pies); h: cuánto se ha levantado (0..1)."""
        t = self.t
        if kind == 'niebla':
            sp = self.jf_fog_sprite((250, 226, 170) if state == 1 else (236, 226, 204))
            sp.set_alpha(int(185 + 60 * math.sin(t * 0.9 + i * 1.3)))
            s.blit(sp, (sx - sp.get_width() / 2, sy - sp.get_height() + 14 + math.sin(t * 1.3 + i * 0.7) * 6))
            return
        if h <= 0:
            return
        if kind == 'carros':
            # los carros de la Cosecha, empujados desde fuera, y entre ellos estacas con gavillas
            push = (1 - h) * 70
            x, y = sx + math.cos(ang) * push, sy + math.sin(ang) * push * 0.6
            if i % 3 == 0:
                import gfx_pueblo
                from data import D_CART
                c = self.__dict__.setdefault('jf_cartc', {})
                if i % 4 not in c:
                    c[i % 4] = gfx_pueblo.prop(D_CART, random.Random(i % 4), i % 4)
                layers, ax, ay = c[i % 4]
                for img, _ in layers:
                    s.blit(img, (x - ax, y - ay))
            else:
                wood, dark = (118, 84, 52), (70, 48, 30)
                for dx, lean in ((-5, -0.35), (5, 0.35)):
                    top = (x + dx + lean * 30, y - 38 * h)
                    pygame.draw.line(s, dark, (x + dx, y + 2), top, 4)
                    pygame.draw.line(s, wood, (x + dx, y + 1), top, 2)
                    pygame.draw.polygon(s, (196, 172, 130), [top, (top[0] - 2, top[1] + 6), (top[0] + 2, top[1] + 6)])
                if i % 3 == 1:
                    pygame.draw.ellipse(s, (196, 160, 70), (x - 6, y - 22 * h, 12, 16))
                    pygame.draw.line(s, (150, 110, 50), (x - 6, y - 16 * h), (x + 6, y - 16 * h), 2)
        elif kind == 'lanzas':
            # lanzas de luz que caen del cielo y se clavan alrededor del patio
            fall = (1 - h) ** 2 * 520
            y = sy - fall
            g = gfx34_glow(26, int(120 + 60 * math.sin(t * 3 + i)))
            s.blit(g, (sx - g.get_width() / 2, y - 40 - g.get_height() / 2), special_flags=pygame.BLEND_RGB_ADD)
            pygame.draw.line(s, (255, 236, 170), (sx, y + 4), (sx, y - 70), 3)
            pygame.draw.line(s, (255, 255, 235), (sx, y + 2), (sx, y - 70), 1)
            pygame.draw.polygon(s, (255, 248, 210), [(sx, y - 84), (sx - 5, y - 70), (sx + 5, y - 70)])
            if h < 1:
                pygame.draw.line(s, (255, 236, 170), (sx, y - 84), (sx, y - 84 - 120 * (1 - h)), 1)
            elif i % 2 == 0:
                pygame.draw.ellipse(s, (255, 230, 150), (sx - 10, sy - 3, 20, 6), 1)
        elif kind == 'cuervos':
            # un remolino de cuervos encima de la escalera
            rr = random.Random(i)
            for k in range(int(22 * h)):
                ph = rr.uniform(0, math.tau)
                sp_ = rr.uniform(1.6, 3.2) * (1 if k % 2 else -1)
                R = rr.uniform(10, 34)
                hh = rr.uniform(6, 70)
                a = ph + t * sp_
                x, y = sx + math.cos(a) * R, sy - hh + math.sin(a) * R * 0.35
                fl = math.sin(t * 18 + k) * 4
                pygame.draw.polygon(s, (18, 16, 24), [(x - 6, y - fl), (x, y + 1), (x + 6, y - fl), (x, y - 2)])
            if h > 0.5 and i == 0:
                g = gfx34_glow(40, 60)
                s.blit(g, (sx - g.get_width() / 2 + 16, sy - 40 - g.get_height() / 2), special_flags=pygame.BLEND_RGB_SUB)
        elif kind == 'raices':
            # raíces y zarzas que salen del suelo entre los árboles
            rr = random.Random(i * 7 + 3)
            for k in range(3):
                ox_ = rr.uniform(-12, 12)
                L = (40 + rr.uniform(0, 34)) * h
                lean_ = rr.uniform(-0.45, 0.45)
                bx, by = sx + ox_, sy + rr.uniform(-4, 4)
                mid = (bx + lean_ * L * 0.4, by - L * 0.5)
                tip = (bx + lean_ * L, by - L)
                poly = [(bx - 6, by), (mid[0] - 4, mid[1]), tip, (mid[0] + 4, mid[1]), (bx + 6, by)]
                pygame.draw.polygon(s, (92, 70, 48), poly)
                pygame.draw.polygon(s, (40, 30, 22), poly, 2)
                for q in range(3):                             # espinas
                    u = 0.25 + q * 0.22
                    px_, py_ = bx + (tip[0] - bx) * u, by + (tip[1] - by) * u
                    side = 1 if q % 2 else -1
                    pygame.draw.polygon(s, (54, 40, 30), [(px_, py_), (px_ + 7 * side, py_ - 2), (px_, py_ - 4)])
                if L > 30:
                    pygame.draw.circle(s, (96, 146, 70), (int(mid[0]), int(mid[1])), 3)
        elif kind == 'estacas':
            self.sg_barrier(s, sx, sy, i, h)              # estacas con redes en la pasarela del embarcadero
        elif kind == 'hoguera':
            self.bs_barrier(s, sx, sy, i, h)              # leña ardiendo en las puertas de la nave (client_bastian.py)
        elif kind == 'cera':
            self.il_barrier(s, sx, sy, i, h)              # la cera tapa la escalera y el rastrillo (client_ilse.py)
        elif kind == 'agua':
            self.rn_barrier(s, sx, sy, i, h)              # una cortina de agua sobre la escalera (client_reina.py)
        elif kind == 'simun':
            self.zh_barrier(s, sx, sy, i, h)              # la tormenta se cierra en corro (client_zahir.py)
        elif kind == 'reja':
            # la reja del foso, que cae de golpe
            import gfx_pueblo
            from data import D_BARS
            c = self.__dict__.setdefault('jf_barc', None)
            if c is None:
                c = self.jf_barc = gfx_pueblo.prop(D_BARS, random.Random(1), 0)
            layers, ax, ay = c
            drop = (1 - h) ** 2 * 90
            for img, _ in layers:
                s.blit(img, (sx - ax, sy - ay - drop))

    def jf_clamp(self, x, y):
        """No se sale de una pelea; desde fuera, a una pelea empezada (o a la niebla) solo se entra con [E]."""
        for k, state, inside in self.me.get('ja') or []:
            if state == 2 or k not in J.ARENAS:
                continue
            a = J.ARENAS[k]
            if inside:
                if not J.inside(a, x, y, 14):
                    return J.clamp_in(a, x, y, 14)
            elif (state == 1 or a.get('close') == 'niebla') and J.inside(a, x, y, -8):
                return J.push_out(a, x, y, 8)
        return x, y

    def jf_prompt(self, x, y):
        for k, state, inside in self.me.get('ja') or []:
            if state == 2 or inside or k not in J.ARENAS:
                continue
            a = J.ARENAS[k]
            if -70 < J.edge(a, x, y) < 30:
                if a.get('close') == 'niebla' and state == 0:
                    return '[E] Atravesar la niebla'
                if state == 1:
                    return '[E] Entrar en la pelea'
        return ''

    # ---------------------------------------------------------------- sucesos
    def jf_event(self, ev):
        k = ev[0]
        if k in ('jgrab', 'jdrain', 'jdrink', 'jsplash'):
            return self.sg_event(ev)
        if k == 'jsay':
            kind, text = ev[1], ev[2]
            name = J.DEFS.get(kind, {}).get('n', '').split(',')[0]
            self.jf_sub = [name, text, 4.5 + len(text) * 0.03, kind]
            return True
        if k == 'jsw':
            x, y, ang, rng, half, kind, p2 = ev[1:8]
            col = (255, 235, 200) if kind == 'gaspar' else (240, 200, 180) if kind == 'bestia' else (220, 200, 230) if kind == 'corvina' else (200, 230, 170) if kind == 'ciervo' else (210, 210, 225) if kind == 'lisandro' else (230, 220, 220)
            if p2:
                col = (255, 214, 110) if kind == 'gaspar' else (240, 90, 80)
            self.jf_fx.append(['arc', x, y, ang, rng, half, 0.0, 0.22, col])
            self.sfx.play('swing', 0.7)
            return True
        if k == 'jdon':
            return self.dn_ev(ev)
        if k == 'jchain':
            # Lisandro arranca la cadena del poste
            self.parts.burst(ev[1], ev[2] - 20, 26, (150, 150, 160), spd=240, life=0.9, size=3)
            self.sfx.play('crush', 0.8)
            self.shake = max(self.shake, 12)
            return True
        if k == 'jhowl':
            self.jf_fx.append(['spin', ev[1], ev[2], 0.0, 430, 0.0, 0.0, 0.7, (200, 210, 240)])
            return True
        if k == 'jwhip':
            x, y, ang, rng = ev[1:5]
            self.jf_fx.append(['arc', x, y, ang, rng, 0.28, 0.0, 0.25, (190, 190, 200)])
            self.sfx.play('swing', 0.8)
            return True
        if k == 'jfosa':
            return self.os_ev(ev)                       # Osric: una fosa que se abre (client_osric.py)
        if k == 'jmark':
            return self.bs_ev(ev)                       # Bastian te marca como hereje (client_bastian.py)
        if k in ('ilseal', 'ilnana'):
            return self.il_ev(ev)                       # la cera de la Madre Ilse (client_ilse.py)
        if k in ('rnond', 'rnahoga', 'rnmarea'):
            return self.rn_ev(ev)                       # el agua de la Reina Ahogada (client_reina.py)
        if k[:2] == 'zh':
            return self.zh_ev(ev)                       # Zahir y el simún (client_zahir.py)
        if k == 'jroots':
            # raíces que salen del suelo (el Ciervo de Musgo y lo que deja: el asta y el hechizo)
            x, y, r = ev[1:4]
            self.jf_fx.append(['roots', x, y, 0.0, r, 0.0, 0.0, 0.9, (110, 84, 56)])
            self.parts.burst(x, y, 10, (96, 76, 52), spd=120, life=0.6, size=3)
            self.parts.burst(x, y, 5, (110, 160, 80), spd=80, life=0.7, size=2)
            if math.hypot(x - self.px, y - self.py) < 600:
                self.sfx.play('crush', 0.25)
            return True
        if k == 'jcrows':
            # Lady Corvina: se deshace (0) o vuelve (1) en una bandada, o la llama (2)
            x, y, mode = ev[1:4]
            self.parts.burst(x, y - 30, 22 if mode < 2 else 14, (24, 20, 28), spd=200 if mode == 0 else 140, life=0.9, size=4)
            self.parts.burst(x, y - 30, 6, (150, 30, 60), spd=120, life=0.6, size=2)
            self.sfx.play('swing', 0.5)
            return True
        if k == 'jroar':
            # el rugido de la Bestia (1: el grande, que empuja)
            self.sfx.play('roar_big' if ev[3] else 'roar', 1.0 if ev[3] else 0.7)
            self.shake = max(self.shake, 10 if ev[3] else 4)
            if ev[3]:
                self.jf_fx.append(['spin', ev[1], ev[2], 0.0, 200, 0.0, 0.0, 0.4, (240, 200, 170)])
            return True
        if k == 'jspin':
            x, y, r, kind = ev[1:5]
            self.jf_fx.append(['spin', x, y, 0.0, r, 0.0, 0.0, 0.3, (230, 200, 200)])
            self.sfx.play('swing', 0.6)
            return True
        if k == 'jintro':
            kind = J.ARENAS[ev[1]]['boss']
            beats = J.scene(kind, bool(ev[3]))
            self.jf_intro = {'kind': kind, 'k': ev[1], 'bid': ev[2], 't': 0.0, 'beats': beats, 'bi': -1,
                             'lt': sum(b['t'] for b in beats), 'dur': J.intro_time(kind, bool(ev[3])), 'card': False}
            self.jf_sub = None
            return True
        if k == 'jskip':
            ji = getattr(self, 'jf_intro', None)
            if ji and ji['k'] == ev[1] and ji['t'] < ji['lt']:
                ji['dur'] = 4.4                 # solo queda su nombre
                ji['t'] = ji['lt'] = 0.0
                ji['bi'] = len(ji['beats'])
            return True
        if k == 'jepi':
            self.jf_epi = [J.LORE[ev[1]]['epitaph'], 0.0]
            return True
        if k == 'jfight':
            on = ev[3]
            if on:
                self.sfx.play('bell', 0.6)
            return True
        if k == 'jfogin':
            self.sfx.play('grace', 0.35)
            self.parts.burst(ev[1], ev[2] - 20, 24, (240, 235, 220), spd=120, life=0.9, size=4)
            return True
        if k == 'jclose':
            # la arena se cierra (jefes.ARENAS close): el ruido de lo que se levanta
            kind = J.ARENAS[ev[1]].get('close')
            self.__dict__.setdefault('jf_closed', {})[ev[1]] = self.t
            self.sfx.play({'carros': 'crush', 'lanzas': 'magic', 'cuervos': 'swing', 'raices': 'crush', 'reja': 'crush', 'estacas': 'crush', 'hoguera': 'fire', 'cera': 'splash', 'simun': 'roar_big'}.get(kind, 'bell'),
                          0.7)
            self.shake = max(self.shake, 5)
            return True
        if k == 'jdag':
            self.sfx.play('swing', 0.35)
            return True
        if k == 'jdown':
            kind, x, y, retreat = ev[1:5]
            face, p2, ids = (ev[5], ev[6], ev[7]) if len(ev) > 7 else (math.pi / 2, 0, [])
            self.jf_dead_n += 1
            self.jf_dead.append({'id': -self.jf_dead_n, 'kind': kind, 'x': x, 'y': y, 'face': face, 'p2': p2, 'retreat': retreat, 't': 0.0,
                                 'mine': self.myid in ids, 'flash': False})
            self.sfx.play('bell', 0.8)
            return True
        return False

    def jf_boss_pos(self, bid):
        for v in self.ents.values():
            if v.d[0] == bid:
                return v.x, v.y
        return None

    def jf_beat(self):
        """El plano de la escena de presentación que toca ahora (o None)."""
        return self.jf_beat_u()[0]

    def jf_beat_u(self):
        """El plano que toca y cuánto lleva (0..1, suavizado)."""
        ji = getattr(self, 'jf_intro', None)
        if not ji or ji['t'] >= ji['lt'] or not ji['beats']:
            return None, 0.0
        t0 = 0.0
        for b in ji['beats']:
            if ji['t'] < t0 + b['t']:
                u = max(0.0, min(1.0, (ji['t'] - t0) / b['t']))
                return b, u * u * (3 - 2 * u)
            t0 += b['t']
        return None, 0.0

    def jf_camera(self):
        b, u = self.jf_beat_u()
        if b is None:
            return None
        ji = self.jf_intro
        a = J.ARENAS[ji['k']]
        who = b.get('cam', ('boss', 1.3))[0]
        bp = self.jf_boss_pos(ji['bid']) or (a['x'], a['y'])
        if who == 'arena':
            x, y = a['x'], a['y']
        elif who == 'player':
            x, y = self.px, self.py
        elif who == 'mid':
            x, y = (bp[0] + self.px) / 2, (bp[1] + self.py) / 2
        elif who == 'pair':                       # el otro de la pareja (los Hermanos Sanguijuela)
            pk = a.get('pair')
            x, y = next(((v.x, v.y) for v in self.ents.values() if v.d[1] == pk), bp)
        else:
            x, y = bp
        ox, oy = b.get('off', (0, 0))
        if b.get('off2'):                         # la cámara se desliza durante el plano
            ox, oy = ox + (b['off2'][0] - ox) * u, oy + (b['off2'][1] - oy) * u
        return x + ox, y + oy - 40

    def jf_zoom(self):
        b, u = self.jf_beat_u()
        if b is None:
            return None
        c = b.get('cam', ('boss', 1.3))
        return c[1] + (c[2] - c[1]) * u if len(c) > 2 else c[1]

    def jf_skip(self):
        """[E] durante la escena de presentación: se salta (el servidor lleva al jefe a su sitio)."""
        ji = getattr(self, 'jf_intro', None)
        if not ji or ji['t'] >= ji['lt'] or ji['t'] < 0.6:
            return False
        self.pending_ev.append(['jskip'])
        return True

    def jf_scene_fx(self, names):
        """Los efectos de un plano de la escena (jefes.SCENES fx), alrededor del jefe."""
        ji = self.jf_intro
        x, y = self.jf_boss_pos(ji['bid']) or (J.ARENAS[ji['k']]['x'], J.ARENAS[ji['k']]['y'])
        P = self.parts
        for n in names:
            if n == 'afilar':                                   # chispas de las hoces al afilarse
                P.burst(x + 16, y - 40, 14, (255, 220, 150), spd=160, life=0.45, size=2)
                self.sfx.play('swing', 0.5)
            elif n == 'giro':
                self.jf_fx.append(['spin', x, y, 0.0, 120, 0.0, 0.0, 0.5, (230, 210, 210)])
                self.sfx.play('swing', 0.8)
            elif n in ('risa', 'campana'):
                self.sfx.play('bell', 0.5)
            elif n == 'cojo':                                   # arrastra la pierna: polvo a cada paso
                P.burst(x - 8, y, 8, (170, 160, 140), spd=50, life=0.8, size=2)
            elif n == 'luz':                                    # la luz que el Rey le prestó
                self.jf_fx.append(['pillar', x, y, 0.0, 0, 0, 0.0, 2.6, (255, 220, 140)])
                self.sfx.play('magic', 0.8)
            elif n == 'destello':                               # ...y te ciega un momento
                self.jf_flash = 1.0
                self.shake = max(self.shake, 10)
            elif n == 'polvo':                                  # se levanta: polvo y el martillo que arrastra
                P.burst(x, y + 4, 16, (170, 160, 140), spd=90, life=0.9, size=3)
                self.sfx.play('crush', 0.35)
            elif n == 'brasas':                                 # Valdris, que ardió: brasas que suben alrededor
                r_ = self.rng
                for _ in range(3):
                    P.burst(x + r_.uniform(-260, 260), y + r_.uniform(-40, 160), 1, r_.choice(((255, 150, 50), (255, 200, 90),
                            (230, 90, 30))), spd=40, life=2.4, size=2)
            elif n == 'chispas':                                # la luz del Rey le corre por la armadura
                P.burst(x + self.rng.uniform(-18, 18), y - 30 + self.rng.uniform(-30, 20), 2, (255, 236, 170), spd=70,
                        life=0.6, size=2)
            else:
                self.il_scene_fx(n, x, y)                       # los de la Madre Ilse (client_ilse.py)

    def jf_update(self, dt):
        self.jf_dt = dt
        self.jf_flash = max(0.0, getattr(self, 'jf_flash', 0.0) - dt * 1.4)
        ji = getattr(self, 'jf_intro', None)
        if ji:
            ji['t'] += dt
            t0 = 0.0
            for i, b in enumerate(ji['beats']):
                if ji['t'] < t0 + b['t']:
                    if i > ji['bi']:
                        ji['bi'] = i
                        ji['rep'] = {}
                        if b.get('fx'):
                            self.jf_scene_fx(b['fx'])
                    for n, every in b.get('rep', ()):        # los que se repiten durante el plano
                        ji['rep'][n] = ji['rep'].get(n, 0.0) + dt
                        if ji['rep'][n] >= every:
                            ji['rep'][n] -= every
                            self.jf_scene_fx([n])
                    break
                t0 += b['t']
            if ji['t'] >= ji['lt'] and not ji['card']:
                # su nombre, con la cámara en él (la cinemática de jefe de siempre, con una línea de su historia)
                ji['card'] = True
                p = self.jf_boss_pos(ji['bid']) or (self.px, self.py)
                D = J.DEFS[ji['kind']]
                self.cine = dict(kind='boss', x=p[0], y=p[1], title=D['n'], sub=D['t'], lore=J.LORE[ji['kind']]['lore'], lvl=2, t=0.0, dur=4.4)
                if ji['kind'] in J.CINE_CARD:
                    self.cine['tint'], self.cine['ring'] = J.CINE_CARD[ji['kind']]
                self.sfx.play('bell', 0.9)
            if ji['t'] >= ji['dur']:
                self.jf_intro = None
        epi = getattr(self, 'jf_epi', None)
        if epi:
            epi[1] += dt
            if epi[1] > 8.0:
                self.jf_epi = None
        if self.jf_sub:
            self.jf_sub[2] -= dt
            if self.jf_sub[2] <= 0:
                self.jf_sub = None
        keep = []
        for f in self.jf_fx:
            f[6] += dt
            if f[6] < f[7]:
                keep.append(f)
        self.jf_fx = keep
        alive = {v.d[0] for v in self.ents.values()} | {d['id'] for d in self.jf_dead}
        for i in [i for i in self.jf if i not in alive]:
            del self.jf[i]
        self.jf_dead_update(dt)
        self.zh_update(dt)

    def jf_draw_fx(self, s, ox, oy):
        self.sg_draw_grabs(s, ox, oy)                     # la cuerda del garfio de Abdón
        self.bs_draw_mark(s, ox, oy)                      # la marca del hereje de Bastian (client_bastian.py)
        self.il_draw_seal(s, ox, oy)                      # sellado en la cera de la Madre Ilse (client_ilse.py)
        self.rn_draw_hold(s, ox, oy)                      # con la cabeza en el agua de la Reina (client_reina.py)
        for kind, x, y, ang, rng, half, tt, dur, col in self.jf_fx:
            p = tt / dur
            sx, sy = x - ox, y - oy - gfx34.LIFT
            if kind == 'arc':
                # media luna del tajo, aplastada como el suelo en la vista 3/4
                a0, a1 = ang - half, ang + half
                n = 16
                outer, inner = [], []
                w = 1 - p
                for i in range(n + 1):
                    u = i / n
                    a = a0 + (a1 - a0) * u
                    th = math.sin(u * math.pi) * (16 * w + 3)
                    outer.append((sx + math.cos(a) * rng, sy + math.sin(a) * rng * PY))
                    inner.append((sx + math.cos(a) * (rng - th), sy + math.sin(a) * (rng - th) * PY))
                c = mix(col, (255, 255, 255), 0.3 * w)
                pygame.draw.polygon(s, c, outer + inner[::-1])
                pygame.draw.lines(s, (255, 255, 255), False, outer, max(1, int(3 * w)))
            elif kind == 'roots':
                # tres o cuatro raíces puntiagudas que suben deprisa y se hunden despacio
                h = (min(1.0, p / 0.15) if p < 0.15 else max(0.0, 1 - (p - 0.4) / 0.6) if p > 0.4 else 1.0)
                rr = random.Random(int(x * 13 + y * 7))
                pygame.draw.ellipse(s, (52, 40, 30), (sx - rng * 0.9, sy - rng * 0.35, rng * 1.8, rng * 0.7))
                order = sorted(range(4), key=lambda i: rr.random())
                for i in order:
                    ox_ = (i - 1.5) * rng * 0.42 + rr.uniform(-5, 5)
                    oy_ = rr.uniform(-rng * 0.22, rng * 0.22)
                    L = (52 + rr.uniform(0, 34)) * h
                    lean_ = rr.uniform(-0.4, 0.4)
                    bx, by = sx + ox_, sy + oy_
                    mid = (bx + lean_ * L * 0.4 + rr.uniform(-4, 4), by - L * 0.5)
                    tip = (bx + lean_ * L, by - L)
                    poly = [(bx - 9, by), (mid[0] - 5, mid[1]), tip, (mid[0] + 5, mid[1]), (bx + 9, by)]
                    pygame.draw.polygon(s, (104, 80, 54), poly)
                    pygame.draw.polygon(s, (44, 32, 24), poly, 2)
                    pygame.draw.line(s, (168, 136, 96), (bx - 3, by - 2), mid, 2)
                    if L > 30:
                        pygame.draw.circle(s, (110, 160, 80), (int(mid[0]), int(mid[1])), 4)
                        pygame.draw.circle(s, (150, 200, 110), (int(mid[0]) - 1, int(mid[1]) - 1), 2)
            elif kind == 'fosa':
                pass                                    # en el suelo, debajo de todos (client_osric.os_draw_ground)
            elif kind == 'spin':
                r = rng * (0.6 + 0.5 * p)
                pygame.draw.ellipse(s, col, (sx - r, sy - r * PY, 2 * r, 2 * r * PY), max(1, int(6 * (1 - p))))
            elif kind == 'pillar':
                # columna de luz suave: brilla de golpe y se abre y apaga
                a = (1 - p) ** 1.5 * min(1.0, p * 8)
                beam = self.jf_beam()
                bw = int(beam.get_width() * (0.6 + 0.9 * p))
                img = pygame.transform.smoothscale(beam, (max(2, bw), beam.get_height()))
                img.set_alpha(int(255 * a))
                s.blit(img, (sx - bw / 2, sy - beam.get_height() + 30), special_flags=pygame.BLEND_RGB_ADD)
                g = gfx34_glow(int(70 + 40 * p), int(200 * a))
                s.blit(g, (sx - g.get_width() / 2, sy - g.get_height() / 2), special_flags=pygame.BLEND_RGB_ADD)

    def jf_beam(self):
        b = getattr(self, '_jf_beam', None)
        if b is None:
            w, h = 90, 520
            b = pygame.Surface((w, h))
            for x in range(w):
                u = abs(x - (w - 1) / 2) / ((w - 1) / 2)
                hor = max(0.0, 1 - u * u) ** 2
                for y in range(0, h, 2):
                    v = y / h
                    vert = min(1.0, v / 0.5) * min(1.0, (1 - v) / 0.06)
                    k = hor * vert
                    c = (int(255 * min(1, k * 1.3)), int(225 * min(1, k * 1.2)), int(150 * k))
                    b.fill(c, (x, y, 1, 2))
            self._jf_beam = b
        return b

    def jf_draw_intro(self, s):
        """Presentación del jefe (bandas negras y sus frases) y su epitafio cuando cae."""
        F = self.F
        ji = getattr(self, 'jf_intro', None)
        b_, u_ = self.jf_beat_u()
        if b_ is not None and b_.get('grade'):
            # el color del plano (la noche azul ante la Puerta, el fuego de Valdris, la luz del Rey), con fundido
            r_, g_, bb_, al_ = b_['grade']
            k_ = min(1.0, u_ / 0.2, (1 - u_) / 0.2) if b_['t'] > 1 else 1.0
            if sum((r_, g_, bb_)) > 120:              # luz (fuego, la luz del Rey): se suma
                gr = pygame.Surface((W, H))
                f_ = al_ * k_ / 255
                gr.fill((int(r_ * f_), int(g_ * f_), int(bb_ * f_)))
                s.blit(gr, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
            else:                                     # sombra (la noche ante la Puerta): se pinta encima
                gr = pygame.Surface((W, H), pygame.SRCALPHA)
                gr.fill((r_, g_, bb_, int(al_ * k_)))
                s.blit(gr, (0, 0))
        if getattr(self, 'jf_flash', 0.0) > 0:
            fl = pygame.Surface((W, H), pygame.SRCALPHA)
            fl.fill((255, 240, 200, int(220 * self.jf_flash ** 2)))
            s.blit(fl, (0, 0))
        if ji and ji['t'] < ji['lt']:
            t = ji['t']
            a = min(1.0, t / 0.5, max(0.0, (ji['lt'] - t) / 0.4))
            bh = int(78 * a)
            pygame.draw.rect(s, (0, 0, 0), (0, 0, W, bh))
            pygame.draw.rect(s, (0, 0, 0), (0, H - bh, W, bh))
            t0 = 0.0
            for b in ji['beats']:
                d = b['t']
                if t0 <= t < t0 + d:
                    if b.get('text'):
                        text, who = b['text'], b.get('who')
                        la = min(1.0, (t - t0) / 0.35, (t0 + d - t) / 0.35)
                        name = J.DEFS[ji['kind']]['n'].split(',')[0] if who is None else who
                        from client import wrap
                        lns = wrap(text if text.startswith('(') else f'«{text}»', F.f['sub'], W - 220)
                        y0 = H - 128 - 26 * (len(lns) - 1)
                        F.blit(s, 'small', name, W / 2, y0 - 22, (230, 196, 120), 'tc', alpha=255 * la)
                        for i_, ln in enumerate(lns):
                            F.blit(s, 'sub', ln, W / 2, y0 + i_ * 26, (240, 236, 226), 'tc', alpha=255 * la)
                    break
                t0 += d
            if t > 0.6:
                F.blit(s, 'tiny', '[E] Saltar', W - 24, H - 30, (170, 160, 140), 'tr', alpha=200 * a)
        epi = getattr(self, 'jf_epi', None)
        if epi and not (self.show_inv or self.show_map or getattr(self, 'show_quest', False)):
            t = epi[1]
            a = min(1.0, max(0.0, (t - 1.2) / 0.8), max(0.0, (8.0 - t) / 1.0))
            if a > 0:
                from client import wrap
                for i, ln in enumerate(wrap(epi[0], F.f['reg'], 760)):
                    F.blit(s, 'reg', ln, W / 2, H * 0.3 + 84 + i * 26, (214, 204, 186), 'tc', alpha=255 * a)

    def jf_draw_sub(self, s):
        self.sg_draw_held(s)
        if not self.jf_sub:
            return
        name, text, tl = self.jf_sub[:3]
        kind = self.jf_sub[3] if len(self.jf_sub) > 3 else None
        a = min(1.0, tl / 0.6)
        y = H - 196 - (0 if not getattr(self, '_bb', False) else 10)
        txt = text if text.startswith('(') else f'«{text}»'      # lo que no se dice (el Ciervo no habla) va sin comillas
        face = kind is not None and self.cf_img(kind, 74, 88) is not None      # su cara (client_caras)
        w_ = max(self.F.f['ui'].size(txt)[0], self.F.f['small'].size(name)[0]) + 40
        fw = 88 if face else 0
        bh = 100 if face else 52
        x0 = W / 2 - (w_ + fw) / 2
        bg = pygame.Surface((w_ + fw, bh), pygame.SRCALPHA)
        bg.fill((0, 0, 0, int(140 * a)))
        s.blit(bg, (x0, y - 6 - (bh - 52)))
        if face:
            self.cf_draw(s, kind, x0 + 8, y - 6 - (bh - 52) + 6, 74, 88, alpha=255 * a)
        cx = x0 + fw + w_ / 2
        ty = y - (bh - 52) / 2
        self.F.blit(s, 'small', name, cx, ty, (230, 196, 120), 'tc', alpha=255 * a)
        self.F.blit(s, 'ui', txt, cx, ty + 20, (240, 236, 226), 'tc', alpha=255 * a)

    def jf_draw_dagger(self, s, x, y, sx, sy, a, vx, vy, glows, lights):
        """Daga de luz: tiembla en el aire mientras espera y deja estela al salir."""
        moving = abs(vx) + abs(vy) > 50
        if not moving:
            sx += math.sin(self.t * 50 + x) * 1.2
        ca, sa = math.cos(a), math.sin(a * 1.0)
        L = 20
        tip = (sx + ca * L, sy + sa * L * PY)
        tail = (sx - ca * 8, sy - sa * 8 * PY)
        if moving:
            pygame.draw.line(s, (255, 236, 170), (sx - ca * 46, sy - sa * 46 * PY), tail, 3)
        pygame.draw.polygon(s, (255, 236, 150), [tip, (sx - sa * 4, sy + ca * 4 * PY), tail, (sx + sa * 4, sy - ca * 4 * PY)])
        pygame.draw.line(s, (255, 255, 240), tail, tip, 1)
        glows.append((x, y, 40, (200, 170, 70)))
        lights.append((x, y, 90, (255, 220, 140)))


_GLOW = {}


def gfx34_glow(r, a):
    """Resplandor redondo (para sumar a la imagen)."""
    key = (r // 4, a // 16)
    g = _GLOW.get(key)
    if g is None:
        R = max(4, key[0] * 4)
        g = pygame.Surface((2 * R, 2 * R))
        for i in range(12):
            f = 1 - i / 12
            k = (i + 1) / 12 * (key[1] * 16) / 255
            pygame.draw.circle(g, (int(120 * k), int(100 * k), int(50 * k)), (R, R), int(R * f))
        _GLOW[key] = g
    return g


def _adelta(a, b):
    """Cuánto hay que girar de a a b (por el camino corto)."""
    return (b - a + math.pi) % math.tau - math.pi
