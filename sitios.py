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
                  D_HERBS, D_DEADTREE, D_RUBBLE, T_BRIDGE, T_SHALLOW, T_DEEP, T_WALL, T_ROAD)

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
    rows = plan.split('\n')
    while rows and not rows[0].strip():
        rows.pop(0)
    while rows and not rows[-1].strip():
        rows.pop()                       # (2026-12-11: las filas en blanco de en medio se quedan: son suelo despejado)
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


# =========================================================================================== Acto II, II-c: la Ciénaga
# (2026-12-11, el usuario: «continua con el II-c»: la Ciénaga llena de sitios con historia, ecos y vida, como el Acto I.)
# Leyenda propia (además de la común): ~ agua baja   w agua honda   = tablas   ^ juncos   Z tinajas   e hierbas colgadas
# D árbol muerto   R escombro   I estaca   Q barca blanca   (sobre las tablas: k cajas, u barril, l farol, n banco)
_CIENAGA = {'^': (None, D_REEDS), 'Z': (T_BRIDGE, D_JARS), 'e': (T_BRIDGE, D_HERBS), 'D': (None, D_DEADTREE),
            'R': (None, D_RUBBLE), 'I': (T_SHALLOW, D_STAKE), 'Q': (T_DEEP, D_BOAT),
            '1': (T_ROAD, 0), '2': (T_ROAD, 0), '3': (T_ROAD, 0)}      # lo que se mira, siempre en seco
_SOBRE_TABLAS = {'k': (T_BRIDGE, D_CRATES), 'u': (T_BRIDGE, D_BARREL), 'l': (T_BRIDGE, D_LAMP), 'n': (T_BRIDGE, D_BENCH),
                 '1': (T_BRIDGE, 0), '2': (T_BRIDGE, 0), '3': (T_BRIDGE, 0)}

site('islote_herejes', 'El Islote de los Herejes', """
~~~~~^~~~~~~==~~~~~~^~~~~~
~^~~~~~ ,,,,==,,,,,, ~~~^~
~~~~ ,,,t,,,,,,,,,t,,, ~~~
~~~ ,,1,,,,,,F,,,,,,2,, ~~
~~~~ ,,,k,,,,,,,,,,u,,, ~~
~~^~~~ ,,,t,,,,,,t,,, ~~^~
~~~~~~~^ ,,,,,,,,,, ~~~~~~
~~^~~~~~~~~~~~~~~~~~~~^~~~
""", 'Monjes y fieles que huyeron de la Catedral de la Llama Velada cuando oyeron cantar a la cera. Viven en los juncos, '
     'rezan contra la Santa y no se fían de nadie: para ellos, todo el que llega viene de la Iglesia.',
     at=(1364, 1723), kinds=['hereje', 'hereje', 'hereje'], marks=_CIENAGA, spur=(-1, -4),
     looks={'1': ('El sermón de la tabla', 'Una tabla clavada en un poste, escrita con carbón y letra de monje: «La Santa no '
                  'es santa. La Santa es cera. Debajo de la Catedral cantan niños que no se mueven. Yo los oí. Hermano '
                  'Teodulfo, que fue cantor.»'),
            '2': ('Los hábitos quemados', 'Un montón de hábitos de la Llama Velada, blancos con la llama roja en el pecho, '
                  'quemados a medias. Al lado, cabezas de cera de las que se ponen en los altares, aplastadas a pisotones.')})

