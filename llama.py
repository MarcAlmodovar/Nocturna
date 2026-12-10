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
"""
STAGES = ['nada', 'odo', 'palafitos', 'camino', 'barcas', 'libro']
IDX = {s: i for i, s in enumerate(STAGES)}

# los momentos en que Odo y Garza están en Brezal (client_vecinos: 'only')
EN_BREZAL = ['odo', 'palafitos', 'camino', 'barcas', 'libro']
# desde que vuelve Pardal (II-b) hasta el final (las etapas que se añadan después también cuentan)
DESDE_LIBRO = STAGES[STAGES.index('libro'):]

GOALS = {
    'odo': 'Busca al monje escondido en la Oveja Negra, en Brezal',
    'palafitos': 'Ve a los Palafitos, en la Ciénaga, y busca a Marisma',
    'camino': 'Busca las barcas blancas en el Camino de la Ciénaga',
    'barcas': 'Mira en la barca blanca del embarcadero',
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
