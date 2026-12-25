# -*- coding: utf-8 -*-
"""Modo historia (H3): jefes «de verdad» (solo datos, los usan el servidor y el cliente).

Cada jefe pelea en su arena, cerrada con un muro de niebla. Sus ataques son poses animadas (preparación, golpe y
recuperación), con golpes retrasados y cadenas que cambian cada vez. Hablan al empezar, al cambiar de fase y al caer.
"""
import math
import mundo
from data import TILE

# poses que el servidor manda al cliente (el cliente sabe dibujar cada una)
POSES = ['idle', 'walk', 'over_w', 'over_h', 'over_s', 'over_r', 'side_w', 'side_s', 'back_w', 'back_s', 'stab_w', 'stab_s',
         'thr_w', 'thr_s', 'jump_w', 'jump_a', 'jump_s', 'spin_w', 'spin_s', 'cross_w', 'cross_s', 'stagger', 'kneel', 'taunt',
         'rise', 'summon', 'gold_w', 'gold_s', 'reap_w', 'reap_s', 'hook_w', 'hook_s',
         'vanish', 'gone', 'appear', 'flurry_w', 'flurry_s', 'guard']
POSE_ID = {n: i for i, n in enumerate(POSES)}

# Arenas: centro en casillas y radio en píxeles (o `rect`: la sala, en casillas desde el centro). Cada una con la forma de
# su sitio y su cierre (`close`, 2026-12-09, a petición del usuario: «no me gusta que las arenas sean un círculo blanco»):
# se entra andando y, cuando el jefe te ve, la pelea se cierra con algo de su historia, solo donde el sitio tiene huecos
# (entre los árboles del claro, la entrada del foso, la escalera del salón...). 'niebla' es la de siempre: se cruza con [E].
#   carros: los Grises cierran la plaza con carros de la Cosecha y estacas   lanzas: lanzas de luz del Heraldo
#   cuervos: un remolino de cuervos tapa la escalera   raices: raíces y zarzas entre los árboles
#   reja: una reja cae en la entrada del foso   niebla: niebla de harina en los huecos del matorral (con [E])
#   estacas: estacas con redes de pescar y garfios clavadas en la pasarela del embarcadero
#   hoguera: los monjes echan leña en las puertas de la nave y Bastian la prende con la antorcha
#   cera: la cera caliente baja del techo y tapa la escalera del laboratorio y el rastrillo
ARENAS = {
    'cosecha': dict(name='Plaza de la Cosecha', boss='ulric', at=('arena_cosecha', 0, 0), r=440, close='carros',
                    story='La plaza donde la Guardia Gris reúne cada año a los elegidos para la Cosecha. Ulric los espera con sus hoces.'),
    'puerta_gris': dict(name='Patio del Heraldo', boss='gaspar', at=('arena_heraldo', 0, 0), r=470, close='lanzas',
                        story='Explanada ante la Puerta del Castillo Gris. Sir Gaspar la guarda desde que el Rey le encargó encontrarte.'),
    # H4b: no aparece hasta que la Bestia sale del molino (molino.py, etapa 'prado')
    # H4d: el salón de la torre del homenaje del Castillo Gris (castillo.py); se abre cuando vuelves a Brezal con los niños
    'torre': dict(name='Salón de los Cuervos', boss='corvina', at=('cg_salon', 0, -1), r=290, need='cg>=vuelta',
                  close='cuervos', rect=(-14, -11, 13, 11), gates=[(-1, 12), (0, 12)],
                  story='El salón de la torre del homenaje del Castillo Gris. Huele a pluma y a cera. Lady Corvina recibe aquí.'),
    # H4e: el claro donde el camino del Castillo Gris entra en el Bosque Umbrío (planos 'claro_ciervo')
    'claro': dict(name='Claro del Ciervo', boss='ciervo', at=('claro_ciervo', 0, 0), r=470, close='raices',
                  story='Un claro redondo en la linde del Bosque Umbrío, con siete piedras de los Primeros comidas por el musgo.'),
    # H4f: el foso de la Perrera Real (perrera.py); se abre con la llave del montero
    'foso': dict(name='El Foso de la Perrera', boss='lisandro', at=('perrera', -11, -6), r=360, need='pe:foso', close='reja',
                 story='El foso de la Perrera Real: un círculo de tierra pisada con un poste en medio y una cadena. Huele a perro y a otra cosa.'),
    # II-b: el embarcadero de los Hermanos Sanguijuela (sitios.py), sobre la Ciénaga. Pelean los dos (pair: el segundo
    # jefe, que empieza en pair_at, casillas desde el centro). Se cierra en la pasarela con estacas y redes.
    'embarcadero': dict(name='El Embarcadero de los Sanguijuela', boss='abdon', pair='senen', pair_at=(-6, -3),
                        at=('embarcadero', 0, 0), r=380, need='a2>=camino', close='estacas', rect=(-11, -6, 10, 6),
                        gates=[(-1, -7), (0, -7)],
                        story='Una plataforma de tablas sobre la Ciénaga. Aquí paran las barcas blancas de la Catedral, '
                              'y aquí viven los dos hermanos que las reman.'),
    # II-d: la explanada delante de la verja de la Necrópolis, entre los riscos del paso (sitios.py 'explanada_sepulturero')
    'puertas': dict(name='La Explanada del Sepulturero', boss='osric', at=('explanada_sepulturero', 0, 0), r=330,
                    close='niebla',
                    story='Delante de la verja de la Necrópolis, entre los riscos, la tierra está removida y llena de fosas '
                          'pequeñas. Aquí entierra Osric lo que la Catedral le baja de noche.'),
    # II-e1: la nave de la Catedral de la Llama Velada (catedral.py): la nave y el crucero, entre la puerta grande y la
    # del coro. Las rejas de la sacristía y del presbiterio están cerradas: Bastian lleva la llave de la sacristía.
    'nave': dict(name='La Nave de la Llama Velada', boss='bastian', at=('catedral', -35, 0), r=900, close='hoguera',
                 rect=(-28, -14, 28, 14), gates=[(-29, g) for g in range(-4, 5)] + [(g, 15) for g in range(20, 25)],
                 story='La nave de la Catedral: columnas, bancos vacíos y braseros. Al fondo, tras la reja, el altar de '
                       'la Santa entre cientos de velas. Huele a cera caliente.'),
    # II-e3: el presbiterio de la Catedral (catedral.PRESB): se llega por debajo, por la escalera de la Santa, desde el
    # Coro de Cera. La caja deja fuera el ábside del altar (al norte), la escalera (al sur) y el pasillo del rastrillo.
    'presbiterio': dict(name='El Presbiterio de la Santa', boss='ilse', at=('catedral', 8, -2), r=520, close='cera',
                        rect=(-12, -13, 12, 13), gates=[(g, 14) for g in range(-3, 6)] + [(13, g) for g in range(-1, 6)],
                        story='Detrás de la reja, el presbiterio: el altar de la Santa entre cientos de velas, y alrededor, '
                              'en dos filas, los niños de cera que cantan sin abrir la boca.'),
    # II-g2: el Salón del Trono de Aguaclara (hundida.TRONO), hundido y con el suelo de agua. Se baja por la escalera de la
    # Antesala; la caja deja fuera el trono (al norte) y la escalera (al sur). Las seis columnas quedan dentro: cuando la
    # reina respira hondo y sube el agua (su 'marea'), solo se salva quien se arrima a una.
    'trono': dict(name='El Salón del Trono de Aguaclara', boss='reina', at=('ciudad_hundida', -54, -46), r=560, close='agua',
                  rect=(-16, -14, 16, 15), gates=[(g, 16) for g in range(-2, 3)],
                  story='El salón donde la reina de Aguaclara recibía a los pescadores. Está hundido, con el agua por los '
                        'tobillos, y al fondo, en el trono, el agua no se mueve. Algo respira debajo.'),
    # III-b: la Garganta del Simún, donde la vaguada de las dunas se estrecha antes de Arena Eterna. La tormenta no para
    # nunca; cuando Zahir te ve, se cierra en corro. Detrás, el muro de arena que tapa el paso (atajos.GATES['simun']).
    'garganta': dict(name='La Garganta del Simún', boss='zahir', at=('caravana_enterrada', -52, 69), r=768, close='simun',
                     clear=True,
                     story='El paso entre las dunas y la llanura de Arena Eterna. Hace treinta y cuatro años que sopla '
                           'el mismo viento. Dentro se oye trotar un caballo, siempre dando vueltas.'),
    'molino': dict(name='Prado del Molino', boss='bestia', at=('arena_molino', 0, 0), r=470, need='prado', close='niebla',
                   story='El prado al norte del molino de Brezal, donde las ovejas ya no pastan. Ahí duerme lo que fue Ruperto.'),
}
for _k, _a in ARENAS.items():
    # el centro va pegado a su sitio o lugar (mundo.anchor): si el mapa cambia, la arena se mueve con él
    _ax, _ay = mundo.anchor(_a['at'][0])
    _a['tx'], _a['ty'] = _ax + _a['at'][1], _ay + _a['at'][2]
    _a['x'] = _a['tx'] * TILE + TILE // 2
    _a['y'] = _a['ty'] * TILE + TILE // 2
    if _a.get('rect'):
        _x0, _y0, _x1, _y1 = _a['rect']
        _a['box'] = ((_a['tx'] + _x0) * TILE, (_a['ty'] + _y0) * TILE, (_a['tx'] + _x1 + 1) * TILE, (_a['ty'] + _y1 + 1) * TILE)


