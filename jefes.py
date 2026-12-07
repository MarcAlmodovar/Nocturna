# -*- coding: utf-8 -*-
"""Modo historia (H3): jefes «de verdad» (solo datos, los usan el servidor y el cliente).

Cada jefe pelea en su arena, cerrada con un muro de niebla. Sus ataques son poses animadas (preparación, golpe y
recuperación), con golpes retrasados y cadenas que cambian cada vez. Hablan al empezar, al cambiar de fase y al caer.
"""
import mundo
from data import TILE

# poses que el servidor manda al cliente (el cliente sabe dibujar cada una)
POSES = ['idle', 'walk', 'over_w', 'over_h', 'over_s', 'over_r', 'side_w', 'side_s', 'back_w', 'back_s', 'stab_w', 'stab_s',
         'thr_w', 'thr_s', 'jump_w', 'jump_a', 'jump_s', 'spin_w', 'spin_s', 'cross_w', 'cross_s', 'stagger', 'kneel', 'taunt',
         'rise', 'summon', 'gold_w', 'gold_s', 'reap_w', 'reap_s', 'hook_w', 'hook_s']
POSE_ID = {n: i for i, n in enumerate(POSES)}

# arenas: centro en casillas, radio en píxeles; el jefe espera en el centro y la niebla cierra el círculo
ARENAS = {
    'cosecha': dict(name='Plaza de la Cosecha', boss='ulric', tx=4288, ty=4736, r=440,
                    story='La plaza donde la Guardia Gris reúne cada año a los elegidos para la Cosecha. Ulric los espera con sus hoces.'),
    'puerta_gris': dict(name='Patio del Heraldo', boss='gaspar', tx=3328, ty=5724, r=470,
                        story='Explanada ante la Puerta del Castillo Gris. Sir Gaspar la guarda desde que el Rey le encargó encontrarte.'),
}
for _k, _a in ARENAS.items():
    _a['x'] = _a['tx'] * TILE + TILE // 2
    _a['y'] = _a['ty'] * TILE + TILE // 2

# jefes: vida, daño, velocidad, radio, tamaño de dibujo, runas, fase 2 (fracción de vida), lo que dejan al caer
DEFS = {
    'ulric': dict(
        n='Ulric, el Cosechador', t='Verdugo de la Guardia Gris', hp=1150, dmg=17, spd=118, r=20, scale=1.55, runes=900,
        p2=0.5, drop='u_hoces', retreat=False,
        col=(58, 52, 56), col2=(170, 40, 40),
        say={'start': ['Otro para la Cosecha. Arrodíllate y no dolerá.', 'Te escapaste del carro... el Rey odia que le falte grano.'],
             'p2': ['¡Basta de juegos! ¡La siega empieza ahora!'],
             'heal': ['Bebe, bebe. La carne fresca corta mejor.'],
             'kill': ['Uno más para el granero.'],
             'die': ['Las hoces... no eran... para mí...']}),
    'gaspar': dict(
        n='Sir Gaspar, el Heraldo Cojo', t='Comandante de la Guardia Gris', hp=2050, dmg=24, spd=104, r=21, scale=1.7, runes=2400,
        p2=0.55, drop='u_daga_heraldo', retreat=True,
        col=(112, 116, 128), col2=(230, 196, 90),
        say={'start': ['Así que eres tú. Esperaba algo más... alto.', 'El Rey me pidió tu cabeza. No te la pediré dos veces.'],
             'p2': ['Te concedo el honor de ver la luz del Heraldo.', '¡Arrodíllate ante la luz que me dieron!'],
             'heal': ['¿Sed? Bebe tranquilo... te espero.', 'Ese frasco no te salvará.'],
             'taunt': ['Ruedas como un perro asustado.', '¿Huyes? Esta pierna coja te alcanza igual.', 'Levanta el arma, al menos.'],
             'kill': ['Vuelve cuando sepas quién eres.', 'Qué pena. Tenía tantas preguntas.'],
             'die': ['Bien... muy bien. Ya sabes lo que eres. Nos veremos en Solmeria.']}),
}

# armas únicas que dejan (se dan con su historia)
UNIQUE = {
    'u_hoces': dict(name='Hoces del Cosechador', look='guadana', story='Las hoces gemelas con las que Ulric segaba a los elegidos de la Cosecha.'),
    'u_daga_heraldo': dict(name='Daga de luz del Heraldo', look='daga',
                           story='Se le cayó a Sir Gaspar al retirarse. Aún brilla con la luz que el Rey le concedió.'),
}


def arena_of(boss):
    for k, a in ARENAS.items():
        if a['boss'] == boss:
            return k
    return None
