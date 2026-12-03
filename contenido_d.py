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

# --------------------------------------------------------------------------- eventos del mundo (D1)
# clave: (título del cartel, subtítulo, color, peso)
WORLD_EVENTS = {
    'luna': ('LUNA DE SANGRE', 'Las runas valen el doble... y los enemigos golpean más fuerte', (230, 50, 60), 14),
    'meteoro': ('LLUVIA DE ESTRELLAS', 'Un meteorito caerá pronto: su núcleo guarda tesoros', (255, 160, 70), 22),
    'caravana': ('CARAVANA ASEDIADA', 'Defiende la caravana de los bandidos: los mercaderes te lo pagarán', (255, 210, 90), 20),
    'errante': ('UN JEFE ERRANTE', 'Un enemigo poderoso vaga por la isla', (255, 70, 70), 18),
    'grieta': ('GRIETA DEL VACÍO', 'Cierra la grieta resistiendo tres oleadas', (180, 110, 255), 20),
}
EVENT_NAMES = {'luna': 'Luna de sangre', 'meteoro': 'Meteorito', 'caravana': 'Caravana asediada', 'errante': 'Jefe errante',
               'grieta': 'Grieta del vacío'}
CARAVAN_FOES = ['bandido', 'bandido', 'arquero', 'espadachin', 'ballestero', 'capitan']
METEOR_FOES = ['brasa', 'diablillo', 'salamandra']

# --------------------------------------------------------------------------- pactos (D2)
# clave: (nombre, descripción, % de ecos extra, modificadores)
PACTS = {
    'fragil': ('Carne frágil', 'Tu vida máxima baja un 30 %.', 20, {'php': 0.70}),
    'sed': ('Sed eterna', 'Empiezas con un frasco menos y curan un 20 % menos.', 15, {'flasks': -1, 'fheal': 0.8}),
    'fieras': ('Bestias fieras', 'Los enemigos hacen un 30 % más de daño.', 25, {'edmg': 1.3}),
    'hierro': ('Pieles de hierro', 'Los enemigos tienen un 40 % más de vida.', 25, {'ehp': 1.4}),
    'marcados': ('Los marcados', 'Más élites, y con un rasgo más.', 20, {'elite': 0.08, 'aff': 1}),
    'prisa': ('Lluvia impaciente', 'El día dura un 20 % menos.', 20, {'phase': 0.8}),
    'bolsa': ('Bolsa rota', 'Ganas un 40 % menos de runas.', 15, {'runes': 0.6}),
    'ciego': ('Ceguera', 'Sin minimapa (el mapa grande sigue funcionando).', 10, {'blind': 1}),
    'colera': ('Señores coléricos', 'Los jefes tienen un 25 % más de vida y daño.', 30, {'bhp': 1.25, 'bdmg': 1.25}),
}
PACT_ORDER = list(PACTS)

# --------------------------------------------------------------------------- niveles de Noche (D15)
# cada nivel incluye los anteriores; +10 % de ecos por nivel
NOCHE_LEVELS = [
    ('Noche I', 'Los enemigos tienen un 10 % más de vida.', {'ehp': 1.1}),
    ('Noche II', 'Los frascos curan un 15 % menos.', {'fheal': 0.85}),
    ('Noche III', 'Aparecen más élites.', {'elite': 0.05}),
    ('Noche IV', 'Los enemigos hacen un 10 % más de daño.', {'edmg': 1.1}),
    ('Noche V', 'Los jefes tienen un 15 % más de vida.', {'bhp': 1.15}),
    ('Noche VI', 'El día dura un 10 % menos.', {'phase': 0.9}),
    ('Noche VII', 'Los enemigos tienen otro 15 % más de vida.', {'ehp': 1.15}),
    ('Noche VIII', 'Empiezas con un frasco menos.', {'flasks': -1}),
    ('Noche IX', 'Los enemigos hacen otro 15 % más de daño.', {'edmg': 1.15}),
    ('Noche X', 'Los jefes hacen un 20 % más de daño y las élites tienen un rasgo más.', {'bdmg': 1.2, 'aff': 1}),
]
NOCHE_MAX = len(NOCHE_LEVELS)
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']


def run_mods(pacts, nl):
    """Combina pactos y nivel de Noche en un diccionario de modificadores."""
    m = {'php': 1.0, 'flasks': 0, 'fheal': 1.0, 'edmg': 1.0, 'ehp': 1.0, 'elite': 0.0, 'aff': 0, 'phase': 1.0,
         'runes': 1.0, 'blind': 0, 'bhp': 1.0, 'bdmg': 1.0}
    srcs = [PACTS[k][3] for k in pacts if k in PACTS] + [NOCHE_LEVELS[i][2] for i in range(max(0, min(NOCHE_MAX, nl)))]
    for d in srcs:
        for k, v in d.items():
            if k in ('flasks', 'aff', 'blind'):
                m[k] += v
            elif k == 'elite':
                m[k] += v
            else:
                m[k] *= v
    return m


def ecos_mult(pacts, nl):
    return 1 + sum(PACTS[k][2] for k in pacts if k in PACTS) / 100 + 0.1 * max(0, min(NOCHE_MAX, nl))

# --------------------------------------------------------------------------- herrero (D5)
SMITH_COUNT = 4
SMITH_LINES = ['«El acero recuerda cada golpe. Dámelo y lo haré recordar más.»',
               '«Dos hojas iguales valen menos que una mejor. Fundámoslas.»',
               '«La llama de mi fragua no se apaga ni bajo la Noche Eterna.»']
