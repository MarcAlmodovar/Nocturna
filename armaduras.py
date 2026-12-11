# -*- coding: utf-8 -*-
"""Modo historia (H2): armaduras visibles por piezas (cabeza, torso, brazos, piernas).

Cada conjunto pertenece a alguien del mundo (una facción, un pueblo o un origen) y se consigue donde tiene sentido:
el de tu origen lo llevas puesto al empezar y el de cada pueblo lo vende su mercader.
La defensa suma reducción de daño. El peso, comparado con tu carga máxima (sube con Aguante), decide la voltereta.
"""
SLOTS = ['cabeza', 'torso', 'brazos', 'piernas']
SLOT_NAMES = {'cabeza': 'Cabeza', 'torso': 'Torso', 'brazos': 'Brazos', 'piernas': 'Piernas'}
SHARE = {'cabeza': 0.2, 'torso': 0.42, 'brazos': 0.18, 'piernas': 0.2}

# d: reducción de daño del conjunto entero; w: peso del conjunto entero; r: rareza (para el color)
# look: cómo se ve (casco y colores de torso, ribete, piernas, botas, manos, hombreras)
SETS = {
    'guardia_gris': dict(
        name='de la Guardia Gris', who='La orden de caballeros del Rey. La tropa no sabe a quién sirve de verdad.',
        pieces=['Yelmo de la Guardia Gris', 'Coraza de la Guardia Gris', 'Guanteletes de la Guardia Gris', 'Grebas de la Guardia Gris'],
        d=0.24, w=22, r=2,
        look=dict(helm='yelmo', col=(112, 116, 128), col2=(70, 74, 90), legc=(80, 84, 96), bootc=(60, 62, 72), handc=(150, 152, 165),
                  pauldron=True, pauldc=(140, 144, 158), cape=(70, 74, 92))),
    'mercenario': dict(
        name='de mercenario', who='Cuero remachado del Gremio de la Bolsa: se lo dan a quien firma un contrato.',
        pieces=['Capucha de mercenario', 'Cuero de mercenario', 'Brazales de mercenario', 'Botas de mercenario'],
        d=0.17, w=14, r=1,
        look=dict(helm='capucha', head=(96, 62, 40), col=(120, 74, 48), col2=(170, 140, 100), legc=(80, 58, 42), bootc=(56, 40, 30),
                  handc=(110, 80, 56), fur=True)),
    'torre': dict(
        name='de la Torre', who='Túnicas de los astrónomos de la Torre de las Mil Lentes, bordadas con constelaciones.',
        pieces=['Sombrero de la Torre', 'Túnica de la Torre', 'Guantes de la Torre', 'Sandalias de la Torre'],
        d=0.08, w=6, r=1,
        look=dict(helm='sombrero', head=(50, 50, 110), col=(58, 58, 120), col2=(200, 180, 240), legc=(50, 50, 96), bootc=(70, 60, 50),
                  handc=(190, 180, 220), robe=True, sash=(200, 180, 240))),
    'limhaven': dict(
        name='de cazador de Limhaven', who='Lo que visten los cazadores de las praderas y bosques de Limhaven.',
        pieces=['Capucha de cazador', 'Jubón de cazador', 'Guantes de cazador', 'Botas de cazador'],
        d=0.11, w=8, r=1,
        look=dict(helm='capucha', head=(66, 96, 56), col=(78, 104, 62), col2=(170, 140, 90), legc=(84, 70, 52), bootc=(70, 50, 34),
                  handc=(120, 90, 60), quiver=True, cape=(60, 88, 52))),
    'llama': dict(
        name='de la Llama Velada', who='El hábito de los clérigos de la Iglesia. Blanco por fuera; nadie mira debajo.',
        pieces=['Velo de la Llama', 'Hábito de la Llama', 'Guantes de la Llama', 'Calzas de la Llama'],
        d=0.09, w=7, r=1,
        look=dict(helm='velo', head=(220, 214, 196), col=(214, 206, 180), col2=(176, 128, 64), legc=(180, 170, 150), bootc=(120, 96, 70),
                  handc=(230, 224, 210), robe=True, sash=(176, 128, 64))),
    'callejon': dict(
        name='de los callejones', who='Ropa oscura y sin ruido de los ladrones de Solmeria.',
        pieces=['Embozo de los callejones', 'Chaleco de los callejones', 'Guantes de los callejones', 'Calzas de los callejones'],
        d=0.1, w=6, r=1,
        look=dict(helm='capucha', head=(44, 40, 48), col=(56, 52, 58), col2=(140, 40, 40), legc=(44, 40, 46), bootc=(34, 30, 34),
                  handc=(60, 54, 60), scarf=(140, 40, 40))),
    'harapos': dict(
        name='harapiento', who='Lo único que tiene un desdichado.',
        pieces=['Trapo en la cabeza', 'Harapos', 'Vendas en las manos', 'Taparrabos'],
        d=0.03, w=2, r=0,
        look=dict(col=(130, 118, 98), col2=(150, 140, 120), legc=(150, 120, 96), bootc=(120, 96, 76), handc=(200, 190, 170))),
    'descendientes': dict(
        name='de los Descendientes', who='Ropas de hierbas trenzadas de la aldea de los Descendientes, herederos de los Primeros.',
        pieces=['Corona de hojas', 'Vestidura de los Descendientes', 'Brazaletes de corteza', 'Polainas de corteza'],
        d=0.1, w=7, r=2,
        look=dict(helm='astas', head=(110, 90, 60), col=(84, 110, 70), col2=(200, 190, 120), legc=(96, 80, 56), bootc=(70, 56, 40),
                  handc=(120, 100, 70), robe=True, sash=(200, 190, 120))),
    'palafitos': dict(
        name='de los Palafitos', who='Cuero de pez curtido en la ciénaga. Huele, pero no se pudre.',
        pieces=['Gorro de piel de pez', 'Coraza de escamas', 'Guantes de piel de pez', 'Botas de pantano'],
        d=0.16, w=13, r=2,
        look=dict(helm='capucha', head=(70, 96, 84), col=(80, 110, 96), col2=(150, 170, 130), legc=(66, 84, 70), bootc=(46, 56, 44),
                  handc=(96, 120, 100))),
    'desierto': dict(
        name='del desierto', who='Telas claras de Arena Eterna, contra el sol y la ceniza dorada.',
        pieces=['Turbante del desierto', 'Ropaje del desierto', 'Guantes del desierto', 'Botas del desierto'],
        d=0.1, w=7, r=2,
        look=dict(helm='turbante', head=(220, 200, 150), col=(214, 190, 140), col2=(170, 70, 50), legc=(190, 170, 130), bootc=(130, 100, 70),
                  handc=(200, 180, 140), sash=(170, 70, 50), cape=(200, 176, 128))),
    'forja': dict(
        name='de la Forja', who='Hierro negro de la Fragua de los Juramentos. Pesa como una promesa.',
        pieces=['Yelmo de la Forja', 'Coraza de la Forja', 'Guanteletes de la Forja', 'Grebas de la Forja'],
        d=0.34, w=34, r=3,
        look=dict(helm='cuernos', head=(60, 54, 52), col=(66, 58, 56), col2=(220, 110, 40), legc=(56, 50, 48), bootc=(40, 36, 34),
                  handc=(90, 80, 76), pauldron=True, pauldc=(80, 70, 66))),
    'bastion': dict(
        name='del Bastión', who='Acero y pieles de los guardianes del Bastión de las Cumbres.',
        pieces=['Yelmo del Bastión', 'Coraza del Bastión', 'Guanteletes del Bastión', 'Grebas del Bastión'],
        d=0.26, w=24, r=3,
        look=dict(helm='yelmo', head=(170, 180, 196), col=(150, 160, 178), col2=(230, 230, 236), legc=(110, 116, 130), bootc=(80, 70, 60),
                  handc=(180, 186, 200), pauldron=True, pauldc=(200, 205, 215), fur=True, cape=(120, 130, 150))),
}

