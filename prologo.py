# -*- coding: utf-8 -*-
"""Modo historia (H4a): el prólogo, «La Cosecha de Espigal» (solo datos; los usan el servidor y el cliente).

Despiertas en el Cuartel de la Guardia Gris la mañana de la Cosecha (te criaste en el orfanato de la Guardia). Tobías,
tu amigo del orfanato, te cuenta qué pasa; la sargento Brask te entrena en el patio; el capitán Bertrán explica a la
columna lo de Espigal (el Resquicio cayó en su pozo). Al anochecer bajáis a la aldea. Te niegas a matar a Marta y a su
hija Nela, Tobías te deja ir, la Guardia se vuelve contra ti, Ulric te cierra la plaza y saltas al torrente. Despiertas
en el campamento de un caballero viejo y sin blasón (es Sir Aldren, que no dice quién es) que te explica el mundo, te
regala su caballo y te manda a Brezal, con Mirla.
"""
from data import TILE
import mundo
import planos

# etapas, en orden
STAGES = ['intro', 'cuartel', 'patio', 'leccion', 'reunion', 'marcha', 'orden', 'casas', 'familia', 'traicion', 'camino', 'plaza',
          'huida', 'salto', 'aldren', 'mision', 'hecho']
CUARTEL = {'intro', 'cuartel', 'patio', 'leccion', 'reunion', 'marcha'}
NIGHT = {'orden', 'casas', 'familia', 'traicion', 'camino', 'plaza', 'huida', 'salto'}     # Espigal: de noche y ardiendo
NO_HORSE = set(STAGES[:STAGES.index('mision')])         # el caballo te lo da el caballero sin blasón

# qué tienes que hacer en cada etapa (texto del objetivo)
GOALS = {
    'cuartel': 'Habla con Tobías',
    'patio': 'Ve al patio: la sargento Brask te espera',
    'reunion': 'Forma en la puerta del cuartel: el capitán Bertrán va a hablar',
    'orden': 'Habla con el capitán Bertrán',
    'casas': 'Registra las casas del este de Espigal',
    'familia': 'Decide',
    'traicion': 'Sobrevive a la Guardia Gris',
    'camino': 'Lleva a Marta y a Nela hasta la plaza',
    'plaza': 'Ulric te cierra el paso: atraviesa la niebla',
    'huida': 'Huye por el Salto del Segador',
    'salto': 'Salta al torrente',
    'aldren': 'Habla con el caballero sin blasón',
    'mision': 'Busca a Mirla en Brezal y dile que te manda el viejo del río',
}

NAMES = {'bertran': 'Capitán Bertrán', 'marta': 'Marta', 'nela': 'Nela', 'benita': 'Benita', 'soldado': 'Soldado de la Guardia', 'voz': '',
         'tobias': 'Tobías', 'brask': 'Sargento Brask', 'ulric': 'Ulric, el Cosechador', 'aldren': 'Caballero sin blasón',
         'mirla': 'Mirla, la herbolaria', 'casilda': 'Casilda', 'remedios': 'Remedios, la alcaldesa', 'nico': 'Nico',
         'liebre': 'Liebre'}

