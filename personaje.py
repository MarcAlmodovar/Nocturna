# -*- coding: utf-8 -*-
"""Modo historia (H2): atributos, niveles, orígenes y escalado de armas del personaje propio.

Como en Elden Ring: el nivel es la suma de los 8 atributos menos 79. Cada origen empieza con sus atributos,
su arma y un estilo de combate (las habilidades Q/R/C salen de una clase de Expedición).
"""
from data import CHARACTERS, WEAPON_CATS

ATTRS = ['vig', 'men', 'agu', 'fue', 'des', 'int', 'fe', 'arc']
ATTR_NAMES = {'vig': 'Vigor', 'men': 'Mente', 'agu': 'Aguante', 'fue': 'Fuerza', 'des': 'Destreza', 'int': 'Inteligencia',
              'fe': 'Fe', 'arc': 'Arcano'}
ATTR_DESC = {'vig': 'Vida máxima.', 'men': 'Recarga de habilidades y de la definitiva.', 'agu': 'Aguante máximo y su recuperación.',
             'fue': 'Daño de armas pesadas.', 'des': 'Daño de armas rápidas y de tiro.', 'int': 'Daño de bastones y hechicerías.',
             'fe': 'Daño de sellos y milagros; curación de los frascos.', 'arc': 'Críticos, runas obtenidas y armas extrañas.'}
ATTR_MAX = 99
LEVEL_MAX = 713          # 8 × 99 − 79

# origen: nombre, descripción, estilo de combate (clase de Expedición), atributos, arma inicial, colores de la ropa
ORIGINS = {
    'caballero': dict(name='Caballero', desc='Un caballero de la guardia que desertó. Equilibrado y resistente.', base='vanguardia',
                      attrs=dict(vig=15, men=10, agu=11, fue=14, des=13, int=9, fe=9, arc=7), weapon='espada',
                      col=(70, 96, 150), col2=(200, 200, 210)),
    'mercenario': dict(name='Mercenario', desc='Vende su hacha al mejor postor. Mucha fuerza y vida.', base='berserker',
                       attrs=dict(vig=14, men=9, agu=12, fue=16, des=10, int=7, fe=8, arc=11), weapon='hacha',
                       col=(120, 70, 50), col2=(170, 150, 120)),
    'hechicero': dict(name='Hechicero', desc='Estudió las estrellas en la Torre de las Mil Lentes. Frágil y sabio.', base='piromante',
                      attrs=dict(vig=9, men=15, agu=9, fue=8, des=12, int=16, fe=7, arc=9), weapon='baston',
                      col=(60, 60, 120), col2=(190, 170, 230)),
    'explorador': dict(name='Explorador', desc='Cazador de los bosques de Limhaven. Rápido y certero.', base='cazadora',
                       attrs=dict(vig=12, men=11, agu=13, fue=12, des=15, int=9, fe=8, arc=8), weapon='arco',
                       col=(70, 100, 60), col2=(170, 140, 90)),
    'clerigo': dict(name='Clérigo', desc='Sirvió a la Llama Velada hasta descubrir su mentira. Fe y milagros.', base='guardiana',
                    attrs=dict(vig=10, men=14, agu=8, fue=11, des=9, int=7, fe=16, arc=10), weapon='sello',
                    col=(200, 190, 160), col2=(150, 110, 60)),
    'ladron': dict(name='Ladrón', desc='Creció en los callejones de Solmeria. Ágil y con suerte.', base='sombra',
                   attrs=dict(vig=10, men=11, agu=10, fue=9, des=13, int=9, fe=8, arc=14), weapon='daga',
                   col=(60, 56, 60), col2=(140, 40, 40)),
    'desdichado': dict(name='Desdichado', desc='No tiene nada ni a nadie. Todos los atributos a 10: para quien sabe lo que hace.',
                       base='berserker', attrs=dict(vig=10, men=10, agu=10, fue=10, des=10, int=10, fe=10, arc=10), weapon='punos',
                       col=(120, 110, 95), col2=(150, 140, 120)),
}
ORIGIN_ORDER = ['caballero', 'mercenario', 'hechicero', 'explorador', 'clerigo', 'ladron', 'desdichado']

# recuerdo inicial (objeto con el que empiezas)
MEMENTOS = {
    'nada': ('Nada', 'Empiezas sin nada.'),
    'frasco': ('Frasco de más', 'Un frasco de curación extra.'),
    'runas': ('Bolsa de runas', 'Empiezas con 600 runas.'),
    'amuleto': ('Amuleto de la madre', 'Un talismán corriente de recuerdo.'),
    'afilar': ('Piedra de afilar', 'Tu arma inicial empieza mejorada (+1).'),
}
MEMENTO_ORDER = ['nada', 'frasco', 'runas', 'amuleto', 'afilar']

