# -*- coding: utf-8 -*-
"""Modo historia (H2): opciones de aspecto del personaje propio (solo datos).

Cada opción es (clave, etiqueta, tipo, opciones, pestaña, valor por defecto):
- 'opt': lista de nombres (se guarda el índice),
- 'col': paleta de colores (se guarda el índice),
- 'sl':  deslizador de 0 a 100.
Lo usan heroe.py (figura en el juego), retrato.py (retrato grande) y creador.py (el creador).
"""
import random

# ------------------------------------------------------------------ paletas
SKINS = [(255, 228, 206), (247, 214, 186), (240, 200, 166), (228, 186, 150), (214, 170, 130), (198, 152, 112), (182, 134, 96),
         (162, 116, 82), (140, 98, 68), (118, 82, 58), (98, 68, 48), (78, 54, 40), (222, 206, 196), (196, 204, 210),
         (176, 196, 168), (150, 140, 170)]
HAIR_COLS = [(24, 20, 20), (48, 34, 26), (74, 50, 34), (104, 70, 44), (138, 98, 60), (176, 134, 82), (214, 182, 122),
             (236, 214, 164), (120, 48, 26), (162, 70, 34), (196, 104, 52), (104, 100, 98), (160, 158, 154), (232, 230, 224),
             (52, 70, 140), (50, 116, 76), (110, 56, 150), (206, 100, 150), (170, 30, 40), (60, 150, 170)]
EYE_COLS = [(64, 40, 26), (98, 62, 34), (130, 92, 46), (150, 116, 54), (70, 110, 60), (96, 140, 84), (50, 90, 150), (90, 140, 190),
            (130, 160, 176), (100, 100, 108), (170, 130, 40), (180, 50, 40), (140, 80, 200), (230, 200, 90), (220, 220, 230)]
LIP_COLS = [None, (196, 110, 110), (176, 70, 80), (150, 40, 50), (120, 70, 60), (110, 60, 120), (60, 40, 46), (210, 160, 150)]
PAINT_COLS = [(160, 30, 30), (26, 26, 30), (40, 90, 170), (234, 234, 230), (200, 150, 40), (50, 120, 70), (120, 50, 140), (210, 90, 30),
              (90, 190, 210)]
TAT_COLS = [(30, 40, 70), (26, 26, 30), (110, 30, 30), (40, 80, 60), (90, 60, 30), (200, 180, 120)]

# ------------------------------------------------------------------ opciones con nombre
FACES = ['Ovalada', 'Redonda', 'Cuadrada', 'Alargada', 'Corazón', 'Diamante', 'Triangular']
# anchura de frente, pómulos, mandíbula, anchura y largo de barbilla, largo de cara
FACE_PRESETS = [(0.95, 1.0, 0.86, 0.9, 1.0, 1.0), (1.0, 1.04, 0.98, 1.1, 0.92, 0.93), (1.0, 1.0, 1.1, 1.3, 0.96, 0.97),
                (0.93, 0.95, 0.86, 0.95, 1.08, 1.1), (1.05, 1.03, 0.8, 0.66, 1.03, 1.0), (0.86, 1.07, 0.84, 0.76, 1.04, 1.0),
                (0.86, 0.96, 1.07, 1.12, 0.97, 1.0)]
EARS = ['Normales', 'Pegadas', 'Separadas', 'Puntiagudas']
EYE_SHAPES = ['Almendrados', 'Redondos', 'Rasgados', 'Caídos', 'Encapotados', 'Felinos', 'Hundidos']
# altura del párpado de arriba, del de abajo, inclinación, desplazamiento del pico, encapotado, hundido
EYE_PRESETS = [(0.62, 0.3, 0.06, -0.12, 0, 0), (0.8, 0.5, 0.0, 0.0, 0, 0), (0.42, 0.22, 0.16, 0.0, 0, 0), (0.6, 0.32, -0.14, 0.18, 0, 0),
               (0.55, 0.3, 0.02, 0.0, 1, 0), (0.5, 0.24, 0.28, 0.22, 0, 0), (0.56, 0.32, 0.03, 0.0, 0, 1)]
