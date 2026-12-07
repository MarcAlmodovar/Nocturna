# -*- coding: utf-8 -*-
"""Modo historia (H4a): el prólogo, «La Cosecha de Espigal» (solo datos; los usan el servidor y el cliente).

Eres de la Guardia Gris (te criaste en su orfanato). Esta noche te toca la Cosecha de Espigal: el Resquicio cayó en el
pozo de la aldea y todo el que bebió lo lleva dentro. Te niegas a matar a Marta y a su hija Nela, la Guardia se vuelve
contra ti, Ulric te cierra la plaza y huyes saltando al torrente. Despiertas en la orilla del río, en Limhaven: nadie te
recuerda. Alguien te sacó del agua y encendió una hoguera (es Sir Aldren, que te sigue sin decírtelo).
"""
from data import TILE
import mundo
import planos

# etapas, en orden
STAGES = ['intro', 'orden', 'casas', 'familia', 'traicion', 'camino', 'plaza', 'huida', 'salto', 'despertar', 'hecho']
NIGHT = set(STAGES[:STAGES.index('despertar')])       # en Espigal es de noche y arde

# qué tienes que hacer en cada etapa (texto del objetivo)
GOALS = {
    'orden': 'Habla con el capitán Bertrán',
    'casas': 'Registra las casas de Espigal',
    'familia': 'Decide',
    'traicion': 'Sobrevive a la Guardia Gris',
    'camino': 'Lleva a Marta y a Nela hasta la plaza',
    'plaza': 'Ulric te cierra el paso: atraviesa la niebla',
    'huida': 'Huye por el Salto del Segador',
    'salto': 'Salta al torrente',
    'despertar': 'Busca refugio en Brezal, al oeste del río',
}

NAMES = {'bertran': 'Capitán Bertrán', 'marta': 'Marta', 'nela': 'Nela', 'soldado': 'Soldado de la Guardia', 'voz': ''}

# lo que se dice en cada momento: (quién, texto); {n} es el nombre del personaje
DLG = {
    'orden': [('bertran', 'Llegas tarde, {n}. El Resquicio cayó en el pozo de Espigal en primavera. Todo el que bebió de ese pozo lo lleva dentro.'),
              ('bertran', 'Ulric está reuniendo en la plaza a los que bebieron. Tú registra las casas: que no quede nadie escondido.'),
              ('bertran', 'Y no los mires a la cara. Así se duerme mejor.')],
    'familia': [('marta', '¡No! Por favor... Nela solo bebió agua. ¡Tiene siete años!'),
                ('nela', 'Mamá, ¿es el Rey?')],
    'traicion': [('soldado', '¿Qué haces? ¡Capitán, el nuevo se ablanda!'),
                 ('bertran', 'Pues que Ulric lo coseche con ellas. ¡Matadlo!')],
    'camino': [('marta', 'Gracias... La única salida del valle es por la plaza. Detrás está el Salto del Segador: el torrente baja hasta el río.'),
               ('marta', 'Ve delante. Nosotras te seguimos.')],
    'plaza': [('marta', 'Déjame vendarte eso. Ulric está ahí dentro, con los que bebieron del pozo.'),
              ('nela', 'Ese hombre tiene dos hoces. Las afila cantando.')],
    'huida': [('bertran', '¡Ha matado a Ulric! ¡Tocad las campanas! ¡Que no salga del valle!'),
              ('marta', '¡Al Salto, rápido! ¡Nosotras te seguimos!')],
    'salto': [('marta', 'Nosotras conocemos las sendas del monte. A ti te buscarán por todo el reino. Salta: el torrente baja al río.'),
              ('nela', '¿Cómo te llamas?'),
              ('nela', '{n}... Yo me acordaré de ti.')],
    'despertar': [('voz', 'A tu lado arde una hoguera que no encendiste. Unas huellas de botas se alejan hacia el norte.')],
    'brezal': [('voz', 'Brezal. Nadie te mira dos veces. Nadie te recuerda.')],
}

# lo que dice Ulric al empezar en el prólogo (jefes.DEFS['ulric'] tiene las demás)
ULRIC_START = ['¿Un Gris que baja el arma? El Rey también cosecha traidores.', 'Bertrán dice que te has ablandado. Yo te enseño a segar.']

# la introducción: lo que pasó hace mil años y por qué estás esta noche en Espigal
INTRO = ['Hace mil años, el Rey David mató a Dios en la Noche Roja.',
         'El alma de Manolo estalló en Resquicios que cayeron por todo el mundo. A quien los absorbe, lo pudren.',
         'Desde entonces, cada noche dura un poco más.',
         'Cada otoño, la Guardia Gris sale a la Cosecha: donde cae un Resquicio, no queda nadie.']
