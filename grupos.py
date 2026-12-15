# -*- coding: utf-8 -*-
"""Modo historia: los grupos de enemigos colocados a mano en cada zona (mundo lineal, paso 2, 2026-12-10).

Antes cada celda del mundo sorteaba si tenía un grupo (server_puestos). Con el mundo lineal, como en Dark Souls 3, cada
grupo está puesto a mano en su sitio y con su razón. Los sitios con historia (sitios.py) y la guarnición del Castillo Gris
tienen sus propios enemigos aparte, y las patrullas van por los caminos (server_caminos.py).

Cada grupo: (clave, x, y, [(especie, número)], élite, frases al verte). x, y en casillas del mundo; el servidor busca
cerca el primer sitio donde se pueda estar (no en el agua ni en el camino, lejos del muro de la zona). El nivel sale del
bioma (como siempre). élite = el primero del grupo es más fuerte (el macho de la manada, el jefe de la partida).
La razón va en el comentario de encima; la vida de la naturaleza (lobos, jabalíes, sapos...) no necesita más.
"""

# frases de los que te buscan
_CAZA = ['¡Esa cara es la del cartel!', 'Cien coronas, y no pone si entero.', 'Quieto. Ni el Rey ni yo tenemos prisa.']
_MONTEROS = ['¡Los perros han olido algo!', '¡Suelta! ¡Suéltalos!', 'El montero quiere la pieza viva.']
_HEREJES = ['¡Otro de la Catedral!', 'Aquí no cantamos para nadie.', '¡Que no se lleve a nadie más!']
_BARQUEROS = ['¿Vienes a por las barcas? Las barcas son de Abdón.', 'Uno más para la tinaja.', '¡Al agua con él!']
_NOMADAS = ['¡El camino del oro se paga con agua!', '¡Otro que le lleva oro al Patrono!', 'Suelta el odre y vete descalzo.']
_COBRADORES = ['El Patrono paga más por los que llegan vivos.', '¡Este pelea! ¡A la escuela con él!', 'No le deis en la cara.']
_TEMPLARIOS = ['La Llama no se mira de frente.', '¡Arrodíllate ante la Catedral!', 'Nadie sale de la Necrópolis sin bendición.']

