# -*- coding: utf-8 -*-
"""Modo historia, Acto II «La Llama Velada» (H6): la historia del Hermano Odo y de Garza (datos; servidor en
server_llama.py, cliente en client_llama.py). Plan acordado con el usuario el 2026-12-10 (DESARROLLO.md).

Odo era maestro del coro de niños de la Catedral de la Llama Velada. Cada luna nueva bajan por la Ciénaga barcas blancas
que se llevan a los niños que cantan bien «para cantarle a la Santa», Madre Ilse. Odo bajó a buscar a uno y los vio:
de pie dentro de la cera, bajo la Catedral. Garza, una niña de los Palafitos, iba a ser la siguiente; se la llevó de
noche y se quemó las manos con las velas de la puerta. Llega a Brezal escondido después de que caiga Lisandro.

Etapas (se guardan en la partida como 'acto2'):
- 'nada': antes de vencer a Lisandro.
- 'odo': Odo y Garza se esconden en la Oveja Negra, en Brezal. Fermín y Fermina lo cuentan.
- 'palafitos': le has dicho a Odo que irás a los Palafitos a contárselo a Marisma, la abuela de Garza.
- 'camino': Marisma te ha hablado de las barcas blancas y de los Hermanos Sanguijuela (II-b).
- 'barcas': han caído los Hermanos Sanguijuela en su embarcadero (jefes.py, arena 'embarcadero').
- 'libro': has mirado en la barca blanca: sacas a Pardal de la jaula y te llevas el libro de cargas.
II-f (2026-12-12), la decisión de Odo (HISTORIA.md, 2.6):
- 'santa': ha caído la Madre Ilse. Odo, en la Oveja Negra, duda entre leerlo todo en el Atrio de la Catedral o huir.
- 'atrio': le has dicho que lo lea. Te espera en el Atrio con los peregrinos; Fermín ha llevado a Garza con su abuela.
  Al leer los nombres salen los Hermanos de la Llama de la Casa de la Inquisición: la emboscada (server_llama).
- 'martir': Odo muere en el Atrio con una saeta en el costado, y los peregrinos repiten los nombres: la gente se levanta.
- 'huida': le has dicho que huya. Deja a Garza con Marisma y se esconde con los Descendientes. Vive; la Iglesia sigue.
'martir' y 'huida' son finales (los dos cuentan como «a2>=martir»).
"""
STAGES = ['nada', 'odo', 'palafitos', 'camino', 'barcas', 'libro', 'santa', 'atrio', 'martir', 'huida']
IDX = {s: i for i, s in enumerate(STAGES)}

# los momentos en que Odo y Garza están en Brezal (client_vecinos: 'only')
EN_BREZAL = ['odo', 'palafitos', 'camino', 'barcas', 'libro', 'santa']
FINAL = ('martir', 'huida')
# desde que vuelve Pardal (II-b) hasta el final (las etapas que se añadan después también cuentan)
DESDE_LIBRO = STAGES[STAGES.index('libro'):]

GOALS = {
    'odo': 'Busca al monje escondido en la Oveja Negra, en Brezal',
    'palafitos': 'Ve a los Palafitos, en la Ciénaga, y busca a Marisma',
    'camino': 'Busca las barcas blancas en el Camino de la Ciénaga',
    'barcas': 'Mira en la barca blanca del embarcadero',
    'santa': 'Cuéntale al Hermano Odo, en Brezal, que la Santa ha caído',
    'atrio': 'Ve al Atrio de la Catedral: Odo va a leer las pruebas',
}

# II-b: lo que hay en la barca blanca (marca 3 del plano del embarcadero, sitios.py). Pardal es el hijo de Fidel, el
# anguilero de los Palafitos, que les vendía anguilas a los Sanguijuela para cebar las sanguijuelas.
BARCA = [
    ('La barca blanca', '(Bajo la lona hay una jaula de mimbre, de las de llevar gallinas. Dentro, un niño de diez años con '
                        'una vela apagada entre las manos, que no te mira.)'),
    ('Pardal', 'No he cantado. No he cantado nada, de verdad. Senén dice que si no canto me toca la tinaja.'),
    ('Pardal', '...¿Se han muerto? ¿Los dos? Entonces me voy a casa. Mi padre es Fidel, el de las anguilas. Él les vendía '
             'las anguilas. No sabía para qué eran.'),
    ('La barca blanca', '(Debajo del banco del remero, envuelto en hule, hay un libro de cargas. Letra de monje, '
                        'cuidadosa. Cada luna nueva, lo mismo:)'),
    ('Libro de cargas', '«Al Muelle de la Catedral, para el Hermano Bastian: tres niños que cantan; doce cubos de sangre de '
                        'santo. Pagado en cera bendita.» Y en el margen, con otra letra: «La Madre pide más. Siempre más.»'),
]
GOAL_LIBRO = None          # II-c/II-d: el camino sigue hacia la Catedral

