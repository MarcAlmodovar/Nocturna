# -*- coding: utf-8 -*-
"""Las caras de los personajes para el retrato junto a lo que dicen (2026-12-10, pedido por el usuario: «que al hablar se
vea la cara de los personajes, incluso de los NPCs y bosses; que no sean caras aleatorias, que sean como son ellos»).

Cada cara está diseñada a mano en DISENO (edad, peinado, barba, forma de la cara, gesto, marcas...) a partir de lo que se
sabe de cada uno. Los colores de piel, pelo y ropa, y lo que llevan en la cabeza (capucha, yelmo, pañuelo), salen de su
muñeco del juego (vecinos.py, client_prologo.STYLES, client_jefes.STYLE...) para que el retrato y el muñeco sean la misma
persona. Las caras que no son de persona (la Bestia, Lisandro, el Ciervo) se dibujan aparte (bestias()).

cara(clave) -> (aspecto, estilo de ropa, colores de ropa) para retrato.render; None si no tiene cara (un cartel, una voz).
de_nombre(nombre) -> clave, para los textos que solo traen el nombre de quien habla.
"""
import aspecto as A

# ------------------------------------------------------------------ cómo se escribe una cara
_HAIR = {h['n']: i for i, h in enumerate(A.HAIRS)}


def _near(col, pal):
    best, bd = 0, 1e18
    for i, c in enumerate(pal):
        if c is None:
            continue
        d = sum((a - b) ** 2 for a, b in zip(c, col))
        if d < bd:
            best, bd = i, d
    return best


# rasgos de partida según quién es: hombre, mujer, niño o niña (luego cada uno cambia lo suyo)
_BASE = {
    'h': dict(jaw=62, chinw=58, browt=64, lash=18, lipu=38, lipl=44, neck=58, shoul=62, muscle=48, build=55, cheek=48,
              brow='Rectas', face='Cuadrada', mwid=52, esize=64),
    'm': dict(jaw=36, chinw=38, browt=38, lash=62, lipu=52, lipl=60, neck=28, shoul=38, muscle=28, build=44, cheek=58,
              brow='Arqueadas', face='Ovalada', mwid=46, blush=40, esize=70),
    'n': dict(jaw=38, chinw=42, browt=40, lash=48, lipu=46, lipl=52, neck=22, shoul=30, muscle=15, build=40, cheek=62,
              brow='Redondeadas', face='Redonda', esize=82, flen=30, chinl=34, nlen=26, fwid=56, blush=55, freck=0),
    'a': dict(jaw=34, chinw=38, browt=34, lash=64, lipu=48, lipl=56, neck=20, shoul=28, muscle=12, build=38, cheek=64,
              brow='Redondeadas', face='Redonda', esize=84, flen=30, chinl=32, nlen=24, fwid=55, blush=60, freck=0),
}
_NAMED = {'face': A.FACES, 'ears': A.EARS, 'eshape': A.EYE_SHAPES, 'brow': A.BROWS, 'nose': A.NOSES, 'scar': A.SCARS,
          'eyest': A.EYE_STATE, 'paint': A.PAINTS, 'tat': A.TATS, 'beard': A.BEARDS, 'must': A.MUSTS, 'scars': A.SIDES}
_COLS = {'skin': A.SKINS, 'hcol': A.HAIR_COLS, 'bcol': A.HAIR_COLS, 'eyes': A.EYE_COLS, 'lipc': A.LIP_COLS,
         'pcol': A.PAINT_COLS, 'tcol': A.TAT_COLS}


def _c(sx, years, **kw):
    """Una cara: sx 'h' hombre, 'm' mujer, 'n' niño, 'a' niña; years, la edad (arrugas, canas y ojeras)."""
    d = dict(A.DEFAULT_LOOK)
    d.update(eyes=(98, 62, 34), mexp=52, freck=0, scar='Ninguna', beard='Sin barba', must='Sin bigote')
    d.update(_BASE[sx])
    d['age'] = max(0, min(100, int((years - 24) * 1.7)))
    d['bags'] = max(0, min(80, int((years - 20) * 0.9)))
    d.update(kw)
    out = {}
    for k, v in d.items():
        if k in _NAMED and isinstance(v, str):
            v = _NAMED[k].index(v)
        elif k == 'hair' and isinstance(v, str):
            v = _HAIR[v]
        elif k in _COLS and isinstance(v, tuple):
            v = _near(v, _COLS[k])
        out[k] = v
    return out