site('campanario_arrabal', 'El Campanario del Arrabal', """
~~~~~~~~^~~~~~~~~~~~~~~~
~~R#~~~~~~~~~~~~~~#R~~~~
~~~#~~~~~#####~~~~#~~~^~
~^~~~~~~~#...#~~~~~~~~~~
~~~~~R~~~#.1.#~~~R~~~~~~
~~~~~~~~~##.##~~~~~~~~~~
~~#R~~~~~~,2,~~~~~~#~~~~
~~~#~~~~~~,,,~~~~~~#R~~~
~~~~~~~3~,,,,,~~~~~~~^~~
~~^~~~~~~~,,,~~~~~~~~~~~
""", 'Lo que queda del arrabal de la Ciudad hundida. El agua llegó hasta aquí en una sola noche; el campanario aguantó. '
     'Los que vivían alrededor siguen andando por sus calles, debajo del agua.',
     at=(2148, 872), kinds=['ahogado', 'ahogado', 'ahogado'], marks=_CIENAGA, spur=(0, 5),
     looks={'1': ('La campana', 'La campana está caída dentro del campanario, partida por la mitad. Tiene grabada una '
                  'corona sobre las olas y unas letras: «Que el agua obedezca a la Reina».'),
            '2': ('La puerta del campanario', 'En el quicio de la puerta, rayas hechas con cuchillo, una encima de otra, cada '
                  'una con una hora: «a la de vísperas», «a medianoche», «al alba». La de arriba no tiene hora.'),
            '3': ('El cimiento', 'Una piedra de los Primeros puesta de cimiento, del revés, con las letras hacia abajo. El agua '
                  'las ha lavado tanto que se leen al tacto. Mirla sabría leerlas.')})

site('arbol_zuecos', 'El Árbol de los Zuecos', """
~~~~~~~~^~~~~~~~~~~~~
~~^~~~~ ,,,,,,, ~~~~~
~~~~~ ,,,,,,,,,,, ~~~
~~~~ ,,,1,,W,,2,,, ~~
~~~~~ ,,,,,,,,,,, ~~^
~~^~~~~ ,,,,,,, ~~~~~
~~~~~~~~~~==~~~~~~~~~
~~~~~~^~~~==~~~~^~~~~
""", 'Un árbol muerto en un islote, frente a los Palafitos. Cuando las barcas blancas se llevan a un niño que canta, su '
     'madre cuelga aquí sus zuecos. Hay más zuecos que hojas tuvo nunca.',
     at=(1569, 1447), marks=_CIENAGA, spur=(0, 4),
     looks={'1': ('Los zuecos', 'Zuecos pequeños colgados de las ramas por los cordones, cientos, unos negros de años y '
                  'otros todavía con barro. En cada uno, un nombre a punta de navaja. «Garza» está y alguien lo ha tachado. '
                  '«Pardal», también, tachado con prisa.'),
            '2': ('La cinta', 'Atada a la rama más baja, una cinta de lana que alguien cambia cada año: está nueva. Tiene dos '
                  'nombres bordados, «Tilo» y «Ébano», y debajo la palabra de los Primeros que hay bajo los nombres del '
                  'Árbol Hueco: «recuerda».')})

site('choza_bruja', 'La Choza de la Bruja de los Juncos', """
~~~~~^~~~~~~~~~~^~~~
~~^~~~~~~~~~~~~~~~~~
~~~~I####.####I~~~~~
~~~~~#e.....e#~~~^~~
~~^~~#Z.1...Z#~~~~~~
~~~~~#Z...2.u#~~~~~~
~~~~I###.####I~~~~~~
~~~~~~~~==~~~~~~~~~~
~~~^~~~~==~~~~~~^~~~
""", 'La bruja de los juncos vende remedios a quien pague: a los de los Palafitos, para las fiebres; a los barqueros de la '
     'Catedral, para que los niños no lloren en la barca. Cría limos en tinajas, para las pociones.',
     at=(2060, 1063), kinds=['bruja', 'limo', 'limo'], marks=dict(_CIENAGA, **{'.': (T_BRIDGE, 0), '#': (T_WALL, 0)},
                                                                   **_SOBRE_TABLAS), spur=(0, 6),
     looks={'1': ('El recetario', 'Un cuaderno grasiento, con recetas y precios. «Para la fiebre del agua: corteza de sauce. '
                  'Dos coronas.» «Para que un niño no llore en la barca: adormidera y miel, tres gotas. La Catedral paga el '
                  'frasco a diez.» En la última hoja: «La Madre ya no quiere que duerman. Quiere que canten.»'),
            '2': ('Las tinajas', 'Tinajas tapadas con tela atada. Dentro, algo gelatinoso y verde que se encoge cuando te '
                  'acercas. En una tela, con tiza: «No abrir de noche: se salen».')})