# lo que se dice en cada momento: (quién, texto); {n} es el nombre del personaje
DLG = {
    'despierta': [('tobias', '¡{n}! ¡Arriba! Brask ya ha tocado diana dos veces, y a la tercera viene con el cubo de agua.')],
    'tobias': [('tobias', 'Hoy es el día: la Cosecha de Espigal. ¿Te acuerdas de cuando en el orfanato jugábamos a ser de la Guardia? Pues ya está.'),
               ('tobias', 'Dicen que en primavera cayó un Resquicio en el pozo de la aldea. Un trozo del alma de Dios, ¿te imaginas? Y que todo el que bebió de ese pozo lo lleva dentro.'),
               ('tobias', 'Los Resquicios pudren a la gente. Primero la fiebre, luego los ojos... y luego ya no son gente. Para eso está la Cosecha: para que no se pudran.'),
               ('tobias', 'Anda, ve al patio antes de que Brask nos haga correr con la armadura puesta. Yo voy detrás.')],
    'brask': [('brask', '{n}. Tarde, como siempre. Esta noche no te voy a poder gritar, así que aprovecho ahora.'),
              ('brask', 'Esos muñecos son de paja y de sacos viejos. Golpéalos como si te debieran dinero.')],
    'l_atk': [('brask', 'Ataque rápido: el que no deja pensar al otro. Tres golpes.')],
    'l_heavy': [('brask', 'Ahora fuerte. Gasta más aguante, pero rompe guardias y escudos. Dos.')],
    'l_roll': [('brask', 'Y lo más importante: que no te den. Rueda. Mientras ruedas, nada te toca.')],
    'l_art': [('brask', 'Cada arma tiene su truco. El de la tuya va con la C. Úsalo cuando cuente, no cuando te aburras.')],
    'l_flask': [('brask', '¡Y esto por llegar tarde! Bebe del frasco, anda. Tienes pocos y se rellenan en los Lugares de Gracia: no los malgastes.')],
    'brask_fin': [('brask', 'Suficiente. Esta noche nadie se va a defender, {n}. Son segadores con hoces de trigo.'),
                  ('brask', 'No me mires así. Hace veinte años yo también fui a mi primera Cosecha. Se olvida... casi.'),
                  ('brask', 'A la puerta. Bertrán va a hablar a la columna.')],
    'reunion': [('bertran', '¡Guardia Gris! Esta noche bajamos a Espigal.'),
                ('bertran', 'En primavera cayó un Resquicio en su pozo. El Concilio ha confirmado la mancha: todos los que bebieron la llevan dentro.'),
                ('bertran', 'Hace mil años, el Rey David nos libró de un dios loco. Su alma cayó en pedazos, y cada pedazo pudre lo que toca. Nosotros somos los que limpian.'),
                ('bertran', 'Ulric ya espera en la plaza con sus hoces. Vosotros, casa por casa. Nadie se queda escondido. Nadie cruza el Salto.'),
                ('tobias', '...casa por casa.'),
                ('bertran', 'Por el Rey y por la Aurora. ¡En marcha!')],
    'orden': [('bertran', 'Ya has oído las campanas. Empieza por las casas del este. Ulric se ocupa de la plaza.'),
              ('bertran', 'Y {n}: no los mires a la cara. Así se duerme mejor.')],
    'familia': [('marta', '¡No! Por favor... Nela solo bebió agua. ¡Tiene siete años!'),
                ('nela', 'Mamá, ¿es el Rey?'),
                ('marta', 'No mires, cariño. Cierra los ojos.')],
    'traicion': [('tobias', '{n}, ¿qué haces? ...Baja la voz. Vete. Llévatelas. Yo no he visto nada.'),
                 ('soldado', '¡Pues yo sí! ¡Capitán, el nuevo se ablanda!'),
                 ('bertran', 'Pues que Ulric lo coseche con ellas. ¡Matadlo!'),
                 ('tobias', '¡Corre, {n}!')],
    'camino': [('marta', 'Gracias... El agua del pozo sabía a hierro y a miel. Los niños decían que de noche brillaba. Nadie sabía nada.'),
               ('marta', 'La única salida del valle es por la plaza. Detrás está el Salto del Segador: el torrente baja hasta el río.'),
               ('marta', 'Ve delante. Nosotras te seguimos.')],
    'plaza': [('marta', 'Espera, déjame vendarte eso.'),
              ('marta', 'El de la plaza es Ulric. Lleva veinte Cosechas. Dicen que guarda un diente de cada uno.'),
              ('nela', 'Tiene dos hoces. Las afila cantando.')],
    'ulric_pre': [('ulric', 'Siega, siega, que el trigo no espera... ¿Eh? ¿Un Gris que viene solo, y sin traer a nadie?'),
                  ('ulric', 'Bertrán me ha mandado un pájaro: dice que te has ablandado. Entra, entra. Te enseño cómo se siega.')],
    'huida': [('bertran', '¡Ha matado a Ulric! ¡Tocad las campanas! ¡Que no salga del valle!'),
              ('marta', '¡Al Salto, rápido! ¡Nosotras te seguimos!')],
    'salto': [('marta', 'Nosotras conocemos las sendas del monte. A ti te buscarán por todo el reino. Salta: el torrente baja al río.'),
              ('nela', '¿Cómo te llamas?'),
              ('nela', '{n}... Yo me acordaré de ti.')],
    'aldren1': [('aldren', 'Despacio. Has tragado medio río.')],
    'aldren2': [('aldren', 'Te saqué del Recodo esta mañana. Llevabas la capa gris, así que la he quemado. Te sobraba.'),
                ('aldren', 'Estás en Limhaven, dos días río abajo de Solmeria. Aquí la Guardia manda menos... pero manda.'),
                ('aldren', 'Lo de Espigal ya corre por los caminos: un Gris que salvó a una madre y a su hija y mató a Ulric. El Rey pagará bien por tu cabeza.'),
                ('aldren', '¿Sabes qué es de verdad un Resquicio? No es la mancha de un dios loco. Es lo que quedó de un dios al que mataron. El Rey David no nos libró de nada.'),
                ('aldren', 'Pero esa es una historia larga, y tú tienes fiebre.'),
                ('aldren', 'Al oeste está Brezal. Allí vive Mirla, la herbolaria. Dile que te manda el viejo del río: sabrá qué hacer con esa herida.'),
                ('aldren', 'Y toma este silbato. Hay un caballo que ya no necesito: se llama Ceniza. Llámalo con la V.'),
                ('aldren', 'En el camino está el Puesto del Vado. Evítalo... o no lo evites. Pero que no te vean la cara.')],
    'brezal': [('voz', 'Brezal. Nadie te mira dos veces. Nadie te recuerda.')],
    'mirla': [('mirla', '¿El viejo del río? Hacía años que no me mandaba a nadie. Déjame ver esa herida.'),
              ('mirla', 'Hum. No está podrida. Debería estarlo: hueles a Resquicio... a Ulric. Interesante.'),
              ('mirla', 'Quédate en Brezal. Aquí nadie hace preguntas. Bueno, yo sí. Pero luego.')],
}