# lo que se dice al elegir la opción (quién, frase), en orden; el cliente lo pasa con [E]
ACEPTA_ODO = [
    ('Hermano Odo', 'Gracias. No sé cómo se dan las gracias a alguien con la cara de los carteles, pero gracias.'),
    ('Hermano Odo', 'Sigue el camino del norte, pasa la aldea de los Descendientes y baja por el Paso del Espinazo '
                    'hasta que la tierra se vuelva agua. Los Palafitos están sobre la Ciénaga. Pregunta por Marisma.'),
    ('Hermano Odo', 'Toma: la llave de la cancela del Espinazo. La Iglesia cerró el paso para que nadie de la Ciénaga '
                    'suba a contar nada. Yo tenía llave por el coro: por ahí subimos Garza y yo, de noche.'),
    ('Hermano Odo', 'Y si ves barcas blancas, no te acerques. Las reman los Hermanos Sanguijuela.'),
]
ACEPTA_MARISMA = [
    ('La vieja Marisma', '¿Viva? ¿Mi Garza está viva? ...Cantaba como un mirlo. Ese fue su pecado. La subieron a la barca '
                         'blanca con una vela en las manos y una canción que no era nuestra.'),
    ('La vieja Marisma', 'Las barcas vienen por el Camino de la Ciénaga, el de las estacas, cada luna nueva. Las reman dos '
                         'hermanos que crían sanguijuelas: los Hermanos Sanguijuela.'),
    ('La vieja Marisma', 'Le venden sangre a la Iglesia, «sangre de santo», y le llevan niños. Nadie aquí se atreve con '
                         'ellos: uno te sujeta y el otro te chupa.'),
    ('La vieja Marisma', 'Si vas a la Catedral, tendrás que pasar por su camino. Mátalos. Y que la marea se lleve sus barcas.'),
]

# ---------------------------------------------------------------------------------------------- II-f: la decisión de Odo
# en la Oveja Negra, tras oír todo lo que dice en 'santa' (vecinos.py), dos opciones: [1] y [2]
OPC_ATRIO = '«Léelo en el Atrio. Yo te guardo la espalda»'
OPC_HUIDA = '«Vete lejos con Garza. Que no te encuentren»'
ACEPTA_ATRIO = [
    ('Hermano Odo', 'Sí. Ya he callado bastante. Toda la vida enseñando a cantar a los niños, y yo sin voz.'),
    ('Hermano Odo', 'Fermín llevará a Garza con su abuela, a los Palafitos. Que no me vea subir.'),
    ('Hermano Odo', 'Te espero en el Atrio, a la hora en que suben los peregrinos. Si viene la Iglesia, que me encuentre '
                    'hablando.'),
]
ACEPTA_HUIDA = [
    ('Hermano Odo', '...Sí. Un muerto no le enseña a nadie a leer. Y Garza ya ha perdido bastante.'),
    ('Hermano Odo', 'La dejaré con Marisma, en los Palafitos, y seguiré hacia la aldea de los Descendientes. Mirla dice '
                    'que allí no entra la Iglesia: no tienen nada que le interese.'),
    ('Hermano Odo', 'Guárdame el libro de cargas. Algún día alguien tendrá que leerlo en voz alta. Ojalá no sea yo.'),
]