# ------------------------------------------------------------------ las caras (rasgos; colores de su muñeco)
# claves: las de vecinos.py, client_prologo.NAMES y jefes.DEFS
DISENO = {
    # --- Brezal
    'remedios': _c('m', 58, face='Alargada', hair='Moño alto', eshape='Encapotados', brow='Rectas', nose='Aguileña', mexp=46,
                   cheek=62, flen=62, browa=44),            # la alcaldesa: seca, cansada, firme
    'fermina': _c('m', 46, face='Redonda', hair='Media melena', fwid=66, cheek=70, mexp=72, blush=70, eshape='Redondos',
                  nose='Respingona', build=70),            # la posadera: mofletes y risa
    'nico': _c('n', 8, hair='Despeinado', freck=45, eyes=(96, 140, 84), nose='Respingona', mexp=50),
    'liebre': _c('a', 7, hair='Dos trenzas', freck=60, eyes=(130, 92, 46), mexp=66, eshape='Redondos'),
    'casilda': _c('m', 70, face='Alargada', hair='Melena corta', eshape='Hundidos', mexp=36, cheek=40, brow='Finas',
                  nose='Aguileña', hgray=80),                # la viuda de Julián, la de la horca
    'tome': _c('h', 55, face='Redonda', hair='Coronilla calva', beard='Sombra', mexp=60, nose='Ancha', eshape='Caídos',
               fwid=60, blush=50),                           # el hortelano tranquilo (con su capucha)
    'benita': _c('m', 50, face='Redonda', hair='Trenza', eshape='Caídos', mexp=38, bags=70, brow='Redondeadas'),
    'ambrosio': _c('h', 72, face='Alargada', hair='Melena corta', beard='Barba larga', blen=70, must='Poblado',
                   eshape='Hundidos', nose='Romana', mexp=55, hgray=90),   # el pastor viejo de las historias
    # --- el Puerto
    'ordonez': _c('h', 50, face='Alargada', hair='Hacia atrás', must='Lápiz', eshape='Rasgados', nose='Fina', mexp=44,
                  brow='Angulosas', cheek=40, fwid=38),      # el Contador Mayor
    'ilduara': _c('m', 44, face='Cuadrada', hair='Coleta al hombro', jaw=55, mexp=58, freck=30, brow='Rectas',
                  browt=55, scar='Mejilla', scars='Izquierdo'),   # constructora: manos y cara de obra
    'rufina': _c('m', 48, face='Redonda', hair='Ondulado largo', mexp=78, lipl=34, scar='Labio', scars='Derecho',
                 eshape='Rasgados', fwid=62),               # la Desdentada: sonrisa ancha y el labio partido
    'anis': _c('m', 52, face='Ovalada', hair='Melena corta', mexp=60, eshape='Caídos', blush=30),
    'telmo': _c('h', 58, face='Cuadrada', hair='Entradas', beard='Barba completa', mexp=54, nose='Ancha', hgray=30),
    'guardia_g1': _c('h', 34, face='Cuadrada', beard='Barba corta', mexp=44, nose='Chata'),
    'guardia_g2': _c('h', 28, face='Ovalada', beard='Sombra', mexp=56, eshape='Rasgados'),
    'guardia_g3': _c('h', 40, face='Triangular', must='Poblado', mexp=40, scar='Ceja partida'),
    'pregonero': _c('h', 42, face='Redonda', hair='Tupé', must='Manillar', mexp=74, eshape='Redondos', mwid=70),
    'pita': _c('a', 9, hair='Coletas', mexp=70, freck=35, eyes=(96, 62, 34)),
    'pez': _c('n', 7, hair='Rizos cortos', mexp=56, eyes=(64, 40, 26), earsz=70),
    'desertor': _c('h', 38, face='Alargada', hair='Despeinado', beard='Barba corta', eshape='Hundidos', mexp=40,
                   scar='Sobre el ojo', scars='Derecho', bags=75),   # el que también fue de la Guardia
    'pescador1': _c('h', 40, face='Cuadrada', beard='Barba corta', eshape='Rasgados', mexp=48, nose='Ancha'),
    'pescador2': _c('h', 76, face='Alargada', hair='Calvo', beard='Barba completa', must='Morsa', eshape='Hundidos',
                    mexp=58, nose='Romana'),               # Marcial, sesenta años pescando
    'estibador1': _c('h', 30, face='Cuadrada', hair='Rapado', mexp=50, neck=85, muscle=80, nose='Chata'),
    'estibador2': _c('h', 36, face='Redonda', hair='Corto', beard='Sombra', must='Herradura', mexp=46, neck=80),
    'escribano': _c('h', 22, face='Alargada', hair='Raya al lado', mexp=48, eshape='Redondos', browh=70, nose='Fina'),
    'dama': _c('m', 45, face='Corazón', hair='Moño alto', lipc=(176, 70, 80), mexp=46, eshape='Encapotados',
               brow='Finas', nose='Fina', browa=60),       # Doña Elvira: nobleza venida a menos
    'borracho': _c('h', 45, face='Redonda', beard='Barba corta', blush=90, eshape='Caídos', mexp=68, nose='Ancha'),
    # --- Arena Eterna
    'aguador': _c('h', 50, face='Alargada', beard='Barba corta', mexp=66, eshape='Almendrados', nose='Aguileña'),
    'mayordomo': _c('h', 62, face='Alargada', hair='Hacia atrás', must='Fino', mexp=42, browh=64, nose='Fina'),
    'lanista': _c('m', 44, face='Cuadrada', hair='Recogido de guerrero', scar='Mejilla', scars='Derecho', mexp=46,
                  brow='Angulosas', jaw=55),
    'gladiador1': _c('h', 30, face='Cuadrada', beard='Barba corta', scar='Nariz', mexp=40, neck=90, muscle=90),
    'gladiador2': _c('m', 26, face='Diamante', hair='Dos trenzas', scar='Ceja partida', scars='Izquierdo', mexp=56,
                     eshape='Felinos', paint='Franjas de guerra', pcol=(26, 26, 30)),
    'sacerdote': _c('h', 64, face='Redonda', hair='Coronilla calva', mexp=62, eshape='Caídos', fwid=64),
    'caravanero': _c('h', 48, face='Alargada', beard='Barba completa', eshape='Rasgados', mexp=50, nose='Aguileña'),
    'corredor': _c('h', 35, face='Triangular', hair='Hacia atrás', beard='Perilla', must='Lápiz', mexp=70,
                   eshape='Rasgados'),
    'perista': _c('h', 40, face='Alargada', beard='Sombra', eshape='Hundidos', mexp=38, scar='Mejilla'),
    'vendedora': _c('m', 40, face='Ovalada', hair='Melena larga', mexp=66, eyes=(64, 40, 26), eshape='Almendrados'),
    'nino_zoco1': _c('n', 9, hair='Corto', mexp=72, eyes=(64, 40, 26)),
    'nino_zoco2': _c('a', 8, hair='Dos trenzas', mexp=58, eyes=(64, 40, 26)),
    'noble': _c('h', 55, face='Redonda', hair='Raya al lado', must='Manillar', beard='Perilla', mexp=64, blush=60,
                fwid=66),
    'guardia_arena': _c('h', 36, face='Cuadrada', beard='Candado', mexp=44),
    # --- los Descendientes y el norte
    'sauce': _c('m', 82, face='Alargada', hair='Trenza', eshape='Hundidos', mexp=60, tat='Puntos en la frente',
                tcol=(40, 80, 60)),
    'escriba': _c('h', 32, face='Alargada', hair='Coleta al hombro', mexp=52, tat='Espiral en la sien', tcol=(40, 80, 60)),
    'marisma': _c('m', 76, face='Triangular', hair='Melena salvaje', eshape='Hundidos', mexp=44, eyes=(130, 160, 176)),
    'anguilero': _c('h', 44, face='Alargada', beard='Chivo', mexp=40, eshape='Caídos'),
    'herrero_mayor': _c('h', 52, face='Cuadrada', hair='Rapado', beard='Barba trenzada', mexp=40, neck=90, muscle=85,
                        scar='Quemadura', scars='Izquierdo'),
    'cazadora': _c('m', 30, face='Diamante', hair='Trenza', eyes=(90, 140, 190), mexp=50, freck=40, eshape='Rasgados',
                   paint='Franjas de guerra', pcol=(40, 90, 170)),
    'capitan_bastion': _c('h', 50, face='Cuadrada', beard='Barba corta', mexp=44, scar='Frente', hgray=50),
    # --- por los caminos
    'ondina': _c('m', 36, face='Ovalada', hair='Coleta al hombro', mexp=60, freck=35, cheek=60),
    'fermin': _c('h', 26, face='Redonda', hair='Despeinado', mexp=76, eshape='Redondos', freck=55, earsz=72),
    'brigida': _c('m', 60, face='Redonda', mexp=58, eshape='Caídos', brow='Finas'),
    'ines': _c('a', 14, hair='Melena corta', mexp=46, eshape='Redondos', esize=70, freck=20),
    'junco': _c('h', 28, face='Alargada', hair='Dos trenzas', mexp=56, tat='Líneas en la barbilla', tcol=(40, 80, 60)),
    # II-c: los del camino de los Palafitos a la Ciudad hundida
    # --- Acto III: el Camino de los Peregrinos (desierto.py)
    'alondra': _c('a', 9, hair='Dos trenzas', mexp=48, eyes=(110, 90, 60), eshape='Redondos', bags=40),     # los ojos de Casta
    'eladio': _c('h', 72, face='Alargada', hair='Coronilla calva', beard='Barba completa', eshape='Caídos', mexp=60, nose='Romana'),
    'bernarda': _c('m', 60, face='Redonda', hair='Moño alto', eshape='Caídos', mexp=52, cheek=60, nose='Ancha'),
    'casta': _c('m', 38, face='Alargada', hair='Moño alto', eshape='Caídos', mexp=36, bags=85, cheek=30, eyes=(110, 90, 60)),
    'cirilo': _c('h', 50, face='Redonda', hair='Coronilla calva', mexp=62, eshape='Redondos', cheek=70, hgray=40,
                 nose='Ancha'),
    'tadeo': _c('h', 62, face='Alargada', beard='Barba corta', eshape='Hundidos', mexp=44, nose='Romana', hgray=70),
    # --- el prólogo
    'bertran': _c('h', 48, face='Cuadrada', must='Herradura', beard='Sombra', mexp=40, scar='Ceja partida',
                  brow='Angulosas', eshape='Rasgados', hcol=(104, 70, 44)),
    'marta': _c('m', 38, face='Ovalada', hair='Melena corta', mexp=56, eshape='Almendrados', freck=20),
    'nela': _c('a', 10, hair='Dos trenzas', freck=50, mexp=62),
    'tobias': _c('h', 19, face='Ovalada', hair='Despeinado', freck=45, mexp=66, eshape='Redondos', beard='Sin barba'),
    'brask': _c('h', 50, face='Cuadrada', hair='Rapado', must='Poblado', mexp=36, scar='Zarpazo', scars='Izquierdo',
                brow='Pobladas', neck=85),
    'soldado': _c('h', 26, face='Ovalada', beard='Sombra', mexp=46),
    'aldren': _c('h', 44, face='Alargada', beard='Barba corta', eshape='Hundidos', mexp=42, scar='Sobre el ojo',
                 brow='Rectas', hcol=(48, 34, 26)),        # el caballero sin blasón, bajo su capucha
    # II-f3: después de contarte tu origen se baja la capucha: pelo gris, y media cara gris y rajada por el Resquicio
    # que se tragó la Noche Roja (retrato.headgear, 'ash')
    'aldren_ceniza': _c('h', 56, face='Alargada', hair='Media melena', beard='Barba corta', eshape='Hundidos', mexp=40,
                        scar='Sobre el ojo', brow='Rectas', hcol=(150, 148, 142), bcol=(150, 148, 142)),
    'mirla': _c('m', 36, face='Diamante', hair='Trenza', eyes=(70, 110, 60), mexp=56, eshape='Almendrados',
                tat='Espiral en la sien', tcol=(40, 80, 60), hcol=(74, 50, 34), freck=25),
    'anselmo': _c('h', 60, face='Cuadrada', hair='Rapado', beard='Barba completa', must='Poblado', mexp=48, neck=90,
                  muscle=90, scar='Quemadura', scars='Derecho', hcol=(160, 158, 154), bcol=(160, 158, 154)),
    # --- Ébano, la Dama de Cera (ebano.py): de la edad de Mirla; la máscara de cera sobre los ojos, labios oscuros
    'ebano': _c('m', 36, face='Alargada', hair='Muy largo', mexp=42, cheek=38,
                fwid=42, lipc=(92, 40, 52), brow='Finas', nose='Fina', blush=0, hcol=(22, 18, 22)),
    # --- Acto II (llama.py)
    'odo': _c('h', 42, face='Alargada', hair='Coronilla calva', beard='Sombra', eshape='Hundidos', mexp=40, bags=90,
              cheek=36, fwid=40, nose='Fina', brow='Finas', browa=36),      # el maestro del coro: sin dormir, sin comer
    'garza': _c('a', 9, hair='Trenza', eyes=(100, 100, 108), mexp=44, eshape='Caídos', freck=20),
    # II-f1: los peregrinos del Atrio de la Catedral
    'dorotea': _c('m', 48, face='Redonda', hair='Moño alto', eshape='Caídos', mexp=38, bags=70, eyes=(96, 80, 60)),
    'baldomero': _c('h', 74, face='Alargada', hair='Calvo', beard='Barba larga', eshape='Hundidos', mexp=50, bags=80),
    'rosalia': _c('m', 34, face='Ovalada', hair='Dos trenzas', eshape='Almendrados', mexp=58, freck=35,
                  eyes=(70, 90, 60)),
    'celso': _c('h', 17, face='Ovalada', hair='Coronilla calva', eshape='Redondos', mexp=50, freck=15),
    'pardal': _c('n', 10, hair='Despeinado', eyes=(110, 104, 90), mexp=40, eshape='Caídos', freck=30, nose='Respingona',
               cheek=40),                                   # el hijo de Fidel, el anguilero: no ha cantado
    # los Hermanos Sanguijuela, gemelos: la misma cara (nariz chata, ojos pequeños y juntos), uno gordo y otro chupado
    'abdon': _c('h', 46, face='Redonda', hair='Calvo', beard='Sombra', eshape='Rasgados', esize=54, mexp=58, fwid=74, cheek=78,
                nose='Chata', brow='Pobladas', neck=95, scar='Mejilla', scars='Derecho', blush=60),
    'senen': _c('h', 46, face='Alargada', hair='Calvo', beard='Sin barba', eshape='Rasgados', esize=54, mexp=64, fwid=34, cheek=28,
                nose='Chata', brow='Finas', bags=90),
    # Osric, el Sepulturero: cara ancha y blanca de no ver el sol, los ojos hundidos y mansos, la barba de días con tierra
    'osric': _c('h', 60, face='Cuadrada', hair='Coronilla calva', beard='Sombra', eshape='Caídos', esize=48, mexp=46,
                fwid=82, cheek=60, nose='Ancha', brow='Pobladas', bags=95, hgray=60, skin=(214, 202, 188)),
    # el Hermano Bastian: cara larga y rapada, de no comer, los ojos claros y fijos, sin una arruga de reír
    'bastian': _c('h', 50, face='Alargada', hair='Rapado', beard='Sin barba', eshape='Hundidos', esize=44, mexp=30,
                  fwid=40, cheek=24, nose='Aguileña', brow='Finas', bags=70, eyes=(150, 170, 190), skin=(220, 204, 190)),
    # Madre Ilse, la Santa de Cera: cara redonda y mansa de madre, la boca con media sonrisa; la cera le cubre los ojos,
    # como a Ébano (la Iglesia se los selló para que no viera llorar a los niños), y la toca blanca le enmarca la cara
    'ilse': _c('m', 40, face='Ovalada', hair='Calvo', mexp=62, eshape='Caídos', cheek=70, fwid=62, nose='Fina',
               brow='Redondeadas', lipc=(176, 130, 112), blush=0, bags=20),
    # la Reina Ahogada, Nerea de Aguaclara: era joven (la de la estatua de la Plaza); la cara redonda e hinchada de tanto
    # tiempo en el agua, gris azulada, los ojos blancos y el pelo negro, suelto y mojado pegado a la cara
    'reina': _c('m', 30, face='Redonda', hair='Muy largo', mexp=40, eshape='Redondos', esize=60, cheek=74, fwid=66,
                nose='Fina', brow='Finas', eyes=(214, 234, 238), skin=(168, 186, 186), hcol=(26, 30, 38),
                lipc=(110, 120, 140), blush=0, bags=60),
    # Zahir: lo que se le ve por encima del velo; la piel curtida, los ojos llenos de luz de arena, las cejas blancas de sol
    'zahir': _c('h', 66, face='Alargada', hair='Calvo', beard='Barba corta', eshape='Hundidos', esize=50, mexp=40, fwid=44,
                cheek=26, nose='Aguileña', brow='Pobladas', bags=85, eyes=(255, 214, 120), skin=(138, 94, 64),
                bcol=(214, 196, 160)),
    # --- los jefes con cara de persona
    'ulric': _c('h', 54, face='Alargada', beard='Barba corta', eshape='Hundidos', mexp=34, scar='Mejilla',
                bags=85, nose='Romana', hcol=(48, 34, 26), bcol=(104, 100, 98)),   # el segador de Espigal
    'gaspar': _c('h', 58, face='Cuadrada', beard='Barba completa', must='Poblado', mexp=40, scar='Sobre el ojo',
                 scars='Izquierdo', eyest='Ojo ciego', brow='Pobladas', hcol=(160, 158, 154), bcol=(160, 158, 154)),
    'corvina': _c('m', 40, face='Diamante', hair='Moño alto', eyes=(180, 50, 40), lipc=(150, 40, 50), mexp=44,
                  eshape='Felinos', brow='Finas', nose='Fina', cheek=72, hcol=(24, 20, 20), blush=0, browa=62),
}