site('garita_diezmo', 'La Garita del Diezmo de Cera', """
,,,,,,,,,,,,,,,,,,,,
 ,,,,,,,,,,,,,,,,,, 
    #####.###   s2  
    #.J1...k#   ,   
    #.n.....#  ,,,  
    #u..k...#  l    
    #########       
""", 'La Iglesia cobra aquí el diezmo de los Palafitos: ni grano ni monedas, cera. Velas, cuarenta cada luna nueva. Quien '
     'no llega, paga de otra manera. Desde que huyó el Hermano Odo, los penitentes también miran quién pasa.',
     at=(2055, 1149), kinds=['llama_penitente', 'llama_penitente', 'llama_ballestero'], spur=(1, -3),
     marks={'1': (T_FLOOR, 0), '2': (T_ROAD, 0)},
     looks={'1': ('El libro del diezmo', 'Columnas de nombres de los Palafitos y, al lado, velas. «Fidel: 40. Marisma: 40. '
                  'Casta: 37; faltan 3, se cobran en cantores.» Más abajo, la misma letra: «Casta: cobrado. La niña, a la '
                  'barca. Canta regular».'),
            '2': ('El cartel', 'Un cartel nuevo, con el sello de la Llama Velada: «Se busca al Hermano Odo, maestro del coro, '
                  'por robo de una cantora. Treinta monedas de plata a quien lo entregue vivo en la Catedral». La cantora '
                  'robada es Garza.')})


# =========================================================================================== Acto II, II-d: las Puertas
# (2026-12-11, el usuario: «sigue con el II-d»: la Necrópolis y Osric, el Sepulturero Mayor.)
site('barca_varada', 'La Barca Varada', """
~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~
~~~~ ,,B,, ~~~~
  ,,1,,,,,2,,  
   ,,,,,,,,,   
""", 'Aquí se acaba el agua. Las barcas blancas dejan a los niños en esta orilla y el resto del camino hasta la Catedral '
     'lo hacen a pie, por las Puertas de la Necrópolis. Una barca se quedó varada y nadie la ha vuelto a echar al agua.',
     at=(2325, 868), marks=dict(_CIENAGA, B=(None, D_BOAT)),
     looks={'1': ('Las velas de la barca', 'En la borda de la barca varada hay velas pequeñas pegadas con su propia cera, en '
                  'fila: unas gastadas, otras nuevas. Alguien de los Palafitos baja a encenderlas cada luna nueva. Una por '
                  'cada niño que pasó por aquí.'),
            '2': ('Las huellas', 'En el barro, huellas pequeñas de pies descalzos, todas hacia el este, hacia las Puertas de '
                  'la Necrópolis. Al lado, las de unas botas muy grandes que van y vuelven.')})