ORIGIN_INTRO = {
    'caballero': 'Te criaste en el orfanato de la Guardia Gris y llevas su capa desde los quince años. Esta es tu primera Cosecha.',
    'mercenario': 'Te criaste en el orfanato de la Guardia Gris y te fuiste en cuanto pudiste. Esta noche la Guardia paga bien: le faltan brazos para la Cosecha.',
    'hechicero': 'Del orfanato de la Guardia Gris pasaste a la Torre de las Mil Lentes. La Torre te presta a la Guardia: alguien tiene que encontrar el Resquicio.',
    'explorador': 'Te criaste en el orfanato de la Guardia Gris. Ahora rastreas para ella: esta noche, que nadie de Espigal escape al monte.',
    'clerigo': 'Del orfanato de la Guardia Gris pasaste al seminario de la Llama Velada. La Iglesia te manda a bendecir la Cosecha.',
    'ladron': 'Te criaste en el orfanato de la Guardia Gris y en los callejones de Solmeria. Te pillaron robando: tu indulto es una noche en la Cosecha.',
    'desdichado': 'Te criaste en el orfanato de la Guardia Gris y nunca tuviste nada más. La Guardia te dio un plato y una orden.',
}
TITLE = ('PRÓLOGO', 'La Cosecha de Espigal')
FALL = ['El torrente te arrastra entre las rocas...', '...una noche y un día.', 'Alguien te saca del agua.']
WAKE_TITLE = ('EL CABALLERO OLVIDADO', 'Praderas de Limhaven')

# pistas del tutorial: (clave, etapas en las que sale, texto con las teclas entre corchetes)
HINTS = [
    ('mover', ('orden',), '[W A S D] moverte'),
    ('hablar', ('orden',), '[E] hablar, recoger, usar'),
    ('rodar', ('casas',), '[Espacio] voltereta: mientras ruedas no te hacen daño'),
    ('inv', ('casas',), '[Tab] inventario: tu equipo, y la historia de tu arma al pasar el ratón'),
    ('atacar', ('traicion',), '[Clic] atacar   ·   [Clic derecho] ataque fuerte'),
    ('arte', ('traicion', 'camino'), '[C] ataque especial de tu arma'),
    ('hechizo', ('traicion', 'camino'), '[X] lanzar hechizo (gasta PM, la barra azul)'),
    ('frasco', ('traicion', 'camino', 'plaza', 'huida'), '[F] beber un frasco: te cura'),
    ('aguante', ('camino',), 'Atacar y rodar gasta aguante (la barra verde): si se vacía, no puedes'),
    ('cambiar', ('camino',), '[1] [2] [3] cambiar de arma'),
    ('niebla', ('plaza',), '[E] atravesar la niebla: dentro espera un gran enemigo'),
    ('runas', ('huida',), 'Las runas suben de nivel en un Lugar de Gracia. Si mueres, se quedan donde caíste'),
    ('mapa', ('despertar',), '[M] mapa   ·   los Lugares de Gracia curan, rellenan frascos y guardan tu regreso'),
]

# patrullas de la Guardia: marca del plano -> enemigos
PATROLS = {
    'traicion': ('H', ['espadachin', 'lancero']),
    'g1': ('1', ['espadachin', 'lancero']),
    'g2': ('2', ['ballestero', 'espadachin']),
    'huida': ('3', ['ballestero', 'lancero', 'ballestero']),
}

# casas que arden (esquina del muro de arriba en el plano de Espigal, ancho)
FIRES = [(2, 8, 7), (12, 8, 9), (22, 8, 8), (2, 16, 7), (28, 19, 6), (49, 16, 6)]

# límites del valle durante la noche (casillas, desde el centro de la plaza): x, y mínimos y máximos
BOUNDS = (-36, -63, 36, 31)


def site(k):
    for st in mundo.plan().sites:
        if st['k'] == k:
            return st
    return None


def at(k, ch, i=0):
    """Píxel (centro de casilla) de la marca `ch` del plano del sitio `k`."""
    st = site(k)
    x, y = planos.find(st['plan'], ch)[i]
    return ((st['sx'] + x) * TILE + TILE // 2, (st['sy'] + y) * TILE + TILE // 2)


def tile_px(k, x, y):
    st = site(k)
    return ((st['sx'] + x) * TILE + TILE // 2, (st['sy'] + y) * TILE + TILE // 2)


_P = {}


def P(name):
    """Puntos del guion, en píxeles."""
    if not _P:
        import jefes
        a = jefes.ARENAS['cosecha']
        _P.update(start=at('espigal', 'A'), bertran=at('espigal', 'K'), house=at('espigal', 'H'), hide=at('espigal', 'E'),
                  well=at('espigal', 'O'), g1=at('espigal', '1'), g2=at('espigal', '2'), g3=at('espigal', '3'),
                  ledge=at('salto', 'L'), family_end=at('salto', 'N'), aldren=at('salto', 'D'), wake=at('recodo', 'W'),
                  plaza=(a['x'], a['y']), plaza_n=(a['x'] - 9 * TILE, a['y'] - a['r'] - 70),
                  brezal=(mundo.PLACE_BY_KEY['brezal']['x'] * TILE, mundo.PLACE_BY_KEY['brezal']['y'] * TILE))
        hx, hy = _P['house']
        _P['door'] = (hx - 5 * TILE, hy)
    return _P[name]


def bounds_px():
    cx, cy = P('plaza')
    x0, y0, x1, y1 = BOUNDS
    return cx + x0 * TILE, cy + y0 * TILE, cx + x1 * TILE, cy + y1 * TILE


# por dónde andan Marta y Nela (de un punto del guion al siguiente)
def family_path(stage):
    if stage == 'camino':
        hx, hy = P('house')
        return [P('house'), P('door'), (hx - 5 * TILE, hy + 4 * TILE), (hx - 22 * TILE, hy + 4 * TILE), (hx - 22 * TILE, hy + 13 * TILE),
                P('hide'), P('plaza_n')]
    if stage in ('huida', 'salto'):
        lx, ly = P('ledge')
        return [P('plaza_n'), P('plaza'), (lx, ly - 7 * TILE), P('family_end')]
    return []