# escalado de armas: categoría -> {atributo: letra}
GRADE = {'S': 0.030, 'A': 0.024, 'B': 0.018, 'C': 0.012, 'D': 0.007, 'E': 0.003}
SCALING = {
    'espada': dict(fue='C', des='C'), 'mandoble': dict(fue='B', des='D'), 'daga': dict(des='A', arc='D'), 'lanza': dict(fue='C', des='B'),
    'martillo': dict(fue='A'), 'katana': dict(des='B', fue='D'), 'hacha': dict(fue='B', des='D'), 'guadana': dict(fue='C', arc='C'),
    'latigo': dict(des='B', arc='D'), 'punos': dict(fue='C', des='C'), 'arco': dict(des='B'), 'ballesta': dict(des='D'),
    'baston': dict(int='A'), 'sello': dict(fe='A'), 'tomo': dict(int='B', arc='C'), 'chakram': dict(des='B', arc='D'),
    'cuchillos': dict(des='B', arc='C'), 'u_hoces': dict(des='B', arc='C'), 'u_garras': dict(fue='B', des='C'), 'u_garfio': dict(fue='B', des='C'), 'u_pala': dict(fue='A', fe='D'), 'u_lanza_guia': dict(des='B', fue='C'), 'u_mangual': dict(fue='B', fe='C'), 'u_cirial': dict(fue='C', fe='B'), 'u_cantaro': dict(fue='B', int='C'), 'u_estoque': dict(des='A', arc='D'), 'u_asta': dict(fue='B', fe='C'), 'u_cadena': dict(des='B', fue='C'), 'u_daga_heraldo': dict(des='B', fe='C'), 'u_martillo_heraldo': dict(fue='B', fe='C'), 'vara': dict(int='B', fe='D'), 'rodela': dict(fue='B'), 'mangual': dict(fue='B', des='D'),
    'alabarda': dict(fue='B', des='C'), 'nunchaku': dict(des='A'), 'bumeran': dict(des='B'), 'arpon': dict(fue='C', des='C'),
    'paves': dict(fue='A'), 'abanicos': dict(des='B', arc='C'), 'arcabuz': dict(des='C', arc='C'), 'campana': dict(fe='A'),
    'serpentina': dict(arc='A'), 'orbes': dict(int='B', arc='C'), 'guanteletes': dict(fue='B'), 'hoces': dict(des='B', arc='D'),
    'tridente': dict(fue='C', fe='C'), 'baraja': dict(arc='A'),
}
DEFAULT_SCALING = dict(fue='C', des='C')
import magia as _magia
SCALING.update(_magia.CAT_SCALING)
import armas_historia as _ah
SCALING.update(_ah.scaling())


def scaling(cat):
    return SCALING.get(cat, DEFAULT_SCALING)


def _soft(v, base=10):
    """Puntos útiles por encima de `base`, con topes blandos en 40 y 60."""
    a = max(0, min(v, 40) - base)
    b = max(0, min(v, 60) - 40) * 0.5
    c = max(0, v - 60) * 0.25
    return a + b + c


def weapon_bonus(attrs, cat):
    """Multiplicador de daño del arma por los atributos."""
    return 1 + sum(GRADE[g] * _soft(attrs.get(a, 10)) for a, g in scaling(cat).items())


def level_of(attrs):
    return sum(attrs.get(a, 10) for a in ATTRS) - 79


def level_cost(lvl):
    """Runas para pasar del nivel `lvl` al siguiente."""
    return int(100 + 30 * lvl + 1.2 * lvl ** 2)


def hp_mult(v):
    if v <= 40:
        return 0.4 + 0.04 * v
    if v <= 60:
        return 2.0 + 0.025 * (v - 40)
    return 2.5 + 0.005 * (v - 60)


def st_mult(a):
    return 0.7 + 0.025 * min(a, 40) + 0.01 * max(0, min(a, 60) - 40) + 0.003 * max(0, a - 60)


def clean_sc(d):
    """Valida el personaje que manda un cliente. Devuelve None si no sirve."""
    if not isinstance(d, dict) or d.get('origin') not in ORIGINS:
        return None
    o = d['origin']
    import aspecto
    look = aspecto.clean(d.get('look'))
    mem = d.get('memento') if d.get('memento') in MEMENTOS else 'nada'
    return {'origin': o, 'attrs': clean_attrs(d.get('attrs') or {}, o), 'look': look, 'memento': mem,
            'name': str(d.get('name', ''))[:16]}


def clean_attrs(d, origin):
    base = ORIGINS[origin]['attrs']
    out = {}
    for a in ATTRS:
        try:
            out[a] = max(base[a], min(ATTR_MAX, int(d.get(a, base[a]))))
        except (TypeError, ValueError):
            out[a] = base[a]
    return out


def apply_stats(p, s):
    """Cambia las estadísticas calculadas `s` según los atributos del personaje de la historia `p.sc`."""
    sc = p.sc
    at = sc['attrs']
    s['mhp'] *= hp_mult(at['vig'])
    s['mst'] = s['mst'] * st_mult(at['agu'])
    s['stregen'] *= 1 + 0.008 * max(0, at['agu'] - 10)
    m = max(0, at['men'] - 10)
    s['cdr'] = min(0.6, s['cdr'] + min(0.35, 0.007 * m))
    s['ult'] *= 1 + 0.015 * m
    s['flask'] *= 1 + 0.006 * max(0, at['fe'] - 10)
    s['crit'] += 0.0025 * max(0, at['arc'] - 10)
    s['runes'] *= 1 + 0.008 * max(0, at['arc'] - 10)
    w = p.weapons[p.slot]
    cat = w['c'] if w else 'punos'
    if _ah.meets(at, _ah.req_of(cat)):
        s['dmg'] *= 0.6        # sin los requisitos el arma pega poco y no escala (como en los Souls)
    else:
        s['dmg'] *= weapon_bonus(at, cat)
    import armaduras
    s['dr'] += armaduras.defense(p.armor)
    p.st_roll = armaduras.roll_class(p.armor, at['agu'])
    s['spd'] *= armaduras.ROLLS[p.st_roll]['spd']