# los que salen en la historia con otra clave o con otro nombre
ALIAS = {'liebre_celda': 'liebre', 'nico_celda': 'nico',
         # II-f: Odo y Garza en otros sitios (el Atrio, los Descendientes, los Palafitos)
         'odo_atrio': 'odo', 'odo_martir': 'odo', 'odo_desc': 'odo', 'garza_casa': 'garza', 'casta_casa': 'casta', 'alondra_casa': 'alondra'}
# quién lleva qué en la cabeza (y su ropa) cuando no viene de vecinos.py
_JEFES_ROPA = {'ulric', 'gaspar', 'corvina', 'abdon', 'senen', 'osric', 'bastian', 'ilse', 'reina', 'zahir'}
BESTIAS = ('bestia', 'lisandro', 'ciervo')


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def _ropa(lk):
    """Del muñeco del juego al retrato: lo que lleva en la cabeza y la ropa."""
    armc = lk.get('armc', (110, 100, 90))
    sash = lk.get('sash')
    st = {}
    for k in ('robe', 'cape', 'pauldron', 'pauldc'):
        if lk.get(k):
            st[k] = lk[k]
    if sash:
        st['sash'] = sash
    helm = lk.get('helm')
    if helm == 'capucha':
        st['hood'] = lk.get('head', _shade(armc, 0.8))
    elif helm == 'yelmo':
        st['helm'] = lk.get('head') if lk.get('head') and lk.get('head') != lk.get('skin') else (150, 152, 165)
    if lk.get('kerchief'):
        st['kerchief'] = lk['kerchief']
    return st, (armc, sash or _shade(armc, 1.3))


