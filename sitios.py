# -*- coding: utf-8 -*-
"""Los sitios pequeños del Acto I (2026-12-09, paso 5c: «el mundo se siente muy vacío»; nada genérico).

Cada sitio tiene su razón de estar en la historia, su plano (planos.py), sus enemigos si los hay (y por qué) y cosas que
se miran con [E] (LOOKS: una marca del plano → título y texto; client_sitios.py, todo del cliente). Al descubrirlo se
cuenta su historia en el cuadro de diálogo. Se añaden al final de mundo.DESIGNED_SITES (los ids de los de antes no cambian).

Leyenda propia de estos planos (además de la de planos.py):
  Y horca   c carro   V reja   & armero   J mesa   k cajas   u barril   h heno   s tablón   n banco   l farol
  A altar   o pozo    g mies   - | valla   L tronco caído   1 2 3 lo que se mira (sobre suelo, sin nada encima)
"""
from data import (T_FLOOR, D_GALLOWS, D_CART, D_BARS, D_RACK, D_TABLE, D_CRATES, D_BARREL, D_HAY, D_SIGN, D_BENCH, D_LAMP,
                  D_ALTAR, D_WELL, D_CROPS, D_FENCE_H, D_FENCE_V, D_LOG, D_GIANTTREE, D_BOAT, D_STAKE, D_JARS, D_REEDS,
                  T_BRIDGE, T_SHALLOW, T_DEEP)

PLANS = {}
LOCAL = {}
SITES = {}          # mundo.SITES: plano y enemigos
DESIGNED = []       # mundo.DESIGNED_SITES: dónde y su historia
LOOKS = {}          # sitio -> {marca: (título, texto)}
# marcas comunes a todos estos planos (casilla None = el suelo de alrededor, que pone planos.stamp)
_MARKS = {'Y': (None, D_GALLOWS), 'c': (None, D_CART), 'V': (T_FLOOR, D_BARS), '&': (None, D_RACK), 'J': (T_FLOOR, D_TABLE),
          'k': (None, D_CRATES), 'u': (None, D_BARREL), 'h': (None, D_HAY), 's': (None, D_SIGN), 'n': (T_FLOOR, D_BENCH),
          'l': (None, D_LAMP), 'A': (T_FLOOR, D_ALTAR), 'o': (None, D_WELL), 'g': (None, D_CROPS), '-': (None, D_FENCE_H),
          '|': (None, D_FENCE_V), 'L': (None, D_LOG), 'W': (None, D_GIANTTREE), '1': (None, 0), '2': (None, 0), '3': (None, 0)}


def site(k, name, plan, story, at, kinds=(), elite=0.0, looks=None, marks=None, spur=None):
    """Registra un sitio. at = (lugar o sitio, dx, dy) en casillas o (x, y) del mundo. kinds = sus enemigos (o ninguno)."""
    rows = [r for r in plan.split('\n') if r.strip()]
    wd = max(len(r) for r in rows)
    PLANS[k] = '\n'.join(r.ljust(wd) for r in rows)    # rectángulo entero: lo que no se escribe es suelo del bioma
    LOCAL[k] = dict(_MARKS, **(marks or {}))
    n = len(kinds)
    SITES[k] = dict(name=name, plan=k, w=0, pack=(n, n), kinds=list(kinds), elite=elite)
    d = dict(k=k, name=name, story=story)
    if isinstance(at[0], str):
        d['at'] = at
    else:
        d['x'], d['y'] = at
        d['abs'] = True              # ya en casillas del mundo de 6.144 (mundo no lo escala)
    if spur:
        d['spur'] = spur
    DESIGNED.append(d)
    LOOKS[k] = looks or {}


# =========================================================================================== Praderas de Limhaven
site('horca_cruce', 'La Horca del Camino', """
``  r     ,,,     r  ``
` f  x   ,,,,,   x  f `
    x  ,,,,,,,,,  x
     ,,,,,,1Y,,,,,
       ,,,,,,,,,,
  f   x  ,,,,,  x   f
`    2x   ,,,   x     `
``  r     ,,,     r  ``
""", 'Junto al camino real, la Guardia Gris colgó a los cinco de Brezal que no quisieron entregar a sus hijos en la '
     'última Cosecha. Los cuervos de la Castellana todavía vienen.',
     at=(2001, 4320), kinds=['cuervo'] * 4,
     looks={'1': ('La horca', 'Cinco sogas. Alguien de Brezal las corta cada invierno y la Guardia las vuelve a colgar cada '
                  'primavera. En la madera, a punta de cuchillo: «Tomás, Lucía, Abel, Ferrán, Ferrán».'),
            '2': ('Las tumbas', 'Cinco montones de piedras sin nombre. En uno han dejado un zueco pequeño, y en otro, una '
                  'flor de brezo que aún no se ha secado.')})

