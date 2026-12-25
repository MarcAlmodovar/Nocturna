# -*- coding: utf-8 -*-
"""Modo historia: las cancelas del mapa que se abren con la historia (mundo lineal, paso 2, 2026-12-10).

Como en Dark Souls 3, las zonas se abren en orden: los pasos estrechos entre zonas (zonas.PASSES) tienen una cancela
que corta el paso de risco a risco hasta que la historia la abre. Datos aquí; servidor en server_atajos.py, cliente en
client_atajos.py. Se aplican como la capa 'atajos' del mapa (BigMap.set_over), igual que las puertas del Castillo Gris.

Cada cancela es una fila (row=(y, x del centro)) o una columna (col=(x, y del centro)) de casillas: desde el centro hacia
los dos lados, todas las que se pisan hasta salir de la zona (dentro del paso puede haber escalones con su risco).
Cerrada, llevan la pieza `decor` (sólida). Se abre con [E] si se cumple `need` (misiones.py: 'a2>=etapa', 'jd:jefe');
si no, se lee `look`. Abierta queda abierta (se guarda).

Los atajos de un solo lado (puertas que solo se abren desde dentro y te devuelven a la gracia de antes): los del Castillo
Gris (castillo.py: la poterna desde el Patio de los Carros, la reja de los calabozos) y, desde el paso 2 del mapa nuevo,
las cancelas con `side` ('n', 's', 'e', 'o': el lado desde el que se abren) en las sendas de zonas.LINKS; desde el otro
lado solo se leen (`back`). Los de la Catedral y la Ciudad hundida irán con su parte del Acto II.
"""
from data import D_BARS, D_FENCE_H, D_PORTCULLIS, D_STAKE, D_STORM, SOLID_TILES, TILE