def _sprite(k):
    """El muñeco del juego de cada personaje (para sacarle los colores)."""
    import vecinos
    for lst in list(vecinos.VECINOS.values()) + [vecinos.VIAJEROS]:
        for n in lst:
            if n['k'] == k and n.get('look'):
                return n['look']
    if k in ('mirla',):
        from client_magia import MIRLA_STYLE
        return MIRLA_STYLE
    if k == 'anselmo':
        from client_armas import ANSELMO_STYLE
        return dict(ANSELMO_STYLE, armc=(120, 80, 50), sash=(150, 104, 66))     # el mandil de cuero
    if k in _JEFES_ROPA:
        from client_jefes import STYLE
        return STYLE[k]
    from client_prologo import STYLES
    if k in STYLES:
        return STYLES[k]
    return None


# colores de pelo de los del prólogo (su muñeco los lleva en hair_fn)
_PELO = {'marta': (96, 64, 40), 'nela': (214, 170, 90), 'tobias': (190, 120, 60), 'brask': (150, 146, 140)}
_CACHE = {}


def cara(k):
    """(aspecto, estilo, colores) del retrato de k; None si no tiene."""
    k = ALIAS.get(k, k)
    if k in _CACHE:
        return _CACHE[k]
    out = None
    if k in DISENO:
        look = dict(DISENO[k])
        lk = _sprite(k) or {}
        st, cols = _ropa(lk)
        if lk.get('skin'):
            look['skin'] = _near(lk['skin'], A.SKINS)
        hair = _PELO.get(k) or lk.get('hair')
        if hair and 'hcol' not in _raw(k):
            look['hcol'] = _near(hair, A.HAIR_COLS[:14])          # el pelo de los muñecos, en colores de verdad
            if 'bcol' not in _raw(k):
                look['bcol'] = look['hcol']
        if lk.get('eyes') and 'eyes' not in _raw(k):
            look['eyes'] = _near(lk['eyes'], A.EYE_COLS)
        if k == 'ebano':
            st['veil'] = (18, 16, 22)                            # el velo de encaje del luto
            st['lace'] = True
            st['wax'] = (236, 224, 190)                          # la máscara de cera sobre los ojos
        if k == 'ilse':
            st['veil'] = (246, 242, 232)                         # la toca blanca de la Iglesia
            st['wax'] = (236, 222, 186)                          # la cera sobre los ojos
        if k == 'brigida':
            st['veil'] = st.pop('hood', (40, 36, 40))            # la toca de la Llama Velada
        if k == 'bertran':
            st['crest'] = (150, 40, 40)                          # la cresta de capitán
        if k == 'aldren_ceniza':
            st.pop('hood', None)
            st['ash'] = (132, 128, 122)                          # media cara de ceniza
        if k == 'corvina':
            st['scarf'] = (24, 20, 30)                           # el cuello de plumas
        out = (look, st, cols)
    _CACHE[k] = out
    return out