def dlg_time(key):
    """Lo que dura una conversación en pantalla (segundos)."""
    return sum(2.6 + len(t) * 0.05 for _, t in DLG.get(key, []))


# lo que dice Ulric al empezar en el prólogo (jefes.DEFS['ulric'] tiene las demás)
ULRIC_START = ['¿Un Gris que baja el arma? El Rey también cosecha traidores.', 'Ven aquí. Las hoces no muerden... mucho.']

# la introducción: lo que pasó hace mil años y por qué estás en el cuartel
INTRO = ['Hace mil años, el Rey David mató a Dios en la Noche Roja.',
         'El alma de Manolo estalló en Resquicios que cayeron por todo el mundo. A quien los absorbe, lo pudren.',
         'Desde entonces, cada noche dura un poco más.',
         'Cada otoño, la Guardia Gris sale a la Cosecha: donde cae un Resquicio, no queda nadie.']
ORIGIN_INTRO = {
    'caballero': 'Te criaste en el orfanato de la Guardia Gris y llevas su capa desde los quince años. Mañana es tu primera Cosecha.',
    'mercenario': 'Te criaste en el orfanato de la Guardia Gris y te fuiste en cuanto pudiste. Ahora la Guardia paga bien: le faltan brazos para la Cosecha.',
    'hechicero': 'Del orfanato de la Guardia Gris pasaste a la Torre de las Mil Lentes. La Torre te presta a la Guardia: alguien tiene que encontrar el Resquicio.',
    'explorador': 'Te criaste en el orfanato de la Guardia Gris. Ahora rastreas para ella: que nadie de la aldea escape al monte.',
    'clerigo': 'Del orfanato de la Guardia Gris pasaste al seminario de la Llama Velada. La Iglesia te manda a bendecir la Cosecha.',
    'ladron': 'Te criaste en el orfanato de la Guardia Gris y en los callejones de Solmeria. Te pillaron robando: tu indulto es una noche en la Cosecha.',
    'desdichado': 'Te criaste en el orfanato de la Guardia Gris y nunca tuviste nada más. La Guardia te dio un catre, un plato y una orden.',
}
TITLE = ('PRÓLOGO', 'La Cosecha de Espigal')
# cinemáticas y fundidos: (texto de lugar, texto)
WAKE_CUARTEL = ('Cuartel de la Guardia Gris', 'La mañana de la Cosecha')
MARCH = ['Al caer la noche, la columna baja por los trigales hacia Espigal.', 'En la aldea ya suenan las campanas.']
FALL = ['El torrente te arrastra entre las rocas...', '...una noche y un día.', 'Alguien te saca del agua.']
WAKE_TITLE = ('EL CABALLERO OLVIDADO', 'Praderas de Limhaven')

