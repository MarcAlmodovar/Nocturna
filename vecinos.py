# -*- coding: utf-8 -*-
"""Vecinos de los pueblos y ciudades (modo historia): gente amigable que pasea por su sitio y te habla con [E].

Cada vecino tiene su historia, su ruta y lo que dice. La ruta son puntos del plano del lugar: (x, y) en casillas del
plano, una marca ('6' = donde está la marca 6) o (marca, dx, dy). Se recorre de ida y vuelta (o en círculo si `loop`),
parándose `wait` segundos en cada punto. Si la ruta tiene un solo punto, se queda ahí y mira a quien se acerca.

`lines` se dicen en orden al hablar con él (la primera es el saludo; luego vuelve a la segunda). `amb` son frases sueltas
que dice en voz alta, en un bocadillo, cuando pasas cerca. `look` es su aspecto (lo dibuja client_vecinos.py).
"""

# ------------------------------------------------------------------------------------------------ aspectos de base
def _look(skin, shirt, legs, boots=(62, 48, 38), hair=(80, 56, 40), **kw):
    d = dict(skin=skin, armc=shirt, handc=skin, legc=legs, bootc=boots, hair=hair)
    d.update(kw)
    return d


S1, S2, S3, S4 = (226, 186, 156), (204, 160, 128), (176, 130, 100), (140, 100, 76)

