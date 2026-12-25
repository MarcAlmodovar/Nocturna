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

# H4b (molino.py): lo que dicen en Brezal según la etapa de la Bestia del Molino ('by' en cada vecino). Si no tienen
# frases para una etapa, dicen las de siempre ('lines'); en 'hecho', si no hay, las de 'prado'.
BY_BREZAL = {
    'benita': {
        'llave': ['Toma, la llave grande, la del candado. Si... si no te contesta, no entres. Prométemelo.',
                  'Llévale pan. Le gusta el de centeno. Le gustaba.',
                  'El trigo de este año lo compró barato. De la Cosecha de Espigal, dijo. Que era una suerte.'],
        'prado': ['¡Lo has visto! ¡Era él! Llevaba su delantal... ¡llevaba su delantal puesto!',
                  'No le hagas daño... O sí. No lo sé. Ya no sé qué es peor.',
                  'Ha dejado un agujero en la pared de atrás del tamaño de un carro. Mi Ruperto, que no mataba ni una mosca.'],
        'hecho': ['Me lo has devuelto. Pequeño, frío y lleno de harina, pero era él. Gracias. Creo que gracias.',
                  'Lo enterraré junto a la muela. Le gustaba oírla girar.',
                  'Ahora el molino es mío. No sé moler. Aprenderé: el pueblo necesita pan.'],
    },
    'remedios': {
        'prado': ['¿Una bestia en el prado del norte? Que nadie salga del pueblo hasta que se arregle. Tú sí, que llevas espada.',
                  'Ahora no sé quién querrá vivir en Brezal. Ni quién querrá quedarse.'],
        'hecho': ['Has librado a Brezal de... de Ruperto. Pobre hombre. Fermina no te cobrará la sopa en un mes.',
                  'Los pastores vuelven a subir por el camino del norte, hacia la Aldea de los Descendientes. Ya no les da miedo.',
                  'Brezal vuelve a ser un buen sitio para echar raíces. Gracias a ti.',
                  'Ese trigo de Espigal... Si la Guardia vende la Cosecha con eso dentro, no es solo cosa nuestra.'],
    },
    'nico': {
        'prado': ['¡Ha salido un oso del molino! ¡Uno de verdad! ...¿Por qué Liebre dice que es el señor Ruperto?'],
        'hecho': ['¡Yo lo dije! ¡Era el señor Ruperto! ...¿Por qué nadie está contento?',
                  '¿Puedo ver tu espada? ¿Tiene sangre de oso? ...Vale, no quiero verla.'],
    },
    'liebre': {
        'prado': ['¡La luz roja ya no está en el molino! Ahora está en el prado. Se mueve. Nico tampoco se lo cree.'],
        'hecho': ['Ya no hay luz roja en ningún sitio. Me da un poco de pena: era bonita.'],
    },
    'ambrosio': {
        'prado': ['Te lo dije: las ovejas saben cosas. Lo que duerme en el prado no es un oso. Los osos no lloran.'],
        'hecho': ['Las ovejas vuelven a pastar al norte. Ya te lo dije: las ovejas saben cosas.',
                  'Encontré a Ruperto entre la harina, ¿sabes? Le cerré los ojos. Tenía cara de alivio.'],
    },
    'fermina': {
        'hecho': ['¡Al que libró a Brezal de la Bestia, sopa gratis hasta que reviente! Y vino. Bueno, vino no, que se acaba.',
                  'Benita viene a comer aquí ahora. No habla mucho. Le pongo la sopa caliente y no le pregunto.'],
    },
    'casilda': {
        'hecho': ['Ruperto molió el trigo de mi Julián treinta años. Que la tierra le sea ligera.',
                  'La Guardia se llevó a nuestros niños, y ahora nos manda su trigo envenenado. Algún día alguien les cobrará.'],
    },
}