# ---------------------------------------------------------------- forma de las arenas
def edge(a, x, y):
    """Distancia (en píxeles) de (x, y) al borde de la arena: positiva dentro, negativa fuera."""
    b = a.get('box')
    if b:
        x0, y0, x1, y1 = b
        if x0 <= x <= x1 and y0 <= y <= y1:
            return min(x - x0, x1 - x, y - y0, y1 - y)
        return -max(x0 - x, x - x1, y0 - y, y - y1)
    return a['r'] - math.hypot(x - a['x'], y - a['y'])


def inside(a, x, y, m=0.0):
    """¿Está (x, y) dentro de la arena, a más de m píxeles del borde?"""
    return edge(a, x, y) >= m


def clamp_in(a, x, y, m):
    """El punto más cercano a (x, y) que queda dentro de la arena, a m píxeles del borde."""
    b = a.get('box')
    if b:
        return min(max(x, b[0] + m), b[2] - m), min(max(y, b[1] + m), b[3] - m)
    dx, dy = x - a['x'], y - a['y']
    d = math.hypot(dx, dy) or 1
    if d <= a['r'] - m:
        return x, y
    return a['x'] + dx / d * (a['r'] - m), a['y'] + dy / d * (a['r'] - m)


def push_out(a, x, y, m):
    """El punto más cercano a (x, y) que queda fuera de la arena, a m píxeles del borde."""
    b = a.get('box')
    if b:
        x0, y0, x1, y1 = b
        opts = [(x0 - m - x, 0), (x1 + m - x, 0), (0, y0 - m - y), (0, y1 + m - y)]
        dx, dy = min(opts, key=lambda o: abs(o[0]) + abs(o[1]))
        return x + dx, y + dy
    dx, dy = x - a['x'], y - a['y']
    d = math.hypot(dx, dy) or 1
    return a['x'] + dx / d * (a['r'] + m), a['y'] + dy / d * (a['r'] + m)