# en el Atrio ('atrio'): hablando con Odo, [1] para que empiece. Lo lee delante de la Puerta Grande; con la última frase
# salen los Hermanos de la Casa de la Inquisición (el cliente manda ['a2', 'iglesia'] y el servidor los suelta)
OPC_LEER = '«Empieza. Estoy aquí»'
LECTURA = [
    ('El Atrio', '(Hay una veintena de peregrinos en el Atrio, con sus cirios. Han subido a rezarle a la Santa y se han '
           'encontrado la Puerta Grande abierta y el presbiterio vacío.)'),
    ('Hermano Odo', '¡Hermanos! Me llamo Odo. Fui maestro del coro de esta Catedral. Escuchadme, y luego rezad lo que '
                    'queráis.'),
    ('Hermano Odo', '«Al Muelle de la Catedral, para el Hermano Bastian: tres niños que cantan; doce cubos de sangre de '
                    'santo. Pagado en cera bendita.» Cada luna nueva, lo mismo. Este es el libro.'),
    ('Hermano Odo', '«Que sean niños, que canten afinado y que no hayan conocido otra madre. La cera guarda la voz cuando el '
                    'cuerpo ya no puede.» Lo firma Lucan, el Pontífice.'),
    ('Hermano Odo', 'Y estos son los nombres de la pared de la Espera, debajo de la Catedral: Tomé. Brizna. Lucía, la de los '
                    'Palafitos. Ébano. Tilo. Mateo...'),
    ('Dorotea', '¡Mateo! ¡Mi Mateo cantaba aquí! ¡Subo cada año a oírlo!'),
    ('Hermano Odo', 'No se los llevó la Santa. Se los llevó la Iglesia, para que el Rey...'),
    ('Una voz', '¡HEREJE!'),
    ('El Atrio', '(Por la verja de la Casa de la Inquisición salen Hermanos de la Llama con antorchas y ballestas. Los peregrinos '
           'se apartan. Odo no.)'),
]
# al caer la emboscada ('martir')
MARTIR = [
    ('El Atrio', '(Odo está sentado en el escalón de la Puerta Grande, con una saeta de ballesta en el costado. Los peregrinos '
           'lo rodean con sus cirios.)'),
    ('Hermano Odo', 'Han venido. Claro que han venido. Pero lo han oído, ¿verdad? Los nombres. Lo han oído todos.'),
    ('Hermano Odo', 'A Garza... no le digas nada. Que cante lo que quiera. Lo que ella quiera.'),
    ('El Atrio', '(Cierra los ojos y tararea algo muy bajo. No es la canción de la Santa.)'),
    ('El Atrio', '(Los peregrinos no se van. Dorotea empieza a repetir los nombres en voz alta. Luego otro. Luego todos.)'),
]
# dónde está Odo en el Atrio y por dónde salen los Hermanos (casillas del plano de la Catedral, catedral.py)
ATRIO_ODO = (40, 90)
ATRIO_R = 30                    # casillas: lo bastante cerca del Atrio para empezar
EMBOSCADA = [('inquisidor', 30, 124), ('llama_hermano', 29, 122), ('llama_hermano', 31, 123),
             ('llama_ballestero', 28, 126), ('llama_ballestero', 32, 126),
             ('templario', 30, 57), ('llama_hermano', 29, 58), ('llama_ballestero', 31, 56)]

# ---------------------------------------------------------------------------------------------- II-f2: Ébano y Tilo
# Tilo era el cuarto niño del Árbol Hueco (ebano.py); sigue en el Coro de Cera, tarareando (catedral.LOOK['tilo']). Al
# caer la Madre, la cera ya no le sujeta la voz, solo la guarda. Se guarda en la partida como 'tilo':
#   0 nada · 1 se lo has contado a Ébano y te ha enseñado la canción del Árbol Hueco · 2 se la has cantado a Tilo y
#   tienes su cinta · 3 le has dado la cinta a Ébano.
OPC_TILO = '«He visto a Tilo, en el Coro de Cera»'
OPC_CINTA = '«Tilo ya no tararea. Te traigo su cinta»'
OPC_CANTA = '«Canta para mí»   (subir de nivel)'
TILO_EBANO = [
    ('Ébano, la Dama de Cera', '...¿Tilo? (Todas las velas de la casa se inclinan a la vez hacia ella.)'),
    ('Ébano, la Dama de Cera', '¿Sigue tarareando? Siempre tarareaba. En los ensayos desafinaba la tercera nota a '
                               'propósito, para hacerme reír.'),
    ('Ébano, la Dama de Cera', 'Si la Madre ha caído, la cera ya no le sujeta la voz: solo se la guarda. Y una voz '
                               'guardada no descansa.'),
    ('Ébano, la Dama de Cera', 'Yo no puedo bajar. No sé si volvería a salir. Pero tú puedes cantarle por mí. Es la '
                               'canción del Árbol Hueco, la que cantábamos los cuatro debajo de las raíces.'),
    ('Ébano, la Dama de Cera', '(Te la canta al oído, tres veces, muy bajo. No tiene letra. La tercera nota está '
                               'desafinada.)'),
    ('Ébano, la Dama de Cera', 'Desafina la tercera. Si no la desafinas, no sabrá que vienes de mi parte.'),
]
PROMPT_TILO = '[E] Cantarle a Tilo la canción del Árbol Hueco'
TILO_CANTA = [
    ('El Coro de Cera', '(Te acercas al santo de cera y le cantas la canción del Árbol Hueco. Desafinas la tercera '
                        'nota.)'),
    ('El Coro de Cera', '(Por dentro, el tarareo se para. Luego vuelve y canta contigo, desafinando la tercera.)'),
    ('El Coro de Cera', '(La cera se raja de arriba abajo, despacio, como se abre una vaina. Dentro no hay nadie: un '
                        'hueco con forma de niño y un polvo fino que huele a la resina del Árbol.)'),
    ('El Coro de Cera', '(La cinta de la muñeca se te queda en la mano. Ya no tararea nadie.)'),
]
TILO_VACIO = ('Un santo de cera rajado', 'Abierto de arriba abajo, como una vaina. Dentro, un hueco con forma de niño y '
              'un poco de polvo que huele a resina. En el pie, casi borrado: «Tilo, de los Descendientes». Ya no tararea '
              'nadie.')