VECINOS = {
    # ======================================================================================== Brezal
    'brezal': [
        dict(k='remedios', name='Remedios, la alcaldesa', route=['6', ('6', -3, -1), ('6', -3, 1)], wait=(4, 9),
             look=_look(S2, (110, 70, 80), (70, 56, 60), hair=(150, 146, 140), robe=True, sash=(200, 170, 90), bw=1.05),
             lines=['Así que tú eres el que trajo la herbolaria del río. Bienvenido a Brezal. Aquí no preguntamos de dónde '
                    'viene nadie.',
                    'El terreno del sureste, el de la valla, está sin dueño desde que se llevaron a los Ferrán. Si algún día '
                    'quieres echar raíces, háblame.',
                    'La Guardia viene a por la Cosecha cada siete años. Faltan dos. Este pueblo ya enterró a sus valientes '
                    'una vez: no quiero enterrar a nadie más.',
                    'Ruperto, el molinero, lleva tres semanas sin salir del molino. Su mujer dice que está enfermo. Yo digo '
                    'que en ese molino se oyen cosas.']),
        dict(k='fermina', name='Fermina, la posadera', route=['7', ('7', 2, 1), ('7', -3, 1), ('7', 0, 2)], wait=(3, 7),
             look=_look(S1, (150, 80, 60), (90, 70, 56), hair=(120, 70, 40), robe=True, sash=(230, 220, 200), bw=1.12),
             lines=['¡Pasa, pasa, que en la Oveja Negra hay sopa y no se cobra la primera noche al que viene del río!',
                    'La posada se llama así por mi abuelo, que era la oveja negra de su familia. Se fue a la Guardia y '
                    'volvió sin una oreja y sin ganas de volver.',
                    'Si oyes cantar por la noche es Ambrosio. Si oyes llorar, es la Casilda, en la plaza. Déjala, que ya '
                    'se le pasa.']),
        dict(k='nico', name='Nico', route=[('G', -4, -3), ('G', 2, -3), ('G', 2, 2), ('G', -4, 2)], loop=True, wait=(0, 1),
             speed=95, look=_look(S1, (90, 120, 150), (90, 80, 70), hair=(150, 110, 60), scale=0.72),
             lines=['¿Eres de la Guardia? Mi madre dice que si viene la Guardia me esconda en el pozo.',
                    'Liebre dice que en el molino vive un monstruo. Yo digo que es el señor Ruperto, que tiene la cara rara.',
                    '¡Te pillo! ...No, tú no juegas, que llevas espada.'],
             amb=['¡Liebre, que no vale esconderse en la fuente!', '¡Uno, dos, tres, por mí!']),
        dict(k='liebre', name='Liebre', route=[('G', 2, 2), ('G', -4, 2), ('G', -4, -3), ('G', 2, -3)], loop=True, wait=(0, 1),
             speed=100, look=_look(S1, (170, 90, 70), (110, 90, 70), hair=(200, 160, 90), scale=0.68, braids=True),
             lines=['Me llamo Liebre porque corro mucho. Mi nombre de verdad es Ágata, pero eso es de mayores.',
                    'Anoche había una luz roja en la ventana de arriba del molino. Se movía. Nico no se lo cree.'],
             amb=['¡No me pillas!', '¡Nico, que te he visto!']),
        dict(k='casilda', name='Casilda', route=[('8', 1, 1)], look=_look(S3, (54, 50, 56), (50, 46, 52), hair=(120, 116, 112),
             robe=True, kerchief=(40, 38, 44)),
             lines=['Esta horca era de mi Julián. Salió con ella cuando vino la Guardia a por los niños, la primera vez. '
                    'Volvió clavada en la plaza, y él no volvió.',
                    'Treinta años ya. Los niños que se llevaron aquella Cosecha tendrían ahora tu edad.',
                    '...¿Tú de dónde dices que vienes? Tienes la cara de alguien.']),
        dict(k='tome', name='Tomé, el hortelano', route=[(5, 31), (9, 33), (3, 33), (8, 31)], wait=(3, 8),
             look=_look(S3, (120, 110, 80), (80, 70, 56), hair=(60, 44, 34), helm='capucha', head=(140, 120, 80)),
             lines=['Las coles no saben de reyes ni de guardias. Por eso me gustan.',
                    'El brezo de aquí cura las fiebres si se cuece con miel. Mirla lo sabe mejor que yo, pero yo lo sé '
                    'desde antes.'],
             amb=['Maldita babosa...', 'Este año viene buena la cosecha. La de coles, digo.']),
        dict(k='benita', name='Benita, la del molinero', route=[(48, 12), (53, 12), (53, 10)], wait=(2, 6),
             look=_look(S2, (130, 110, 90), (90, 80, 70), hair=(90, 70, 50), robe=True, kerchief=(150, 130, 100)),
             lines=['No, no, al molino no se puede pasar. Mi Ruperto está malo, muy malo. Le molesta la luz.',
                    'Le dejo la comida en la puerta. Por la mañana el plato está vacío... y lamido.',
                    'Dice que no entre nadie. Que lo que tiene se pega. Yo... yo ya no sé lo que tiene.']),
        dict(k='ambrosio', name='Ambrosio, el pastor', route=[(36, 27), (62, 27)], wait=(5, 12), speed=40,
             look=_look(S3, (140, 120, 90), (100, 86, 66), hair=(200, 200, 196), cape=(110, 96, 70)),
             lines=['Las ovejas no quieren pastar al norte del molino. Las ovejas saben cosas.',
                    'Hace mil años, dicen, aquí no había luna. Y la gente veía igual. A mí me lo contó mi abuelo, que lo '
                    'oyó de la suya, que estaba loca.'],
             amb=['Ea, ea, ea...', '♪ Por el brezal va la luna, por el brezal va... ♪']),
    ],

    # ======================================================================================== Puerto de Limhaven
    'puerto': [
        dict(k='ordonez', name='Maese Ordóñez, Contador Mayor', route=['6', ('6', 3, 2), ('6', -3, 2)], wait=(5, 10),
             look=_look(S1, (30, 28, 34), (40, 38, 44), hair=(60, 56, 54), robe=True, sash=(200, 168, 70), bw=1.1),
             lines=['Casa de la Bolsa del Gremio. Todo lo que entra en el Puerto, entra en mis libros. Usted también, ya.',
                    'La Guardia Gris no pisa esta ciudad. El Gremio paga al Rey un diezmo por eso, y el Rey es muy '
                    'puntual cobrando.',
                    'El solar del Barrio Alto está en venta. Caro, como todo lo bueno. Cuando tenga con qué, hablemos.',
                    'Si encuentra… objetos raros, de los que brillan sin luz, tráigalos. El Gremio paga bien y no pregunta.']),
        dict(k='rufina', name='Rufina, la Desdentada', route=['7', ('7', 3, 2), ('7', -4, 1)], wait=(3, 7),
             look=_look(S2, (90, 110, 120), (70, 70, 80), hair=(170, 60, 40), robe=True, sash=(220, 200, 160), bw=1.15),
             lines=['¡Bienvenido a la Sirena Desdentada! La sirena es el cartel. La desdentada soy yo. Las dos cobramos.',
                    'Perdí los dientes en una pelea con un contramaestre. Él perdió el barco. Lo tengo colgado ahí, el timón.',
                    'Aquí vienen desertores, contrabandistas, poetas y algún que otro santo. A todos les sirvo lo mismo.']),
        dict(k='anis', name='Sor Anís, de las Redes', route=['8', ('8', 2, -2)], wait=(6, 12),
             look=_look(S1, (70, 90, 110), (60, 76, 96), hair=(60, 76, 96), robe=True, helm='capucha', head=(70, 90, 110)),
             lines=['Santa Brea de las Redes cuida de los que salen a la mar. No pide diezmos ni hogueras. Por eso la '
                    'Iglesia de la Llama no la quiere.',
                    'Dicen que Brea remendaba redes a la luz de la luna... cuando todavía no había luna. Las historias de '
                    'los marineros son así.',
                    'Puedes rezar aquí sin que nadie te mire. Muchos de la Guardia lo hacen, de paisano.']),
        dict(k='telmo', name='Maese Telmo, carpintero de ribera', route=['9', ('9', 0, 4), ('9', -5, 4)], wait=(4, 9),
             look=_look(S3, (150, 120, 80), (90, 76, 60), hair=(80, 60, 44), sash=(110, 80, 50), bw=1.1, shw=1.1),
             lines=['Ese casco será la «Hija del Río». Un año más y navega. Si el Gremio paga la madera, que paga tarde.',
                    'Un barco se hace como una persona: primero los huesos, luego la piel, y al final le pones nombre y '
                    'rezas.']),
        dict(k='guardia_g1', name='Guardia del Gremio', route=[(127, 39)], look=_look(S2, (30, 28, 34), (40, 38, 44),
             hair=(40, 30, 24), helm='yelmo', sash=(200, 168, 70), cape=(36, 34, 40)),
             lines=['Bienvenido al Puerto de Limhaven. Aquí no entra la Guardia Gris. Aquí entra el dinero.',
                    'Si armas jaleo, te sacamos. Si pagas, te sacamos con cuidado.']),
        dict(k='guardia_g2', name='Guardia del Gremio', route=[(127, 44)], look=_look(S3, (30, 28, 34), (40, 38, 44),
             hair=(30, 24, 20), helm='yelmo', sash=(200, 168, 70), cape=(36, 34, 40)),
             lines=['¿Vienes de Brezal? Por ese camino llega gente con prisa y sin papeles. Pasa, pasa.']),
        dict(k='pregonero', name='Bartolo, el pregonero', route=[(66, 43), (78, 43), (78, 37), (66, 37)], loop=True,
             wait=(2, 4), look=_look(S1, (180, 60, 50), (60, 50, 60), hair=(110, 70, 40), cape=(150, 40, 36)),
             lines=['¡Noticias del Puerto! ¡El que quiera saber, que pregunte, y el que quiera saber más, que pague!',
                    'Se dice que en Arena Eterna han abierto otra vez el Gran Coliseo. Se dice que el campeón no ha perdido '
                    'en cien años. Se dice mucho.'],
             amb=['¡Se vende solar en el Barrio Alto, razón en la Casa de la Bolsa!',
                  '¡Llega la «Golondrina» con sal y especias del sur!',
                  '¡El Gremio busca hombres para la ruta del Desierto! ¡Paga doble, vuelve la mitad!']),
        dict(k='pita', name='Pita', route=[('q', -3, -2), ('q', 3, -2), ('q', 3, 3), ('q', -3, 3)], loop=True, wait=(0, 1),
             speed=100, look=_look(S1, (200, 160, 60), (110, 90, 70), hair=(60, 40, 30), scale=0.7),
             lines=['¡Si tiras una moneda a la fuente, el Gremio te la cobra! Es broma. Creo.'],
             amb=['¡A que no me pillas!', '¡Pez, que vienes!']),
        dict(k='pez', name='Pez', route=[('q', 3, 3), ('q', -3, 3), ('q', -3, -2), ('q', 3, -2)], loop=True, wait=(0, 1),
             speed=104, look=_look(S2, (70, 130, 120), (90, 80, 70), hair=(30, 26, 24), scale=0.66),
             lines=['Mi padre es pescador. Yo me llamo Pez. Mi hermana se llama Ostra. Mi padre no tiene imaginación.'],
             amb=['¡Pita tramposa!']),
        dict(k='desertor', name='Hombre del banco', route=[(64, 37)], look=_look(S2, (100, 102, 110), (78, 80, 88),
             hair=(70, 60, 50), cape=(80, 82, 90)),
             lines=['...Esa forma de llevar la espada. Tú has sido de la Guardia. No digas nada: yo también.',
                    'Aquí hay más desertores de los que crees. El Gremio nos deja vivir mientras paguemos y no hagamos ruido.',
                    'Si te buscan, no te escondas en la posada: es lo primero que miran. Escóndete en la capilla. Allí no '
                    'entra ni el Rey.']),
        dict(k='pescador1', name='Lope, pescador', route=[(27, 46), (41, 62)], wait=(4, 10), speed=45,
             look=_look(S4, (80, 100, 110), (70, 70, 74), hair=(40, 34, 30), helm='capucha', head=(110, 100, 70)),
             lines=['Por el este no se pesca nada desde hace un mes. Dicen que hay algo grande bajo el agua, que se come '
                    'las redes.',
                    'Mi hijo se llama Pez. No me mire así.'],
             amb=['Hoy, sardinas. Mañana, sardinas. Pasado...']),
        dict(k='pescador2', name='Marcial, el viejo', route=[(27, 61)], look=_look(S4, (120, 110, 90), (80, 74, 66),
             hair=(220, 220, 214)),
             lines=['Sesenta años pescando aquí. Vi construir el faro. Vi a la Guardia intentar entrar en el Puerto, y vi al '
                    'Gremio pagarle para que se fuera. El dinero hunde más barcos que el mar.']),
        dict(k='estibador1', name='Estibador', route=[(84, 59), (84, 62), (72, 62), (72, 77), (56, 77)], wait=(2, 5),
             look=_look(S3, (150, 130, 100), (80, 70, 60), hair=(30, 24, 20), bw=1.15, shw=1.2, carry=True),
             lines=['Cajas al almacén, cajas al barco, cajas al almacén. Si supiera lo que llevan, me pagarían menos.'],
             amb=['¡Paso, paso!', 'Esta pesa como un muerto. A lo mejor lo es.']),
        dict(k='estibador2', name='Estibador', route=[(56, 77), (72, 77), (72, 62), (84, 62), (84, 59)], wait=(2, 5),
             look=_look(S4, (120, 100, 80), (70, 64, 58), hair=(50, 40, 30), bw=1.1, shw=1.15, carry=True),
             lines=['El Gremio paga a fin de mes. El mes del Gremio tiene cuarenta días.'],
             amb=['¡Cuidado la espalda!']),
        dict(k='escribano', name='Escribiente del Gremio', route=[(71, 31), (71, 34), (60, 34), (60, 41), (25, 41)],
             wait=(1, 3), speed=70, look=_look(S1, (40, 38, 46), (50, 48, 54), hair=(90, 64, 40), sash=(200, 168, 70)),
             lines=['¡Perdón, perdón, que llevo los manifiestos de la «Balanza» y Maese Ordóñez cuenta los minutos!'],
             amb=['Treinta barriles, doce fardos, un loro...']),
        dict(k='dama', name='Doña Elvira de Castroalto', route=[(12, 18), (85, 18)], wait=(3, 8), speed=38,
             look=_look(S1, (120, 50, 70), (90, 40, 60), hair=(40, 30, 30), robe=True, sash=(220, 190, 120), cape=(80, 30, 50)),
             lines=['Ah, otro aventurero. El Barrio Alto está lleno de ellos desde que el Gremio vende solares a '
                    'cualquiera con bolsa.',
                    'Mi familia tenía tierras en Solmeria antes del Velo. Ahora tenemos un balcón con vistas al faro. '
                    'Es lo que hay.']),
        dict(k='borracho', name='Marinero', route=[(48, 57), (52, 58), (45, 58)], wait=(2, 6), speed=30,
             look=_look(S3, (110, 120, 140), (70, 70, 80), hair=(150, 90, 50), helm='capucha', head=(140, 50, 40)),
             lines=['¿Sabes por qué el faro da vueltas? ¡Porque está borracho! ...No. Es por los barcos. Creo.',
                    'Yo vi a la Reina Ahogada. En la Ciénaga, en la ciudad hundida. Cantaba. Nadie me cree. Ni yo.'],
             amb=['♪ Y la sirena no tiene dientes, ay, no tiene dientes... ♪', '¡Otra ronda, Rufina!']),
        dict(k='guardia_g3', name='Guardia del Gremio', route=[(90, 41), (126, 41)], wait=(4, 9), speed=45,
             look=_look(S2, (30, 28, 34), (40, 38, 44), hair=(50, 40, 30), helm='yelmo', sash=(200, 168, 70), cape=(36, 34, 40)),
             lines=['Ronda de la calle del Gremio. Nada que ver aquí, salvo a mí.']),
    ],

    # ======================================================================================== los otros pueblos
    'aldea_desc': [
        dict(k='sauce', name='La Abuela Sauce', route=['4'], look=_look(S3, (90, 110, 74), (70, 84, 60), hair=(230, 230, 224),
             robe=True, kerchief=(110, 130, 90)),
             lines=['Grabamos los nombres de los muertos en el Árbol. El Árbol se acuerda de ellos por nosotros.',
                    'Nuestras abuelas decían que venimos de los gigantes de piedra. Mira las estatuas rotas: tienen nuestras '
                    'manos, seis dedos.']),
        dict(k='escriba', name='Oren, el escriba', route=['6', ('6', 2, 1)], wait=(4, 10),
             look=_look(S2, (120, 100, 70), (90, 80, 60), hair=(70, 56, 40), robe=True),
             lines=['Copio las inscripciones de los monolitos antes de que la lluvia se las coma. No sé leerlas. Mirla sí.']),
    ],
    'palafitos': [
        dict(k='marisma', name='La vieja Marisma', route=['4'], look=_look(S4, (80, 90, 70), (60, 64, 54), hair=(180, 180, 170),
             robe=True, kerchief=(70, 80, 60)),
             lines=['La marea sube cuando la luna llora. Este mes ha llorado mucho.',
                    'No te fíes de las barcas de la Iglesia. Vienen a bendecir y se llevan a los niños que cantan bien.']),
        dict(k='anguilero', name='Fidel, el anguilero', route=['6', ('6', -2, 1)], wait=(3, 8),
             look=_look(S3, (90, 100, 80), (70, 70, 60), hair=(40, 36, 30), helm='capucha', head=(90, 100, 80)),
             lines=['Las anguilas de aquí tienen los ojos blancos. Saben a barro y a pena. Se venden igual.']),
    ],
    'fragua': [
        dict(k='herrero_mayor', name='Maese Corvo, herrero de juramentos', route=['4', ('4', 2, 0)], wait=(3, 7),
             look=_look(S3, (90, 70, 56), (70, 60, 50), hair=(30, 26, 24), sash=(140, 50, 30), bw=1.2, shw=1.2),
             lines=['Aquí se forjaban las espadas de los juramentos de la Guardia. Desde que Bruna se encerró, solo '
                    'forjamos clavos y miedo.']),
    ],
    'bastion_norte': [
        dict(k='cazadora', name='Iria, la cazadora', route=['4', ('4', 2, 1)], wait=(4, 9),
             look=_look(S1, (110, 110, 120), (90, 86, 90), hair=(220, 210, 190), cape=(200, 200, 205), braids=True),
             lines=['El paso de la Ciudadela se cierra con la primera nevada fuerte. Si vas a subir, sube ya.']),
        dict(k='capitan_bastion', name='Capitán Arnal', route=['6', ('6', 3, 0)], wait=(5, 10),
             look=_look(S2, (110, 112, 122), (78, 80, 88), hair=(120, 110, 100), helm='yelmo', cape=(200, 200, 205)),
             lines=['En el Bastión servimos a Halvard antes que al Rey. El Rey está lejos. El Lobo Blanco, no.']),
    ],
}