GATES = {
    # El Paso del Espinazo, entre el Bosque Umbrío y la Ciénaga. La Iglesia de la Llama Velada lo cerró con una cancela
    # de hierro para que nadie de la Ciénaga suba a contar lo de las barcas blancas. El Hermano Odo tenía llave (era
    # maestro del coro): por aquí huyó con Garza. Te la da cuando le dices que irás a los Palafitos (Acto II).
    'espinazo': dict(
        name='Cancela del Espinazo', row=(2080, 1015), decor=D_BARS, need='a2>=palafitos',
        look=('La cancela del Espinazo', 'Hierro nuevo entre dos riscos viejos, con la llama roja de la Iglesia en el '
              'candado. Al otro lado, el desfiladero baja hacia un olor a agua quieta. En la piedra alguien ha rayado: '
              '«LOS QUE CANTAN NO VUELVEN».'),
        opened='Abres la cancela con la llave del Hermano Odo: el Paso del Espinazo baja hacia la Ciénaga'),
    # Las Puertas de la Necrópolis: la verja del cementerio de la Catedral, entre los riscos del paso. Osric, el
    # Sepulturero Mayor, guarda la llave y la explanada de delante (Acto II, II-d: hasta entonces no se abre).
    'necropolis': dict(
        name='Puertas de la Necrópolis', col=(2504, 900), decor=D_PORTCULLIS, need='jd:osric',
        look=('Las Puertas de la Necrópolis', 'Una verja de hierro negro, más alta que tres hombres, cerrada con una '
              'cadena gruesa como un brazo. Al otro lado se oye cavar, sin parar. Solo el Sepulturero tiene la llave.'),
        opened='La verja de la Necrópolis se abre con la llave del Sepulturero'),
    # ---- paso 2 del mapa nuevo (Limhaven y el Umbrío): los atajos, sendas estrechas (zonas.LINKS) con una cancela que
    # solo se abre desde un lado (side), como las puertas de Dark Souls que te devuelven a la hoguera de antes.
    # La Trocha de los Lobos: los hermanos Garra la cerraron con estacas junto al bosque para que la manada no tuviera
    # por dónde volver al Umbrío y cazarla en la granja quemada. Desde el bosque se arrancan; desde la granja, no.
    'trocha_lobos': dict(
        name='Estacas de los Garra', row=(3840, 1839), decor=D_STAKE, side='n', what='las estacas',
        look=('Las estacas de los Garra', 'Estacas afiladas clavadas en la trocha, atadas con cuerda de cazador y con '
              'mechones de lobo enganchados. Del lado del bosque se pueden arrancar.'),
        back=('Las estacas de los Garra', 'La trocha de los lobos sube hacia el bosque, pero alguien la ha cerrado con '
              'estacas clavadas desde el otro lado. Entre las puntas hay pelo gris y sangre seca.'),
        opened='Arrancas las estacas: la Trocha de los Lobos baja a la Granja de los Olmedo'),
    # La Senda de las Raíces: los Descendientes bajaban por la Hondonada a rezar en las Ruinas de los Primeros. Cuando los
    # monteros del Rey empezaron a cazarlos, la cerraron con una valla de su lado, junto al Árbol Hueco.
    'senda_raices': dict(
        name='Valla de los Descendientes', row=(2520, 1159), decor=D_FENCE_H, side='n', what='la valla',
        look=('La valla de los Descendientes', 'Una valla de ramas trenzadas con letras de los Primeros pintadas en '
              'blanco. Abajo, la senda se mete en la Hondonada, entre raíces, hacia las Ruinas.'),
        back=('La valla de los Descendientes', 'La senda sube entre raíces y acaba en una valla de ramas trenzadas, '
              'atada desde el otro lado. Tiene pintadas letras de los Primeros: Mirla sabría leerlas.'),
        opened='Desatas la valla: la Senda de las Raíces baja por la Hondonada hasta las Ruinas de los Primeros'),
    # El Camino del Coro (paso 3): el coro de la Catedral bajaba por aquí en procesión a enterrar a sus maestros en la
    # Cripta de los Cantores. El Hermano Bastian lo cerró con una reja por arriba cuando tapió a Ezequiel en su nicho.
    'coro': dict(
        name='Reja del Coro', row=(880, 3550), decor=D_BARS, side='n', what='la reja',
        look=('La reja del Coro', 'Una reja nueva, cerrada con un pasador por este lado. Abajo, el camino del coro baja '
              'entre los panteones hasta la Cripta de los Cantores. En los barrotes hay cera seca, como si alguien se '
              'hubiera agarrado a ellos con las manos llenas de cera.'),
        back=('La reja del Coro', 'El camino de la procesión sube hacia la Catedral y acaba en una reja con el pasador '
              'echado por el otro lado. Desde aquí se oye el órgano.'),
        opened='Corres el pasador: el Camino del Coro baja a la Cripta de los Cantores'),
    # ---- mapa nuevo (2026-12-11, MAPA_NUEVO.md): las cancelas de la mitad este del anillo. Sus actos aún no están
    # hechos: se abren con el jefe que cierra cada tramo (need) cuando exista.
    # Por detrás de la Catedral: la puerta de los peregrinos que bajan al desierto con el oro de la Iglesia.
    'peregrinos': dict(
        name='Puerta de los Peregrinos', col=(3960, 795), decor=D_PORTCULLIS, need='jd:ilse',
        look=('La Puerta de los Peregrinos', 'Un rastrillo con la llama roja de la Iglesia. Por debajo se cuela un aire '
              'caliente que huele a arena. En el suelo, roderas de carros cargados: el camino baja al este.'),
        opened='El rastrillo de los Peregrinos sube: el camino baja hacia el desierto'),
    # La Garganta del Simún: la tormenta que abrió Zahir. No se abre a mano: se para cuando él cae (server_zahir.zh_open).
    'simun': dict(
        name='El muro del Simún', row=(1093, 4639), decor=D_STORM, need='jd:zahir', what='la tormenta',
        look=('El muro del Simún', 'Un muro de arena que sube hasta donde alcanza la vista y gira sin avanzar. Metes la mano '
              'y el viento te la devuelve. Dentro se oye silbar a alguien: tres notas, y luego espera.'),
        opened='El viento se para. Al fondo se ve la muralla de Arena Eterna'),
    # Las Lomas de Ceniza: la cadena que cierra el paso de las caravanas del Coliseo a la Fragua.
    'caravanas': dict(
        name='Cadena de las Caravanas', row=(1960, 4890), decor=D_BARS, need='jd:ramiro',
        look=('La cadena de las caravanas', 'Una cadena al rojo vivo cruza el paso de risco a risco, con el sello del '
              'Coliseo. Solo pasan las caravanas del Campeón.'),
        opened='La cadena de las caravanas cae: el paso baja hacia la Fragua'),
    # La subida de los carros de hierro: por aquí suben a las Cumbres las cadenas que forja Bruna.
    'carros': dict(
        name='Portón de los Carros', row=(3170, 5145), decor=D_PORTCULLIS, need='jd:bruna',
        look=('El portón de los carros', 'Un portón de hierro negro con marcas de cadenas arrastradas. Arriba, en la '
              'nieve, se ve humo de la Ciudadela.'),
        opened='El portón de los carros se abre: la subida lleva a las Cumbres'),
    # La falda de las Cumbres: la verja de la Guardia Gris que baja al Bosque Cristalino.
    'falda': dict(
        name='Verja de la Falda', col=(5040, 4410), decor=D_BARS, need='jd:halvard',
        look=('La verja de la falda', 'Una verja de la Guardia Gris con escarcha en los barrotes. Abajo, entre los '
              'árboles, brilla algo como cristal.'),
        opened='La verja de la falda se abre: la senda baja al Bosque Cristalino'),
    # La Senda del Alba, de la Torre de las Mil Lentes a la Puerta de Solmeria: se cierra desde el lado de la Torre.
    'alba': dict(
        name='Cancela del Alba', row=(3840, 3390), decor=D_BARS, need='jd:elias',
        look=('La cancela del Alba', 'Una cancela de bronce, cerrada por el otro lado. En ella hay grabado un ojo con '
              'muchas pupilas: el sello de la Torre de las Mil Lentes.'),
        opened='La cancela del Alba se abre: la senda sube hacia la Puerta de Solmeria'),
    # La Puerta de Solmeria: la ves cerrada desde el Acto I; Elías sabe cómo se abre (Acto V).
    'puerta_sol': dict(
        name='Puerta de Solmeria', row=(3440, 3074), decor=D_PORTCULLIS, need='jd:elias',
        look=('La Puerta de Solmeria', 'Un rastrillo de oro viejo, tan alto que no se le ve el final. Arriba, en la '
              'meseta, la Ciudad Dorada brilla aunque sea de noche. No hay cerradura por este lado.'),
        opened='La Puerta de Solmeria se abre. Arriba espera la Ciudad Dorada'),
}