# conjunto con el que empieza cada origen
ORIGIN_SET = {'caballero': 'guardia_gris', 'mercenario': 'mercenario', 'hechicero': 'torre', 'explorador': 'limhaven',
              'clerigo': 'llama', 'ladron': 'callejon', 'desdichado': 'harapos'}
# el desdichado solo lleva el taparrabos
ORIGIN_SLOTS = {'desdichado': ['piernas']}
# conjunto que vende el mercader de cada pueblo
VILLAGE_SET = {'brezal': 'limhaven', 'aldea_desc': 'descendientes', 'palafitos': 'palafitos', 'arena_eterna': 'desierto',
               'fragua': 'forja', 'bastion_norte': 'bastion'}

# voltereta según la carga: velocidad, duración, invulnerabilidad, aguante, multiplicador de velocidad al andar
ROLLS = {
    'ligera': dict(name='Ligera', v=610, t=0.3, ifr=0.36, st=14, spd=1.0),
    'media': dict(name='Media', v=560, t=0.3, ifr=0.32, st=16, spd=1.0),
    'pesada': dict(name='Pesada', v=450, t=0.34, ifr=0.26, st=22, spd=0.94),
    'sobrecargado': dict(name='Sobrecargado', v=240, t=0.38, ifr=0.1, st=28, spd=0.8),
}