GROUPS = [
    # =================================================================== Praderas de Limhaven
    # --- la vereda del río, del Recodo a Brezal
    # los jabalíes bajan a hozar en las huertas de la orilla, las de los de Brezal
    ('l_vado_jabalies', 2405, 4560, [('jabali', 2)], False, None),
    # dos cazarrecompensas que leyeron tu cartel en el tablón del Puesto y te esperan en el Estrecho del Vado, donde la
    # vereda se cierra entre riscos y no hay por dónde rodearlos
    ('l_vado_caza', 2262, 4568, [('cazarrecompensas', 1), ('cazarrecompensas_arco', 1)], False, _CAZA),
    # la manada que duerme en la pradera del sur del río
    ('l_vado_lobos', 2090, 4585, [('lobo', 3)], True, None),
    # --- el camino real, de Brezal al Castillo Gris
    # los cuervos de Lady Corvina vigilan el camino que sube a su castillo y le llevan lo que ven
    ('l_real_cuervos', 1955, 4395, [('cuervo', 4)], False, None),
    # lobos que bajan de los cerros a la horca: los cuerpos se quedan colgados semanas
    ('l_real_lobos', 2035, 4255, [('lobo', 3)], False, None),
    # una partida de cazarrecompensas acampa a la sombra de la atalaya, a la espera de que alguien pague por ti
    ('l_real_caza', 2105, 4185, [('cazarrecompensas', 2)], False, _CAZA),
    ('l_real_jabalies', 2150, 4040, [('jabali', 2)], False, None),
    # los que no se atreven a entrar en el castillo esperan en la cuesta a que te cansen los de dentro
    ('l_real_caza2', 2175, 3965, [('cazarrecompensas', 1), ('cazarrecompensas_arco', 2)], True, _CAZA),
    # --- (opcional) la granja de los Olmedo: desde que no hay perros, los lobos rondan la granja quemada
    ('l_granja_lobos', 1705, 4390, [('lobo', 4)], True, None),
    ('l_granja_cuervos', 1625, 4345, [('cuervo', 3)], False, None),
    # --- (opcional) la costa, hasta el Puerto
    ('l_costa_jabalies', 1640, 4660, [('jabali', 2)], False, None),
    ('l_costa_lobos', 1350, 4800, [('lobo', 3)], False, None),
    # los que esperan a la salida del Puerto: saben que un desertor querrá un barco
    ('l_costa_caza', 1080, 4925, [('cazarrecompensas', 2), ('cazarrecompensas_arco', 1)], True, _CAZA),
    ('l_costa_cangrejos', 700, 5040, [('cangrejo', 3)], False, None),
    # --- (opcional) la Garra y el Túmulo
    ('l_tumulo_lobos', 1290, 4600, [('lobo', 3)], False, None),
    # --- (opcional) la Ermita: los cuervos de la Castellana anidan en su campanario
    ('l_ermita_cuervos', 2380, 3870, [('cuervo', 4)], False, None),
    ('l_ermita_jabalies', 2560, 3845, [('jabali', 2)], False, None),

    # =================================================================== Bosque Umbrío
    # --- la linde, del castillo al claro
    ('u_linde_lobos', 2100, 3840, [('lobo', 3)], False, None),
    # los duendes se llevan lo que se cayó del carro volcado de la Cosecha
    ('u_linde_duendes', 1820, 3650, [('duende', 4)], False, None),
    ('u_linde_aranas', 1700, 3520, [('arana', 2)], False, None),
    # --- dentro del bosque: los monteros de Lisandro sacan a los sabuesos a cazarte
    ('u_bosque_caza', 1565, 3195, [('sabueso_rey', 2), ('gris_ballestero', 1)], False, _MONTEROS),
    ('u_bosque_oso', 1520, 3090, [('oso', 1)], False, None),
    # el rincón donde se pudren los árboles que tiró la tormenta
    ('u_bosque_podrido', 1300, 3255, [('hongo', 3), ('enredadera', 1)], False, None),
    # un ent joven guarda los árboles viejos que rodean el altar de las raíces
    ('u_bosque_ent', 1270, 3170, [('treant', 1), ('hongo', 2)], False, None),
    ('u_bosque_aranas', 1350, 3265, [('arana', 3)], False, None),
    # --- el camino del norte, hacia el Árbol Hueco y los Descendientes
    ('u_norte_lobos', 1290, 3050, [('lobo', 3)], True, None),
    ('u_norte_duendes', 1170, 2955, [('duende', 4)], False, None),
    # las arañas del Árbol Hueco bajan por el camino del norte: tejen donde el rodeo de la Hondonada vuelve a subir
    ('u_norte_aranas', 1015, 2610, [('arana', 3)], False, None),
    ('u_norte_oso', 1030, 2730, [('oso', 1)], False, None),
    # la segunda partida de caza: los monteros siguen el rastro de los Descendientes hacia su aldea
    ('u_norte_caza', 1080, 2560, [('sabueso_rey', 3), ('gris_ballestero', 1)], True, _MONTEROS),
    ('u_norte_ent', 970, 2430, [('treant', 1), ('enredadera', 1)], False, None),

    # =================================================================== Ciénaga Podrida
    # (II-c, 2026-12-11: los herejes del islote y la bruja de los juncos están ahora en sus
    # sitios, sitios.py, con su historia; también los penitentes de la garita y los ahogados del campanario)
    # la vida de la ciénaga a la salida del Espinazo
    ('c_sapos', 1290, 1760, [('sapo', 3)], False, None),
    ('c_sanguijuelas', 1385, 1655, [('sanguijuela', 3)], False, None),
    # los ahogados de la ciudad hundida: se ahogaron cuando subió el agua y siguen andando por donde estaban sus calles
    ('c_ahogados', 1460, 1560, [('ahogado', 3)], False, None),
    ('c_mosquitos', 1545, 1500, [('mosquitos', 2)], False, None),
    # la gente de los Hermanos Sanguijuela vigila la pasarela de su embarcadero
    ('c_barqueros', 1800, 1365, [('bandido', 2), ('ballestero', 1)], True, _BARQUEROS),
    ('c_limos', 1765, 1259, [('limo', 3)], False, None),
    ('c_ahogados2', 1990, 1215, [('ahogado', 3)], False, None),
    # el barro se levanta solo donde se hundieron las casas de la ciudad
    ('c_golem', 2150, 985, [('golem_lodo', 1)], False, None),
    ('c_herejes2', 1608, 1572, [('hereje', 2), ('bruja', 1)], False, _HEREJES),

    # =================================================================== Necrópolis Maldita
    # los muertos que el Sepulturero no llegó a enterrar
    ('n_esqueletos', 3003, 873, [('esqueleto', 3)], False, None),
    ('n_gules', 3100, 965, [('gul', 2)], False, None),
    ('n_arqueros', 3196, 845, [('esq_arquero', 2), ('esqueleto', 1)], False, None),
    # los templarios de la Iglesia guardan el camino de la Catedral (la calle del norte, la que sube)
    ('n_templarios', 3300, 815, [('templario', 2)], True, _TEMPLARIOS),
    # (II-d, 2026-12-11: el nigromante de la Iglesia que levanta a los muertos para la nave de la Catedral está ahora en
    # su sitio, el Osario del Hermano Lázaro, sitios.py)
    # (paso 3) en la calle del sur, al pie del Camino del Coro: los cantores muertos que siguen ensayando
    ('n_banshees', 3380, 905, [('banshee', 2)], False, None),
    ('n_inquisidor', 3410, 790, [('inquisidor', 1), ('templario', 1)], True, _TEMPLARIOS),

    # =================================================================== Desierto de Ceniza Dorada (III-a, 2026-12-15)
    # (los de la Iglesia están en su Fielato; los nómadas del pozo, las crías del Costillar y los muertos de los Reyes del
    # Sol, en sus sitios, sitios.py)
    # anidan entre las piedras de la salida de los riscos: los peregrinos descalzos no los ven
    ('d_escorpiones', 4350, 930, [('escorpion', 3)], False, None),
    # los chacales siguen a los carros de la Catedral desde que uno se paró al sol
    ('d_chacales', 4425, 935, [('chacal', 4)], True, None),
    # los vigías de la Muela bajan al camino en cuanto ven polvo
    ('d_nomadas', 4545, 845, [('nomada', 2), ('danzarin', 1)], False, _NOMADAS),
    # la vaguada del sur de la Muela: la arena blanda, donde cazan los gusanos
    ('d_gusanos', 4545, 920, [('gusano', 2)], False, None),
    # peregrinos que no llegaron: el sol los secó de pie
    ('d_momias', 4665, 845, [('momia', 3)], False, None),
    # el viento del Simún, que se queda con la forma de los que se lleva
    ('d_djinn', 4725, 905, [('djinn', 1), ('chacal', 2)], False, None),
    ('d_escorpiones2', 4655, 960, [('escorpion', 3)], False, None),
    # --- (opcional) hacia las tumbas
    ('d_nomadas2', 4690, 775, [('nomada', 2), ('danzarin', 1)], True, _NOMADAS),
    ('d_momias2', 4860, 690, [('momia', 3)], False, None),
    ('d_sacerdotes', 4900, 665, [('sacerdote_sol', 1), ('momia', 2)], True, None),
    # --- pasada la Garganta del Simún: los cobradores del Patrono buscan gente para la arena a las puertas de la ciudad
    ('d_cobradores', 4600, 1165, [('cazarrecompensas', 2), ('cazarrecompensas_arco', 1)], True, _COBRADORES),
]
