# -*- coding: utf-8 -*-
"""Modo historia: el registro de misiones, «el Diario» (datos; la pantalla está en client_misiones.py).

Pedido por el usuario el 2026-12-07 («haz que haya un registro de misiones»). Se abre con [J] (con mando: Y desde el
mapa). No guarda nada propio: todo sale del estado de cada historia que ya manda el servidor (prólogo 'pro', molino
'mol', castillo 'cg', jefes vencidos 'jd', casas). Cada misión es un diario: se van añadiendo entradas según avanza,
escritas como las escribiría el protagonista, y arriba va lo que toca hacer ahora.

Condiciones (cadenas), que evalúa el cliente:
  'pro>=etapa'  etapa del prólogo (prologo.STAGES; sin prólogo cuenta como 'hecho')
  'mol>=etapa'  etapa de la Bestia del Molino (molino.STAGES)
  'cg>=etapa'   etapa del diezmo de Brezal (castillo.STAGES)
  'jd:jefe'     jefe vencido
  'open:puerta' puerta del castillo abierta (castillo.DOORS)
  'pe:puerta'   puerta de la Perrera Real abierta (perrera.DOORS)
  'casa:arena' tienes el solar de Arena Eterna (casas.py)
  'a2>=etapa'   etapa del Acto II, la historia de Odo y Garza (llama.STAGES)
  'a2==a|b'     la etapa es justo una de esas (para las ramas: 'martir' o 'huida')
  'at:cancela'  cancela de un paso abierta (atajos.GATES)
  'me:clave'    una marca de la partida que manda el servidor ('me:a2o': Aldren te ha contado tu origen)
Varias separadas por ' & ' tienen que cumplirse todas.
"""