site('granja_olmedo', 'Granja quemada de los Olmedo', """
``  -------------   ``
`  |gg gg gg gg |  T `
   |g gg g  gg  |
   |  g   g  g  |  o2
   ----   ------
      ##r##.r#
  T   #..r...#   L
      #.1...C#
      ##r#..##   T
`         ,,         `
""", 'Los Olmedo escondieron a su hija de la Cosecha. La Guardia atrancó la puerta y quemó la granja. Ahora duermen aquí '
     'los lobos.',
     at=(1560, 4300), kinds=['lobo', 'lobo', 'lobo'], spur=(0, 5),
     looks={'1': ('Bajo las tablas', 'Un hueco bajo el suelo quemado, con una manta y un caballito de madera. Ahí cabía una '
                  'niña. No hay huesos: ni de ella ni de nadie.'),
            '2': ('El pozo', 'En el brocal, rayas de tiza, una por día. Cuarenta y tres. Luego, con otra letra, más pequeña: '
                  '«me voy con la señora del bosque».')})

site('campamento_garra', 'Campamento de los Garra', """
``   T       T     ``
`  t    k u   t    `
    &    ,,,    V
  s1  ,,,,F,,,, V2
    k    ,,,    V
`  t   C   h  t    `
``   T   ,,    T   ``
""", 'Los hermanos Garra cazaban lobos por la piel hasta que el Rey puso precio a tu cabeza. Ahora cazan otra cosa.',
     at=(1400, 4640), kinds=['cazarrecompensas', 'cazarrecompensas', 'cazarrecompensas_arco', 'cazarrecompensas_arco'],
     elite=1.0, spur=(0, 3),
     looks={'1': ('El tablón', 'Carteles clavados con navaja. El tuyo, con la cara mal dibujada: cien coronas. «La '
                  'Enmascarada, que manda en el Alba Rota: quinientas». «Pim, buhonero, por deudas: pregunten en el '
                  'Gremio». En el tuyo alguien ha escrito: «vivo, que paga el doble».'),
            '2': ('La jaula', 'Una jaula baja con un cuenco de agua y paja nueva. Para los que valen más vivos. La paja la '
                  'han cambiado esta semana.')})

site('atalaya_brezo', 'Atalaya del Brezo', """
``    ,,      ``
`  #########   `
   #.......#
   #.J1..&.#  u
   #.......#
   #.n...k.#
   ####.####
`  l  ,,,  l   `
``    ,,      ``
""", 'Torre de vigía de la Guardia Gris sobre el camino de Brezal. Desde aquí se cuentan los niños del pueblo para la '
     'próxima Cosecha.',
     at=(2128, 4150), kinds=['gris_soldado', 'gris_ballestero', 'gris_ballestero'], spur=(0, 4),
     looks={'1': ('El libro de guardia', '«Día 3: el desertor no ha pasado. Día 9: tampoco. Día 11: un caballo gris, sin '
                  'jinete, bebiendo en el río. Bonito animal. Día 12: el caballo otra vez. Me mira.» Más abajo, otra '
                  'lista: «Brezal: siete niños de la edad. Faltan dos años».')})

site('tumulo_primeros', 'Túmulo de los Primeros', """
``     f   P   f     ``
`   P     f f     P  `
  f    f       f    f
 P   f    1S    f   P
  f    f   C   f    f
`   P     f f     P  `
``     f   P   f     ``
""", 'Un anillo de piedras de los que vinieron antes que los reyes. Los pastores de Brezal no traen aquí las ovejas: dicen '
     'que se quedan quietas, mirando al norte.',
     at=(1180, 4560),
     looks={'1': ('La piedra alta', 'Letras de los Primeros, talladas tan hondo que el musgo no las tapa. No se parecen a '
                  'nada que conozcas y, cuando no las miras, parecen moverse. Mirla sabría leerlas.')})