def _raw(k):
    """Las claves de color que se pusieron a mano en la cara de k (no se pisan con los colores del muñeco)."""
    return _MANUAL.get(k, ())


_MANUAL = {'ebano': {'hcol'}, 'bertran': {'hcol'}, 'aldren': {'hcol'}, 'aldren_ceniza': {'hcol', 'bcol'}, 'mirla': {'hcol', 'eyes'}, 'anselmo': {'hcol', 'bcol'},
           'ulric': {'hcol', 'bcol'}, 'gaspar': {'hcol', 'bcol'}, 'corvina': {'hcol', 'eyes'}, 'nico': {'eyes'},
           'liebre': {'eyes'}, 'pita': {'eyes'}, 'pez': {'eyes'}, 'vendedora': {'eyes'}, 'nino_zoco1': {'eyes'},
           'nino_zoco2': {'eyes'}, 'marisma': {'eyes'}, 'cazadora': {'eyes'}}


def de_nombre(name):
    """La clave del personaje que habla, por su nombre (como sale en el cuadro de diálogo)."""
    global _BYNAME
    if not name:
        return None
    if _BYNAME is None:
        _BYNAME = {}
        import vecinos
        for lst in list(vecinos.VECINOS.values()) + [vecinos.VIAJEROS]:
            for n in lst:
                _BYNAME.setdefault(n['name'], n['k'])
                _BYNAME.setdefault(n['name'].split(',')[0], n['k'])
        try:
            import prologo
            for k, nm in prologo.NAMES.items():
                if nm:
                    _BYNAME.setdefault(nm, k)
                    _BYNAME.setdefault(nm.split(',')[0], k)
        except ImportError:
            pass
        import jefes
        for k, d in jefes.DEFS.items():
            _BYNAME.setdefault(d['n'], k)
            _BYNAME.setdefault(d['n'].split(',')[0], k)
        _BYNAME.update({'Mirla': 'mirla', 'Anselmo': 'anselmo', 'Anselmo, el herrero': 'anselmo'})
    return _BYNAME.get(name) or _BYNAME.get(name.split(',')[0])


_BYNAME = None