BROWS = ['Rectas', 'Arqueadas', 'Angulosas', 'Redondeadas', 'Finas', 'Pobladas', 'Despeinadas']
NOSES = ['Recta', 'Fina', 'Aguileña', 'Respingona', 'Chata', 'Romana', 'Ancha']
SCARS = ['Ninguna', 'Mejilla', 'Ceja partida', 'Sobre el ojo', 'Labio', 'Frente', 'Zarpazo', 'Quemadura', 'Nariz']
SIDES = ['Izquierdo', 'Derecho']
EYE_STATE = ['Sanos', 'Ojo ciego', 'Parche']
PAINTS = ['Ninguna', 'Franjas de guerra', 'Antifaz', 'Runas', 'Lágrimas', 'Media cara', 'Ojos pintados', 'Punto en la frente',
          'Barbilla pintada']
TATS = ['Ninguno', 'Espiral en la sien', 'Líneas en la barbilla', 'Runas en el cuello', 'Marca en la mejilla', 'Lágrima',
        'Puntos en la frente']
VOICES = ['Grave', 'Media', 'Aguda', 'Ronca', 'Suave', 'Silenciosa']
BEARDS = ['Sin barba', 'Sombra', 'Perilla', 'Candado', 'Chivo', 'Patillas', 'Collar', 'Barba corta', 'Barba completa', 'Barba larga',
          'Barba trenzada', 'Barba bifurcada']
MUSTS = ['Sin bigote', 'Fino', 'Poblado', 'Manillar', 'Morsa', 'Herradura', 'Lápiz']

# peinados: cap 0 nada, 1 rapado, 2 corto, 3 normal, 4 abultado · hl línea del pelo · fr flequillo · back largo por detrás (0-5)
# side mechones delante (0-5) · tex textura · ex extras · shave lados rapados
HAIRS = [
    dict(n='Calvo', cap=0),
    dict(n='Rapado', cap=1),
    dict(n='Entradas', cap=2, hl='entradas', fr='corto'),
    dict(n='Coronilla calva', cap=2, fr='corto', ex=['coronilla']),
    dict(n='Corto', cap=2, fr='corto'),
    dict(n='Raya al lado', cap=3, fr='lado'),
    dict(n='Hacia atrás', cap=3, hl='alta', fr='atras'),
    dict(n='Despeinado', cap=3, vol=2, fr='despeinado'),
    dict(n='Puntas', cap=3, vol=1, fr='puntas'),
    dict(n='Tupé', cap=3, hl='alta', fr='tupe'),
    dict(n='Flequillo recto', cap=3, fr='flequillo', back=2, side=2),
    dict(n='Melena corta', cap=3, fr='cortinas', back=2, side=2),
    dict(n='Media melena', cap=3, fr='lado', back=3, side=3),
    dict(n='Melena larga', cap=3, fr='cortinas', back=4, side=4),
    dict(n='Ondulado largo', cap=3, vol=2, fr='lado', back=4, side=4, tex='ondulado'),
    dict(n='Muy largo', cap=3, fr='raya', back=5, side=5),
    dict(n='Mechón sobre el ojo', cap=3, fr='mechon', back=2),
    dict(n='Rizos cortos', cap=4, vol=2, fr='rizos', tex='rizado'),
    dict(n='Rizos largos', cap=4, vol=3, fr='rizos', back=4, side=3, tex='rizado'),
    dict(n='Afro', cap=4, vol=2, fr='rizos', ex=['afro'], tex='rizado'),
    dict(n='Melena salvaje', cap=4, vol=4, fr='despeinado', back=4, side=3, tex='salvaje'),
    dict(n='Lobo', cap=3, vol=1, fr='despeinado', back=3),
    dict(n='Coleta al hombro', cap=3, hl='alta', fr='raya', ex=['coleta']),
    dict(n='Coleta alta', cap=3, hl='alta', fr='atras', ex=['coleta_alta']),
    dict(n='Moño alto', cap=3, hl='alta', fr='atras', ex=['mono']),
    dict(n='Recogido de guerrero', cap=3, hl='alta', fr='atras', ex=['samurai'], shave=True),
    dict(n='Trenza', cap=3, fr='raya', ex=['trenza']),
    dict(n='Dos trenzas', cap=3, fr='raya', ex=['trenzas']),
    dict(n='Coletas', cap=3, fr='flequillo', ex=['coletas']),
    dict(n='Cresta', cap=1, ex=['cresta']),
    dict(n='Rapado a los lados', cap=3, fr='lado', shave=True),
    dict(n='Rastas', cap=3, fr='raya', back=4, side=3, tex='rastas'),
]
for _h in HAIRS:
    _h.setdefault('hl', 'normal')
    _h.setdefault('vol', 0)
    _h.setdefault('fr', '')
    _h.setdefault('back', 0)
    _h.setdefault('side', 0)
    _h.setdefault('tex', 'liso')
    _h.setdefault('ex', [])
    _h.setdefault('shave', False)

