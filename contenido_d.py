# -*- coding: utf-8 -*-
"""Datos de la fase D: rasgos de élite, postura, eventos del mundo, pactos, niveles de Noche, herrero, bestiario..."""

# --------------------------------------------------------------------------- élites con rasgos (D9)
# código de una letra (viaja en la instantánea), nombre, color, descripción
AFFIXES = {
    'veloz': ('v', 'Veloz', (120, 230, 255), 'Se mueve y ataca mucho más rápido.'),
    'gigante': ('g', 'Gigante', (230, 190, 120), 'Más grande, más vida y no retrocede.'),
    'explosivo': ('x', 'Explosivo', (255, 140, 60), 'Al morir estalla tras un instante.'),
    'escarcha': ('e', 'Escudo de escarcha', (170, 220, 255), 'Un escudo de hielo absorbe el daño y se regenera.'),
    'vampirico': ('m', 'Vampírico', (230, 60, 90), 'Se cura con el daño que te hace.'),
    'teleporta': ('t', 'Errático', (200, 140, 255), 'Aparece de golpe a tu espalda.'),
    'invocador': ('i', 'Invocador', (150, 255, 170), 'Llama a sus secuaces cada poco.'),
    'ardiente': ('a', 'Ardiente', (255, 110, 40), 'Deja un rastro de fuego al moverse.'),
    'espinoso': ('s', 'Espinoso', (200, 200, 120), 'Devuelve parte del daño cuerpo a cuerpo.'),
}
AFFIX_BY_CODE = {v[0]: k for k, v in AFFIXES.items()}
ELITE_MINIONS = {'fuego': 'diablillo', 'hielo': 'lobo_escarcha', 'veneno': 'limito', '': 'duende', 'sagrado': 'esqueleto',
                 'cristal': 'polilla', 'rayo': 'polilla', 'sangrado': 'esqueleto'}

# --------------------------------------------------------------------------- postura (D10)
POSTURE_NORMAL = 0.40     # fracción de la vida máxima
POSTURE_BOSS = 0.11
POSTURE_DELAY = 2.4       # segundos sin golpes antes de recuperarse
BREAK_STUN = 2.2
BREAK_STUN_BOSS = 3.4
RIPOSTE_MULT = 2.6
RIPOSTE_MULT_BOSS = 2.0
