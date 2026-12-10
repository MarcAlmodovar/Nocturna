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
"""
STAGES = ['nada', 'odo', 'palafitos', 'camino']
IDX = {s: i for i, s in enumerate(STAGES)}

# los momentos en que Odo y Garza están en Brezal (client_vecinos: 'only')
EN_BREZAL = ['odo', 'palafitos', 'camino']

GOALS = {
    'odo': 'Busca al monje escondido en la Oveja Negra, en Brezal',
    'palafitos': 'Ve a los Palafitos, en la Ciénaga, y busca a Marisma',
    'camino': 'Busca las barcas blancas en el Camino de la Ciénaga',
}

# lo que se dice al elegir la opción (quién, frase), en orden; el cliente lo pasa con [E]
ACEPTA_ODO = [
    ('Hermano Odo', 'Gracias. No sé cómo se dan las gracias a alguien con la cara de los carteles, pero gracias.'),
    ('Hermano Odo', 'Sigue el camino del norte hasta que la tierra se vuelva agua. Los Palafitos están sobre la Ciénaga. '
                    'Pregunta por Marisma.'),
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