# ropa de cada origen (dibujo)
ORIGIN_STYLE = {
    'caballero': dict(cape=(40, 62, 120), pauldron=True, shield=True),
    'mercenario': dict(cape=(90, 64, 40), fur=True),
    'hechicero': dict(cape=(40, 40, 90), robe=True, sash=(200, 180, 240)),
    'explorador': dict(cape=(50, 80, 46), quiver=True, scarf=(120, 90, 50)),
    'clerigo': dict(cape=(220, 214, 190), robe=True, sash=(170, 120, 60)),
    'ladron': dict(cape=None, scarf=(140, 40, 40)),
    'desdichado': dict(cape=None),
}

# ------------------------------------------------------------------ lista de opciones
O, COL, SL = 'opt', 'col', 'sl'
LOOK = [
    ('build', 'Complexión', SL, None, 'Cuerpo', 50), ('muscle', 'Musculatura', SL, None, 'Cuerpo', 40),
    ('height', 'Altura', SL, None, 'Cuerpo', 50), ('shoul', 'Anchura de hombros', SL, None, 'Cuerpo', 50),
    ('neck', 'Grosor del cuello', SL, None, 'Cuerpo', 40), ('skin', 'Tono de piel', COL, SKINS, 'Cuerpo', 3),
    ('voice', 'Voz', O, VOICES, 'Cuerpo', 1),

    ('face', 'Forma de la cara', O, FACES, 'Rostro', 0), ('fwid', 'Anchura de la cara', SL, None, 'Rostro', 50),
    ('flen', 'Largo de la cara', SL, None, 'Rostro', 50), ('fore', 'Altura de la frente', SL, None, 'Rostro', 50),
    ('cheek', 'Pómulos', SL, None, 'Rostro', 50), ('jaw', 'Mandíbula', SL, None, 'Rostro', 50),
    ('chinw', 'Anchura de la barbilla', SL, None, 'Rostro', 50), ('chinl', 'Largo de la barbilla', SL, None, 'Rostro', 50),
    ('ears', 'Orejas', O, EARS, 'Rostro', 0), ('earsz', 'Tamaño de las orejas', SL, None, 'Rostro', 50),
    ('age', 'Edad (arrugas)', SL, None, 'Rostro', 12), ('blush', 'Rubor', SL, None, 'Rostro', 30),
    ('freck', 'Pecas', SL, None, 'Rostro', 0), ('bags', 'Ojeras', SL, None, 'Rostro', 15),

    ('eshape', 'Forma de los ojos', O, EYE_SHAPES, 'Ojos', 0), ('eyes', 'Color de ojos', COL, EYE_COLS, 'Ojos', 1),
    ('esize', 'Tamaño de los ojos', SL, None, 'Ojos', 50), ('esep', 'Separación', SL, None, 'Ojos', 50),
    ('eyh', 'Altura de los ojos', SL, None, 'Ojos', 50), ('etilt', 'Inclinación', SL, None, 'Ojos', 50),
    ('lash', 'Pestañas', SL, None, 'Ojos', 35),
    ('brow', 'Cejas', O, BROWS, 'Ojos', 1), ('browt', 'Grosor de las cejas', SL, None, 'Ojos', 50),
    ('browh', 'Altura de las cejas', SL, None, 'Ojos', 50), ('browa', 'Ángulo de las cejas', SL, None, 'Ojos', 50),

    ('nose', 'Nariz', O, NOSES, 'Nariz y boca', 0), ('nlen', 'Largo de la nariz', SL, None, 'Nariz y boca', 50),
    ('nwid', 'Anchura de la nariz', SL, None, 'Nariz y boca', 50), ('ntip', 'Punta de la nariz', SL, None, 'Nariz y boca', 50),
    ('mwid', 'Anchura de la boca', SL, None, 'Nariz y boca', 50), ('lipu', 'Labio de arriba', SL, None, 'Nariz y boca', 45),
    ('lipl', 'Labio de abajo', SL, None, 'Nariz y boca', 50), ('mexp', 'Expresión', SL, None, 'Nariz y boca', 52),
    ('mouy', 'Altura de la boca', SL, None, 'Nariz y boca', 50), ('lipc', 'Color de labios', COL, LIP_COLS, 'Nariz y boca', 0),

    ('hair', 'Peinado', O, [h['n'] for h in HAIRS], 'Pelo', 5), ('hcol', 'Color del pelo', COL, HAIR_COLS, 'Pelo', 2),
    ('hvol', 'Volumen', SL, None, 'Pelo', 50), ('hlen', 'Largo', SL, None, 'Pelo', 50),
    ('hpart', 'Raya', O, ['Izquierda', 'Derecha'], 'Pelo', 0), ('hgray', 'Canas', SL, None, 'Pelo', 0),

    ('beard', 'Barba', O, BEARDS, 'Barba', 0), ('must', 'Bigote', O, MUSTS, 'Barba', 0),
    ('bcol', 'Color de barba y cejas', COL, HAIR_COLS, 'Barba', 2), ('bden', 'Densidad', SL, None, 'Barba', 75),
    ('blen', 'Largo de la barba', SL, None, 'Barba', 50),

    ('scar', 'Cicatriz', O, SCARS, 'Marcas', 0), ('scars', 'Lado de la cicatriz', O, SIDES, 'Marcas', 1),
    ('eyest', 'Ojos', O, EYE_STATE, 'Marcas', 0), ('paint', 'Pintura', O, PAINTS, 'Marcas', 0),
    ('pcol', 'Color de la pintura', COL, PAINT_COLS, 'Marcas', 0), ('tat', 'Tatuaje', O, TATS, 'Marcas', 0),
    ('tcol', 'Color del tatuaje', COL, TAT_COLS, 'Marcas', 0),
]
LOOK_BY_KEY = {e[0]: e for e in LOOK}
DEFAULT_LOOK = {e[0]: e[5] for e in LOOK}
LOOK_TABS = ['Cuerpo', 'Rostro', 'Ojos', 'Nariz y boca', 'Pelo', 'Barba', 'Marcas']