site('ermita_llama', 'Ermita de la Llama Velada', """
``   f   ,,,   f  ``
`  #######.######  `
   #.....l2l....#
   #.n.n.....n.n#
   #.n.n.....n.n#
   #............#
   #l....A1S...l#
   ##############
""", 'Una ermita de camino de la Iglesia de la Llama Velada. Los peregrinos que van a Solmeria encienden aquí una vela '
     'por el Dios Manolo, que según la Iglesia murió porque quiso.',
     at=(2699, 3815), spur=(0, -4),
     looks={'1': ('El cuadro del altar', 'Un hombre hecho de luz se tumba en un altar y sonríe mientras siete figuras con '
                  'velo le abren el pecho. Debajo: «Se dio por amor». La pintura de la sonrisa es más nueva que la del resto.'),
            '2': ('El cepillo', 'El cepillo de las limosnas, con candado de la Iglesia, lleno hasta arriba. Nadie lo roba: '
                  'dicen que da mala suerte. O que la Iglesia sabe quién ha sido.')})

# =========================================================================================== Bosque Umbrío
site('cabana_monteros', 'Cabaña de los monteros', """
``  T     T     T  ``
`   #######   V V  `
    #.J1..#   V V
    #..h..#   ,,,
    #&...k#  ,,,,
    ###.###  ,,2
`      ,,,,,,,     `
``  T    ,,     T  ``
""", 'Donde los monteros de la Perrera Real descansan entre cacería y cacería. Los sabuesos duermen fuera, en jaulas.',
     at=(1549, 3121), kinds=['sabueso_rey', 'sabueso_rey', 'gris_ballestero'], spur=(0, 4),
     looks={'1': ('El libro de piezas', '«Ciervos: 14. Jabalíes: 6. Lobos: 9. Desertores: 1 (devuelto al Castillo; la oreja, '
                  'para el señor Lisandro).» La línea siguiente está en blanco. Al margen, tu descripción, con buena letra.'),
            '2': ('Los collares', 'Collares de perro colgados de un clavo, con su chapa: «Fiel», «Hambre», «Rey». Uno no tiene '
                  'nombre: en la Perrera, los perros no tienen nombre hasta que cazan a alguien.')})

site('arbol_hueco', 'El Árbol Hueco', """
``   T    T   T    T   ``
`  T    L   W   L    T `
     L   b  ,,,  b   L
   L   1  ,,,,,,,   b  L
     L   ,,,,C,,,,   L
`  T   L  ,,,,,,,  L   T `
``   T     L ,,, L     T ``
``          ,,,          ``
""", 'Un roble tan viejo que se ha abierto por abajo: entre sus raíces cabe una casa. Los Descendientes enseñaban aquí a sus '
     'hijos las letras de los Primeros. Luego llegaron las arañas.',
     at=(1113, 2424), kinds=['arana', 'arana', 'arana'], spur=(0, 4),
     looks={'1': ('Nombres en las raíces', 'Nombres tallados en las raíces, a la altura de un niño: «Junco», «Mirla», «Tilo», '
                  '«Ébano». Debajo de cada uno, la misma palabra en la letra de los Primeros, una y otra vez, cada vez '
                  'mejor hecha.')})

site('altar_raices', 'Altar de las Raíces', """
``  T    r   r    T  ``
`    P  L     L  P   `
   r   m  ,,,  m   r
     P   ,1A,,   P
   m   r  ,,,  r   m
`    P  m     m  P   `
``  T    r   r    T  ``
""", 'Las raíces del Umbrío se están comiendo un altar de los Primeros. Lo que crece encima no quiere que lo veas.',
     at=(1238, 3235), kinds=['enredadera', 'enredadera', 'hongo', 'hongo'],
     looks={'1': ('El altar partido', 'Las raíces lo han partido en dos. En la mitad que queda, tallado: un hombre tumbado '
                  'y siete figuras con velo alrededor. La misma escena que en la ermita del camino. Aquí el hombre no '
                  'sonríe: grita.')})