_cells = {}


def tiles(k):
    """Casillas (x, y) de la cancela k: la fila o la columna de su centro, hasta el risco por los dos lados."""
    if k in _cells:
        return _cells[k]
    import mundo
    N = mundo.GCH

    def t(x, y):
        return mundo.gen_chunk(x // N, y // N)[0][(y % N) * N + x % N]

    g = GATES[k]
    out = []
    if 'row' in g:
        y, xc = g['row']
        pts = [(xc, y)] + [(xc + s * i, y) for s in (-1, 1) for i in range(1, 80)]
    else:
        x, yc = g['col']
        pts = [(x, yc)] + [(x, yc + s * i) for s in (-1, 1) for i in range(1, 80)]
    side = {}
    for (x, y) in pts:
        s = (x - g['row'][1]) if 'row' in g else (y - g['col'][1])
        s = (s > 0) - (s < 0)
        if side.get(s):
            continue                      # ya se ha llegado al muro de la zona por este lado
        if mundo.zone_d(x, y) < -0.5:
            side[s] = True                # fuera de la zona: el risco del borde (dentro puede haber escalones)
            continue
        if t(x, y) not in SOLID_TILES:
            out.append((x, y))
    _cells[k] = out
    return out


def cells(closed):
    """La capa 'atajos' de BigMap.over: las cancelas cerradas, con su pieza sobre la casilla de debajo."""
    import mundo
    N = mundo.GCH
    out = {}
    for k in closed:
        for (x, y) in tiles(k):
            out[(x, y)] = (mundo.gen_chunk(x // N, y // N)[0][(y % N) * N + x % N], GATES[k]['decor'])
    return out


def from_side(k, x, y):
    """¿Está (x, y) (píxeles) en el lado desde el que se abre la cancela? Las de un solo lado (side: 'n', 's', 'e', 'o')
    son los atajos: se abren desde dentro y desde fuera solo se ven atrancadas. Las demás, desde los dos lados."""
    sd = GATES[k].get('side')
    if not sd:
        return True
    g = GATES[k]
    if 'row' in g:
        c = (g['row'][0] + 0.5) * TILE
        return y < c if sd == 'n' else y > c
    c = (g['col'][0] + 0.5) * TILE
    return x < c if sd == 'o' else x > c


def center(k):
    ts = tiles(k)
    x, y = ts[0]
    return x * TILE + TILE // 2, y * TILE + TILE // 2


def near(x, y, r=64):
    """La cancela a menos de r píxeles de alguna de sus casillas (o None)."""
    for k, g in GATES.items():
        cx, cy = (g['row'][1], g['row'][0]) if 'row' in g else g['col']
        if abs(cx * TILE - x) > 120 * TILE or abs(cy * TILE - y) > 120 * TILE:
            continue
        for (tx, ty) in tiles(k):
            if (tx * TILE + TILE // 2 - x) ** 2 + (ty * TILE + TILE // 2 - y) ** 2 < r * r:
                return k
    return None