TILO_VUELTA = [
    ('Ébano, la Dama de Cera', 'Lo he oído. Desde aquí. La tercera nota.'),
    ('Ébano, la Dama de Cera', '(Le das la cinta. La palpa con los dedos, despacio, y se la ata a la muñeca, junto a la '
                               'suya.)'),
    ('Ébano, la Dama de Cera', 'Éramos cuatro debajo del Árbol. Ahora hay uno menos esperando.'),
    ('Ébano, la Dama de Cera', 'Gracias. ...Ven cuando quieras que cante. Ahora canto mejor: somos dos.'),
]

# ---------------------------------------------------------------------------------------------- II-f3: tu origen
# Al final del Acto II (Odo ha muerto o ha huido), Sir Aldren te cuenta junto a su hoguera del Recodo quién eres
# (HISTORIA.md, 2.3: «El noveno eres tú»). Se guarda en la partida como 'origen' (True/False). Mientras lo cuenta, la
# escena se enmarca con bandas negras y suena su tema (client_llama, client_story.story_audio). El texto no dice nunca si
# eres hombre o mujer: «criatura», «hijo de Dios» en plural, «sangre de Manolo».
GOAL_ORIGEN = 'Vuelve a la Hoguera de Aldren, en el Recodo'
_ALDREN_CENIZA = ('Sir Aldren', 'aldren_ceniza')         # (nombre, cara): sin la capucha
OPC_ORIGEN = '«Me siento junto al fuego»'
ORIGEN = [
    ('Sir Aldren', 'Siéntate. Esta vez no te voy a mandar a ningún sitio.'),
    ('Sir Aldren', 'Hace mil años yo era caballero de David. De su guardia, cuando aún era el capitán Pons y no rey de '
                   'nada.'),
    ('Sir Aldren', 'La Noche Roja no vi la espada. Vi apagarse la luz. Todo el cielo se puso rojo, como una herida.'),
    ('Sir Aldren', 'Después nos mandaron a cazar a sus hijos, los nueve. A mí me tocó la criatura más pequeña: tenía '
                   'meses y dormía en una cuna de piedra.'),
    ('Sir Aldren', 'Tenía la espada en la mano. La criatura me agarró el dedo y no me soltó. Hay órdenes que no se '
                   'pueden cumplir con un dedo cogido.'),
    ('Sir Aldren', 'No podía esconderte de David: los Resquicios te habrían encontrado. Eres de su sangre. Así que te '
                   'escondí de ti.'),
    ('Sir Aldren', 'Los Descendientes te sellaron la memoria y la luz con letras de los Primeros, y te dormiste. Sin luz '
                   'no crecías. Mil años de cuna, debajo del Árbol Hueco.'),
    ('Sir Aldren', 'Generación tras generación, te guardaron sin saber qué guardaban. Los niños aprendían las letras '
                   'encima de ti. Ébano también.'),
    ('Sir Aldren', 'Hace veintitantos años la Larga Noche empezó a pesar demasiado y el sello se rajó. Empezaste a '
                   'crecer.'),
    ('Sir Aldren', 'Te llevé al último sitio donde el Rey buscaría al hijo de Manolo: a su propia casa. A la puerta del '
                   'orfanato de la Guardia Gris.'),
    (_ALDREN_CENIZA, '¿Que cómo sigo vivo? (Se baja la capucha. Media cara es gris y está rajada, como la ceniza de un '
                   'fuego viejo.)'),
    (_ALDREN_CENIZA, 'La Noche Roja me tragué un Resquicio para tener tiempo de guardarte. Me pudre por dentro, despacio. '
                   'Mil años despacio.'),
    (_ALDREN_CENIZA, 'Te he seguido siempre. La noche de Espigal también: cuando saltaste al torrente, yo ya tenía el fuego '
                   'encendido.'),
    (_ALDREN_CENIZA, 'Por eso los Resquicios no te pudren: te reconocen. Eres sangre de Manolo, su novena criatura. Eres de '
                   'los Hijos de Dios.'),
    (_ALDREN_CENIZA, 'A cuatro de tus hermanos los encadenó David. Lisandro era uno. Ilse, otra. ...Sí. Ya lo sé.'),
    (_ALDREN_CENIZA, 'No te lo dije antes porque necesitaba que fueras alguien antes de ser eso. Ya lo eres.'),
    (_ALDREN_CENIZA, 'Ramiro, el orgulloso, sigue encadenado a la arena del Gran Coliseo, en el desierto. Si quieres saber '
                   'quién eres, empieza por tus hermanos.'),
    (_ALDREN_CENIZA, 'Ahora vete. Y si algún día te ofrezco mi espada, no la cojas. Pesa mil años.'),
]