site('explanada_sepulturero', 'La Explanada del Sepulturero', """
 x  x  x  x  x  x  x  x  x 
                          `
 x  x  x  x  x  x  x  x  x 
                          `
 x  x  x             ##### 
 x  x  x  1          #.J3# 
                     #...# 
 x  x  x             ##.## 
                          `
                          `
                          `
                          `
                          `
    c2                     
                          `
                          `
 x  x  x  x  x  x  x  x  x 
                          `
 x  x  x  x  x  x  x  x  x 
                          `
 x  x  x  x  x  x  x  x  x 
""", 'Delante de la verja de la Necrópolis la tierra está removida y llena de fosas pequeñas, en hileras. Al fondo, la '
     'chabola del Sepulturero. Huele a tierra mojada y a cera.',
     at=(2445, 890), marks={'3': (T_FLOOR, 0)},
     looks={'1': ('Las fosas pequeñas', 'Hileras de fosas del largo de un brazo, con una tablilla clavada en cada una. Sin '
                  'nombres: números, a punta de navaja. El último es el cuatrocientos doce. Al lado hay una fosa abierta, a '
                  'medio cavar, todavía sin número.'),
            '2': ('La carretilla', 'Una carretilla de mano con el fondo forrado de sábanas blancas dobladas, de las de la '
                  'Catedral, con la llama roja bordada en una esquina. Huelen a cera.'),
            '3': ('El libro de las fosas', 'Un cuaderno con tapas de madera. Cada línea, un número, una luna nueva y una nota '
                  'con la letra torcida de quien aprendió a escribir de mayor: «412. Luna nueva de otoño. Pesaba poco. Traía '
                  'una cinta verde». «411. Cinta azul. Olía a cera». En la primera hoja, con otra letra, cuidadosa, de monje: '
                  '«Para el Hermano Osric. Son santos. Que duerman. Bastian».')})

# =========================================================================================== Acto II, II-d: la Necrópolis
site('osario_lazaro', 'El Osario del Hermano Lázaro', """
 x   x   x   x   x 
                  `
  ###.######.###   
  #..1.......k.#   
  #.J........2.#   
  #..u...A.....#   
  ##############   
                  `
 x   x   x   x   x 
""", 'Un osario de la Iglesia en mitad de la Necrópolis. El Hermano Lázaro levanta aquí a los muertos de pie para la '
     'nave de la Catedral: guardias que no comen, ni duermen, ni cobran.',
     at=(3120, 870), kinds=['nigromante', 'esqueleto', 'esqueleto'],
     marks={'1': (T_FLOOR, 0), '2': (T_FLOOR, 0)},
     looks={'1': ('La orden', 'Un papel clavado en la mesa con un cuchillo de hueso: «Al Hermano Lázaro: cuarenta muertos de '
                  'pie para la nave de la Catedral, que no coman ni duerman ni cobren. Los templarios ya no bastan. '
                  'Bastian».'),
            '2': ('Los huesos', 'Huesos de adulto, por tamaños, en cestos con etiqueta: «fémures», «costillas», «manos». '
                  'Aparte, un cesto con tapa y lacre: «Pequeños. No tocar. Son de Osric».')})

site('cripta_cantores', 'La Cripta de los Cantores', """
RRRRRRRRRRRRRRRRRRR
R.................R
R.P.....1.....P...R
R.................R
R..2..........x...R
R.P...........P...R
R.................R
RRRRRRRR...RRRRRRRR
""", 'Aquí entierra la Catedral a los maestros de su coro, cada uno en su nicho y con su placa. Dicen que, de noche, los '
     'cantores muertos siguen ensayando, y que no les gusta que los interrumpan.',
     at=(3250, 945), kinds=['espectro', 'espectro'], marks={'1': (T_FLOOR, 0), '2': (T_FLOOR, 0), 'R': (T_WALL, 0)},
     looks={'1': ('El nicho tapiado', 'Un nicho tapiado con ladrillo, más nuevo que todos los demás. Sin placa. En la '
                  'argamasa, cuando aún estaba blanda, alguien dibujó con el dedo una llama, la de la Iglesia. Si acercas '
                  'la oreja, no se oye nada. Ya no.'),
            '2': ('Las placas del coro', 'Placas de bronce con los nombres de los maestros del coro de la Catedral. La '
                  'última: «Hermano Ezequiel, maestro del coro». Sin fecha de muerte. Debajo ya han clavado los clavos para '
                  'la siguiente, sin placa todavía. El maestro que vino después de Ezequiel fue el Hermano Odo.')})