def gate_pts(a, solid, step=26):
    """Dónde se levanta el cierre: [(x, y, ángulo hacia fuera)]. En una sala, sus puertas (gates); en un círculo, los
    puntos del borde por donde se podría salir (lo de fuera no es macizo: los huecos entre árboles, la entrada del foso).
    solid(tx, ty) dice si una casilla es maciza."""
    if a.get('gates'):
        return [((a['tx'] + gx) * TILE + TILE // 2, (a['ty'] + gy) * TILE + TILE // 2, math.pi / 2) for gx, gy in a['gates']]
    out = []
    R = a['r']
    n = max(12, int(R * math.tau / step))
    for i in range(n):
        ang = i / n * math.tau
        x, y = a['x'] + math.cos(ang) * R, a['y'] + math.sin(ang) * R
        ox, oy = a['x'] + math.cos(ang) * (R + 22), a['y'] + math.sin(ang) * (R + 22)
        if not solid(int(ox // TILE), int(oy // TILE)) and not solid(int(x // TILE), int(y // TILE)):
            out.append((x, y, ang))
    return out

# jefes: vida, daño, velocidad, radio, tamaño de dibujo, runas, fase 2 (fracción de vida); al caer dan su alma (magia.SOULS)
DEFS = {
    'ulric': dict(
        n='Ulric, el Cosechador', t='Verdugo de la Guardia Gris', hp=1380, dmg=28, spd=118, r=20, scale=1.55, runes=900,
        p2=0.5, retreat=False,
        col=(58, 52, 56), col2=(170, 40, 40),
        say={'start': ['Otro para la Cosecha. Arrodíllate y no dolerá.', 'Te escapaste del carro... el Rey odia que le falte grano.'],
             'p2': ['¡Basta de juegos! ¡La siega empieza ahora!'],
             'heal': ['Bebe, bebe. La carne fresca corta mejor.'],
             'kill': ['Uno más para el granero.'],
             'die': ['Las hoces... no eran... para mí...']}),
    'gaspar': dict(
        n='Sir Gaspar, el Heraldo Cojo', t='Comandante de la Guardia Gris', hp=2870, dmg=48, spd=104, r=21, scale=1.7, runes=2400,
        p2=0.55, retreat=True,
        col=(112, 116, 128), col2=(230, 196, 90),
        say={'start': ['Así que eres tú. Esperaba algo más... alto.', 'El Rey me pidió tu cabeza. No te la pediré dos veces.'],
             'p2': ['Te concedo el honor de ver la luz del Heraldo.', '¡Arrodíllate ante la luz que me dieron!'],
             'heal': ['¿Sed? Bebe tranquilo... te espero.', 'Ese frasco no te salvará.'],
             'taunt': ['Ruedas como un perro asustado.', '¿Huyes? Esta pierna coja te alcanza igual.', 'Levanta el arma, al menos.'],
             'kill': ['Vuelve cuando sepas quién eres.', 'Qué pena. Tenía tantas preguntas.'],
             'die': ['Bien... muy bien. Ya sabes lo que eres. Nos veremos en Solmeria.']}),
    # H4b: Ruperto, el molinero de Brezal. Se tragó con la harina un Resquicio que venía en el trigo de la Cosecha de Espigal.
    'bestia': dict(
        n='Ruperto, la Bestia del Molino', t='El molinero de Brezal', hp=2100, dmg=40, spd=132, r=26, scale=2.05, runes=1500,
        p2=0.5, retreat=False,
        col=(96, 68, 46), col2=(150, 40, 30),
        say={'start': ['¡FUERA! ¡Fuera de mi molino!', 'Be... ¿Benita? No... tú no hueles a harina.'],
             'p2': ['¡NO ME MIRES! ¡Que no me mire nadie así!', 'Tengo... HAMBRE...'],
             'heal': ['Huele a miel... GRRRAAH', '¡Eso! ¡Dame eso!'],
             'weep': ['Benita... Benita, cierra la puerta...', 'No quiero... no quiero...', 'El pan... se me quema el pan...'],
             'kill': ['Perdón... perdón...', 'Otro plato... lamido...'],
             'die': ['Dile a Benita... que no deje que se le queme el pan...']}),
    # H4d: Lady Corvina, la castellana del Castillo Gris. Cría los cuervos que llevan los mensajes del Rey y manda a los niños de
    # la Cosecha a la Perrera Real, a dar de comer a Lisandro. Esgrima rápida; se deshace en cuervos y vuelve a tu espalda.
    'corvina': dict(
        n='Lady Corvina, la Castellana Cuervo', t='Señora del Castillo Gris', hp=2450, dmg=38, spd=150, r=18, scale=1.6, runes=2800,
        p2=0.5, retreat=False,
        col=(40, 36, 48), col2=(150, 30, 60),
        say={'start': ['Has dejado sin cena al perro del Rey. Alguien tendrá que ocupar su plato.', 'Mis cuervos me lo cuentan todo. De ti, poco bueno.'],
             'p2': ['¡Volad, hijos míos! ¡Picadle los ojos!', 'Basta de cortesía.'],
             'heal': ['Bebe, bebe. Los cuervos prefieren la carne tierna.', 'Ese frasco... qué vulgar.'],
             'taunt': ['¿Eso es esgrima? En la corte te echarían a los perros.', 'Me aburres, desertor.'],
             'vanish': ['¿Dónde miras?', 'Aquí.', 'Detrás, querido.'],
             'kill': ['Uno menos que contar.', 'Mis cuervos cenarán bien esta noche.'],
             'die': ['Los cuervos... volverán a la torre... sin mí...']}),
    # H4f: el hijo pequeño de Manolo (HISTORIA.md 2.3). El Rey lo encadenó en la Perrera con un Resquicio en el pecho y lo
    # hizo su perro de caza. Ya no recuerda que fue humano, pero te huele «a casa». En la fase 1 está encadenado al poste
    # (no se aleja de él más que la cadena); en la 2 la arranca. Con rabia a veces se arrodilla y suplica: tu ventana.
    'lisandro': dict(
        n='Lisandro, el Lobo de la Corona', t='El perro del Rey', hp=3220, dmg=44, spd=190, r=20, scale=1.7, runes=4000,
        p2=0.5, retreat=False, chain=230,
        col=(96, 92, 100), col2=(210, 176, 80),
        say={'start': ['¡GRRAAAH!', 'El Rey dice... que no pare. Que no pare nunca.'],
             'p2': ['¡La cadena! ¡Se ha roto la cadena!', '(Arranca la cadena del poste de un tirón.)'],
             'heal': ['Huele a... medicina. Mamá daba medicina...', '¡Eso no! ¡Eso no se come!'],
             'beg': ['Para... para, por favor...', 'Duele... el collar duele...', '¿Hermano? No... no puede ser... hueles a casa...'],
             'kill': ['Perdón... perdón, Majestad...', 'Ya está... ya está... ¿me das la cena?'],
             'die': ['El collar... quítame el collar... hermano...']}),
    # H4e: el guardián del Bosque Umbrío, puesto por los Primeros. Desde que el Rey levantó la Perrera Real en su bosque, sus
    # cazadores y Lisandro le han matado la manada; ahora embiste a todo el que huela al Rey. No habla.
    'ciervo': dict(
        n='El Ciervo de Musgo', t='Guardián del Bosque Umbrío', hp=2660, dmg=42, spd=170, r=30, scale=1.0, runes=3000,
        p2=0.5, retreat=False,
        col=(70, 92, 52), col2=(150, 200, 110),
        say={}),                                 # no habla (2026-12-10): ni frases ni acotaciones
    # II-b: los Hermanos Sanguijuela, gemelos de los Palafitos. Crían sanguijuelas en tinajas («las niñas») y reman las
    # barcas blancas de la Catedral: le llevan los niños que cantan y le venden «sangre de santo» (la de los que no
    # cantan). Pelean juntos: Abdón te engancha con el garfio y te sujeta, y Senén te sangra mientras tanto. Si cae uno,
    # el otro se enfurece (server_jefes: j_pair_down). pair_n: cómo se llaman los dos juntos (cartel y Diario).
    'abdon': dict(
        n='Abdón Sanguijuela, el Barquero', t='Rema las barcas blancas', hp=2000, dmg=46, spd=112, r=24, scale=1.85,
        runes=5200, p2=0.5, retreat=False, pair_n='Los Hermanos Sanguijuela',
        col=(92, 98, 86), col2=(196, 190, 170),
        say={'start': ['¡Al agua con él, hermano!', 'Quieto. Quieto, que te engancho.'],
             'p2': ['¡Senén! ¡Que se nos escapa!', '(Escupe al agua.) Se acabó remar despacio.'],
             'heal': ['Bebe, bebe. Más sangre para las niñas.', '¡Senén, que se cura!'],
             'grab': ['¡Te tengo! ¡Senén, ahora!', '¡Ya es tuyo, hermano!', 'Shhh. Quieto. Que no se derrame.'],
             'rage': ['¡SENÉN! ¡Levanta, Senén!', 'Lo has matado... lo has MATADO...'],
             'kill': ['Al agua. Ya lo recogerá la marea.', 'Este no canta. A la tinaja.'],
             'die': ['Senén... rema tú... que yo no puedo...', 'La barca... que no se la lleve la marea...']}),
    'senen': dict(
        n='Senén Sanguijuela, el Sangrador', t='Cría las sanguijuelas', hp=1500, dmg=34, spd=168, r=17, scale=1.45,
        runes=0, p2=0.5, retreat=False,
        col=(110, 40, 44), col2=(214, 200, 176),
        say={'start': ['Despacio, hermano, que se estropea la sangre.', 'Hola, hola. ¿Cantas? No importa: sangras.'],
             'p2': ['¡Niñas! ¡A comer, niñas!', 'Mira qué venas... qué desperdicio.'],
             'heal': ['Eso, bebe. Que la sangre se espese.', 'Más agua en la tinaja, más sangre para mí.'],
             'drain': ['Shhh... ya está, ya está...', 'Qué venas... qué venas tan buenas...', 'Un cubo. Medio cubo más.'],
             'rage': ['¿Abdón? ¿Abdón? ...Tú. TÚ.', 'Niñas... comed. Comedlo todo.'],
             'kill': ['Para la Catedral. Sangre de santo, a peso.', 'Las niñas cenan bien esta noche.'],
             'die': ['Las niñas... ¿quién les dará de comer a las niñas...?', 'Abdón... ¿remas tú...?']}),
}

# II-d: Osric, el Sepulturero Mayor. Entierra de noche, sin nombre, lo que la Catedral le baja envuelto en sábanas
# blancas: los niños que se mueren en la cera. Cree que son santos que se van a dormir, y no deja que nadie las cuente.
# Lleva al hombro un ataúd pequeño, vacío de huesos: dentro guarda las cintas que traían atadas a la muñeca (LORE).
DEFS['osric'] = dict(
    n='Osric, el Sepulturero Mayor', t='Guarda las Puertas de la Necrópolis', hp=3500, dmg=48, spd=118, r=26, scale=1.95,
    runes=6400, p2=0.5, retreat=False,
    col=(84, 74, 62), col2=(176, 166, 150),
    say={'start': ['Otro que viene a contar. Aquí no se cuenta.', 'Vuelve por donde has venido. O quédate: sitio hay.'],
         'p2': ['(Se descuelga el ataúd de la espalda.) Pesa poco. Todos pesan poco.',
                'Cuatrocientos doce. No voy a cavar el cuatrocientos trece para ti. ¿O sí?'],
         'heal': ['Bebe, bebe. Abajo no hay sed.', 'Cúrate. Me gusta enterrar a la gente sana.'],
         'muertos': ['Despertad, viejos. Hay visita.', 'Arriba. No es para vosotros esta tierra.',
                     'Los grandes no se quedan quietos. Nunca.'],
         'kill': ['Al hoyo. Sin sábana: no eres santo.', 'Este es grande. Este no cuenta.'],
         'die': ['Cuatrocientos... trece...', 'La llave... en el cinto... que no los despierte nadie...']})

# II-e1: el Hermano Bastian, el Inquisidor. Guarda la nave de la Catedral y trae a la Madre Ilse los niños que cantan; a
# los que preguntan por ellos, los quema. Él tapió al Hermano Ezequiel en la Cripta de los Cantores y cerró la Reja del
# Coro. Lleva la llave de la sacristía, por donde se baja al laboratorio. Cree de verdad que los niños están mejor
# quietos en la cera: su hermano pequeño subió a cantar hace treinta años (LORE).
DEFS['bastian'] = dict(
    n='Hermano Bastian, el Inquisidor', t='Guarda la nave de la Catedral', hp=3800, dmg=50, spd=110, r=24, scale=1.85,
    runes=7200, p2=0.5, retreat=False,
    col=(44, 38, 42), col2=(170, 40, 30),
    say={'start': ['Aquí se canta o se arde. Tú no cantas.', 'Fuera de la casa de la Santa, hereje.'],
         'p2': ['(Mete la antorcha en un brasero y la saca chorreando fuego.) La Madre me perdonará el ruido.',
                '¡Ezequiel también gritaba! ¡Y ahora es santo!'],
         'heal': ['¿Te curas? Eso es no fiarse de la Santa.', 'Bebe, hereje. Bebe, y luego arde.'],
         'marca': ['Hereje.', 'Te marco, para que la Santa sepa a quién no mirar.', 'Ya llevas la llama. No la apagues con agua.'],
         'castigo': ['¡Te lo advertí!', 'La Santa no perdona dos veces.', '¡Arde!'],
         'hoguera': ['Leña para el hereje.', 'Arde, y quedarás limpio.'],
         'autodefe': ['Señora, acepta este fuego.', 'Por la Llama que no se apaga...'],
         'kill': ['Al osario. Sin vela.', 'Ni para santo sirves.'],
         'die': ['Madre... los de abajo... ¿quién les cambiará las velas...?', 'La llave... no bajes... no la despiertes...']})

# II-e3: Madre Ilse, la Santa de Cera (HISTORIA.md 2.3): una de los Hijos Encadenados. Cuidaba de los huérfanos; la
# Iglesia de la Llama Velada la hizo «santa viviente» de cera con un gran Resquicio dentro, y lo calma con las voces de
# los niños que sella en cera (la carta de Lucan, en el laboratorio). Enorme y lenta; la cera te pega los pies; las
# velas que planta estallan (server_ilse.py). No sabe que hace daño: cree que los protege.
DEFS['ilse'] = dict(
    n='Madre Ilse, la Santa de Cera', t='La Santa de la Catedral', hp=4700, dmg=54, spd=80, r=34, scale=2.45,
    runes=9000, p2=0.5, retreat=False,
    col=(226, 208, 164), col2=(250, 196, 110),
    say={'start': ['Shhh. Que se despiertan.', 'Ven con la Madre, que tienes frío.'],
         'p2': ['(La cera de la cara se le agrieta. Por las grietas sale luz, como de un horno.) ¡¿Por qué no te quedas '
                'quieto?! ¡Todos se quedan quietos!',
                '(Se arranca las velas de la corona y las tira al suelo, encendidas.) Quieto. Quieto, como los demás.'],
         'heal': ['¿Te duele? Ven, que la Madre te tapa.', 'Eso no cura, mi niño. La cera sí.'],
         'abrazo': ['Ven aquí.', 'Te tengo. Ya está, ya está.', 'Quietecito.'],
         'velas': ['Una vela para cada uno.', 'Que no se apaguen. Aquí nunca se apagan.'],
         'nana': ['(Canta una nana muy bajito. Los niños de cera cantan con ella.)', 'Duérmete, niño, duérmete ya...'],
         'kill': ['Ya está. Ya no tienes frío.', 'Uno más en el coro.'],
         'die': ['¿Ya... ya es de día...?', 'Cuidad de los pequeños... que nadie... los despierte...']})

# II-g2 (opcional): la Reina Ahogada, Nerea de Aguaclara (HUNDIDA.md). Era mortal, no una de los Hijos: se tragó el
# Resquicio del lago para que el Rey no se lo sacara a su gente y le mandó al agua que subiera. El agua no paró, y ella
# respira debajo: es la marea de la ciudad. Lleva el cántaro de la estatua de la Plaza («el lago le da de beber a la
# ciudad»), la corona de olas y el pelo suelto, que flota. Habla: todavía cree que es la noche de la Cosecha y que la
# columna de la Guardia está en la Calzada (server_reina.py).
DEFS['reina'] = dict(
    n='La Reina Ahogada', t='Nerea, reina de Aguaclara', hp=4200, dmg=50, spd=96, r=28, scale=2.1,
    runes=7800, p2=0.5, retreat=False,
    col=(96, 140, 150), col2=(200, 236, 240),
    say={'start': ['¿Ya están en la Calzada? ...No. Tú vienes sin nadie, criatura, y sin antorcha.',
                   'No te lo vas a llevar. No se lo di al Rey, y no te lo voy a dar a ti.'],
         'p2': ['(Respira hondo. Muy hondo. En todo el salón, el agua empieza a subir.) Sube. Sube, te digo.',
                '(Se le abre la boca más de lo que debería, y sale agua negra.) ¡Le dije que subiera! ¡Le dije que parara!'],
         'heal': ['Bebe. Aquí el agua no se acaba nunca.', '¿Tienes sed? Yo tengo todo el lago.'],
         'ola': ['El lago le da de beber a la ciudad.', 'Toma. Toma agua.'],
         'remolino': ['Abajo. Abajo se está en calma.', 'Ven a ver el fondo.'],
         'agarre': ['Shhh. Aguanta la respiración.', 'Sé nadar. ¿Y tú?'],
         'llamada': ['Gente de Aguaclara, cantad. Cantadle al lago.', 'Arriba, los míos. Está aquí la Guardia.',
                     'No os vayáis de la ciudad. Nunca os vayáis.'],
         'marea': ['Sube.', 'Sube... sube...'],
         'kill': ['Uno más para la ciudad. Aquí nadie se va.', 'Ya está. Ya no tienes que respirar.'],
         'die': ['El agua... ya no me hace caso...', 'Decidle a la gente... que ya pueden... salir...']})

# III-b: Zahir, el Jinete del Simún (HISTORIA.md 2.7). El mejor guía de caravanas del desierto. Llevaba doce niños para la
# escuela de gladiadores del Patrono y un cofre del Gremio con un Resquicio; uno de los niños era Hamid, su hijo. Rompió la
# jaula, lo mandó correr a los huesos del Costillar y abrió el cofre para que el viento parase a los demás. Los paró a todos
# y no ha parado. Busca la cara de un niño de catorce años en cada uno que pasa (server_zahir.py).
DEFS['zahir'] = dict(
    n='Zahir, el Jinete del Simún', t='El que mira las caras', hp=5000, dmg=55, spd=205, r=28, scale=1.5,
    runes=9400, p2=0.5, retreat=False,
    col=(170, 148, 112), col2=(44, 58, 104),
    say={'start': ['Para. Quiero verte la cara.', 'Nadie cruza hasta que yo lo encuentre.'],
         'p2': ['(Se baja el velo. Debajo no hay barba ni boca: hay arena, que se va con el viento.) ¡Sopla! ¡Que no pase nadie!',
                '¡Le pedí que no pasara nadie! ¡Y no pasa nadie! ¡¿Dónde está mi hijo?!'],
         'heal': ['Bebe. En el Pozo del Patrono te cobrarían por eso.', 'El agua no se bebe deprisa en el desierto.'],
         'mirar': ['Quieto. Déjame verte.', 'La cara. Enséñame la cara.', '¿Hamid?'],
         'no_eres': ['No eres tú.', 'No. Tú no silbas.', 'Tampoco.'],
         'simun': ['¡Cerrad los ojos, caravana!', '¡Agachaos! ¡Que viene!', '¡Viento!'],
         'caida': ['¡La yegua! ¡Sujetad la yegua!', 'A pie también sé el camino.', '(Escupe arena.) Treinta años sin pisar el suelo.'],
         'silba': ['(Silba tres notas.)'],
         'kill': ['No era. Que siga la caravana.', 'La arena te tapa mejor que una manta.'],
         'die': ['(Silba tres notas, y espera.) ...Ya no sopla. ¿Lo oyes, Hamid? Ya puedes mirar.']})

# los jefes que pelean en pareja: el primero manda (su arena, su alma y su cartel); el segundo aparece con él
PAIRS = {'abdon': 'senen'}
PAIR_OF = {v: k for k, v in PAIRS.items()}

# 2026-12-09 (usuario: «quitan poco, y sus patrones son simples»): el doble de daño y un 40% más de vida, combos que
# enlazan (server_jefes.j_recover) y, con rabia, un ataque propio de cada jefe que solo sale en la fase 2:
P2_MOVES = {'ulric': 'gransiega', 'gaspar': 'juicio', 'bestia': 'hambre', 'corvina': 'tormenta', 'ciervo': 'estampida',
            'lisandro': 'caceria', 'abdon': 'ahogadilla', 'senen': 'plaga',
            'osric': 'ataud', 'bastian': 'autodefe', 'ilse': 'nana', 'reina': 'marea', 'zahir': 'simun'}

DEATH_T = 3.2      # lo que dura la caída del jefe antes de darte su alma

# Presentación (la primera vez que cruzas su niebla): unas frases con la cámara en el jefe y luego su nombre con una línea
# de su historia. Al caer, su epitafio. (quién habla: None = el jefe)
LORE = {
    'ulric': dict(
        intro=[(None, 'Cuarenta cosechas llevo. Cuarenta otoños bajando a las aldeas con mis hoces y mi carro.'),
               (None, 'Antes segaba trigo, ¿sabes? En Espigal, como estos. Luego el Rey me enseñó que la gente también se siega.'),
               (None, 'Ponte donde pueda verte bien. A los Grises los siego despacio.')],
        lore='Fue segador en Espigal antes de que el Rey le diera las hoces. Desde entonces baja cada otoño a la Cosecha.',
        epitaph='Ulric segó cuarenta cosechas. En Espigal nadie recuerda ya su apellido, solo el ruido de su carro.'),
    'gaspar': dict(
        intro=[(None, 'Te he buscado por media isla, y resulta que vienes tú a mi puerta. El Rey estará contento.'),
               (None, 'Me llaman el Heraldo Cojo. Esta pierna me la rompió un caballero como tú... el día que ardió Valdris.'),
               (None, 'No sabes quién eres, ¿verdad? Yo sí. Por eso no puedo dejarte pasar.')],
        lore='Comandante de la Guardia Gris. Sabe la verdad que la tropa ignora, y por qué el Rey quiere tu cabeza.',
        epitaph='Sir Gaspar se retira herido, envuelto en la luz que el Rey le prestó. No ha muerto: te esperará en Solmeria.'),
    'bestia': dict(
        intro=[(None, '...¿Benita? No. Tú no hueles a harina. Hueles a hierro. Como ellos.'),
               (None, 'Venía en el trigo, ¿sabes? En los sacos de la Cosecha de Espigal. Una piedrecita roja, caliente, entre el grano.'),
               (None, 'Me la tragué con la harina. Desde entonces tengo hambre. ¡Vete antes de que me acuerde de que tengo hambre!')],
        lore='Ruperto molía el trigo de Brezal desde los doce años. El Resquicio del pozo de Espigal le llegó en un saco de la Cosecha.',
        epitaph='Al caer, la Bestia vuelve a ser Ruperto: pequeño, calvo, cubierto de harina. Benita lo enterrará junto al molino.'),
    'lisandro': dict(
        intro=[(None, '(En el centro del foso, encadenado a un poste, un hombre enorme a cuatro patas. Lleva un collar de oro '
                      'con el sello del Rey, y la cara le ha crecido hacia delante, como la de un lobo.)'),
               (None, 'Hambre... hambre. ¿Traes niños? ¿La señora de los cuervos manda niños?'),
               (None, 'No... tú no eres de comer. Hueles... hueles a casa. ¿Por qué hueles a casa? ¡¿POR QUÉ HUELES A CASA?!')],
        lore='El perro de caza del Rey, encadenado en la Perrera Real desde hace mil años. Come lo que le manda el Castillo Gris.',
        epitaph='Al caer, Lisandro se hace pequeño: un muchacho flaco con un collar de oro demasiado grande. Algo sale de su '
                'pecho, una luz que no se queda en el suelo: busca tu mano. Entra en ti como quien vuelve a casa. No te '
                'pudre. Te enciende.'),
    'ciervo': dict(
        intro=[],
        lore='El guardián que los Primeros dejaron en la linde del Bosque Umbrío. Desde que el Rey levantó la Perrera, sus '
             'cazadores le han matado la manada.',
        epitaph='El Ciervo de Musgo se arrodilla y el musgo lo cubre del todo. En la cornamenta llevaba un trozo de cadena con '
                'el sello del Rey: la cadena de un perro muy grande. No distinguía a un desertor de un cazador del Rey; '
                'llevabas el gris de la Guardia.'),
    'abdon': dict(
        intro=[(None, '(Un hombre enorme amarra una barca blanca al embarcadero. Lleva un garfio de barquero tan largo como '
                      'él, y un delantal de cuero manchado de algo que no es barro.)'),
               ('Senén Sanguijuela', '¿Visita, hermano? Mira qué venas. Gordas como anguilas. Las niñas van a comer bien esta semana.'),
               (None, 'La Catedral paga por los que cantan. Por los que no cantan paga Senén, a peso. Tú no tienes cara '
                      'de cantar.')],
        lore='Gemelos de los Palafitos. Crían sanguijuelas en tinajas y reman las barcas blancas de la Catedral: le llevan '
             'los niños que cantan y le venden lo demás como «sangre de santo».',
        epitaph='Los Hermanos Sanguijuela caen en las tablas del embarcadero, juntos, como cayeron juntos al mundo. En las '
                'tinajas, las sanguijuelas siguen gordas y rojas, y todavía no saben que ya no las va a alimentar nadie.'),
    'osric': dict(
        intro=[(None, '(Un hombre enorme cava sin parar una fosa pequeña. A la espalda lleva un ataúd de niño, atado con '
                      'una cadena.)'),
               (None, 'Cuatrocientos doce. Cuatrocientos doce agujeros pequeños, y todos los he cavado yo.'),
               (None, 'La Catedral me los baja de noche, envueltos en sábanas blancas. Santos, dicen. Los santos pesan muy '
                      'poco.'),
               (None, 'Nadie pasa a contar las fosas. Nadie. Tú no vas a ser el primero.')],
        lore='Sepulturero de la Catedral de la Llama Velada. Entierra de noche, sin nombre, lo que la Catedral baja envuelto '
             'en sábanas blancas, y guarda la llave de la verja para que nadie cuente las fosas.',
        epitaph='Osric se sienta en el borde de una fosa a medio cavar y deja la pala a un lado. En el cinto lleva la llave de '
                'la verja. El ataúd de la espalda no tiene huesos: está lleno de cintas, cientos, de las que traían atadas a '
                'la muñeca. No sabía cómo se llamaban, así que guardaba las cintas.'),
    'bastian': dict(
        intro=[(None, '(Un monje enorme, con capucha roja, reza de rodillas ante la reja del presbiterio. A su lado, en el '
                      'suelo, un mangual y una antorcha encendida.)'),
               (None, '¿Vienes a cantar? No. Los que vienen a cantar suben de noche, por las Puertas, y no traen espada.'),
               (None, 'Detrás de esa reja está la Madre. Cuida de los niños como nadie los cuidó nunca: quietos, calientes, '
                      'a salvo. Ninguno vuelve a tener hambre.'),
               (None, 'Yo guardo su casa. Le subo la cera y arranco la mala hierba. Y tú eres mala hierba.')],
        lore='Inquisidor de la Iglesia de la Llama Velada y guardián de la Catedral. Le lleva a la Madre Ilse los niños que '
             'cantan y quema a quien pregunta por ellos. Tapió al Hermano Ezequiel en la Cripta de los Cantores.',
        epitaph='El Hermano Bastian cae de rodillas ante la reja del presbiterio, de cara a la Santa, como rezaba. Del cinto '
                'le cuelga la llave de la sacristía. En la mano aprieta una cinta de niño, azul y gastada de tanto tocarla: '
                'la de su hermano pequeño, que subió a cantar hace treinta años.'),
    'ilse': dict(
        intro=[(None, '(De rodillas ante el altar, de espaldas, reza una mujer enorme. Es de cera, amarilla y lisa como un '
                      'cirio, y lleva en la cabeza una corona de velas encendidas. Alrededor, los niños de cera cantan sin '
                      'abrir la boca.)'),
               (None, 'Shhh. Despacio, que se despiertan. Me ha costado tanto que se duerman...'),
               (None, 'Aquí nadie tiene frío. Nadie tiene hambre. Nadie se va nunca, ni se lo llevan los soldados por la '
                      'noche.'),
               (None, '...Tú hueles a humo. A aquella noche, la roja. Ven con la Madre, mi niño: hay sitio en el coro para '
                      'uno más.')],
        lore='La Santa de la Catedral de la Llama Velada. Cuidaba de los huérfanos hasta que la Iglesia la hizo de cera y '
             'de velas que nunca se apagan. Ahora «protege» a los niños sellándolos en cera.',
        epitaph='La cera se derrite a chorros y se lleva la corona de velas. Debajo queda una mujer pequeña y flaca, con las '
                'manos llenas de quemaduras viejas de cambiar velas. Te mira como se mira a un niño que vuelve tarde a '
                'casa. Algo sale de su pecho, una luz caliente, y busca tu mano. En el coro, los niños de cera dejan de '
                'cantar, y a alguno se le agrieta la cera, como un cascarón.'),
    'zahir': dict(
        intro=[(None, '(En medio de la tormenta, un hombre a caballo da vueltas, despacio. Lleva la cara tapada con un velo '
                      'añil, y en la lanza, atado, un cordón rojo de niño.)'),
               (None, 'Alto la caravana. Uno por uno. Que os vea la cara.'),
               (None, 'Tiene catorce años. Silba. Le dije que corriera a los huesos y que no mirase.'),
               (None, 'Tú tampoco. Nunca es ninguno. Pues de aquí no pasa nadie.')],
        lore='El mejor guía de caravanas del desierto. Abrió un cofre que no era suyo para que el viento parase a los que se '
             'llevaban a su hijo. Desde entonces es el viento el que guía.',
        epitaph='Zahir cae de rodillas, de cara al norte, hacia el Costillar, y el viento se para por primera vez en treinta '
                'y cuatro años. La yegua se acerca y le empuja el hombro con el hocico. Lo que queda de él es arena, y se va '
                'posando, muy despacio, sin que nadie la empuje. En la mano tenía medio silbato de caña.'),
    'reina': dict(
        intro=[(None, '(En el trono, el agua no se mueve. Luego se mueve. Se levanta del asiento una mujer enorme, gris y '
                      'blanda como lo que lleva mucho tiempo en el agua, con una corona de olas de plata negra y el pelo '
                      'suelto, que flota a su alrededor como si siguiera debajo del lago. En la mano lleva un cántaro.)'),
               (None, '¿Han llegado ya a la Puerta? Les he oído cantar en la Calzada. Traen un tronco.'),
               (None, 'Me piden lo que cayó en el lago. Dicen que es del Rey. El lago no es del Rey: es de los que le cantan.'),
               (None, 'Me lo he tragado, ¿sabes? Está aquí, caliente. Ahora tendrán que sacármelo a mí. Y el agua... el agua '
                      'me obedece. Mira.')],
        lore='Nerea, reina de Aguaclara, la ciudad del lago. Se tragó el Resquicio que cayó en su lago para que el Rey no se '
             'lo sacara a su gente, y le mandó al agua que subiera. El agua obedeció y no paró.',
        epitaph='La Reina Ahogada se sienta en el agua, despacio, como quien se sienta en un banco. Debajo de lo gris queda '
                'una mujer joven, la de la estatua de la Plaza, con el pelo mojado pegado a la cara. Respira una vez, larga, '
                'y el agua del salón respira con ella y baja. Por toda la ciudad baja la marea, y esta vez no vuelve a subir. '
                'Del pecho le sale algo que late, caliente, y busca tu mano.'),
    'corvina': dict(
        intro=[(None, 'Así que tú eres el desertor. Mis cuervos te han seguido desde Espigal. Te imaginaba más alto.'),
               (None, 'Esos dos niños iban a la Perrera Real. El perro del Rey tiene hambre, y el Rey no deja que pase hambre.'),
               (None, '¿Sabes lo que es ese perro? Claro que no. Nadie sabe nada de lo que importa. Ven, te lo enseño a picotazos.')],
        lore='Castellana del Castillo Gris. Cría los cuervos que llevan los mensajes del Rey y escoge qué niños de la Cosecha van a la Perrera Real.',
        epitaph='Lady Corvina se deshace en plumas negras. Los cuervos del Castillo Gris vuelan hacia el noroeste, al Bosque Umbrío: '
                'alguien tendrá que decirle al perro del Rey que hoy no cena.'),
}


def line_time(text):
    return 2.4 + len(text) * 0.045


# Cinemática solo para siete (2026-12-10, usuario: muy trabajadas, con cámara, animación, luz y música): Ulric (prólogo),
# Gaspar, Madre Ilse, Ramiro (final del torneo), Sibila (se revela un Velo), Remedios y David Pons Thomas. Los demás
# entran sin escena: la primera vez dicen sus frases de presentación mientras pelean (first_lines), y el Ciervo, nada.
CINE = ('ulric', 'gaspar', 'ilse', 'ramiro', 'sibila', 'remedios', 'david')
# lo propio de cada cinemática: su música (musica.py) y el color del cartel con su nombre (tinte, anillo)
CINE_MUS = {'gaspar': 'heraldo', 'ilse': 'santa'}
CINE_CARD = {'gaspar': ((40, 28, 0), (255, 236, 170)), 'ilse': ((44, 26, 6), (255, 214, 150))}

# Escenas de presentación (2026-12-09, usuario: «si los jefes hablan, que sea animación larga, no pantalla de cine y
# punto»): la primera vez, el jefe hace cosas mientras habla y la cámara se mueve; se salta con [E]. Cada plano:
#   say: qué frase de LORE[jefe]['intro'] se dice (el plano dura lo que la frase) · t: duración si no se dice nada
#   cam: (a quién mira: 'boss', 'arena', 'player' o 'mid' (entre los dos), zoom[, zoom al acabar el plano])
#   off: desplazamiento de la cámara (off2: adónde llega al acabar el plano) · grade: color que tiñe el plano (r, g, b, a)
#   rep: efectos que se repiten durante el plano [(nombre, cada cuántos segundos)]
#   at: dónde aparece el jefe al empezar el plano · you: dónde te pone a ti (para que quepáis los dos en el plano) · walk: adónde anda durante el plano (píxeles desde el centro)
#   face: 'player', 'away' o un ángulo · pose: la pose que hace · fx: efectos del cliente (client_jefes.jf_scene_fx)
SCENES = {
    'ulric': [
        dict(t=2.6, cam=('boss', 1.35), at=(0, -150), face=-1.57, pose='reap_w', fx=['afilar']),
        dict(say=0, cam=('boss', 1.3), walk=(0, -90), face='player', pose='walk'),
        dict(t=1.8, cam=('boss', 1.5), pose='reap_s', fx=['giro']),
        dict(say=1, cam=('mid', 1.2), walk=(0, -40), face='player', pose='walk'),
        dict(say=2, cam=('boss', 1.45), pose='taunt', fx=['risa']),
    ],
    # Gaspar (2026-12-10, pulida): espera de espaldas, arrodillado ante la Puerta del Castillo Gris, mientras dobla la
    # campana; se levanta, te habla, y viene cojeando con las brasas de Valdris en el aire (lo que recuerda); un plano de
    # ti; levanta el martillo y le baja la luz que el Rey le prestó. Música propia (musica.mus_heraldo).
    'gaspar': [
        dict(t=3.6, cam=('arena', 0.95, 1.15), off=(0, -330), off2=(0, -150), at=(0, -130), you=(0, 190), face=-1.57,
             pose='kneel', fx=['campana'], grade=(20, 24, 40, 60)),
        dict(t=1.2, cam=('boss', 1.3, 1.35), face='player', pose='rise', fx=['polvo']),
        dict(say=0, cam=('boss', 1.35, 1.55), face='player', pose='idle'),
        dict(say=1, cam=('mid', 1.05, 1.2), walk=(0, 10), face='player', pose='walk', fx=['brasas'],
             rep=[('cojo', 0.6), ('brasas', 0.25)], grade=(90, 30, 0, 50)),
        dict(t=1.8, cam=('player', 1.55, 1.65), face='player', pose='idle'),
        dict(say=2, cam=('mid', 1.2, 1.3), face='player', pose='over_h'),
        dict(t=2.8, cam=('boss', 1.45, 1.8), pose='gold_w', fx=['luz', 'destello', 'campana'], rep=[('chispas', 0.15)],
             grade=(70, 50, 0, 40)),
    ],
    # Madre Ilse (II-e3): reza de espaldas, de rodillas ante el altar, entre las velas y el coro de cera que canta solo;
    # se levanta (se le caen escamas de cera), te habla y viene despacio, goteando; un plano de ti, con el rojo de la
    # Noche Roja (te huele a aquella noche); abre los brazos y todas las velas del presbiterio se avivan a la vez.
    # Música propia (musica.mus_santa: el órgano de la Catedral y una nana de niños).
    'ilse': [
        dict(t=4.0, cam=('arena', 0.95, 1.12), off=(0, -300), off2=(0, -200), at=(0, -330), you=(0, 210), face=-1.57,
             pose='kneel', fx=['canto'], rep=[('velas', 0.22)], grade=(60, 36, 6, 70)),
        dict(say=0, cam=('boss', 1.2, 1.32), face=-1.57, pose='kneel', rep=[('velas', 0.3), ('goteo', 0.5)],
             grade=(60, 36, 6, 60)),
        dict(t=1.8, cam=('boss', 1.32, 1.4), face='player', pose='rise', fx=['escamas'], rep=[('goteo', 0.25)]),
        dict(say=1, cam=('boss', 1.45, 1.6), face='player', pose='idle', rep=[('goteo', 0.4)]),
        dict(say=2, cam=('mid', 1.05, 1.15), walk=(0, -150), face='player', pose='walk',
             rep=[('pasos', 0.85), ('goteo', 0.35)], grade=(40, 26, 6, 40)),
        dict(t=1.9, cam=('player', 1.6, 1.72), face='player', pose='idle', fx=['latido'], rep=[('humo', 0.2)],
             grade=(110, 20, 10, 60)),
        dict(say=3, cam=('boss', 1.35, 1.5), face='player', pose='summon', rep=[('goteo', 0.3)]),
        dict(t=2.8, cam=('boss', 1.5, 1.85), pose='gold_w', fx=['llamarada', 'destello', 'canto'],
             rep=[('chispas_cera', 0.12)], grade=(120, 70, 10, 50)),
    ],
}


def scene(kind, lines=True):
    """Los planos de la presentación con su duración (sin frases si lines=False: en el prólogo, Ulric ya ha hablado)."""
    intro = LORE.get(kind, {}).get('intro', ())
    out = []
    for bt in SCENES.get(kind, ()):
        if 'say' in bt and not lines:
            continue
        d = dict(bt)
        if 'say' in d:
            d['who'], d['text'] = intro[d['say']]
            d['t'] = line_time(d['text'])
        out.append(d)
    return out


def first_lines(kind):
    """Lo que dice la primera vez un jefe sin cinemática, mientras pelea: sus frases de presentación sin las acotaciones
    (las que van entre paréntesis), cada una con quién la dice (el jefe o, en pareja, el otro: «Senén Sanguijuela»)."""
    if kind in CINE:
        return []
    out = []
    for who, text in LORE.get(kind, {}).get('intro', ()):
        if text.startswith('('):
            continue
        k = kind if who is None else next((d for d, v in DEFS.items() if v['n'].startswith(who)), kind)
        out.append((k, text))
    return out


def intro_time(kind, lines=True):
    """Lo que dura la presentación: los planos de la escena y el nombre (4,4 s)."""
    return sum(b['t'] for b in scene(kind, lines)) + 4.4

def arena_of(boss):
    for k, a in ARENAS.items():
        if a['boss'] == boss:
            return k
    return None