def get(look, k):
    """Valor válido de la opción k: índice (opciones y colores) o 0-100 (deslizadores)."""
    e = LOOK_BY_KEY[k]
    try:
        v = int(look.get(k, e[5]))
    except (TypeError, ValueError, AttributeError):
        return e[5]
    if e[2] == SL:
        return max(0, min(100, v))
    return v % len(e[3])


def f(look, k):
    """Deslizador como número de 0 a 1."""
    return get(look, k) / 100.0


def hair(look):
    return HAIRS[get(look, 'hair')]


def clean(look):
    """Aspecto que manda un cliente, ya validado."""
    if not isinstance(look, dict) or 'mouth' in look or 'brows' in look:
        look = {}      # no es un aspecto o es del formato antiguo (anterior a los deslizadores)
    return {k: get(look, k) for k in LOOK_BY_KEY}


# ------------------------------------------------------------------ al azar (con sentido)
def random_look(rnd=None, tab=None):
    rnd = rnd or random.Random()
    lk = {}
    for k, lab, kind, opts, t, d in LOOK:
        if kind == SL:
            lk[k] = int(max(0, min(100, rnd.gauss(50, 18))))
        else:
            lk[k] = rnd.randrange(len(opts))
    # lo natural es lo más probable
    lk['skin'] = rnd.choice(range(12)) if rnd.random() < 0.9 else lk['skin']
    natural_hair = list(range(14))
    lk['hcol'] = rnd.choice(natural_hair) if rnd.random() < 0.85 else lk['hcol']
    lk['bcol'] = lk['hcol'] if rnd.random() < 0.85 else rnd.choice(natural_hair)
    lk['eyes'] = rnd.choice(range(10)) if rnd.random() < 0.85 else lk['eyes']
    lk['lipc'] = 0 if rnd.random() < 0.7 else lk['lipc']
    lk['age'] = int(abs(rnd.gauss(0, 28)))
    lk['freck'] = 0 if rnd.random() < 0.7 else rnd.randrange(20, 80)
    lk['hgray'] = 0 if rnd.random() < 0.8 else rnd.randrange(20, 90)
    lk['scar'] = 0 if rnd.random() < 0.65 else lk['scar']
    lk['eyest'] = 0 if rnd.random() < 0.9 else lk['eyest']
    lk['paint'] = 0 if rnd.random() < 0.75 else lk['paint']
    lk['tat'] = 0 if rnd.random() < 0.8 else lk['tat']
    lk['ears'] = 0 if rnd.random() < 0.6 else lk['ears']
    lk['beard'] = 0 if rnd.random() < 0.45 else lk['beard']
    lk['must'] = 0 if rnd.random() < 0.6 else lk['must']
    lk['lash'] = int(max(0, min(100, rnd.gauss(40, 25))))
    if tab:
        return {k: (v if LOOK_BY_KEY[k][4] == tab else None) for k, v in lk.items()}
    return lk