# lecciones de la sargento Brask: (clave, cuántas veces, pista con las teclas)
LESSONS = [('atk', 3, '[Clic] ataque rápido al muñeco'),
           ('heavy', 2, '[Clic derecho] ataque fuerte al muñeco'),
           ('roll', 2, '[Espacio] voltereta (con una dirección: [W A S D])'),
           ('art', 1, '[C] ataque especial de tu arma'),
           ('flask', 1, '[F] beber un frasco: te cura')]

# pistas del tutorial: (clave, etapas en las que sale, texto con las teclas entre corchetes)
HINTS = [
    ('mover', ('cuartel',), '[W A S D] moverte'),
    ('hablar', ('cuartel', 'patio'), '[E] hablar, recoger, usar'),
    ('inv', ('reunion',), '[Tab] inventario: tu equipo, y la historia de tu arma'),
    ('mapa', ('reunion',), '[M] mapa'),
    ('hechizo', ('traicion', 'camino'), '[X] cambiar de hechizo: se lanzan atacando con el catalizador (gastan PM)'),
    ('frasco', ('traicion', 'camino', 'plaza', 'huida'), '[F] beber un frasco: te cura'),
    ('aguante', ('camino',), 'Atacar y rodar gasta aguante (la barra verde): si se vacía, no puedes'),
    ('niebla', ('plaza',), '[E] atravesar la niebla: dentro espera un gran enemigo'),
    ('runas', ('huida',), 'Las runas suben de nivel en un Lugar de Gracia. Si mueres, se quedan donde caíste'),
    ('caballo', ('mision',), '[V] llamar a Ceniza, tu caballo'),
    ('gracia', ('mision',), 'Los Lugares de Gracia (luz dorada) curan, rellenan los frascos y guardan tu regreso'),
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

# límites durante la noche (casillas, desde el centro de la plaza): x, y mínimos y máximos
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


def all_at(k, ch):
    st = site(k)
    return [((st['sx'] + x) * TILE + TILE // 2, (st['sy'] + y) * TILE + TILE // 2) for x, y in planos.find(st['plan'], ch)]


_P = {}


def P(name):
    """Puntos del guion, en píxeles."""
    if not _P:
        import jefes
        a = jefes.ARENAS['cosecha']
        _P.update(bunk=at('cuartel', 'I'), tobias=at('cuartel', 'U'), brask=at('cuartel', 'Q'), gate=at('cuartel', 'V'),
                  yard=at('cuartel', 'Y', 1),
                  start=at('espigal', 'A'), bertran=at('espigal', 'K'), house=at('espigal', 'H'), hide=at('espigal', 'E'),
                  well=at('espigal', 'O'), g1=at('espigal', '1'), g2=at('espigal', '2'), g3=at('espigal', '3'),
                  ledge=at('salto', 'L'), family_end=at('salto', 'N'), aldren=at('salto', 'D'), wake=at('recodo', 'W'),
                  camp=at('recodo', 'D'),
                  plaza=(a['x'], a['y']), plaza_n=(a['x'] - 9 * TILE, a['y'] - a['r'] - 70),
                  brezal=(mundo.PLACE_BY_KEY['brezal']['x'] * TILE, mundo.PLACE_BY_KEY['brezal']['y'] * TILE))
        hx, hy = _P['house']
        _P['door'] = (hx - 5 * TILE, hy)
        bx, by = _P['bertran']
        _P['tobias_e'] = (bx - 70, by + 10)          # Tobías junto a Bertrán en Espigal
        _P['tobias_g'] = _P['gate'][0] + 60, _P['gate'][1] - 10
    return _P[name]


def bounds_px(stage):
    if stage in CUARTEL:
        st = site('cuartel')
        return ((st['sx'] - 4) * TILE, (st['sy'] - 3) * TILE, (st['sx'] + st['w'] + 4) * TILE, (st['sy'] + st['h'] + 5) * TILE)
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