QUESTS = [
    dict(k='cosecha', name='La Cosecha de Espigal', kind='main', where='Espigal y el Recodo del Náufrago',
         who='La Guardia Gris', start='pro>=cuartel', done='pro>=hecho', goal='pro',
         entries=[
             ('pro>=cuartel', 'Hoy es la Cosecha de Espigal. Tobías dice que la columna baja al anochecer y que esta '
                              'vez vamos nosotros. La sargento Brask quiere vernos en el patio antes.'),
             ('pro>=orden', 'Espigal, de noche. El capitán Bertrán nos manda registrar las casas: el Resquicio cayó '
                            'en su pozo y la aldea entera es la Cosecha.'),
             ('pro>=traicion', 'En una casa había una mujer, Marta, y su hija, Nela. No las he matado. Ahora la '
                               'Guardia me busca a mí.'),
             ('pro>=huida', 'Ulric, el verdugo, cerró la plaza con sus hoces. Lo he dejado atrás. Solo queda el '
                            'Salto del Segador.'),
             ('pro>=aldren', 'El torrente me ha dejado en el Recodo del Náufrago. Alguien había encendido una '
                             'hoguera: un caballero viejo, sin blasón.'),
             ('pro>=mision', 'El caballero me manda a Brezal, a pie: «Busca a Mirla, la herbolaria. Dile que te manda el '
                             'viejo del río».'),
             ('pro>=hecho', 'Mirla me ha acogido en Brezal. En los tablones de la Guardia cuelga mi cara: desertor, '
                            'por lo de Espigal. Quinientas runas. Detrás de su huerto, en la casa de las velas, Mirla '
                            'esconde a una mujer con una máscara de cera: Ébano. Si le llevo runas, les canta a mis '
                            'Resquicios y me hago más fuerte.'),
         ]),
    dict(k='molino', name='La luz del molino', kind='main', where='Brezal', who='Benita, la del molinero',
         rumor='mol>=rumor & pro>=hecho', start='mol>=llave', done='mol>=hecho', goal='mol',
         rumor_text='En Brezal dicen que el molinero, Ruperto, está enfermo y no sale. Su mujer, Benita, le deja la '
                    'comida en la puerta. Liebre jura que de noche se mueve una luz roja en el ventanuco de arriba.',
         entries=[
             ('mol>=llave', 'Benita me ha dado la llave del molino. Ruperto lleva tres semanas encerrado; el trigo de '
                            'este año lo compró barato, de la Cosecha de Espigal.'),
             ('mol>=prado', 'Al abrir, algo enorme ha reventado la pared de atrás y ha huido al prado del norte. '
                            'Llevaba el delantal de molinero.'),
             ('mol>=hecho', 'Era Ruperto. En un saco de la Cosecha venía una piedrecita roja: el Resquicio del pozo '
                            'de Espigal. Se la tragó con la harina. Benita lo enterrará junto a la muela.'),
         ]),
    dict(k='diezmo', name='El diezmo de Brezal', kind='main', where='Brezal y el Castillo Gris', who='Remedios, la alcaldesa',
         start='cg>=diezmo', done='cg>=vuelta', goal='cg',
         entries=[
             ('cg>=diezmo', 'Esa noche, lejos, se oían cascos de caballo hacia Brezal, y se veían antorchas.'),
             ('cg>=castillo', 'La Guardia se ha llevado a Nico y a Liebre: el diezmo de la Cosecha, dos años antes, por '
                              'esconder una bestia del Rey. Los tienen en el Castillo Gris. El que manda dejó dicho: '
                              '«Que venga el desertor a por ellos».'),
             ('jd:gaspar', 'Sir Gaspar, el Heraldo Cojo, guardaba el patio. Ha caído, pero no ha muerto: se ha ido '
                           'envuelto en una luz que no era suya. Arriba han trabado el rastrillo con una cuña; a la '
                           'izquierda, al pie de la muralla, sube el humo del real de los carreteros.'),
             ('cg>=castillo & open:poterna', 'He quitado la tranca de la poterna, en el Patio de los Carros: da al real '
                                             'de los carreteros, a un paso de la Encrucijada.'),
             ('cg>=castillo & open:barricada', 'He echado escalinata abajo los carros de la barricada: el Patio de Armas '
                                               'ya da al de los Carros.'),
             ('cg>=castillo & open:reja', 'En los calabozos, una palanca sube la reja que da al patio de armas.'),
             ('cg>=libres', 'Nico y Liebre estaban en la celda de en medio. Bodo, el carcelero, tenía las llaves. '
                            'La castellana de los cuervos los iba a mandar a la Perrera Real, «a ver al perro del Rey».'),
             ('cg>=vuelta', 'Los niños han llegado a Brezal antes que yo. El pueblo me ha dado lo que guardaba para '
                            'pagar el diezmo.'),
         ]),
    dict(k='castellana', name='La castellana de los cuervos', kind='main', where='La torre del Castillo Gris',
         who='Lady Corvina', start='cg>=vuelta', done='jd:corvina', goal='torre',
         entries=[
             ('cg>=vuelta', 'Un cuervo me ha traído una nota a la plaza de Brezal: «Has dejado sin cena al perro del Rey. '
                            'Sube a mi torre y paga tú. El rastrillo está abierto. — C.»'),
             ('jd:corvina', 'Lady Corvina se ha deshecho en plumas negras. Sus cuervos se han ido volando hacia el noroeste, '
                            'al Bosque Umbrío. Mandaba a los niños de la Cosecha a la Perrera Real, a dar de comer al '
                            '«perro del Rey».'),
         ]),
    dict(k='perrera', name='El perro del Rey', kind='main', where='La Perrera Real, en el Bosque Umbrío', who='Nico y Liebre',
         rumor='cg>=libres', start='jd:corvina', done='jd:lisandro', goal='bosque',
         rumor_text='Nico dice que la señora de los cuervos los iba a mandar a la Perrera Real, «a ver al perro del Rey, que '
                    'tiene hambre». Remedios dice que la Perrera está en el Bosque Umbrío, al noroeste del castillo, y que nadie que haya '
                    'entrado ha vuelto para contarlo.',
         entries=[
             ('jd:corvina', 'Los cuervos de Lady Corvina se han ido al Bosque Umbrío, por el camino que sale del castillo '
                            'hacia las Ruinas. Allí está la Perrera Real, adonde mandaban a los niños de la Cosecha. Voy a '
                            'ver qué es ese «perro del Rey».'),
             ('jd:ciervo', 'En la linde del bosque me esperaba un ciervo enorme cubierto de musgo, con flechas viejas en el '
                           'costado y un trozo de cadena con el sello del Rey en la cornamenta. No me ha dejado pasar: olía '
                           'a la Guardia Gris. Ahora el camino está abierto.'),
             ('pe:foso', 'La Perrera Real es un pabellón de caza con un foso en medio. El montero, Ilario, llevaba la '
                         'llave colgada del cuello. En su casa hay un libro con los niños que ha comido el perro del Rey: '
                         'mil años de páginas. Los dos últimos nombres eran Nico y Liebre.'),
             ('jd:lisandro', 'En el foso no había un perro. Había un hombre con cara de lobo y un collar de oro, encadenado '
                             'a un poste. Me olía «a casa». Al caer se ha hecho pequeño, un muchacho. Algo ha salido de su '
                             'pecho y ha entrado en mí. No me ha podrido: me ha dado algo. Un Don. No sé por qué a mí.'),
         ]),
    # ---------------------------------------------------------------- Acto II (llama.py)
    dict(k='garza', name='La niña que cantaba', kind='main', where='Brezal y los Palafitos', who='El Hermano Odo',
         start='a2>=odo', done='a2>=camino', goal='a2',
         entries=[
             ('a2>=odo', 'Fermín, el de los carteles, dice que en la Oveja Negra se esconde un monje de la Llama Velada '
                         'con las manos quemadas y una niña que no habla.'),
             ('a2>=palafitos', 'El monje es el Hermano Odo, maestro del coro de la Catedral. Las barcas blancas de la '
                               'Iglesia se llevan a los niños que cantan bien, «para cantarle a la Santa». Bajo la '
                               'Catedral los ha visto dentro de la cera. La niña, Garza, iba a ser la siguiente. Su '
                               'abuela, Marisma, vive en los Palafitos de la Ciénaga. Odo me ha dado la llave de la '
                               'cancela del Espinazo, la que puso la Iglesia: por ahí huyó con Garza.'),
             ('a2>=camino', 'Marisma ha llorado y reído a la vez. Las barcas vienen por el Camino de la Ciénaga, el de '
                            'las estacas; las reman los Hermanos Sanguijuela, que le venden sangre y niños a la Iglesia.'),
         ]),
    dict(k='barcas', name='Las barcas blancas', kind='main', where='El Camino de la Ciénaga', who='La vieja Marisma',
         start='a2>=camino', done='a2>=libro', goal='a2',
         entries=[
             ('a2>=camino', 'Las barcas blancas paran en un embarcadero junto al Camino de la Ciénaga, entre los Palafitos '
                            'y la Ciudad hundida. Allí viven los Hermanos Sanguijuela: uno te sujeta y el otro te chupa.'),
             ('a2>=barcas', 'Han caído los Hermanos Sanguijuela: Abdón, el barquero del garfio, y Senén, el que criaba las '
                            'sanguijuelas. En la barca blanca algo se mueve bajo la lona.'),
             ('a2>=libro', 'Bajo la lona estaba Pardal, el hijo de Fidel el anguilero, que ya ha vuelto a casa. Y un libro '
                           'de cargas: cada luna nueva, tres niños que cantan y doce cubos de «sangre de santo» al Muelle '
                           'de la Catedral, para el Hermano Bastian. En el margen: «La Madre pide más».'),
         ]),
    # II-f (2026-12-12): la decisión de Odo (llama.py)
    dict(k='odo', name='La voz de Odo', kind='main', where='Brezal y el Atrio de la Catedral', who='El Hermano Odo',
         start='a2>=santa', done='a2>=martir', goal='a2',
         entries=[
             ('a2>=santa', 'La Madre Ilse ha caído. El Hermano Odo no sabe si leer las pruebas en el Atrio de la '
                           'Catedral, delante de los peregrinos, o irse lejos con Garza y callar.'),
             ('a2==atrio|martir', 'Odo lo leerá todo en el Atrio, delante de la Puerta Grande: las cargas, la carta del '
                                  'Pontífice y los nombres. Fermín ha llevado a Garza con su abuela.'),
             ('a2==martir', 'Leyó los nombres. Los Hermanos de la Casa de la Inquisición salieron a por él y una saeta le '
                            'dio en el costado. Murió en el escalón de la Puerta Grande. Los peregrinos repiten los '
                            'nombres; en la Ciénaga han hundido las barcas blancas.'),
             ('a2==huida', 'Odo ha dejado a Garza con Marisma y se esconde con los Descendientes. Vive. La Iglesia sigue '
                           'como siempre, y ha pegado carteles: «Odo, ladrón de niños».'),
         ]),
    # II-f3 (2026-12-12): Aldren te cuenta tu origen (llama.ORIGEN)
    dict(k='origen', name='El caballero sin blasón', kind='main', where='El Recodo del Náufrago', who='Sir Aldren',
         start='a2>=martir', done='me:a2o', goal='a2',
         entries=[
             ('a2>=martir', 'El caballero del Recodo me dijo que volviera cuando acabara lo del monje. Que tenía que '
                            'contarme algo y no sabía por dónde empezar.'),
             ('me:a2o', 'Se llama Sir Aldren. Hace mil años era caballero de David, y la Noche Roja le mandaron matar a la '
                        'criatura más pequeña de los nueve hijos de Manolo: a mí. Me escondió de mí, me durmieron mil años '
                        'debajo del Árbol Hueco y luego me dejó en la puerta del orfanato de la Guardia Gris. Por eso los '
                        'Resquicios no me pudren. Lisandro e Ilse eran mis hermanos. Ramiro sigue encadenado en el Gran '
                        'Coliseo, en el desierto.'),
         ]),
    # II-d (2026-12-11): las barcas no llegan a la Catedral; los niños siguen a pie por las Puertas de la Necrópolis
    dict(k='sepulturero', name='Las Puertas de la Necrópolis', kind='main', where='Las Puertas de la Necrópolis',
         who='El libro de cargas', start='a2>=libro', done='jd:osric', goal='osric',
         entries=[
             ('a2>=libro', 'El libro de cargas dice «al Muelle de la Catedral», pero la Catedral está tierra adentro. Las '
                           'barcas siguen por el agua hasta pasada la Ciudad hundida; donde se acaba el agua, los niños '
                           'siguen a pie, por las Puertas de la Necrópolis.'),
             ('jd:osric', 'Delante de la verja vivía Osric, el Sepulturero Mayor. Enterraba de noche lo que la Catedral le '
                          'bajaba envuelto en sábanas blancas: cuatrocientas doce fosas pequeñas. En el ataúd de la '
                          'espalda guardaba las cintas que traían atadas a la muñeca. Su llave abre la verja: detrás, la '
                          'Necrópolis y el camino a la Catedral.'),
         ]),
    # II-e1 (2026-12-11): la Catedral de la Llama Velada, en lo alto de la Necrópolis; el Hermano Bastian guarda la nave
    dict(k='catedral', name='La Catedral de la Llama Velada', kind='main', where='La Catedral de la Llama Velada',
         who='El libro de cargas', start='jd:osric', done='jd:bastian', goal='bastian',
         entries=[
             ('jd:osric', 'Detrás de la verja, la Necrópolis sube por el Monte de la Llama hasta la Catedral. Los niños '
                          'que cantan entran por la puerta grande «a cantarle a la Santa». El libro de cargas nombra al '
                          'Hermano Bastian.'),
             ('jd:bastian', 'En la nave me esperaba el Hermano Bastian, el Inquisidor: el que tapió a Ezequiel en la '
                            'Cripta de los Cantores. Marcaba como hereje a quien se curaba delante de él. Llevaba la '
                            'llave de la sacristía; detrás de su reja hay una escalera que baja, y de ella sube un olor '
                            'a cera caliente.'),
         ]),
    # II-e2 (2026-12-11): el laboratorio de santos, bajo la Catedral (catedral.py, plantas ct_banos y ct_coro)
    dict(k='laboratorio', name='Bajo la Catedral', kind='main', where='La Catedral de la Llama Velada',
         who='La llave de Bastian', start='jd:bastian', done='jd:ilse', goal='lab',
         entries=[
             ('jd:bastian', 'La llave de Bastian abre la sacristía. De la escalera del fondo sube un olor a cera caliente: '
                            'ahí abajo es donde Odo vio a los niños de pie dentro de la cera.'),
             ('ct:osario', 'Bajo la Catedral están los Baños de Cera y el Coro de Cera, donde los santos cantan sin mover '
                           'la boca. Entre ellos estaba Tilo, el amigo de Ébano, y el molde roto del que salió ella. Un '
                           'pasadizo lleva los santos viejos al Osario de Lázaro, y una escalera sube hasta la Madre.'),
             ('jd:ilse', 'En el presbiterio me esperaba la Madre Ilse, la Santa de Cera. Creía que protegía a los niños '
                         'tapándolos con cera. Al caer se derritió, y debajo había una mujer pequeña con las manos '
                         'quemadas de cambiar velas. De su pecho salió una luz que no me pudrió: otro Don, como el de '
                         'Lisandro. A algunos niños del coro se les agrietó la cera. El rastrillo de atrás ha subido, y '
                         'la reja del presbiterio da a la nave. Odo tiene que saber esto.'),
         ]),
    # II-g (2026-12-12, opcional): la Ciudad hundida, Aguaclara, y la Reina Ahogada (hundida.py). Marisma, la que lee las
    # mareas, te lo cuenta cuando vuelve Pardal
    dict(k='reina', name='La Reina de Aguaclara', kind='side', where='La Ciudad hundida', who='La vieja Marisma',
         start='a2>=libro', done='jd:reina', goal='reina',
         entries=[
             ('a2>=libro', 'Marisma dice que la marea sube cada luna un poco más y que los palafitos de abajo ya tienen '
                           'el agua en la puerta. Al noroeste del camino de las barcas está la Ciudad hundida, '
                           'Aguaclara: allí respira la reina que se ahogó con su ciudad, y el agua sube y baja con ella.'),
             ('me:huv', 'En Aguaclara las calles se cubren con la marea alta. Hay que ir por las azoteas y por los tablones '
                       'que echaron los pescadores de los Palafitos. El Gremio de la Bolsa tiene buzos buscando lo que '
                       'se tragó la reina, para subastarlo.'),
             ('jd:reina', 'La reina de Aguaclara se llamaba Nerea. Se tragó el Resquicio del lago para que el Rey no se lo '
                          'sacara a su gente, y le mandó al agua que subiera. El agua le obedeció y ya no paró. Ahora ha '
                          'parado: la marea se ha quedado baja y el puerto se ha vaciado.'),
         ]),
    # ---------------------------------------------------------------- Acto III (desierto.py)
    # III-a/b (2026-12-15): del Camino de los Peregrinos a las puertas de Arena Eterna
    dict(k='oro', name='El precio del oro', kind='main', where='El Desierto de Ceniza Dorada', who='Sir Aldren',
         start='me:a2o', done='jd:ramiro', goal='oro',
         entries=[
             ('me:a2o', 'Aldren dice que empiece por Ramiro, el que sigue encadenado en el Gran Coliseo. Que no le deje '
                        'ganar. La carta del Pontífice hablaba de Arena Eterna: allí compran los santos de la Catedral. Por '
                        'detrás de ella sale el Camino de los Peregrinos, que baja al desierto.'),
             ('at:peregrinos', 'El camino del oro baja entre riscos hasta las dunas. La Iglesia tiene un fielato donde pesa '
                               'lo que llevan los peregrinos y apunta lo que vende. Del Campeón pone: «El Hijo no se vende. '
                               'Se alquila».'),
             ('jd:zahir', 'En la Garganta había una tormenta con un jinete dentro: Zahir, que fue guía de caravanas. '
                          'Llevaba treinta y cuatro años parando a todo el que pasaba para mirarle la cara. Al caer ha '
                          'dejado de soplar el viento, y al fondo se ve la muralla de Arena Eterna.'),
         ]),
    # 2026-12-10: la casa va en Arena Eterna (Acto III; casas.py). El rumor saldrá cuando se llegue a la ciudad.
    dict(k='raices', name='Echar raíces', kind='side', where='Arena Eterna', who='Casiano, mayordomo del Patrono',
         rumor='casa:arena', start='casa:arena', done='casa:arena',
         rumor_text='Casiano, el mayordomo del Patrono, vende el solar de la calle del Patrono por 6000 runas.',
         entries=[
             ('casa:arena', 'He comprado el solar de la calle del Patrono, en Arena Eterna. La Maestra Ilduara me levanta '
                            'la casa cuarto a cuarto.'),
             ('casa:arena', 'El lacre de la escritura es una ramita de brezo, como el del «No» de las cartas de la '
                            'castellana. El dueño «prefiere no figurar».'),
         ]),
]
QUEST_BY_KEY = {q['k']: q for q in QUESTS}

SECTIONS = [('active', 'En curso'), ('rumor', 'Rumores'), ('done', 'Cumplidas')]