site('carro_volcado', 'El Carro Volcado', """
``   T     ,,     T   ``
`  b    ,,,,,,,    b  `
     ,,,,,,,,,,,,
  L  ,,,,,1c,,,,,  b
     ,,,,,,,,,,,,
`  T    ,,,,,,,    L  `
``    T    ,,    T    ``
""", 'Hace años, un carro de la Cosecha no llegó al Castillo Gris. La Guardia dijo que fueron los lobos. Los lobos siguen '
     'aquí.',
     at=(1907, 3738), kinds=['lobo', 'lobo', 'lobo'],
     looks={'1': ('El carro de la Cosecha', 'Volcado y comido por el musgo. La jaula está abierta, y la cerradura está '
                  'forzada desde dentro. En los barrotes hay marcas de dientes pequeños. No de lobo.')})


# =========================================================================================== Acto II: la Ciénaga
# II-b (2026-12-10): el embarcadero de los Hermanos Sanguijuela, junto al Camino de la Ciénaga, entre los Palafitos y la
# Ciudad hundida. Una plataforma de tablas sobre estacas, rodeada de agua honda: se entra por la pasarela del norte, y
# la pelea (jefes.ARENAS['embarcadero']) se cierra ahí. Leyenda propia: = tablas   Q barca blanca   I estaca
# Z tinaja de sanguijuelas (no j: es el faro de client_casas)   ^ juncos   (V jaula, & garfios, l farol, k cajas, u barril, sobre las tablas)
_TABLAS = {'Q': (T_DEEP, D_BOAT), 'I': (T_SHALLOW, D_STAKE), 'Z': (T_BRIDGE, D_JARS), '^': (None, D_REEDS),
           'V': (T_BRIDGE, D_BARS), '&': (T_BRIDGE, D_RACK), 'l': (T_BRIDGE, D_LAMP), 'k': (T_BRIDGE, D_CRATES),
           'u': (T_BRIDGE, D_BARREL), '1': (T_BRIDGE, 0), '2': (T_BRIDGE, 0), '3': (T_BRIDGE, 0)}

site('embarcadero', 'El Embarcadero de los Sanguijuela', """
 ^T^  ^ ^ ^^  ^^ ,,  ^  ^^  ^T   ^^^
     T  ^      ^ ,, ^             ^ 
      ^ ^^^T^^  ^,,   ^ T  ^^^^  T^ 
~~~~~~~~~~~~~~~~~==~~~~~~~~~~~~~~~~~
~~I~~~~~I~~~~I~~~==~~~~I~~~~I~~~~I~~
wwwwwwwwwwwwwwwww==wwwwwwwwwwwwwwwww
wwwwwwwl====================lwwwwwww
wwwwwww=ZZ====&==========VV==wwwwwww
wwwwwIw=Z=2==============1===wIwwwww
wwwwwww======================wwwwwww
wwwwwww======================wwwwwww
wwIwwww======================wwwwIww
wwwwwww======================wwwwwww
wwwwwIw======================wwwwwww
wwwwwww======================wIwwwww
wwwwwww======================wwwwwww
wwwwwww======================wwwwwww
wwwwwww==k=================u=wwwwwww
wwwwIwwl====3===============lwwIwwww
wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww
wwwwwwwwwwwwQwwwwwwwIwwwwwwwwwwwwwww
wwwwwwwwwwwwwwwwwwwwwwwwQwwwwwIwwwww
wwwIwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww
wwwwwwwwwwwwwwwwIwwwwwwwwwwwwwwwwwww
""", 'Una plataforma de tablas sobre la Ciénaga, al final de una pasarela. Aquí paran las barcas blancas de la Catedral '
     'cada luna nueva, y aquí viven los dos hermanos que las reman.',
     at=(1925, 1300), marks=_TABLAS, spur=(-1, -12),
     looks={'1': ('La jaula', 'Una jaula de las de llevar cerdos al mercado, con paja limpia y un cuenco de agua. En los '
                  'barrotes alguien ha atado cintas de colores, como en una feria. Dentro no hay nadie. Esta luna, no.'),
            '2': ('Las tinajas', 'Tinajas de barro llenas de agua negra. Cuando te acercas, el agua se mueve sola: '
                  'cientos de sanguijuelas gordas como dedos, que suben por las paredes hacia tu calor. En la tapa, con '
                  'tiza: «Niñas. No dar de comer después de oscurecer».'),
            '3': ('La barca blanca', 'Una barca larga, encalada hasta la quilla para que se vea de noche. En la proa, la '
                  'llama roja de la Iglesia. Bajo la lona huele a cera y a miedo.')})