VECINOS = {
    # ======================================================================================== Brezal
    'brezal': [
        dict(k='remedios', name='Remedios, la alcaldesa', route=['6', ('6', -3, -1), ('6', -3, 1)], wait=(4, 9),
             look=_look(S2, (110, 70, 80), (70, 56, 60), hair=(150, 146, 140), robe=True, sash=(200, 170, 90), bw=1.05),
             lines=['Así que tú eres el que trajo la herbolaria del río. Bienvenido a Brezal. Aquí no preguntamos de dónde '
                    'viene nadie.',
                    'El terreno del sureste, el de la valla, era de los Ferrán. Desde que se los llevaron no lo toca nadie. '
                    'Ni yo. Hay cosas que un pueblo no vende.',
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
                    'El solar del Barrio Alto ya está vendido. Alguien de fuera, por carta, en oro viejo y sin regatear. '
                    'No me gustan las compras sin cara.',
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
             amb=['¡Vendido el solar del Barrio Alto! ¡A quién, no se sabe!',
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

    # ======================================================================================== Arena Eterna
    'arena_eterna': [
        dict(k='aguador', name='Yusef, el aguador', route=['4', ('4', 0, 6)], wait=(4, 9), speed=40,
             look=_look(S4, (220, 214, 196), (170, 150, 120), hair=(30, 26, 24), helm='capucha', head=(220, 214, 196), carry=True),
             lines=['¡Agua del oasis, fresca como la sombra! Para el que viene de las dunas, la primera es gratis. La segunda, no.',
                    'El oasis no se seca nunca. Dicen que debajo hay una de esas piedras que lloran. Yo no he bajado a mirar.']),
        dict(k='ilduara', name='Maestra Ilduara, constructora del Gremio', route=[(96, 36), (104, 36)], wait=(4, 9), builds=True,
             look=_look(S2, (140, 110, 70), (90, 80, 64), hair=(110, 60, 40), sash=(200, 168, 70), bw=1.1, shw=1.1,
                        kerchief=(170, 150, 110)),
             lines=['¿El solar de la calle del Patrono? Si es tuyo, yo te levanto lo que quieras: salón, dormitorio, forja, '
                    'capilla... Cuarto a cuarto, como se hacen las casas que duran.',
                    'El Gremio me mandó a Arena a levantar la casa de apuestas. Me quedé: aquí siempre hay alguien con runas '
                    'y ganas de tener una puerta que cerrar.',
                    'Una casa no se hace de una vez. Se hace como una vida: un cuarto cuando hace falta, y otro cuando sobra.',
                    'Antes construía murallas para el Rey. Ahora construyo casas para quien paga. Se duerme mejor.']),
        dict(k='mayordomo', name='Casiano, mayordomo del Patrono', route=['6', ('6', 4, 2), ('6', -4, 2)], wait=(4, 9),
             sells='arena',
             look=_look(S1, (90, 40, 70), (60, 30, 50), hair=(200, 196, 190), robe=True, sash=(220, 190, 100)),
             lines=['El Patrono de los Juegos no recibe a nadie sin cita. La cita se pide por escrito. El escrito se paga.',
                    'Los juegos dan de comer a media ciudad. La otra media se los come. Así ha sido siempre.',
                    'El solar de la calle del Patrono está en venta. No es del Patrono: yo solo llevo las cuentas de su '
                    'dueño, que prefiere no figurar. Seis mil runas, y la escritura es suya.']),
        dict(k='lanista', name='Doña Sabina, la lanista', route=['7', ('7', -6, 0), ('7', 6, 0)], wait=(3, 6),
             look=_look(S2, (120, 50, 40), (80, 60, 50), hair=(40, 30, 26), sash=(180, 150, 80), bw=1.15, shw=1.15, cape=(100, 40, 34)),
             lines=['¿Vienes a mirar o a sangrar? Si es a mirar, paga. Si es a sangrar, ponte en la fila.',
                    'Para entrar en el torneo del Gran Coliseo necesitas un patrocinador. Yo patrocino a los que sobreviven a mi '
                    'escuela.',
                    'Ramiro, el Campeón, no ha perdido un combate en mil años. Lo he visto pelear. No pelea para ganar: pelea '
                    'como el que quiere que alguien le pare.']),
        dict(k='gladiador1', name='Bruto, gladiador', route=[(82, 82)], look=_look(S3, (130, 60, 40), (90, 70, 50), hair=(20, 18, 16),
             helm='yelmo', bw=1.25, shw=1.3),
             lines=['Tres años en esta escuela. Si gano diez combates, soy libre. Llevo nueve. El décimo es contra los Gemelos '
                    'de Bronce.',
                    'Mi madre dice que viene a verme. Le he escrito que no. Que de Solmeria aquí no hay camino para una mujer de '
                    'su edad. No sabe leer: me lo habrá leído el cura.']),
        dict(k='gladiador2', name='Kira, reciaria', route=[(90, 82)], look=_look(S2, (60, 100, 120), (70, 60, 50), hair=(150, 40, 30),
             braids=True, bw=1.05),
             lines=['Red y tridente. El que me ataca se enreda solo. Kesh, la Lanza Roja, no se enreda: es demasiado rápida. '
                    'Por eso quiero pelear con ella.']),
        dict(k='sacerdote', name='Padre Benigno, de la Llama', route=['8', ('8', 4, 0)], wait=(5, 10),
             look=_look(S1, (230, 220, 200), (200, 190, 170), hair=(120, 110, 100), robe=True, sash=(200, 80, 40)),
             lines=['La Llama bendice a los que vencen en la arena. A los que pierden... la Llama los recibe igual. En otra parte.',
                    'Mil años de juegos, hijo. Mil años de sangre ofrecida al Rey en su nombre. ¿Quién soy yo para dudarlo?']),
        dict(k='caravanero', name='Hamid, el caravanero', route=['9', ('9', 3, 3), ('9', -3, 2)], wait=(3, 8),
             look=_look(S4, (60, 90, 140), (180, 160, 120), hair=(20, 18, 16), helm='capucha', head=(60, 90, 140), sash=(200, 170, 80)),
             lines=['Las caravanas salen al amanecer y vuelven cuando quieren las dunas. A veces no vuelven.',
                    'Si ves una tormenta de arena con un jinete dentro, no lo mires. Es Zahir, el del Simún. Lo que mira, se lo '
                    'lleva el viento.']),
        dict(k='corredor', name='Nuño, corredor de apuestas del Gremio', route=['+', ('+', 3, 1), ('+', -3, 1)], wait=(3, 7),
             look=_look(S1, (30, 28, 34), (40, 38, 44), hair=(110, 70, 40), sash=(200, 168, 70)),
             lines=['¿Quieres apostar? Ramiro a uno contra mil. Nadie apuesta contra él. Bueno, uno lo hizo. Le pagamos el entierro.',
                    'La Casa de la Bolsa del Puerto y esta casa son la misma casa. El dinero no tiene ciudad.']),
        dict(k='perista', name='Hombre de la puerta', route=['5'], look=_look(S3, (50, 44, 40), (40, 36, 34), hair=(30, 26, 24),
             helm='capucha', head=(50, 44, 40)),
             lines=['¿Mercado? Aquí no hay mercado. Aquí hay una puerta, y yo, y yo no te conozco.',
                    'Vuelve cuando alguien responda por ti. Y si ves a Pim, el buhonero, dile que el Gremio todavía cuenta sus '
                    'deudas.']),
        dict(k='vendedora', name='Zoraida, la de las especias', route=[(53, 49), (71, 49)], wait=(4, 10), speed=36,
             look=_look(S2, (180, 120, 40), (140, 60, 50), hair=(30, 24, 20), robe=True, kerchief=(200, 160, 60)),
             lines=['Comino, azafrán, pimienta del sur y sal del Puerto. Y para ti, que tienes cara de cansado, canela.'],
             amb=['¡Especias, especias, que el guiso sin especias es castigo!', '¡Azafrán de verdad, no de cardo!']),
        dict(k='nino_zoco1', name='Tarik', route=[('o', -3, -2), ('o', 3, -2), ('o', 3, 2), ('o', -3, 2)], loop=True, wait=(0, 1),
             speed=100, look=_look(S3, (200, 190, 160), (120, 100, 70), hair=(20, 18, 16), scale=0.7),
             lines=['¡Yo de mayor voy a ser como Ramiro! Bueno, pero perdiendo alguna vez.'],
             amb=['¡Soy el Campeón Eterno!', '¡Ríndete, Gemelo de Bronce!']),
        dict(k='nino_zoco2', name='Nur', route=[('o', 3, 2), ('o', -3, 2), ('o', -3, -2), ('o', 3, -2)], loop=True, wait=(0, 1),
             speed=104, look=_look(S3, (90, 140, 120), (120, 100, 70), hair=(30, 22, 18), scale=0.66, braids=True),
             lines=['Mi hermano dice que es Ramiro. Yo soy Kesh. Kesh siempre gana a mi hermano.'],
             amb=['¡Lanza Roja!']),
        dict(k='noble', name='Don Fadrique, aficionado', route=[(84, 21), (84, 40), (80, 40)], wait=(4, 9), speed=34,
             look=_look(S1, (150, 120, 60), (90, 70, 40), hair=(60, 50, 40), robe=True, sash=(150, 40, 40), cape=(120, 30, 30)),
             lines=['He visto cuatrocientos combates. Cuatrocientos. Y siempre me emociono cuando sale Ramiro. Es como ver '
                    'llover hacia arriba.',
                    'Dicen que Ramiro fue un caballero de Dios, de los de antes. Tonterías. Los dioses no existen y los caballeros '
                    'se compran.']),
        dict(k='guardia_arena', name='Guardia de la Puerta', route=[(11, 42)], look=_look(S3, (170, 120, 60), (100, 80, 50),
             hair=(30, 24, 20), helm='yelmo', cape=(160, 110, 50)),
             lines=['Puerta de Brezal. El que entra con arma, la lleva envainada. El que sale sin ella, la ha perdido en el '
                    'Coliseo.']),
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

# ------------------------------------------------------------------------------------------------ viajeros (paso 5b)
# 2026-12-09: gente que va de un sitio a otro por los caminos del Acto I, cada uno con su razón. road=(a, b): el camino
# de mundo.ROADS que recorren de punta a punta (de ida y vuelta, parándose `wait` segundos al llegar a cada pueblo).
# Empiezan en `at` (0 = en a, 1 = en b). Las patrullas hostiles de esos caminos son del servidor (server_caminos.py).
VIAJEROS = [
    dict(k='ondina', name='Ondina, arriera del Gremio', road=('brezal', 'puerto'), at=0.35, wait=(25, 50), speed=58,
         look=_look(S2, (70, 96, 84), (80, 66, 52), hair=(60, 40, 30), kerchief=(196, 160, 70), carry=True),
         amb=['¡Arre, que la sal no se vende sola!', 'Sal del Puerto, agujas, hilo... y noticias, que no pesan.'],
         lines=['¿Vas al Puerto? En el Puerto de Limhaven no entra la Guardia Gris. El Gremio de la Bolsa le paga al Rey '
                'para que no entre. Bien pagado, oye.',
                'Llevo sal a Brezal y me traigo lana. A la ida me paran los de gris y me miran la carga. A la vuelta, '
                'también. Nunca se llevan nada: buscan a alguien.',
                'Si ves a un buhonero bajito que se llama Pim, dile que en el Gremio le esperan. Con los brazos abiertos. '
                'Y con un mazo.']),
    # (mapa nuevo, 2026-12-11) por la vereda del río, que pasa por el Puesto del Vado, donde cuelga tu cartel
    dict(k='fermin', name='Fermín, el pegacarteles', road=('brezal', 'recodo'), at=0.35, wait=(20, 40), speed=50,
         look=_look(S1, (150, 132, 90), (90, 80, 60), hair=(170, 120, 60), helm='capucha', head=(120, 50, 40)),
         amb=['¡Se busca! ¡Cien coronas!', 'Un martillo, cuatro clavos y un cartel. Así se sirve al Rey.'],
         lines=['¡Buenas! Voy pegando estos por los árboles del camino. «Se busca: desertor de la Guardia Gris, por '
                'traición en la Cosecha de Espigal». Cien coronas, mira tú.',
                'El dibujo no se parece a nadie, la verdad. El pintor del castillo dibuja a todo el mundo con la misma '
                'cara. Tú, por ejemplo, podrías ser tú.',
                'Me pagan por cartel pegado, no por desertor cogido. Así que a mí, que lo cojan o no, me da lo mismo.']),
    dict(k='brigida', name='Sor Brígida, de la Llama Velada', road=('castillo_gris', 'puerta_sol'), at=0.5, wait=(30, 60),
         speed=40, look=_look(S1, (220, 214, 196), (200, 194, 176), hair=(90, 70, 50), robe=True, helm='capucha',
                              head=(230, 226, 210), sash=(200, 120, 50)),
         amb=['Manolo se dio para que tuviéramos la Noche. Bendita sea la Noche.', 'Un paso, una oración.'],
         lines=['Vamos a pie hasta Solmeria, a ver el Palacio de la Aurora aunque sea desde la puerta. Es la promesa de '
                'la novicia. La mía es acompañarla.',
                'La Iglesia enseña que el Dios Manolo murió porque quiso, para darnos la Noche y el descanso. No hay que '
                'llorarlo: hay que agradecérselo.',
                'Antes los peregrinos parábamos en Espigal a comer pan del trigo de Solmeria. Ahora en Espigal no queda '
                'nadie. Dicen que el pozo... no, mejor no lo digo.']),
    dict(k='ines', name='Inés, la novicia', road=('castillo_gris', 'puerta_sol'), at=0.52, wait=(30, 60), speed=40,
         look=_look(S2, (226, 222, 206), (200, 194, 176), hair=(60, 40, 30), robe=True, scale=0.9),
         amb=['Sor Brígida, ¿falta mucho?', 'Me duelen los pies, pero no lo digo.'],
         lines=['¿Tú también vas a Solmeria? Dicen que allí siempre es de día. A mí la Noche me da miedo, aunque la '
                'Iglesia diga que es un regalo.',
                'Sor Brígida no lo sabe, pero en el Castillo vi a un señor muy viejo con corona que no se movía. Igual era '
                'una estatua. Igual no.']),
    dict(k='junco', name='Junco, herbolario de los Descendientes', road=('ruinas_primeros', 'aldea_desc'), at=0.4,
         wait=(15, 35), speed=46, look=_look(S3, (96, 110, 70), (80, 74, 56), hair=(50, 60, 40), braids=True, carry=True),
         amb=['Esta no. Esta tampoco. Esta... esta sí.', 'Las Ruinas cantan cuando llueve. Nadie me cree.'],
         lines=['¿Vienes de Brezal? ¿Conoces a Mirla? Es de los nuestros, aunque viva fuera. Es la única que aún lee '
                'lo que escribieron los Primeros.',
                'Recojo raíz de ceniza junto a las Ruinas. Solo crece donde los Primeros enterraban algo. Nadie sabe qué.',
                'Los cazadores del Rey sueltan a los perros por el bosque. A mí me conocen. A ti no te conocen: ten '
                'cuidado.']),
    dict(k='tadeo', name='Tadeo, el pescador del río', road=('brezal', 'recodo'), at=0.6, wait=(30, 60), speed=44,
         look=_look(S4, (90, 84, 70), (70, 66, 58), hair=(160, 150, 140), helm='capucha', head=(110, 96, 70)),
         amb=['Hoy pican. Lo noto en la rodilla.', 'El río trae de todo. Algunas cosas, mejor que siga llevándoselas.'],
         lines=['Bajo al Recodo a echar la red. La noche de la Cosecha vi una hoguera allí, en la orilla, y a nadie '
                'al lado. Una hoguera muy bien hecha. De soldado.',
                'Al día siguiente el río bajaba rojo y con trigo. Trigo de Espigal. No pesqué nada en una semana: no '
                'tenía estómago.']),
    # =========================================================== Acto II, II-c: el camino de los Palafitos a la Barca Varada
    # Casta es la madre del eco de la Garita del Diezmo (ecos.py, «Treinta y siete»): le faltaron tres velas y se llevaron
    # a su hija, Alondra. Desde entonces anda cada día hasta la garita a preguntar por ella.
    dict(k='casta', name='Casta, de los Palafitos', road=('palafitos', 'barca_varada'), at=0.3, wait=(40, 80), speed=38,
         de_only=('alo', {0}),                # cuando vuelve Alondra se queda en casa ('casta_casa', desierto.py)
         look=_look(S2, (110, 96, 70), (80, 70, 56), hair=(60, 40, 30), robe=True, carry=True),
         amb=['Alondra... Alondra...', 'Cuarenta velas. Las he contado tres veces.'],
         lines=['¿Vienes de la Catedral? ¿Has visto a una niña de nueve años, con trenzas? Se llama Alondra. Canta regular. '
                'Canta regular, de verdad.',
                'Le faltaron tres velas a mi diezmo. Tres. Y se la llevaron por las tres velas. Ahora pago cuarenta cada '
                'luna nueva, las cuarenta, por si me la devuelven.',
                'En la garita me dicen que está bien, que canta para la Santa, que es un honor. Y yo les doy las gracias. '
                '¿Qué otra cosa les voy a dar?']),
    # el Hermano Cirilo sube la cera del diezmo a la Catedral; fue amigo de Odo y no quiere saber nada de las barcas
    dict(k='cirilo', name='Hermano Cirilo, el cerero', road=('palafitos', 'barca_varada'), at=0.75, wait=(25, 50),
         speed=42, look=_look(S3, (220, 214, 196), (200, 194, 176), hair=(110, 90, 70), robe=True, helm='capucha',
                              head=(230, 226, 210), sash=(186, 46, 40), carry=True),
         amb=['Velas a la Catedral, velas a la Catedral...', 'Bendita sea la Llama. Y bendita la mula que no tengo.'],
         lines=['Subo la cera del diezmo a la Catedral. La Madre Ilse gasta mucha cera. Más cada año. No sé en qué: en la '
                'nave no hay tantas velas.',
                'No me preguntes por el Hermano Odo. Era mi amigo. Dicen que robó una niña. Odo no robaba ni las migas del '
                'refectorio.',
                'Las barcas blancas no son cosa mía, ¿eh? Yo llevo velas. Solo velas. Y no bajo al sótano: el Hermano '
                'Bastian no deja.']),
    # =========================================================== Acto III, III-a: el Camino de los Peregrinos
    # Bernarda, viuda de Solmeria: baja a Arena Eterna a ver a su hijo, que se vendió a la escuela de gladiadores para
    # pagarle a ella el entierro del padre. Dejó los zapatos en el Fielato.
    dict(k='bernarda', name='Bernarda, la peregrina', road=('catedral', 'arena_eterna'), hasta='garganta', at=0.4, wait=(20, 40), speed=36,
         look=_look(S1, (120, 104, 84), (90, 78, 64), hair=(170, 166, 160), robe=True, kerchief=(200, 190, 170)),
         amb=['Quema. Quema. No quema. Quema.', 'Un día de arena. Un día lo aguanta cualquiera.'],
         lines=['¿Tú también has dejado los zapatos en el Fielato? A mí me pesaron la bolsa y dijeron que faltaba. Siempre '
                'falta.',
                'Bajo a ver a mi Bruto. Se vendió a la escuela de gladiadores para pagar el entierro de su padre. Si gana diez '
                'combates, es libre. Me escribió que lleva nueve.',
                'Dicen que en la Garganta hay una tormenta que no se va. Que dentro hay un hombre que te mira a la cara y, si '
                'no eres quien busca, te suelta. Yo no soy nadie. Pasaré.'],
         by_jd={'zahir': ['Se ha parado el viento. Treinta y cuatro años, dicen, y se ha parado hoy, que venía yo.',
                          'Me acerqué tres veces a la tormenta y tres veces di la vuelta. Ahora no tengo excusa: bajo a ver a '
                          'mi Bruto en cuanto se me pase el miedo a lo que me encuentre.']}),
]

for _v in VECINOS['brezal']:
    if _v['k'] in BY_BREZAL:
        _v['by'] = BY_BREZAL[_v['k']]


# H4c (castillo.py): el diezmo. Brezal sin Nico ni Liebre ('castillo') y con ellos de vuelta ('vuelta').
_BY_CG = {
    'remedios': {
        'castillo': ['Los tienen en el Castillo Gris, por el camino del norte. El carro de la Cosecha sale cuando se llene.',
                     'Delante de la puerta hay un caballero cojo con un martillo. Nos dejó dicho que te esperaba a ti.',
                     'Siete años entre Cosecha y Cosecha, y ni eso nos han dejado. Por una bestia que ya estaba muerta.'],
        'vuelta': ['Brezal no olvida, forastero. Ni lo malo ni lo bueno. Lo tuyo es de lo bueno.',
                   'Esa castellana de los cuervos... Dicen que nunca baja de su torre. Que los cuervos le cuentan todo.',
                   '¿La Perrera Real? Está en el Bosque Umbrío, al noroeste: el camino que sale del castillo hacia las Ruinas. Nadie que haya entrado ha vuelto para contarlo.',
                   'Aquí ya eres de los nuestros, forastero. Brezal cuida a los suyos. A su manera.'],
    },
    'fermina': {
        'castillo': ['No he abierto la posada. ¿Para qué? Nadie tiene hambre esta mañana.',
                     'Mi abuelo estuvo en ese castillo. Volvió sin una oreja. Tráelos con las dos, ¿eh?'],
        'vuelta': ['¡Sopa para todos! Hoy no cobro a nadie, y a ti no te cobro nunca más.',
                   'Liebre se ha comido tres tazones. Nico, cuatro. Ya están bien, ya.'],
    },
    'casilda': {
        'castillo': ['Hace treinta años se llevaron a los niños igual. Julián salió con la horca detrás del carro. Ya sabes cómo acabó.',
                     'Liebre me trae flores del brezal cada mañana. Esta mañana no ha venido.'],
        'vuelta': ['Liebre me ha traído flores esta mañana. Como siempre. Como si nada.',
                   'Julián estaría contento. No te conocía, pero estaría contento.',
                   '...¿Tú de dónde dices que vienes? Tienes la cara de alguien. De uno de los que se llevaron hace treinta años.'],
    },
    'benita': {
        'castillo': ['Primero Ruperto y ahora los niños. Esta casa da mala suerte a Brezal. Esta casa... el molino...',
                     'Dicen que fue por mi Ruperto. Que un pueblo que esconde una bestia paga antes. Yo no lo escondía: lo cuidaba.'],
        'vuelta': ['He molido mi primer saco. Me ha salido una harina gruesa, de pobre. Ruperto se habría reído.',
                   'Nico ha venido a ayudarme con la muela. Dice que ahora el molino da menos miedo.'],
    },
    'ambrosio': {
        'castillo': ['Las ovejas no han dormido. Han visto pasar las antorchas. Las ovejas saben cosas.',
                     'Liebre me ayudaba a contar las ovejas. Sin ella siempre me sale una de más.'],
        'vuelta': ['Ya me salen bien las cuentas de las ovejas. Liebre ha vuelto.',
                   '♪ Por el brezal va la luna, por el brezal va... y los niños con ella. ♪'],
    },
    'tome': {
        'castillo': ['Han pisoteado mis coles con los caballos. Eso es lo de menos. Eso es lo de menos...'],
        'vuelta': ['Nico me ha pedido perdón por las coles que pisaron los caballos. ¡Como si hubiera sido él! Buen chico.'],
    },
    'nico': {
        'vuelta': ['¡Tenías que ver a Liebre! Lloraba. ...Bueno, yo también, un poco. Pero menos.',
                   'El carcelero tenía las llaves colgadas del cinto, y hacía ruido como un gato con cascabel. Ya no hace ruido.',
                   'La señora de los cuervos no tenía cara de mala. Tenía cara de nada. Eso da más miedo.'],
        'libres': ['¡Hemos llegado antes que tú! ¡Te lo dijo Liebre!'],
    },
    'liebre': {
        'vuelta': ['¡He corrido todo el camino sin parar! Bueno, paré una vez. Dos.',
                   'En la torre del castillo había una luz y muchos cuervos. Los cuervos nos miraban. Todos a la vez.',
                   'Cuando sea mayor seré de la Guardia. ...No. Seré como tú.'],
        'libres': ['¡Te gané! ¡Llegué antes!'],
    },
}
# H4d/H4e: cuando ha caído Lady Corvina (lo que se dice del Bosque Umbrío y de su guardián)
_BY_CORVINA = {
    'remedios': ['Dicen que los cuervos se fueron todos a la vez, hacia el Umbrío. El cielo se puso negro un buen rato.',
                 'Si vas al Umbrío, ve por el camino del castillo y no te salgas. El bosque tiene guardián, y no le gusta la gente del Rey.'],
    'casilda': ['Mi madre decía que en la linde del Umbrío vive un ciervo grande como una casa, con musgo en vez de pelo. '
                'Que guarda el bosque desde antes de que hubiera reyes.',
                'Los cazadores del Rey fueron a por ese ciervo cuando yo era niña. Volvieron menos de los que fueron.'],
    'fermina': ['Un carretero ha brindado por ti en la posada. Luego se ha ido corriendo, por si alguien lo había visto brindar.'],
    'nico': ['¿Vas a ir a la Perrera? ¡Llévame! ...Vale, no. Pero luego me cuentas cómo es el perro.'],
    'liebre': ['Los cuervos se han ido todos. La torre del castillo ya no tiene luz.'],
    'ambrosio': ['Las ovejas miran hacia el noroeste. Hacia el bosque. Las ovejas saben cosas.'],
}
for _k, _lines in _BY_CORVINA.items():
    _BY_CG.setdefault(_k, {})['corvina'] = _lines
# H4f: cuando ha caído Lisandro (el perro del Rey ya no come)
_BY_LISANDRO = {
    'remedios': ['¿El perro del Rey era un hombre? ...Que no se entere nadie en Brezal. Aquí ya tenemos bastante con lo nuestro.',
                 'Te veo distinto, forastero. Como si llevaras una vela encendida por dentro.'],
    'casilda': ['Julián siempre decía que el perro del Rey no era un perro. Nadie le hizo caso. Como siempre.',
                'Hueles a pan recién hecho. No, no es eso. Hueles a mañana temprano.'],
    'nico': ['¿Era grande? ¿Muy grande? ¿Tenía dientes así? ...¿Por qué pones esa cara?',
             'Liebre dice que el perro del Rey ya no tendrá hambre nunca más. ¿Es verdad?'],
    'liebre': ['Ayer soñé con un niño con collar que corría por el brezal. Se reía. ¿Es raro?'],
    'benita': ['Ruperto se volvió bestia con un Resquicio. Y tú llevas uno dentro, ¿verdad? Se te nota en los ojos. Pero tú no te pudres.'],
    'ambrosio': ['Las ovejas ya no miran al bosque. Ahora te miran a ti. Las ovejas saben cosas.'],
    'fermina': ['En la posada dicen que la Perrera Real está vacía. Nadie se lo cree. Yo sí: te he visto entrar con otra cara.'],
}
for _k, _lines in _BY_LISANDRO.items():
    _BY_CG.setdefault(_k, {})['lisandro'] = _lines
for _v in VECINOS['brezal']:
    for _beat, _lines in _BY_CG.get(_v['k'], {}).items():
        _v.setdefault('by', {})[_beat] = _lines
    if _v['k'] in ('nico', 'liebre'):
        _v['hide'] = {'diezmo', 'castillo'}           # se los ha llevado la Guardia

# ---------------------------------------------------------------- Acto II (2026-12-10, llama.py): Odo y Garza
import ebano as _EB
VECINOS['brezal'].append(_EB.VECINO)           # Ébano, la Dama de Cera (mundo lineal, paso 3): sube de nivel
import llama as _LL
VECINOS['brezal'] += [
    dict(k='odo', name='Hermano Odo', route=[('7', 3, 2)], only=set(_LL.EN_BREZAL), wait=(0, 1),
         look=_look(S2, (196, 186, 164), (120, 110, 96), hair=(70, 56, 44), robe=True, sash=(200, 120, 50),
                    handc=(230, 220, 205)),
         lines=['No grites, por favor. Soy el Hermano Odo, de la Catedral de la Llama Velada. Era maestro del coro. Del '
                'coro de los niños.',
                'Cada luna nueva bajan barcas blancas por la Ciénaga y se llevan a los niños que cantan bien. «Para '
                'cantarle a la Santa», dicen. A Madre Ilse, la Santa de Cera.',
                'Yo los preparaba. Les enseñaba las canciones. Nunca pregunté adónde iban después del último ensayo. '
                'Hasta que bajé a buscar a uno.',
                'Bajo la Catedral hay salas que no salen en ningún plano. Hay niños dentro de la cera, de pie, con la boca '
                'abierta. Cantando todavía, creo. No sé cómo.',
                'Garza iba a ser la siguiente. Me la llevé de noche; me quemé las manos con las velas de la puerta. Es de '
                'los Palafitos. Su abuela se llama Marisma.',
                'Yo no puedo volver a la Ciénaga: es el primer sitio donde me buscará la Iglesia. ¿Irías tú a los '
                'Palafitos? Que su abuela sepa que está viva.'],
         by={'palafitos': ['Sigue el camino del norte hasta que la tierra se vuelva agua. Los Palafitos están sobre la '
                           'Ciénaga. Pregunta por Marisma.',
                           'Garza no ha hablado desde que salimos. Solo tararea. La canción de la Santa. No sé quitársela.',
                           'Si ves barcas blancas, no te acerques. Las reman los Hermanos Sanguijuela.'],
             'libro': ['Un libro de cargas... déjame verlo. Es la letra del Hermano Bastian, el Inquisidor de la '
                       'Catedral. Él firmaba las listas del coro.',
                       '«La Madre pide más.» Lo decía igual en los ensayos: más alto, más limpio, más. Nunca era '
                       'suficiente para la Santa.',
                       'Si sigues el camino de las barcas, llegarás al Muelle de la Catedral. No vayas sin estar '
                       'preparado. Bastian no es un barquero.'],
             # II-f: ha caído la Madre Ilse; al final, dos opciones (client_llama.a2_vc_option)
             'santa': ['¿La Madre... ha caído? (Se sienta. Le tiemblan las manos quemadas.) Entonces se ha callado. Por '
                       'primera vez en veinte años no canta nadie ahí abajo.',
                       'Tengo el libro de cargas. Tú has visto la carta del Pontífice y los nombres de la pared. Con eso '
                       'basta. Con eso sobra.',
                       'Los peregrinos siguen subiendo a la Catedral a rezarle a la Santa. No saben que ya no está. No '
                       'saben lo que era.',
                       'Podría leérselo todo en el Atrio, delante de la Puerta Grande: las cargas, la carta, los nombres. '
                       'Que lo oigan de la boca de un monje de la Llama.',
                       'La Iglesia vendrá a por mí; a Ezequiel lo tapiaron por preguntar. O podría irme lejos con Garza y '
                       'no volver a abrir la boca. ¿Tú qué harías?'],
             'camino': ['¿Marisma vive? Gracias a la Llama. ...Perdón. Ya no sé a quién dar las gracias.',
                        '¿Los Hermanos Sanguijuela? Los vi en el muelle de la Catedral. Descargaban niños y cubos de '
                        'sangre. El Pontífice los saludaba por su nombre.',
                        'Cuando la Iglesia sepa que Garza está aquí, vendrá. Prefiero que estemos lejos antes.']}),
    dict(k='garza', name='Garza', route=[('7', 4, 2)], only=set(_LL.EN_BREZAL), wait=(0, 1),
         look=_look(S3, (80, 96, 84), (66, 72, 62), hair=(30, 26, 24), scale=0.7, braids=True),
         lines=['(Garza no te mira. Tararea muy bajito una canción sin letra.)',
                '(Se esconde detrás de Odo. Tiene cera seca en el pelo y en las uñas.)'],
         by={'camino': ['(Cuando le dices que su abuela la espera, Garza deja de tararear y te mira por primera vez.)',
                        '...¿La abuela ha hecho sopa de anguila? Odio la sopa de anguila. ...¿Ha hecho?'],
             'santa': ['(Garza mira a Odo, que no ha dicho nada desde que se lo has contado. Le coge la manga.)',
                       'La Santa me daba miedo. Pero cantaba bonito. ...¿Eso está mal?'],
             'libro': ['¿Pardal? ¿Pardal ha vuelto? (Se le escapa una sonrisa.) Pardal canta fatal. Le dije que no '
                       'cantara nunca, nunca, nunca.',
                       '(Ha vuelto a tararear, pero ya no es la canción de la Santa. Es otra, más vieja, de la Ciénaga.)']}),
]
_BY_ODO = {
    'fermina': {'odo': ['En el cuarto de arriba tengo a un monje y a una niña. Si alguien pregunta, son mis sobrinos. '
                        'Los dos. Sí, el calvo también.',
                        'El monje no come. La niña come por los dos y no dice ni pío. Algo les ha pasado ahí abajo, en la '
                        'Ciénaga.']},
    'remedios': {'odo': ['Un monje de la Llama escondido en mi pueblo. Lo que nos faltaba. Que se vaya antes de que la '
                         'Iglesia venga a buscarlo.',
                         'La Iglesia no perdona a los que se van. Lo sé de buena tinta. ...No me preguntes cómo.']},
}
_BY_ODO['fermina']['palafitos'] = _BY_ODO['fermina']['odo']
for _v in VECINOS['brezal']:
    for _beat, _lines in _BY_ODO.get(_v['k'], {}).items():
        _v.setdefault('by', {})[_beat] = _lines
for _v in VECINOS['palafitos']:
    if _v['k'] == 'marisma':
        _v['by'] = {'palafitos': ['La marea sube cuando la luna llora. Este mes ha llorado mucho.',
                                  '¿Vienes de Brezal? ¿Qué se te ha perdido en la Ciénaga?'],
                    'camino': ['Garza está viva. Lo digo en voz alta para creérmelo. Garza está viva.',
                               'Las barcas blancas vienen por el Camino de la Ciénaga, el de las estacas. Si vas, que '
                               'no te vean llegar.'],
                    'barcas': ['Dicen que en el embarcadero de los Sanguijuela ya no hay luz. ¿Has sido tú? ...Que la '
                               'marea te lo pague, porque yo no puedo.'],
                    'libro': ['¿Pardal, el de Fidel? ¡Toda la Ciénaga lo daba por perdido! Esta noche hay sopa de '
                              'anguila en todas las casas, quieran o no.',
                              '¿Un libro? Yo no sé leer. Pero si lo escribió la Iglesia, quémalo cuando acabes. Es lo '
                              'que ellos hacen con lo nuestro.']}
    if _v['k'] == 'anguilero':
        _v['by'] = {'camino': ['Las barcas blancas pasan por delante de mi casa cada luna nueva. Yo apago el candil y '
                               'no miro. Que la Llama me perdone. O que no.',
                               'Los Sanguijuela me compran anguilas para cebar las sanguijuelas. Nunca les he cobrado de '
                               'más. Nunca me he atrevido.',
                               'Mi chico, Pardal, lleva tres días sin volver de las nasas. Se habrá ido con los de la otra '
                               'orilla. Seguro que sí.'],
                    'libro': ['Me lo has traído. Me lo has traído de una jaula, y yo les vendía anguilas para cebar a '
                              'esos bichos. Para cebarlos con mi hijo.',
                              'No tengo nada que darte. Toma una anguila. ...No, toma dos.',
                              'Ya no vendo anguilas a nadie de la Iglesia. Que vengan a pedírmelas.']}
        _v['by']['barcas'] = _v['by']['camino']

# II-b: Pardal, el hijo de Fidel, vuelve a casa desde la barca blanca de los Sanguijuela
VECINOS['palafitos'].append(
    dict(k='pardal', name='Pardal', route=[('6', 1, 2), ('6', -1, 2)], wait=(2, 6), only=set(_LL.DESDE_LIBRO),
         look=_look(S3, (96, 104, 84), (70, 72, 60), hair=(46, 36, 28), scale=0.7),
         lines=['No he cantado. Ni una vez. Senén me pellizcaba para que cantara y yo nada. Mi padre dice que soy tonto. '
                'Mi padre llora mucho desde que he vuelto.',
                'En la barca había otros dos, más pequeños. Se los llevaron antes, en la barca de delante, a la Catedral. '
                'Cantaban muy bien.',
                '(Pardal te enseña a coger una anguila con las manos. Se le escapa. Se ríe por primera vez.)']))

# los niños, en la celda del Castillo Gris (solo mientras están presos)
_kid = {v['k']: v for v in VECINOS['brezal'] if v['k'] in ('nico', 'liebre')}
VECINOS['cg_calabozos'] = [          # los calabozos del castillo (una planta, plantas.py)
    dict(_kid['liebre'], k='liebre_celda', route=[('N', 0, 0)], only={'castillo'}, loop=False, hide=set(), by=None,
         lines=['¡Sácanos! ¡Las llaves las tiene el gordo!'],
         amb=['¡Eh! ¡Aquí! ¡Estamos aquí!', '¡Que alguien abra!', 'Nico, no llores, que los de Brezal no lloran.']),
    dict(_kid['nico'], k='nico_celda', route=[('N', 1, 1)], only={'castillo'}, loop=False, hide=set(), by=None,
         lines=['No lloro. Es que hay mucho polvo.'],
         amb=['No lloro. Es el polvo.', '¿Eres tú? ¿El de la espada?', 'Tengo hambre...']),
]

# ---------------------------------------------------------------- II-f (2026-12-12, llama.py): la decisión de Odo
# en el Atrio de la Catedral (casillas del plano de catedral.py): Odo, delante de la Puerta Grande, y los peregrinos
_ATRIO = set(['atrio'])
_DESDE_ATRIO = set(['atrio', 'martir'])
VECINOS['catedral'] = [
    dict(k='odo_atrio', face='odo', name='Hermano Odo', route=[_LL.ATRIO_ODO], only=_ATRIO, wait=(0, 1),
         look=_look(S2, (196, 186, 164), (120, 110, 96), hair=(70, 56, 44), robe=True, sash=(200, 120, 50),
                    handc=(230, 220, 205)),
         lines=['Ya están subiendo. Mira cuántos: vienen a oír cantar a la Santa. Les voy a dar otra cosa que oír.',
                'Tengo el libro en una mano y la carta en la otra. Me tiemblan las dos. Cuando estés listo, empiezo.'],
         amb=['(Repite los nombres en voz baja, para no equivocarse.)', 'Tomé. Brizna. Lucía...']),
    # 'martir': sentado en el escalón de la Puerta Grande, donde le dio la saeta; los peregrinos no lo dejan solo
    dict(k='odo_martir', face='odo', name='Hermano Odo', route=[(_LL.ATRIO_ODO[0], _LL.ATRIO_ODO[1] + 1)],
         only=set(['martir']), wait=(0, 1),
         look=_look(S2, (196, 186, 164), (120, 110, 96), hair=(70, 56, 44), robe=True, sash=(200, 120, 50),
                    handc=(230, 220, 205), crouch=9),
         lines=['(Está sentado en el escalón, con la cabeza apoyada en la Puerta Grande. Tiene los ojos cerrados y la boca '
                'un poco abierta, como si fuera a dar la nota.)',
                '(Alguien le ha puesto el libro de cargas sobre las rodillas, y un cirio encendido a cada lado.)'],
         amb=['(Los peregrinos repiten los nombres a su alrededor, muy bajo.)']),
    # Dorotea, lavandera del Puerto de Limhaven: hace seis años se llevaron a su Mateo «para cantarle a la Santa». Sube
    # cada primavera a oír al coro desde el Atrio; cree que una de las voces es la de él (y lo era)
    dict(k='dorotea', name='Dorotea, la lavandera', route=[(30, 87)], only=_DESDE_ATRIO, wait=(0, 1),
         look=_look(S1, (150, 120, 120), (90, 80, 80), hair=(110, 80, 60), kerchief=(200, 190, 170), robe=True),
         lines=['Subo cada primavera desde el Puerto. Mi Mateo canta en el coro de la Santa, ¿sabe? Desde los siete años.',
                'No me dejan verlo: los del coro no salen. Pero desde aquí se le oye. Yo sé cuál es su voz.'],
         by={'martir': ['Lo oía. Todos estos años lo he oído cantar ahí abajo, y me parecía bonito.',
                        'Voy a bajar. Voy a bajar a la sala esa de la cera y lo voy a encontrar, aunque sea de cera. Me '
                        'lo llevo a casa.',
                        'El monje dijo su nombre delante de todos. Nadie había dicho su nombre en seis años.']}),
    # Baldomero, peregrino viejo: ha subido cuarenta veces la Escalinata, de rodillas las diez últimas
    dict(k='baldomero', name='Baldomero, el peregrino', route=[(27, 93)], only=_DESDE_ATRIO, wait=(0, 1),
         look=_look(S3, (120, 110, 90), (90, 84, 70), hair=(200, 200, 196), robe=True, helm='capucha',
                    head=(120, 110, 90)),
         lines=['Cuarenta veces he subido esta escalera. Las diez últimas, de rodillas. La Santa cura lo que tocas con su '
                'cera.',
                '¿Quién es ese monje? ¿Qué hace con un libro delante de la Puerta Grande?'],
         by={'martir': ['(Se ha quitado la concha de peregrino del cuello y la deja en el escalón, junto a la sangre.)',
                        'Cuarenta veces. Y en la cera que me llevaba a casa iban ellos.',
                        'Bajaré la escalera de pie. Por primera vez en diez años, de pie.']}),
    # Rosalía vende cirios al pie de la Escalinata; la cera se la daban los de la Cerería, «de la buena»
    dict(k='rosalia', name='Rosalía, la de los cirios', route=[(33, 95)], only=_DESDE_ATRIO, wait=(0, 1),
         look=_look(S2, (170, 140, 90), (110, 90, 60), hair=(60, 40, 30), kerchief=(150, 60, 50)),
         lines=['¡Cirios bendecidos! ¡Cera de la Catedral, de la buena! Ya se lo he dicho: de la buena.',
                'Me la dan los Hermanos de la Cerería. Huele distinto a la de abejas. Más dulce.'],
         by={'martir': ['He tirado los cirios por la Escalinata. Todos. Rodaban como...',
                        'Más dulce. Yo decía «más dulce». Que la Llama me perdone. Que no me perdone.']}),
    # el Hermano Celso, novicio de la Catedral: se escondió en el Atrio cuando cayó Bastian; Odo le enseñó a leer
    dict(k='celso', name='Hermano Celso, el novicio', route=[(36, 84)], only=_DESDE_ATRIO, wait=(0, 1),
         look=_look(S1, (150, 130, 104), (110, 96, 80), hair=(150, 100, 60), robe=True, sash=(200, 120, 50)),
         lines=['Hermano Odo... ¡está vivo! Dijeron que lo habían quemado en el Quemadero. Él me enseñó a leer, ¿sabes?',
                'Yo no bajaba nunca. Los novicios no bajamos. Me lo creo todo. Ojalá no me lo creyera.'],
         by={'martir': ['(Se ha quitado el hábito. Lo ha doblado con cuidado, como le enseñaron, y lo ha dejado junto '
                        'a Odo.)',
                        'Él me enseñó las letras. Yo se las enseñaré a otros. Con este libro, para empezar.',
                        'Los Hermanos de la Casa de la Inquisición se han encerrado. Nadie sube a sacarlos. Nadie sube a '
                        'obedecerlos, tampoco.']}),
]
# Garza vuelve con su abuela (en los dos finales)
VECINOS['palafitos'].append(
    dict(k='garza_casa', face='garza', name='Garza', route=[('4', -2, 1), ('4', 1, 2)], wait=(3, 7),
         only=set(_LL.FINAL) | {'atrio'},
         look=_look(S3, (80, 96, 84), (66, 72, 62), hair=(30, 26, 24), scale=0.7, braids=True),
         lines=['La abuela me hace sopa de anguila todos los días. Ya no la odio tanto.',
                '(Garza tararea mientras desenreda una red. Es una canción de la Ciénaga, de las de remar.)'],
         by={'martir': ['Fermín me dijo que Odo se había ido lejos. Fermín miente fatal.',
                        '(Garza canta. Bajito, mal a propósito, como Pardal. Luego se ríe y canta bien.)'],
             'huida': ['Odo se ha ido con los de los gigantes de piedra. Dice que allí le dejan enseñar letras a los '
                       'niños, pero sin cantar.',
                       'Vino un hombre de la Iglesia a preguntar por él. La abuela le tiró la sopa.']}))
# si huye: con los Descendientes, junto a Oren, el escriba
VECINOS['aldea_desc'].append(
    dict(k='odo_desc', face='odo', name='Hermano Odo', route=[('6', -2, 2)], only=set(['huida']), wait=(0, 1),
         look=_look(S2, (150, 140, 120), (110, 100, 86), hair=(70, 56, 44), robe=True, handc=(230, 220, 205)),
         lines=['Aquí no hay velas. Encienden el fuego con boñiga y huele fatal. Duermo como no dormía desde niño.',
                'Le enseño las letras a los niños de la aldea. Me han hecho prometer que nunca les enseñaré a cantar.',
                'Tengo el libro de cargas guardado bajo una piedra. Cada noche pienso en él. Cada noche lo dejo donde '
                'está.',
                'La Iglesia ha pegado carteles: «Odo, el ladrón de niños». ...No les falta razón. Me llevé a una.']))
_BY_F = {
    'fermina': {'santa': ['Dicen que la Santa de la Catedral se ha derretido. El monje de arriba no ha bajado a cenar. '
                          'La niña, sí.'],
                'atrio': ['Mi Fermín se ha llevado a la niña a los Palafitos, con su abuela. El monje se ha ido antes de '
                          'que amaneciera. Ha dejado la cama hecha.'],
                'martir': ['Lo han matado. En el Atrio, delante de todos. A un monje que no comía.',
                           'Ha llegado un peregrino con una copia del libro. La gente la copia otra vez y se la pasa. En '
                           'la Oveja Negra la leemos en voz alta, por las noches.'],
                'huida': ['El monje se fue al norte de noche, con la niña de la mano. Ha dejado pagada la cuenta. Con '
                          'cera, pero pagada.',
                          'Ha venido la Iglesia a pegar carteles: «Odo, ladrón de niños». Fermín los ha pegado del revés.']},
    'remedios': {'martir': ['Han matado al monje en su propia Catedral. Y ahora los de la Ciénaga no dejan pasar las '
                            'barcas de la Iglesia. Nadie les paga el diezmo.',
                            'Yo dije que se fuera. ...Ojalá le hubiera dicho otra cosa.'],
                 'huida': ['El monje se ha ido, por fin. La Iglesia sigue como siempre: el mismo sermón, el mismo '
                           'diezmo. A lo mejor eso es lo que queríamos.']},
}
for _v in VECINOS['brezal']:
    for _beat, _lines in _BY_F.get(_v['k'], {}).items():
        _v.setdefault('by', {})[_beat] = _lines
for _v in VECINOS['palafitos']:
    if _v['k'] == 'marisma':
        _v['by']['martir'] = ['Me la trajo un tal Fermín, con los zapatos llenos de barro. A mi Garza. Ahora come.',
                              'El monje que la salvó ha muerto en la Catedral, dicen. Esta noche la Ciénaga apaga las '
                              'velas de la Iglesia y enciende las suyas.',
                              'Ya no pasan barcas blancas. Las hemos hundido. Todas.']
        # II-g: la Reina de Aguaclara (misiones 'reina'). Desde que vuelve Pardal te cuenta lo de la marea; al caer la
        # reina, el agua baja
        _v['by']['libro'] = _v['by']['libro'] + [
            'La marea sube cada luna un poco más. Los palafitos de abajo ya tienen el agua en la puerta, y las estacas de '
            'mi abuelo no se ven desde que yo era moza.',
            'Al noroeste del camino de las barcas está la Ciudad hundida. Aguaclara, la llamaban. Su reina se ahogó con '
            'ella, y desde entonces el agua sube y baja con su respiración. Si alguien la hiciera descansar...']
        _v['by_jd'] = {'reina': ['Esta mañana se veían las estacas de mi abuelo. Las de abajo. Todas. Llevaba cincuenta '
                                 'años sin verlas.',
                                 'Dicen los pescadores que en Aguaclara el agua ya no sube. Que se ve el fondo del puerto. '
                                 'La reina era de las nuestras, ¿sabes? Del lago. Que descanse.']}
        _v['by']['huida'] = ['Me la trajo el monje de la mano. Lloraba él más que ella.',
                             'La Iglesia dice que la Santa murió de pena y que la mató un desertor. A los de aquí nos da '
                             'igual lo que diga la Iglesia. A los de fuera, no.']

# ---------------------------------------------------------------- Sir Aldren, en su hoguera del Recodo (II-f3)
# Tras el prólogo se queda aquí con Ceniza toda la historia (mundo.py, la gracia «Hoguera de Aldren»). 'after_pro': no
# sale hasta que acaba el prólogo (el prólogo lo dibuja a su manera). Al final del Acto II te cuenta tu origen
# (llama.ORIGEN); después se baja la capucha ('look_origen') y dice 'by_origen' (client_molino.mol_lines).
_ALDREN = dict(helm='capucha', head=(52, 54, 62), skin=(200, 160, 130), bw=1.1, shw=1.1, armc=(60, 62, 70),
               handc=(50, 50, 56), legc=(50, 52, 58), bootc=(36, 34, 36), cape=(46, 48, 56), robe=True, scale=1.05)
VECINOS['recodo'] = [
    dict(k='aldren', name='Sir Aldren', route=[('D', 0, 0)], wait=(0, 1), after_pro=True, look=dict(_ALDREN),
         look_origen=dict(_ALDREN, helm=None, skin=(168, 150, 136), hair=(150, 150, 146)),
         lines=['Siéntate si quieres. El fuego es de todos.',
                '¿Te curó Mirla la herida? Bien. Es buena. Mejor de lo que ella cree.',
                'Ceniza te echa de menos. Es mentira: Ceniza no echa de menos a nadie. Pero te mira cuando pasas.',
                'No me preguntes quién soy. Todavía no.'],
         amb=['(Atiza el fuego con un palo.)', '(Ceniza resopla. Aldren le da una manzana arrugada.)'],
         by={'lisandro': ['Te has tragado un Resquicio y sigues entero. ...No, no me sorprende. Siéntate.',
                          'El perro del Rey tenía nombre, ¿sabes? Lisandro. Le gustaban las manzanas.',
                          'No me preguntes cómo lo sé. Todavía no. Cuando acabes lo de la Catedral, vuelve.'],
             'santa': ['Así que la Santa se ha derretido. Cuidaba de los huérfanos, antes. Mucho antes.',
                       'Cuando acabes con lo del monje, vuelve. Tengo que contarte algo y no sé por dónde empezar.']},
         by_origen=['Ya lo sabes todo. Bueno: todo lo que sé yo, que es menos de lo que parece.',
                    'Ramiro, en el Gran Coliseo del desierto. Empieza por él. Y no le dejes ganar: lleva mil años sin '
                    'poder perder.',
                    'Ceniza y yo nos quedamos aquí. Alguien tiene que tener el fuego encendido para cuando vuelvas.']),
]

# =============================================================== Acto III, III-a: el Carro de los Santos (desierto.py)
_ALONDRA = _look(S2, (222, 212, 184), (200, 188, 160), hair=(60, 40, 30), braids=True, scale=0.68)
_CASTA = _look(S2, (110, 96, 70), (80, 70, 56), hair=(60, 40, 30), robe=True)
VECINOS['carro_santos'] = [
    # Alondra, la hija de Casta: salió andando de la cera con el sol del mediodía. Se queda con los dos que no pudieron
    dict(k='alondra', name='Una niña con cera en el pelo', route=[('4', 0, 0)], de_only=('alo', {0}), wait=(0, 1), look=_ALONDRA,
         lines=['¿Eres de los del carro? ...No. Ellos no miran a la cara.',
                'Me dormí en la Catedral y me desperté aquí. Se me había caído la cara al suelo. Bueno: la de cera.',
                'Los otros dos echaron a andar hacia el agua. Yo me quedo con estos, para que no estén solos.',
                'Canto regular. Lo dijo un señor en una mesa y lo apuntó. Por eso me pusieron detrás, con los chicos.'],
         amb=['(Tararea una canción y se para siempre en la misma nota.)']),
    dict(k='eladio', name='Don Eladio, peregrino', route=[('4', 2, 1)], de_only=('alo', {0}), wait=(0, 1),
         look=_look(S1, (150, 130, 100), (110, 96, 76), hair=(200, 196, 188), robe=True, sash=(120, 90, 60)),
         lines=['Bajaba a Arena Eterna a comprar una bendición. En el Fielato me dejaron sin zapatos, y aquí me encontré a '
                'esta niña tapándoles la cara a dos muertos con un pañuelo.',
                'No me dice de quién es. Solo que su madre hacía velas y que le faltaban tres.',
                'Le doy mi sombra. Es lo único que no me pesaron.']),
]
VECINOS['palafitos'] += [
    dict(k='casta_casa', face='casta', name='Casta, de los Palafitos', route=[('4', 15, -1)], de_only=('alo', {1}), wait=(0, 1),
         look=_CASTA,
         lines=['Canta regular. ¿La oyes? Regular. No se lo digas a nadie: aquí cantamos todos fatal.',
                'Cuarenta velas pagaba, cada luna nueva, por si me la devolvían. Y me la ha traído un señor sin zapatos.',
                'El viejo Eladio duerme en casa. Le estoy haciendo unos zuecos. Grandes. Esos no los cuelgo del árbol.'],
         amb=['♪ ...regular, regular... ♪']),
    dict(k='alondra_casa', face='alondra', name='Alondra', route=[('4', 17, -2)], de_only=('alo', {1}), wait=(0, 1), look=_ALONDRA,
         lines=['Mi madre me ha dado cuarenta abrazos. Dice que los ha contado. Yo conté treinta y siete.',
                'A los del carro les hicimos una casa de piedras. Don Eladio puso la puerta mirando al agua.',
                'Todavía me sale cera de las orejas.'],
         amb=['(Canta. La canción entera, hasta el final.)']),
]