def make_piece(set_key, slot):
    S = SETS[set_key]
    i = SLOTS.index(slot)
    return {'t': 'a', 'set': set_key, 'sl': slot, 'n': S['pieces'][i], 'd': round(S['d'] * SHARE[slot], 3),
            'w': round(S['w'] * SHARE[slot], 1), 'r': S['r']}


def piece_price(it):
    return int(150 + 2600 * it['d'] + 20 * it['w']) * (1 + it['r'])


def valid(it):
    return isinstance(it, dict) and it.get('t') == 'a' and it.get('set') in SETS and it.get('sl') in SLOTS


def capacity(agu):
    return 20 + 1.6 * agu


def load(armor):
    return sum(it['w'] for it in armor.values() if it)


def defense(armor):
    return sum(it['d'] for it in armor.values() if it)


def roll_class(armor, agu):
    f = load(armor) / capacity(agu)
    if f <= 0.3:
        return 'ligera'
    if f <= 0.7:
        return 'media'
    if f <= 1.0:
        return 'pesada'
    return 'sobrecargado'


def vis(armor):
    """Lo que hace falta para dibujarla: {hueco: conjunto}."""
    return {sl: it['set'] for sl, it in armor.items() if it}


def style(v, st):
    """Cambia el estilo de dibujo `st` (de gfx34.draw_humanoid) con la armadura visible `v` = {hueco: conjunto}.
    Devuelve los colores (col, col2) del torso o None si no lleva torso."""
    cols = None
    if v.get('torso'):
        L = SETS[v['torso']]['look']
        cols = (L['col'], L['col2'])
        for k in ('robe', 'fur', 'sash', 'scarf', 'quiver', 'cape'):
            st.pop(k, None)
            if k in L:
                st[k] = L[k]
        if 'cape' not in L:
            st['cape'] = None
    if v.get('cabeza'):
        L = SETS[v['cabeza']]['look']
        if L.get('helm'):
            st['helm'] = L['helm']
            st['head'] = L.get('head', L['col'])
    if v.get('brazos'):
        L = SETS[v['brazos']]['look']
        st['handc'] = L['handc']
        st['armc'] = L['col']
        if L.get('pauldron'):
            st['pauldron'] = True
            st['pauldc'] = L.get('pauldc', (165, 168, 182))
        else:
            st.pop('pauldron', None)
    if v.get('piernas'):
        L = SETS[v['piernas']]['look']
        st['legc'] = L['legc']
        st['bootc'] = L['bootc']
    return cols
