# Nocturna — diario de desarrollo

Este archivo dice **por dónde vamos**. Cualquier conversación (con Claude o sin él) que toque el juego
debe leerlo primero y actualizarlo al terminar cada paso. Lo más reciente va arriba en "Estado actual".

## Estado actual

- **Fases A, B, C y D terminadas**, y el sonido mejorado.
- **Último paso terminado:** ver el registro de abajo.
- **Modo historia «Nocturna: Sons of God»:** diseño completo en **`HISTORIA.md`** (historia, mundo, sistemas, plan H1–H8).
- **H0 (vista 3/4) terminada** y aprobada por el usuario («me parece bien, esta muy bien hecho»).
- **H1 (mundo grande) terminada**, a falta de que el usuario la pruebe: menú principal → «Modo historia (en pruebas)».
  Mundo de 9.216×9.216 casillas (ahora 6.144, ver el plan del 2026-12-09) (`mundo.py`) generado por trozos de 64×64 desde un plano fijo (9 regiones, costa, 17 caminos,
  4 ríos, 4 lagos, 16 lugares con planos en texto de `planos.py`, 28 Lugares de Gracia). Servidor: `server_story.py`
  (enemigos alrededor de cada jugador según la región, sin tormenta ni días, gracias y muerte). Cliente: `client_story.py`
  (minimapa por trozos, mapa del mundo con niebla, avisos de región). Guardado en `historia_guardado.py`.
- **Relleno genérico descartado por el usuario** (2026-12-07): quiere un mundo denso donde todo tenga su historia. Queda el
  motor de sitios (`mundo.SITES`, `DESIGNED_SITES` vacía) para colocar a mano sitios con historia en H4 y H6–H8.
- **H2 (personaje) terminada**, a falta de que el usuario la pruebe: menú → «Modo historia» → ranura → creador.
  `personaje.py` (8 atributos, nivel = suma − 79, 7 orígenes, recuerdos, escalado de armas S–E), `heroe.py` (aspecto:
  16 opciones, retrato frontal y figura en el juego), `creador.py` (ranuras y creador), `armaduras.py` (12 conjuntos de
  facciones y pueblos, 4 piezas, peso → voltereta). Gracias con menú propio (subir atributos, viajar).
- **Creador de personajes rehecho** (2026-12-07, pedido por el usuario: «los pelos se ven muy mal», caras y cuerpos muy
  personalizables): `aspecto.py` (61 opciones con deslizadores, 32 peinados, 12 barbas, 7 bigotes), `retrato.py` (retrato
  por capas con luces y sombras) y `creador.py` (9 pestañas en columna). A falta de que el usuario lo pruebe.
- **H3 (jefes «de verdad») terminada** (2026-12-07), a falta de que el usuario la pruebe. `jefes.py` (datos: poses, arenas,
  jefes y frases), `server_jefes.py` (arenas con niebla, ataques como poses con retrasos variables, lectura del jugador,
  fases, reinicio al morir, victoria y guardado) y `client_jefes.py` (poses animadas, niebla, frases, tajos y dagas de luz).
  Ulric (Plaza de la Cosecha, Solmeria, casilla 4288, 4736) y Sir Gaspar (Patio del Heraldo, al sur del Castillo Gris,
  casilla 3328, 5724).
- **Magia como en los Souls y almas de jefe** (2026-12-07, pedido por el usuario), a falta de que la pruebe: `magia.py`
  (catalizadores, 14 hechizos, almas, objetos repartidos), `server_magia.py` y `client_magia.py`. Los jefes caen con
  animación y te dan su alma; Mirla, en Brezal, la transforma. Teclas: [X] cambiar hechizo, [B] frasco azul.
- **Armas como en los Souls** (2026-12-07, pedido por el usuario), a falta de que las pruebe: `armas_historia.py` (38
  armas fijas con facción, historia y ataques), `server_armas.py`, `client_armas.py`, `gfx_armas.py`. Anselmo, el
  herrero de Brezal, las refuerza con esquirlas.
- **H4a, prólogo «La Cosecha de Espigal»** (2026-12-07), hecho a falta de que el usuario lo juegue (ranura nueva):
  `prologo.py`, `server_prologo.py`, `client_prologo.py`; prueba `pruebas/t_prologo.py`.
- **Mejoras pedidas por el usuario tras probar el prólogo** (2026-12-07), hechas y a falta de que las pruebe: prólogo
  rehecho más pausado (cuartel, lecciones, marcha, campamento del caballero sin blasón), transiciones, inventario por
  categorías con una sola arma, HUD propio (barras con la luna arriba, cruz abajo, runas en marco lunar), casas con
  tejado y presentación de los jefes.
- **Hecho (2026-12-07), falta que lo pruebe el usuario:** la escena de la casa con Marta y Nela, «medio cinemática»
  (cámara, encuadre, gestos). Los tejados, aprobados.
- **Plan acordado con el usuario (2026-12-07), en este orden:**
  1. ✔ (hecho, falta que lo pruebe el usuario) Cada pueblo con su plano, su historia y piezas propias (vallas, pozos, puestos, molino…), empezando por Brezal.
  2. ✔ (hecho, falta que lo pruebe el usuario) Dos ciudades grandes con NPCs amigables: el Puerto de Limhaven (nuevo, del Gremio de la Bolsa) y Arena Eterna.
  3. ✔ (hecho, falta que lo pruebe el usuario) La casa: pequeña en Brezal y grande en el Puerto, por módulos.
  4. ✔ (hecho, falta que lo pruebe el usuario) Pantalla de muerte con personalidad, música y sonido del prólogo, mando; la escena de Marta y Nela.
  5. ✔ (hecho, falta que lo pruebe el usuario) H4b (Brezal y la Bestia del Molino).
- **Siguiente (acordado con el usuario 2026-12-07, «continua como tu dices»):** resto del Acto I (H4). Hechos el Castillo
  Gris (H4c), el Diario de misiones, Lady Corvina en la torre (H4d), el Ciervo de Musgo en la linde del Bosque Umbrío
  (H4e) y la Perrera Real con Lisandro y el primer Don divino (H4f); faltan los ecos, murales y libros para cerrar el
  Acto I.
- **Plan nuevo pedido por el usuario (2026-12-09)** («el mundo se siente muy vacío», bosques que no se pueden pasar,
  caballo, castillos enormes de varias plantas, montañas que se suban, biomas menos separados, muchas rutas):
  1. ✔ Caballo rehecho (Ceniza).
  2. ✔ Mapa nuevo de 6.144 (biomas por clima, red de caminos, montañas con alturas y escaleras, árboles grandes y menos).
  3. ✔ Comprobar todo el contenido recolocado.
  4. ✔ (falta que lo pruebe el usuario) El Castillo Gris enorme (150×126 casillas, 4 niveles de altura) con 4 plantas
     unidas por escaleras: calabozos, Archivo, aposentos y el Salón de los Cuervos (pulido con capturas).
  5. ✔ (falta que lo pruebe el usuario) Llenar el Acto I de sitios pequeños con historia y de vida (animales, viajeros, patrullas, naturaleza).
     El usuario eligió las cuatro cosas: animales que huyen, animales que atacan, viajeros y patrullas, sitios con historia.
     - 5a ✔ La fauna que huye (`server_fauna.py`) y los grupos sueltos con su razón (`server_story.PACKS`).
     - 5b ✔ Viajeros y patrullas por los caminos (`server_caminos.py`, `vecinos.VIAJEROS`).
     - 5c ✔ Diez sitios pequeños con historia en Limhaven y el Umbrío (`sitios.py`, `client_sitios.py`).
  6. ✔ (falta que lo pruebe el usuario) Ecos, murales y libros del Acto I.
     - 6a ✔ Seis ecos (`ecos.py`, `client_ecos.py`).
     - 6b ✔ Tres inscripciones de los Primeros que Mirla traduce y 6c ✔ cuatro libros para la estantería (`escritos.py`,
       `client_escritos.py`).
  7. ✔ (falta que lo pruebe el usuario) Retoque antes del Acto II (pedido el 2026-12-10): enemigos y animales en sitios
     fijos que solo vuelven al descansar o morir (`server_puestos.py`), y la cara de quien habla junto al texto
     (`caras.py`, `retrato_bestias.py`, `client_caras.py`).

- **Mundo lineal como Dark Souls 3 (cambio de rumbo del usuario, 2026-12-10)**, antes de seguir con el Acto II (II-c):
  1. ✔ (falta que lo pruebe el usuario) **El mapa lineal** (`zonas.py`): zonas anchas que se exploran, unidas por pasos,
     con riscos y espesura alrededor; fuera el caballo, el mapa grande y la fauna de relleno; partidas desde cero.
  2. ✔ (falta que lo pruebe el usuario) **Menos gracias** y mejor puestas (de 20 a 12 en las zonas, cada una con su
     razón), enemigos **colocados a mano** (`grupos.py`: 50 grupos con su porqué), **cancelas que abre la historia** en
     los pasos (`atajos.py`: la del Espinazo con la llave de Odo, la de la Necrópolis con la de Osric) y el nombre de la
     zona al entrar. Atajos de un solo lado: los del Castillo Gris (poterna y reja); los de la Catedral y la Ciudad
     hundida, con su parte. El resto del mapa que cambia con la historia va con su parte: la Iglesia buscando a Odo en
     Brezal (II-e), el agua de la Ciudad hundida (II-g), Brezal llenándose con los que salvas (según se salvan).
  3. ✔ (falta que lo pruebe el usuario) **Ébano, la Dama de Cera**, en Brezal: su casa (la casa de las velas, detrás del
     huerto de Mirla), su cara (velo de encaje y máscara de cera) y su historia; **subir de nivel solo con ella**
     («Canta para mí») y «Volver a Brezal» en el menú de cualquier gracia.
  4. ✔ (falta que lo pruebe el usuario) Jefes: fuera la presentación de los que no están en la lista de cinemáticas
     (la primera vez dicen sus frases mientras pelean), el Ciervo sin habla, y la cinemática de Gaspar trabajada (siete
     planos, cámara que se mueve, luz, música propia).
  5. ✔ (falta que lo pruebe el usuario) La casa a **Arena Eterna** (la escritura con el lacre de brezo de Remedios).
     Novios y boda, cuando se llegue a esa ciudad (Acto III).
     Más adelante (2026-12-11): **Ébano se muda a tu casa** si le haces su cuarto; **NPCs con oficio** (herreros,
     vendedores…) que invitas a vivir contigo; **noviazgo y boda** con los que viven en tu casa (si los tratas bien y
     decoras su cuarto), con ventajas.
  6. Batería completa y prueba, y vuelta al Acto II (II-c).

- **El mundo podrido y el mapa nuevo (pedido por el usuario el 2026-12-11)**, antes de seguir con II-e:
  1. ✔ (falta que lo pruebe el usuario) **La corrupción**, a peor por zonas (`corrupcion.py`).
  2. ✔ (falta que lo pruebe el usuario) **El esqueleto del anillo** (`MAPA_NUEVO.md`): la mitad este, en el orden de
     los actos (Desierto con Arena Eterna al noreste, el Volcán al este, las Cumbres al este-sureste, el Cristal al
     sureste, y vuelta a la Puerta de Solmeria). Cada tramo tiene su paso y su cancela, cerrada hasta que caiga el jefe
     de ese acto. Solmeria queda arriba, tras su Puerta. El Bastión del Norte pasa a llamarse **Bastión de las Cumbres**.
  3. ✔ (falta que lo pruebe el usuario) Rehacer **Limhaven y el Umbrío** con la receta de Dark Souls 3: estrechos
     (el Vado, la Hoz del Carro), subidas (las Lomas del Brezo, el Otero de los Primeros), monte cerrado en medio (la
     Espesura del Rey, la Hondonada de las Raíces) y dos atajos de un solo lado (la Trocha de los Lobos, la Senda de las
     Raíces). El Acto I se queda en su sitio (`MAPA_NUEVO.md`, «Paso 2»).
  4. ✔ (falta que lo pruebe el usuario) Lo mismo con **la Ciénaga y la Necrópolis**: los Cañaverales, el estrecho
     de la Garita del Diezmo, la Ciudad hundida en su rama opcional, las terrazas del Monte de la Llama, las Calles de
     los Panteones y el atajo del Camino del Coro (`MAPA_NUEVO.md`, «Paso 3»).
  5. ✔ Vuelta al Acto II (II-e).

- **Acto II, «La Llama Velada» (H6), acordado con el usuario el 2026-12-10** («continua»), en este orden:
  1. ✔ (falta que lo pruebe el usuario) II-a: tras vencer a Lisandro, el **Hermano Odo** llega a Brezal huyendo de la Catedral con **Garza**, una niña de los
     Palafitos que la Iglesia se llevaba («los que cantan bien»). Te pide ayuda: misión en el Diario. Los Palafitos con
     su historia.
  2. ✔ (falta que lo pruebe el usuario) II-b: el Camino de la Ciénaga y **los Hermanos Sanguijuela** (jefe 7).
  3. ✔ (falta que lo pruebe el usuario) II-c: la Ciénaga llena de sitios con historia, ecos y vida (como el Acto I).
  4. ✔ (falta que lo pruebe el usuario) II-d: la Necrópolis y **Osric, el Sepulturero Mayor** (jefe 9) en sus puertas.
  5. II-e: la Catedral de la Llama Velada, en tres partes:
     - ✔ (falta que lo pruebe el usuario) II-e1: **la Catedral por dentro** (`catedral.py`) y **Bastian, el
       Inquisidor** (jefe 10) en la nave.
     - ✔ (falta que lo pruebe el usuario) **La Catedral como escenario entero** (decisión del usuario del 2026-12-11:
       unos 30 minutos; `CATEDRAL.md`): 240×180, Atrio → Cementerio → Claustro → Cerería → Campanario → Galerías Altas
       → Coro Alto → Nártex → nave, tres gracias, 40 enemigos y el Cerero Mayor.
     - ✔ (falta que lo pruebe el usuario) II-e2: el **laboratorio de santos** debajo (Baños de Cera y Coro de Cera),
       bajando por la escalera de la sacristía, con la Hermana Clemencia, Tilo, el molde de Ébano y el pasadizo al
       Osario de Lázaro.
     - ✔ (falta que lo pruebe el usuario) II-e3: **Madre Ilse, la Santa de Cera** (jefe 11) en el presbiterio, con su
       escena (y su música), la cera que pega los pies, las velas que estallan, su alma y el Don **Nana de la Madre**.
       Al caer se abren el rastrillo de atrás y la reja del presbiterio.
  6. II-f, en tres partes:
     - ✔ (falta que lo pruebe el usuario) II-f1: **la decisión de Odo** tras vencer a Ilse: leerlo todo en el Atrio de
       la Catedral (emboscada de la Inquisición y muere mártir; la gente se levanta) o huir con los Descendientes (vive;
       la Iglesia sigue).
     - ✔ (falta que lo pruebe el usuario) II-f2: **contarle a Ébano lo de Tilo**, cantarle a Tilo la canción del
       Árbol Hueco y llevarle su cinta.
     - ✔ (falta que lo pruebe el usuario) II-f3: **Aldren te cuenta tu origen** junto a su hoguera del Recodo.
       Con esto se acaba el Acto II obligatorio.
  7. II-g (opcional), en dos partes:
     - ✔ (falta que lo pruebe el usuario) II-g1: **la Ciudad hundida, Aguaclara, como escenario entero**
       (`HUNDIDA.md`): la Calzada, el Barrio de los Tejados, la Casa de las Mareas, la Plaza, el Puerto y el Palacio;
       la marea que sube y baja; dos atajos; tres gracias; la misión de Marisma.
     - ✔ (falta que lo pruebe el usuario) II-g2: **la Reina Ahogada** (jefe 8) en el Salón del Trono; al caer, el
       agua baja.
  8. ✔ (falta que lo pruebe el usuario) Agrandar **el Castillo Gris** a escenario entero (decisión del usuario del
     2026-12-11; `CASTILLO.md`): 220×200 sobre su cerro, el rastrillo trabado tras Gaspar, el real de los carreteros, la
     obra y la rampa, la Cuervera, el Patio de los Carros, las bodegas, el Patio de Armas, los calabozos y, tras la
     vuelta, el Patio Alto con el Gran Salón; tres atajos y tres élites nuevos o de antes (Tobías, Ivo, Bodo).
  9. **Acto III, «El precio del oro»** (2026-12-15, el usuario: «continua»), por pasos:
     - ✔ (falta que lo pruebe el usuario) III-a: **el Camino de los Peregrinos y las dunas**: la forma del desierto, seis
       sitios con su historia, once grupos, tres ecos, Alondra y la misión «El precio del oro».
     - ✔ (falta que lo pruebe el usuario) III-b: **Zahir, el Jinete del Simún** (jefe 12), en la Garganta: él va a
       caballo y tú a pie. Cierra el paso a la ciudad. Después, hablar con su hijo Hamid.
     - III-c: **Arena Eterna, la gran ciudad**: barrios, el Zoco Bajo (mercado negro), Sabina, Pim, el Patrono y tu casa.
     - III-d: **el Gran Coliseo**, escenario entero, con el torneo: los Gemelos de Bronce (13) y Kesh (14).
     - III-e: **Ramiro, el Campeón Eterno** (15), con cinemática y Don.
     - III-f (opcional): **las Tumbas de los Reyes del Sol**, detrás de la Puerta de los Reyes.
     - III-g: **el volcán**: el Paso de las Caravanas, la Fragua y las Minas con Gorm (16).
     - III-h: **la Forja de los Juramentos**, castillo de unos 30 minutos, con Bruna (17) y el descubrimiento del Concilio.

## Decisiones del usuario

- **(usuario, 2026-12-11) Los castillos son escenarios enteros, gigantes** («espero que los castillos sean escenarios
  enteros, que sean gigantes»): como los grandes de Dark Souls 3, **unos 30 minutos** la primera vez con sus peleas (sin
  el jefe final): varias plantas, murallas, torres y tejados a distintas alturas, varios caminos, atajos que se abren de
  vuelta a la gracia, 2–3 gracias dentro y jefes menores. **Primero la Catedral** (ahora, antes del laboratorio y de
  Ilse, que van dentro), **luego agrandar el Castillo Gris**, y cuando les toque en la historia: **Solmeria, la
  Ciudadela del Invierno, la Forja de los Juramentos, la Torre de las Mil Lentes y el Bastión de las Cumbres**.

- **(usuario, 2026-12-11) El mapa nuevo** (`MAPA_NUEVO.md`, `docs/mapa_nuevo_propuesta.png`):
  - **el anillo de zonas alrededor de Solmeria**, en el orden de los actos, con la Puerta de Solmeria junto a Limhaven
    cerrada hasta el final, «pero que la forma tenga sentido en la historia, la ruta y todo»;
  - **unos 5 minutos** para cruzar cada zona por el camino principal, sin pelear;
  - **viajar desde cualquier gracia**, como ahora;
  - empezar por **el esqueleto y el Acto I**, y después el Acto II.
- **(usuario, 2026-12-11) El mundo, corroído y reventado** («veo demasiado verde, para ser un mundo reventado y corrupto
  todos los bosques son verde brillante, los pantanos son muy vívidos y las Puertas de la Necrópolis es un bosque ultra
  sano»):
  - **A peor por zonas:** Limhaven enferma pero con algo de vida (Brezal, refugio), el Umbrío oscuro y podrido, la
    Ciénaga y la Necrópolis reventadas; cuanto más cerca del Rey o de la Catedral, peor.
  - **Todo esto:** árboles muertos y hierba seca; niebla, ceniza y luz apagada (tinte por zona); ruinas, huesos y restos;
    agua negra y carne corrupta (raíces o bultos de carne donde hay Resquicios).
  - **Primero el aspecto** (la pasada de corrupción en todo el mundo); **después, rehacer el mapa entero** más al estilo
    de Dark Souls 3, «teniendo muy en cuenta que sea explorable más o menos», con **la gran ciudad del desierto** y
    **zonas opcionales**.

- 2026-12-10, **cambio de rumbo: mundo lineal como Dark Souls 3** (en vez de mundo abierto): **un solo mundo conectado**
  con camino principal y zonas opcionales, **zonas anchas que se exploran** (con bordes naturales y pasos entre ellas),
  **sigue habiendo ciudades**, atajos que vuelven a la gracia anterior. **Se sube de nivel solo en Brezal**, con
  **alguien nuevo con su historia** (se viaja allí desde cualquier gracia). Se quedan **los viajeros del camino**; se
  quitan **el caballo, el mapa grande del mundo** (solo minimapa y rombo) y **la fauna suelta de relleno** (los animales
  con historia se quedan). Las partidas guardadas **empiezan de cero** (copia antes).
- 2026-12-10, más del cambio a lineal:
  - **El mapa cambia según avanza la historia** (ejemplos acordados: el puente levadizo del Castillo Gris queda bajado
    como atajo, se arrancan las estacas del camino de la Ciénaga, baja el agua de la Ciudad hundida tras la Reina
    Ahogada, la Iglesia busca a Odo en Brezal, Brezal se llena con los que salvas).
  - **Jefes:** **hablan solo si son humanos, humanos transformados, semihumanos o seres que en la historia pueden hablar**
    (Ruperto y Lisandro hablan; el Ciervo de Musgo no: ni frases ni acotaciones). **Cinemática solo para siete, muy
    trabajada** (cámara, animación, luz y música): Ulric (prólogo), Gaspar, Madre Ilse, Ramiro (final del torneo),
    Sibila (se revela un Velo), Remedios y David Pons Thomas. Los demás, sin cinemática.
  - **Quien sube de nivel: una mujer gótica**, como en los Souls → **Ébano, la Dama de Cera** (propuesta: la cuarta de
    los nombres tallados en el Árbol Hueco; niña de los Descendientes que se llevaron las barcas blancas por su voz,
    escapó de la cera con los ojos sellados por una máscara de cera, de luto, velo de encaje; Mirla la esconde en
    Brezal; te sube de nivel cantándole a tus Resquicios).
  - **La casa se construye en Arena Eterna** (ciudad del coliseo, Acto III), no en Brezal; la escritura lleva la marca
    de Remedios (se mantiene el giro del Primer Velo). Luego, **novios y boda con NPCs** en esa casa.
  - **Tono:** algo oscuro pero no mucho (se piensa en una expansión más oscura); **lo que ya hay se deja como está**.
- 2026-12-10: los enemigos (y la fauna) están siempre en su sitio y reaparecen al descansar en una gracia **y al morir**,
  como en los Souls; los muertos siguen muertos al salir y volver a entrar. Al hablar se ve la cara de cada personaje,
  diseñada a mano (nada al azar); los jefes que no son personas tienen un retrato propio dibujado.
- Acto II (2026-12-10): empieza con Odo llegando a Brezal; la Ciudad hundida y la Reina Ahogada son opcionales; el
  laboratorio de santos va bajo la Catedral; la decisión de Odo llega tras vencer a Ilse.
- Planes para más adelante (2026-12-10): amistad con los NPCs, noviazgo y boda, y elegir el género del personaje (se
  hará junto con la amistad y el romance, para que encajen los pronombres y las frases de los NPCs).
- 2026-12-11, **la casa como hogar de los NPCs** (para cuando se llegue a Arena Eterna y a la casa):
  - **Ébano está en Brezal de forma provisional.** Cuando avance la historia y tengas la casa, puede **vivir en tu
    casa** si le construyes **un cuarto hecho para ella**.
  - Habrá **NPCs con oficio**: herreros y herreras, vendedores y vendedoras… Cada uno con sus cosas (lo que vende,
    lo que hace, su historia), y **puedes invitarlos a vivir en tu casa**.
  - **Noviazgo con los NPCs**: Ébano, la herrera, alguna vendedora y, en general, los que invites a tu casa, **si los
    tratas bien o les decoras bien su cuarto**. Después, **boda**. Ser pareja y casarte **da ventajas**.
  - Respuestas del usuario (2026-12-11):
    - **Ventajas** de la pareja y la boda:
      - **según su oficio**: Ébano te sube de nivel más barato, la herrera refuerza mejor tus armas, la vendedora te
        guarda cosas raras y te hace descuento;
      - **regalos y cuidados**: te deja algo en casa cada día (frascos, comida que cura, materiales);
      - **una bendición para siempre**: un poco más de vida, aguante o algún atributo mientras dure.
    - **Parejas:** de normal, **una sola**. Una **misión secundaria difícil y larga** permite tener **varias a la
      vez**.
    - **Mudanza:** el NPC que invitas **se lleva su taller o su tienda** al cuarto que le construyes. En su ciudad queda
      su sitio vacío, y los vecinos lo comentan.
    - **Género:** los NPCs con los que se puede tener pareja **aceptan a tu personaje sea del género que sea**.

- Modo historia: ver `HISTORIA.md` (decisiones del 2026-12-06: mapa fijo enorme de ~15 min a caballo, ciudades con NPCs
  amistosos, casa por módulos tipo Tears of the Kingdom, niveles y atributos, runas perdidas al morir, cooperativo,
  recogida tipo DS3, creador de personajes, jefes tipo Gael/Margit, historia de Manolo y David Pons Thomas).
- Modo historia, idea original: estilo Elden Ring "normal" (un mundo y una trama). Las historias de cada personaje
  son un extra: completarlas da bonificadores o habilidades nuevas a ese personaje.
- Gráficos: seguir dibujando por código (sin sprites ni imágenes).
- Orden de trabajo:
  - **A)** mazmorras únicas (una arena + un jefe propio por cada arma única, estilo Placidusax),
    arenas únicas para cada jefe final, mapa más grande.
  - **B)** gráficos, animaciones más trabajadas, escenarios animados.
  - **C)** menús.
  - **D)** mecánicas y contenido (eventos, regiones, modificadores, bestiario, retos diarios...).
  - Después: hablar del modo historia.

## Para más adelante (pedido por el usuario)

- [x] **Mejorar los sonidos** (hecho el 2026-12-06). Todo sigue generándose por código, sin archivos:
  - `sintesis.py`: piezas básicas (tablas de onda, cuerda pulsada, campanas, coro, percusión, filtros, eco, bucles sin corte).
  - `sfx.py`: 56 efectos con 118 variantes (golpes según el material, ataques según el arma, elementos, rugidos, muertes según
    el enemigo, pasos según el suelo, trampas, portales, monedas...). Estéreo y posicional: volumen según la distancia y
    reparto izquierda/derecha. El cliente pone la posición de cada evento (`GameClient.on_ev` → `sfx.ctx`).
  - `musica.py`: 6 temas (menú, Bastión, día, noche, jefe, jefe final) y 13 ambientes por bioma, clima, mazmorra y Bastión.
    Se eligen en `client_d.audio_update` y se funden entre sí.
  - Caché en `~/.local/share/nocturna/sonido/v<VERSION>_<rate>/`: efectos ~1 s la primera vez; música y ambientes ~15 s en
    un proceso aparte (empiezan a sonar al estar listos). Subir `sfx.VERSION` al cambiar una receta.
  - Opciones: volumen de efectos, música y ambiente por separado.
  - Ideas para más adelante: voz/rugido propio para cada jefe y tema propio para cada jefe final.

## Fase A — lista de tareas

- [x] Arreglar cierre al usar habilidades (eventos `ucast`/`form`/`song` sin coordenadas en `snapshot`).
- [x] Registro de errores en `~/.local/share/nocturna/errores.log` (`main.log_error`, `server.srv_log_error`).
- [x] `mazmorras.py`: datos de los 8 jefes de mazmorra (`DBOSSES`), ataques propios (`DB_SPECIAL`) y arenas (`DUNGEON_ARENAS`).
- [x] Generar cada mazmorra como una arena única: franja de 8 arenas bajo la isla (`worldgen.build_dungeon_strip`, `gm.ih` = alto de la isla).
- [x] Servidor: jefe dormido → despierta a <430 px → cinemática (`fintro`) → fase 2 (`dphase`) → suelta el arma (`dclear`). En `server_dungeon.py`.
- [x] Ataques propios de los 8 jefes de mazmorra (37 ataques en `server_dungeon.py`) + peligros de escenario en fase 2 (`dboss_env`).
- [x] Dibujo de los 8 jefes (`gfx_dungeon.py`) y sus cinemáticas (`client_dungeon.py`: `dpose`, `DINTRO_FX`).
- [x] Fondos animados de cada arena (`client_dungeon._bg_*`), cambio en fase 2, clima, luz ambiente, proyectiles y peligros nuevos.
- [x] Arenas únicas de los 4 jefes finales: fondo (`_fin_*`) y suelo (`draw_final_floor`) propios, cambian por fase. Solo visual (cliente).
- [x] Mapa más grande: isla 432×432 (antes 352), recuentos de POIs ×1,5, tormenta y fases ajustadas.
- [x] Pruebas automáticas sin errores + capturas revisadas (mazmorras, finales, prueba aleatoria de habilidades).

## Fase B — lista de tareas

- [x] Juego ejecutable: lanzador `~/.local/share/applications/nocturna.desktop` (+ copia en `~/Escritorio`) que abre `jugar.sh`.
- [x] Escenario vivo en el mundo abierto (`client_ambient.py`, mixin `AmbientFX`): viento con rachas, sombras de nubes,
      bandadas (pájaros, gaviotas, cuervos, buitres en círculo, murciélagos de noche) con sombra, hojas, ceniza, almas,
      burbujas de ciénaga y ráfagas de viento visibles.
- [x] Vegetación animada: hierba, juncos y flores ya no se hornean en el bloque (`gfx.SWAY_DECOR`, `Terrain.live_decor`);
      se dibujan cada fotograma meciéndose con el viento y se apartan al pasar un jugador. Copas con brillo que se mueve.
      `Terrain.meta` ahora es `(agua, lava, luces, hogueras, vivos, árboles)`.
- [x] Animaciones de personajes (`client_anim.py`, mixin `AnimFX`): pies que caminan, respiración en reposo, polvo al pisar
      según el suelo, huellas en nieve/arena/ceniza/barro/hielo, salpicadura en agua poco profunda, retroceso + tinte rojo al recibir daño.
- [x] Golpes con peso: el enemigo retrocede y se hincha un instante, estrella de impacto, los críticos congelan los efectos 60 ms
      (`fx_freeze`, solo visual: el servidor no se para) y tiemblan. Muertes: el cuerpo sale despedido, se inclina y se deshace
      en ceniza desde abajo; deja mancha (sangre, icor, huesos, escarcha, ceniza) que dura 18 s (40 s los jefes).
- [x] Capturas revisadas + pruebas sin errores (`pruebas/t_anim_cli.py`, `t_amb_cli.py`, `fuzz.py`).

## Fase C — lista de tareas

- [x] Kit de interfaz común `ui.py`: `panel()` nuevo (degradado, sombra, esquinas y rombos dorados; sustituye al de client.py,
      así que todos los menús lo heredan), `Button` con resalte animado, `Slider`, `Toggle`, `Tabs`, `MenuNav` (teclado),
      `keycap`, `glow_text` (halo + brillo), `vignette_dim`, `open_anim` (entrada suave).
- [x] Opciones (`ajustes.py`, se guardan en `~/.nocturna.json`): volumen, pantalla completa, temblor, números de daño,
      efectos de suelo/nubes (alto/bajo), FPS. Desde el título y desde la pausa.
- [x] Pantalla de título nueva: castillo con ventanas encendidas, niebla, murciélagos, paralaje con el ratón, logo con brillo,
      botones que entran escalonados, navegación con teclado, Opciones y Controles, consejo rotatorio.
- [x] Pausa nueva (`client_menus.py`, mixin `MenusUI`): Continuar / Opciones / Controles / Salir + resumen de la expedición.
- [x] Controles con teclas dibujadas y consejos. Pantalla final animada con tarjetas por jugador y cifras que suben.
- [x] Fuentes: respaldo automático para símbolos que la fuente principal no tiene (✓ ★ ◆ ✚ salían como cuadros en Arch).
      Libro de las Gestas sin textos desbordados.
- [x] Menús de clic (Mesa Redonda, Custodio, Vestidor, Cáliz, Arsenal, mercader) con teclado: flechas/WASD eligen el botón
      más cercano en esa dirección, Enter lo pulsa (`kbnav_*`). Todos los menús superpuestos se abren con animación (`draw_overlay`).
- [x] Mapa grande con zoom (rueda, hacia el cursor, hasta x4) y marcador propio (clic; clic der. lo quita). El marcador sale en
      el minimapa, como columna de luz en el mundo y como flecha con distancia en el borde de la pantalla; se borra al llegar.
      Solo local (no se comparte con otros jugadores).
- [x] Comparar armas: al mirar un arma del suelo sale la equipada debajo, con diferencia de daño y rareza.

## Fase D — lista de tareas (el usuario pidió todas)

Tanda 1 (recomendada):
- [x] D1. Eventos del mundo (`server_d.d_update`, datos en `contenido_d.WORLD_EVENTS`): luna de sangre (runas x2,
      enemigos +25 %, pantalla rojiza), meteorito (aviso, impacto, cráter con botín y guardianes de fuego), caravana
      asediada (3 oleadas de bandidos → runas y 30 % de descuento el resto del día), grieta del vacío (3 oleadas con
      élites → arma rara o legendaria y talismán) y jefe errante (vaga por la isla, botín extra). Cada 70-120 s en el
      día, máx. 2 a la vez. Cartel, columna de luz, icono en el mapa y panel con el tiempo bajo el minimapa.
- [x] D2. Pactos (`contenido_d.PACTS`, 9): se eligen en la Mesa Redonda → botón «Pactos y Noche». Cada uno suma
      Ecos (+10 a +30 %). «Ceguera» oculta el minimapa. Se guardan en `p.rs['em']` y `meta.run_reward` multiplica.
- [x] D5. Herrera (`server_d.d_create_smiths`, 4 fraguas junto a Lugares de Gracia, icono de yunque en el mapa).
      Fundir dos armas de la misma clase y rareza en una de rareza superior, reforjar atributos e infundir elemento.
      El afilado (+12 %) sigue en los mercaderes. Panel `client_d.draw_smith`.
- [x] D9. Élites con rasgos (`contenido_d.AFFIXES`, `server_d.d_make_elite`): veloz, gigante, explosivo, escudo de escarcha,
      vampírico, errático, invocador, ardiente, espinoso. Placa con nombre y rasgos en colores (`client_d.py`).
- [x] D10. Postura (`server_d.d_post_hurt`): barra que se llena con golpes (más con críticos y embestidas), al romperse
      aturde (2,2 s; jefes 3,4 s y cancelan su ataque) y el siguiente golpe hace x2,6 (jefes x2). La instantánea de
      enemigos lleva 3 campos más: `[postura (-1 = rota), códigos de rasgos, escudo]`.
- [x] D13. Bestiario: pestaña nueva del diario ([Tab]). 53 enemigos en 8 páginas por bioma, retrato dibujado con
      `draw_enemy`, bajas por tipo (`save['best']`), historia y debilidad a las 10 bajas, +250 Ecos por página
      completa (`meta.bestiary_update`). Debilidades reales: x1,3 al elemento opuesto, x0,6 al suyo (`WEAKNESS`).
- [x] D15. Niveles de Noche I-X (`contenido_d.NOCHE_LEVELS`, acumulativos, +10 % de Ecos cada uno). Al ganar en
      Noche N se desbloquea N+1 (`save['noche_max']`). El HUD muestra nivel y pactos bajo el panel del día.
      Se pasan al mundo con `gm.d_cfg` antes de crearlo (`server_d.d_mods_init`).
- [x] D19. Señales: [G] señala lo que hay bajo el cursor (enemigo, botín o «aquí»), [T] pide ayuda, [Z] gesto
      «¡Vamos!». La marca del mapa se comparte con los aliados (`['ping', 'marca'|'quitar', x, y]`). Se ven en el
      mundo, en el borde de la pantalla con distancia y en los mapas (`client_d.draw_d_pings`).
Tanda 2:
- [x] D3. Catacumbas cortas con trampas: 5 criptas por isla (`worldgen.build_catacombs`) con un pasillo en zigzag,
      pinchos, saeteras y lanzallamas sincronizados con el reloj del servidor (`server_d.d_traps_update`,
      `client_d.draw_d_traps`, `contenido_d.TRAP_TIMING`), esqueletos y un cofre de nivel superior al fondo.
- [x] D6. Consumibles (`contenido_d.CONSUMABLES`): bomba (se lanza al cursor), cuchillos, 3 aceites elementales
      (40 s), pociones de furia, piedra y viento. Objetos de tipo `'c'` con cantidad; [4] usa y [5] cambia; ranura junto
      a la barra de habilidades. Los sueltan enemigos (más los élites) y cofres.
- [x] D7. Talismanes 13 → 31 (`contenido_d.TALISMAN_EXTRA`, añadidos a `data.TALISMANS` al final de data.py) en
      7 familias. Dos de la misma familia dan una bonificación de pareja (`tal_pair`, aplicada en `d_stats_buffs`);
      rombo de color de la familia en el icono, texto en la ficha, el inventario y el HUD.
- [x] D8. Invocaciones: cenizas de la manada (3 lobos), del caballero y del gran títere. No se gastan: tienen
      recarga (90-120 s). Las sueltan jefes de campo (50 %) y cofres buenos.
- [x] D12. Cazadores de la noche (`contenido_d.HUNTERS`: espada, arco y brujo) desde el día 2, cada 3-5 min:
      persiguen a un jugador, son élites con rasgos, beben hasta 3 frascos y se retiran a los 5 min. Nombre propio
      (`HUNTER_NAMES[id % n]`), seguimiento en el panel de eventos. Sueltan arma épica/legendaria y 2 consumibles.
- [x] D14. Reto diario (casilla en la Mesa Redonda): semilla y 2 pactos sacados de la fecha (`daily_seed`,
      `daily_pacts`), Noche normal. La puntuación son los Ecos de la expedición; récord por día en `save['daily']`
      (últimos 30 días) y aviso en la pantalla final.
- [x] D16. Obras del Bastión: la Maestra de obras (patio de entrada) vende 7 construcciones con Ecos
      (`contenido_d.OBRAS`): jardín, taller, establo, capilla, observatorio, biblioteca y murallas. Se dibujan en el
      Bastión (`client_d.draw_d_obras`) y van al servidor como `o_<clave>` dentro de la meta (`d_apply_obras`).
- [x] D17. Clima global que cambia cada 2-3 min de día (`server_d.d_wx_update`): lluvia (fuego -25 %, rayo +20 %),
      tormenta (además caen rayos con aviso que dañan a todos), niebla (poca visibilidad, crítico +8 %). Variantes por
      bioma cuando llueve: ventisca en las cumbres (más lento), tormenta de arena en el desierto, lluvia de ceniza en el
      volcán (fuego +25 %). De noche se despeja. Efectos visuales y texto en el HUD (`client_d.draw_d_wx`).
Tanda 3:
- [x] D4. Zonas especiales (`worldgen.build_zones`, `server_d.d_zones_update`, `client_d.draw_d_zones`, `contenido_d.ZONE_INFO`),
      una de cada por isla:
      - Coliseo olvidado: pisar el círculo central empieza 3 oleadas de campeones (con élites); si sales 12 s se reinicia.
      - Torre del mago: 3 centinelas y un hechicero élite mantienen un sello; al caer todos sale el tesoro.
      - Ciudad hundida: islas en ruinas entre aguas someras con 3 cofres; los ahogados se levantan sin parar mientras estés dentro.
      - Bosque de setas: setas gigantes que sueltan esporas venenosas al acercarte y 3 setas doradas que curan un 35 % y dejan un consumible.
      Superar coliseo o torre da talismán, arma, botín, runas y cuenta en `rs['zones']` (+80 Ecos cada una).
- [x] D11. 18 enemigos nuevos, 2 por bioma (`contenido_d.ENEMIES_D`, se meten en `ENEMIES` y en las tablas de `BIOMES` al final de data.py),
      con rasgos propios (`server_d.d_trait_tick`, `d_pre_hurt`, `d_on_hurt_player`, `d_on_kill`): caparazón (daño frontal ×0,35),
      drenar (se cura), furia (<40 % vida), rastro (charcos dañinos), estallido (explota al morir) y ralentiza.
      Historia y consejo propios en el bestiario; el bestiario pasa a 5 columnas en páginas de más de 8 enemigos.
- [x] D18. Personajes y encargos: 6 personajes (`contenido_d.NPCS`: Irina, Hermano Odo, Vex, Mirla, Sir Aldren, Pim); 4 por isla
      (`worldgen.build_npcs`, junto a una hoguera). Cada uno ofrece un encargo compartido por el grupo (`server_d.d_make_quest`):
      caza, élite, zona (coliseo/torre), cofres o entrega (objeto marcado en el mapa). Diálogo con retrato (`client_d.draw_npc_dlg`),
      seguimiento en el HUD bajo los eventos y marcas en el mapa. Entregar da runas a todos, botín y +40 Ecos por encargo.
      El guardado apunta cuántos encargos has cumplido para cada personaje (`save['npcs']`); con al menos uno te saludan como a un
      conocido. Base para el modo historia.

## Cómo probar

- Arrancar: `./jugar.sh` (crea `.venv` con `/usr/bin/python3` la primera vez).
- Pruebas sin ventana: carpeta `pruebas/` (instrucciones en `pruebas/LEEME.md`). Usan `SDL_VIDEODRIVER=dummy` y `HOME` apuntando a una carpeta temporal para no tocar
  el guardado real (`~/.local/share/nocturna/progreso.json`).

## Registro

- **2026-12-25** — **Animaciones de todo el juego y Acto III, III-b: Zahir** (el usuario: «mejora el juego, animaciones y
  todo lo que puedas»).
  - **Personas** (`gfx34.draw_humanoid`; vale para el jugador, vecinos, enemigos y jefes): brazos y piernas con codo y
    rodilla (`_limb`), el pie se levanta mientras avanza, los brazos van al revés que las piernas, el cuerpo se inclina
    hacia donde corre y respira por los hombros. La capa va por tramos y llega con retraso.
  - **Gestos** (`gfx34.ACT`, `client_anim.gest_player` / `gest_enemy`): la mano va con el arma. Cada golpe carga, sale
    rápido, se pasa un poco y vuelve a la guardia (`GEST_TAIL`). Solo es dibujo: los tiempos y el alcance del golpe los
    sigue decidiendo el servidor igual que antes. El enemigo se echa atrás mientras prepara y suelta el golpe con el cuerpo.
  - **Voltereta** (`client.draw_tumble`): el cuerpo se encoge y da una vuelta entera, con polvo y dos estelas (antes era
    el muñeco de pie medio transparente).
  - **Bestias y gigantes** (`draw_quad`, `draw_big`): galope con el lomo que ondula, agazaparse y saltar; los gigantes
    levantan los puños y los dejan caer.
  - **Sombras de nubes**: salían cortadas en recto; ahora tienen el borde entero.
  - **Zahir**, conectado y probado (`server_zahir.py`, `client_zahir.py`). La arena de la Garganta se ha movido al centro
    del cañón (se metía en el paredón) y se despeja al generar el terreno (`clear=True` en `jefes.ARENAS`).
    `mundo.VERSION` 36. La lanza va en alto cuando está de guardia y las mangas son añiles (color arena no se veían).
    Arma única: la Lanza del Guía, con el cordón rojo de Hamid.
    Bernarda, la peregrina, se da la vuelta delante de la tormenta (`hasta` en `vecinos.VIAJEROS`) y dice otra cosa cuando
    el viento se para.
  - **Pruebas**: `t_gestos` (tiras de fotogramas `GE_*.png`) y `t_zahir` (tres trozos: caballo, pie, rabia).
    `todas.sh` corre ahora varias a la vez, cada una con su carpeta temporal, y dice al final cuántas van bien y mal.

- **2026-12-15** — **Acto III, III-a: el Camino de los Peregrinos y las dunas** (el usuario: «continua»). Lo que pasa, en
  `desierto.py`; lo que es canon, en `HISTORIA.md` 2.7.
  - **La forma** (`zonas.py`, `mundo.py`): la vaguada baja desde la Puerta de los Peregrinos, se parte en dos alrededor de
    **la Muela de los Nómadas** (un hueco que se rodea por los dos lados), cruza **la Gran Duna** y se cierra en **la
    Garganta**, de unas 60 casillas, antes de abrirse a la llanura de Arena Eterna. `mundo.VERSION` pasa a 35.
  - **Seis sitios** (`sitios.py`):
    - **el Fielato del Oro**, donde la Iglesia pesa lo que llevan los peregrinos (con su libro);
    - **el Carro de los Santos**, con cinco santos de cera que el sol derritió;
    - **el Pozo del Patrono**, donde el agua se paga;
    - **el Costillar**, los huesos enormes donde está rayado «Zahir y Hamid, padre e hijo»;
    - **la Caravana Enterrada**, la que paró el Simún (con su bitácora);
    - **la Puerta de los Reyes**, sellada, para III-f.
  - **Alondra**, la hija que Casta buscaba desde el Acto II, está viva en el Carro con Don Eladio. Con la opción [1] se van
    juntos a los Palafitos: Casta deja el camino y las dos quedan en casa. Se guarda (`desierto` en la partida).
  - **Bernarda**, viajera nueva entre la Catedral y Arena Eterna, es la madre del gladiador Bruto.
  - **Once grupos de enemigos** (nómadas y cobradores con sus frases), **tres ecos** («Lo que pesa un anillo», «Si cantan,
    no escuchar» y «La canción de mi casa»), dos gracias y cinco piezas de decorado: cera derretida, costillas, calavera y
    duna.
  - La misión **«El precio del oro»** empieza cuando Aldren te cuenta tu origen. Condición nueva de las misiones:
    `at:cancela`.
  - Prueba nueva `t_desierto`; `t_ecos`, `t_sitios` y `t_escritos`, al día.

- **2026-12-12** — **El Castillo Gris, escenario entero** (decisión del usuario del 2026-12-11; el usuario: «continua»).
  El recorrido y su porqué, en `CASTILLO.md`, con el plano en `docs/castillo_plano.png`.
  - **El plano** (`castillo.py`) mide 220×200 (antes, 150×126) y crece hacia el norte sobre un cerro de roca
    (`planos.ZTIGHT`). La Puerta Mayor, el Patio del Heraldo y la Encrucijada se quedan en su sitio: el lugar se mueve a
    (2219, 3742) y se ajustan la gracia, la arena de Gaspar, el camino y la zona. `mundo.VERSION` pasa a 34.
  - **Cuando cae Gaspar, el rastrillo sigue trabado** y se rodea la muralla:
    - la Cuesta lleva al **real de los carreteros**, con sus tiendas, sus jaulas, sus sabuesos y el tablón con tu cara;
    - después viene **la obra de la Cuervera**, con la rampa de los canteros hasta el adarve del oeste;
    - el adarve lleva a **la Cuervera** (planta nueva), donde está Tobías, el cuervero, élite, con su cuaderno.
  - **Dentro, patio a patio**:
    - **el Patio de los Carros**, con Ivo, el sargento de la Cosecha, élite, y su tablilla. **La poterna** se abre desde
      aquí: es el atajo al real;
    - la escalinata está cerrada con **una barricada**, así que se pasa por **las bodegas** (planta nueva), donde está el
      libro del granero;
    - se sale a la cantina del **Patio de Armas**, donde están la capilla con su gracia, la horca de Aldric y los
      faroles. **La barricada se echa abajo desde arriba**: es el atajo al Patio de los Carros;
    - **los calabozos** ahora tienen las celdas de castigo, con lo que rayó Aldric la última noche.
  - **Al volver a Brezal con los niños**, la castellana abre el rastrillo, **la reja del cuervo** del Patio Alto y la
    torre. En el Patio Alto están el Gran Salón con el muro de los escudos, el jardín de los cuervos y los Caballeros de
    la Castellana.
  - **Lo nuevo**:
    - **Enemigos**: el carretero de la Cosecha, Ivo, Tobías, que invoca cuervos, y el Caballero de la Castellana.
    - **Guarnición**: 90 enemigos (14 son bandadas de cuervos).
    - **Cosas que mirar**: cinco nuevas. Dos son libros que se guardan: el cuaderno del cuervero y el libro del granero.
    - **Diario**: frases nuevas para la poterna y la barricada, y la de Gaspar cambiada.
    - **Rombo**: lleva a la rampa, o a la poterna si ya está abierta.
  - La palanca de los calabozos pasa a la marca `!`, porque `Canvas` convierte `%` en vacío. La mesa del cantero va en
    `d`, porque `M` pone un mercader en los planos de los lugares.
  - Prueba `t_castillo` rehecha:
    - por dónde se anda con las puertas cerradas y abiertas;
    - las escaleras de todas las plantas;
    - los atajos y la guarnición;
    - la historia entera;
    - lo que se lee.

- **2026-12-12** — **Acto II, II-g2: la Reina Ahogada** (jefe 8, opcional; el usuario: «continua»). Con esto queda
  hecho todo el Acto II. Lo que hace, en `HUNDIDA.md`.
  - **La arena** `trono`: el Salón del Trono de Aguaclara, con el agua por los tobillos y las seis columnas dentro. Al
    entrar, una cortina de agua tapa la escalera. No lleva cinemática: habla al entrar, creyendo que todavía es la
    noche de la Cosecha.
  - **Sus ataques** (`server_reina.py`): cántaro, ola, remolino que tira, agarre que ahoga, hundirse y salir debajo de
    ti, llamada a los ahogados y barrido. Con rabia, **la marea del salón**: solo se salva quien se arrima a una
    columna. Las olas y la marea pegan una vez a cada uno, aunque sean muchos círculos.
  - **Cómo se ve** (`client_reina.py`): gris azulada, con el pelo suelto que flota en las puntas, la corona de olas y el
    cántaro de la estatua, que gotea y vierte agua. También se ven las ondas en el agua, el agua que te cubre en el
    agarre, la cortina de la escalera y los corros a salvo de la marea. Tiene cara para los diálogos.
  - **Su alma**, la Lágrima del lago: el **Cántaro de Aguaclara** (arma única) o el **Aliento de la Reina** (hechizo).
  - **Al caer**, la marea de la ciudad se queda baja, se cierra la misión de Marisma y Marisma lo comenta.
  - **Arreglos de cosas que ya fallaban**:
    - Los ataques de los jefes que se llaman igual se pisaban entre sí, porque todos los jefes comparten la misma clase.
      Osric y la Madre Ilse hacían el barrido de los Sanguijuela, y Lisandro saltaba con el salto de martillo de Gaspar.
      Ahora cada jefe busca primero su ataque propio (`jm_<jefe>_<ataque>`, `server_jefes.j_move_fn`).
    - Los avisos de la Madre Ilse (el sello de cera y la nana) no llegaban al cliente porque no empiezan por «j».
  - Prueba nueva: `t_reina`.

- **2026-12-12** — **Acto II, II-g1: la Ciudad hundida, Aguaclara, escenario entero** (el usuario: «continua»; el
  recorrido y su porqué, en `HUNDIDA.md`).
  - **La historia** (nueva, en `HISTORIA.md`, Acto II): Aguaclara era la ciudad del lago antes de la Ciénaga. En su lago
    cayó un Resquicio; cuando el Rey mandó a la Guardia Gris a hacer la Cosecha de Aguaclara, la reina Nerea se lo tragó
    y le mandó al agua que subiera. El agua no paró. La marea es su respiración, y cada luna sube un poco más en los
    Palafitos.
  - **El plano** (`hundida.py`, 200×150 dentro de su roca): la Calzada con la columna de la Guardia ahogada, la Puerta
    del Lago, el Patio, el Barrio de los Tejados (manzanas con azotea, calles inundadas y los tablones de los pescadores),
    la Casa de las Mareas, la Plaza de la Fuente, el Puerto con la Lonja del Gremio y los embarcaderos, y el Palacio
    (Corte, Aposentos, Antesala y el Salón del Trono hundido).
  - **La marea** (`server_hundida.py`): baja 34 s, sube 6, alta 26 y baja 6. Con la alta las calles son agua honda y
    se va por las azoteas. A quien pilla en la calle lo arrastra a la escalera más cercana (con un golpe); los ahogados
    se hunden y vuelven al bajar. El cliente oscurece el agua mientras sube (`client_hundida.py`).
  - **Atajos**: la reja de la Calle Mayor (desde la Plaza) y la Puerta del Paseo (desde la Antesala; el Paseo se cubre
    con la marea). **Gracias**: la Puerta del Lago, la Fuente de Aguaclara y la Antesala de la Reina.
  - **Enemigos nuevos con su porqué**: la Guardia Gris ahogada, los buzos y ballesteros del Gremio de la Bolsa (buscan
    el Resquicio de la reina para subastarlo) y Ambrosio, el capitán del puerto (élite, con su ancla al lado). 59 en
    total, nivel 4. Pieza nueva: el tejado que asoma del agua (`D_ROOF`).
  - **Quince cosas que mirar**: la columna, la puerta reventada, los tablones con nombres de barcas, la mesa puesta, el
    libro y la regla de las mareas, la estatua de la reina joven, la carta del Gremio («Pim dice que es un Resquicio»),
    la campana de buzo, el banquete, la orden de la Cosecha con el «No» de la reina, su diario, la piedra de los
    Primeros («Sé nadar»), el trono y, cuando baje el agua, la Escalera de los Primeros.
  - **Misión** «La Reina de Aguaclara» (Diario, secundaria): Marisma te lo cuenta cuando vuelve Pardal; el rombo lleva a
    la Calzada y, dentro, al Trono. Marisma tiene frases para después (`by_jd`, nuevo: frases tras caer un jefe).
  - Cambios en el mapa: la ciudad sustituye a la ruina pequeña, el camino y la zona acaban en la Calzada, fuera el grupo
    de ahogados de antes, el Ancla del capitán está en su muelle. `mundo.VERSION` 33. `t_atajos` admite tres gracias
    más. Prueba nueva: `t_hundida`.

- **2026-12-12** — **Acto II, II-f3: Aldren te cuenta tu origen** (el porqué, en `HISTORIA.md`, 2.3).
  - **Aldren se queda en su hoguera del Recodo** con Ceniza desde el final del prólogo, como decía el plan. Antes
    desaparecía. Habla poco y según el momento: tras Lisandro sabe su nombre («le gustaban las manzanas»), y tras la
    Santa te pide que vuelvas.
  - **Cuando Odo ya ha decidido** (muerto o escondido), el Diario abre «El caballero sin blasón» y el rombo lleva a su
    hoguera. Con [1] «Me siento junto al fuego» empieza **la escena**: bandas negras, el mundo más oscuro, su tema y el
    crepitar del fuego.
  - **Lo que cuenta**, en 18 frases:
    - fue caballero de David y le mandaron matar a la criatura más pequeña de Manolo; «me agarró el dedo y no me soltó»;
    - los Descendientes te sellaron la memoria y la luz, y dormiste mil años debajo del Árbol Hueco, con Ébano y los
      otros niños aprendiendo las letras encima de ti;
    - el sello se rajó y te dejó a la puerta del orfanato de la Guardia Gris;
    - se baja la capucha: media cara de ceniza, por el Resquicio que se tragó para tener tiempo de guardarte;
    - eres sangre de Manolo, de los Hijos de Dios: **Lisandro e Ilse eran tus hermanos**;
    - Ramiro sigue encadenado en el Gran Coliseo: «empieza por tus hermanos».
  - **Su cara cambia en mitad de la escena**: retrato nuevo `aldren_ceniza`, con media cara gris agrietada y el pelo y
    la barba grises (`retrato.headgear`, 'ash'). Desde entonces va sin capucha también en el juego.
  - El texto no da por hecho si eres hombre o mujer: «criatura», «su novena criatura», «de los Hijos de Dios».
  - **Caras para los peregrinos del Atrio** (Dorotea, Baldomero, Rosalía y Celso) y alias para Odo y Garza en sus otros
    sitios. `t_caras` admite alias como la misma persona.
  - **Otras piezas**:
    - los vecinos pueden vivir en sitios, no solo en pueblos (`client_vecinos.build`);
    - el Diario admite `me:clave`;
    - `ca_say` acepta (nombre, cara);
    - la partida guarda 'origen'.
  - `t_odo` lo comprueba todo: el rombo, la escena, la cara, lo que dice después, el guardado y que en el prólogo no se
    vea a Aldren dos veces.

- **2026-12-12** — **Acto II, II-f2: Ébano y Tilo**.
  - Tras caer la Madre, Ébano tiene frases nuevas («las velas ya no se inclinan hacia el norte») y **dos opciones**:
    [1] «He visto a Tilo, en el Coro de Cera» y [2] que cante (subir de nivel, como siempre).
  - **Te enseña la canción del Árbol Hueco**, la que cantaban los cuatro niños debajo de las raíces, con la tercera nota
    desafinada a propósito (Tilo lo hacía para hacerla reír). Ella no puede bajar: no sabe si volvería a salir.
  - **En el Coro de Cera**, junto a Tilo: [E] «Cantarle a Tilo la canción del Árbol Hueco». El tarareo se para, luego
    canta contigo desafinando la tercera, y la cera se raja como una vaina. Dentro no hay nadie, solo polvo que huele a
    la resina del Árbol. Su santo queda **rajado y vacío** (`catedral.cells` con 'tilo'), como el molde de Ébano, y al
    mirarlo hay texto nuevo.
  - **Le llevas su cinta**: Ébano se la ata a la muñeca junto a la suya. «Éramos cuatro debajo del Árbol. Ahora hay uno
    menos esperando.» Después habla y tararea distinto.
  - Se guarda en la partida como 'tilo' (0–3). `t_odo` lo comprueba.

- **2026-12-12** — **Acto II, II-f1: la decisión de Odo** (el usuario: «Continúa»; diseño en `HISTORIA.md`, 2.6).
  - **Al caer Ilse**, Odo duda en la Oveja Negra. Tras oírlo todo hay **dos opciones** en el mismo diálogo: [1] y [2]
    (con mando, [Y] y [LS]). Es la primera vez que un diálogo tiene dos.
  - **«Léelo en el Atrio»**: Fermín lleva a Garza con su abuela y Odo te espera delante de la Puerta Grande con los
    peregrinos.
    - Los peregrinos, cada uno con su historia: **Dorotea**, la lavandera del Puerto, que sube cada primavera a oír a
      su Mateo en el coro; **Baldomero**, que ha subido la Escalinata cuarenta veces; **Rosalía**, que vende cirios de la
      Cerería, «de la buena»; y el novicio **Celso**, al que Odo enseñó a leer.
    - Odo lee las cargas, la carta de Lucan y los nombres de la pared. Al oír «Mateo», Dorotea grita, y entonces salen
      de la Casa de la Inquisición (y del Cementerio) **ocho Hermanos de la Llama** a por él.
    - Si caes o te vas, la emboscada se deshace y Odo vuelve a esperar.
    - Al vencerlos, Odo está sentado en el escalón con una saeta en el costado. Muere tarareando una canción que no es
      la de la Santa, y los peregrinos repiten los nombres. Se queda allí sentado, con el libro en las rodillas y un
      cirio a cada lado.
    - **La gente se levanta**: en la Ciénaga hunden las barcas blancas, en la Oveja Negra se lee el libro en voz alta
      por las noches y los Hermanos se encierran en su Casa.
  - **«Vete lejos con Garza»**: Odo deja a Garza con Marisma y se esconde con los Descendientes, en la casa de Oren el
    escriba, donde enseña letras a los niños, «sin cantar». Vive, y la Iglesia sigue: carteles de «Odo, ladrón de
    niños» y el mismo diezmo.
  - En los dos finales, **Garza vuelve con su abuela** a los Palafitos y dice cosas distintas en cada uno.
  - **Diario**: misión «La voz de Odo». Las condiciones admiten etapas exactas (`a2==martir|huida`).
  - `llama.STAGES` gana 'santa', 'atrio', 'martir' y 'huida' (las dos últimas son finales, para los finales del juego).
  - Prueba nueva `t_odo`: las dos ramas, la emboscada (los Hermanos llegan hasta ti, y se deshace si te vas), la
    muerte de Odo, el Diario y el guardado.

- **2026-12-12** — **Acto II, II-e3: Madre Ilse, la Santa de Cera** (jefe 11; el usuario: «continua»).
  - **La arena** (`jefes.ARENAS['presbiterio']`): el centro del presbiterio, llano y sin nada macizo. El altar pasa al
    ábside del norte y las velas, por fuera. Se llega por la escalera de la Santa desde el Coro de Cera; se entra
    andando, y **la cera baja y tapa** la escalera y el rastrillo (cierre `cera`).
  - **Su escena** (está entre las siete con cinemática), con **música propia** (`musica.mus_santa`: el órgano de la
    Catedral y una nana cantada por niños en tres por cuatro, que no resuelve). En ocho planos:
    - reza de rodillas y de espaldas ante el altar, con el coro de cera cantando;
    - se levanta, y se le caen escamas de cera;
    - te habla y viene despacio, goteando;
    - un plano tuyo con humo rojo: «Tú hueles a humo. A aquella noche, la roja»;
    - abre los brazos y todas las velas se avivan.
  - **Cómo es**: enorme, de cera amarilla, con la toca blanca, los ojos cerrados y una **corona de velas**. En la mano
    derecha lleva **el cirial**, un candelero alto que gotea.
  - **Cómo pelea** (`server_ilse.py`, `client_ilse.py`): lenta y enorme.
    - **Abrazo**: abre los brazos y los cierra; si te coge, **te sella en cera**.
    - Manotazo, pisotón (salpica cera) y barrido si te pones detrás.
    - **Goteo**: llueve cera caliente que deja **charcos que frenan**. Si te quedas quieto en ellos sin rodar, la cera
      **te pega los pies**.
    - **Velas** que planta a tu alrededor y **estallan** cuando se acaba la mecha.
    - **Arrastre**: resbala sobre su cera hacia ti y deja un reguero.
    - Con rabia, se agrieta (le sale luz de dentro y abre los ojos) y canta **la nana**: la cera cubre el suelo, prende
      un anillo de velas y al final estalla la corona.
  - **Al caer se derrite.** Epitafio: debajo queda una mujer pequeña con las manos quemadas de cambiar velas, y a
    algunos niños del coro se les agrieta la cera.
  - **Lo que deja**:
    - **Su alma**, la Vela de la Madre: el **Cirial de la Santa** (arma de fuego que estalla) o el milagro **Cera de la
      Santa** (un charco que pega al suelo a los enemigos).
    - **El segundo Don, «Nana de la Madre»**, en **[Y]** (con mando, LT + RB): duerme lo que tienes cerca y cura un
      poco. Los Dones tienen ya dos huecos, cada uno con su espera.
  - **Lo que cambia en la Catedral**:
    - suben el rastrillo de atrás (al Patio de los Peregrinos) y la reja del presbiterio (atajo a la nave);
    - el altar se mira con [E]: «Ilse. Cuidar de los pequeños. Que no se los lleven».
  - **Diario**: se cierra «Bajo la Catedral».
  - **Su cara** para los diálogos: la toca y la cera sobre los ojos, como Ébano.
  - **Arreglos**:
    - en la escalera de la Santa se dibujaba **un barco entero**: el cliente toma la «v» de los planos por un barco
      amarrado;
    - el aviso de la marca de Bastian no llegaba nunca: el evento llevaba el id del jugador donde el servidor espera la
      posición.
  - Prueba nueva `t_ilse` (en la batería).
  - Visto de paso: `t_sanguijuela` falla a veces («se mueve enganchado», el garfio de Abdón). Ya pasaba antes de este
    paso (1 de cada 4 veces con el código anterior); queda pendiente.

- **2026-12-11** — **Acto II, II-e2: el laboratorio de santos, bajo la Catedral** (el usuario: «Continúa»; el detalle, en
  `CATEDRAL.md`).
  - **Dos plantas** bajo la sacristía (`catedral.py`: `ct_banos`, `ct_coro`).
    - **Los Baños de Cera**: la Espera, con las celdas y los nombres de los niños en la pared; la Sala de los Baños, con
      doce tinas; la Despensa de la «sangre de santo»; el Escritorio del Pontífice, con la carta de Lucan; y la Bajada.
    - **El Coro de Cera**: una sala redonda con dos filas de santos; Tilo, que aún tararea, y el molde roto de Ébano; la
      escalera de la Santa con gracia («Bajo el Altar de la Santa»), que sube al presbiterio por debajo del altar; y el
      Pasadizo de los Viejos.
  - **Dos atajos de un solo lado** (`catedral.FLOOR_DOORS`):
    - la portezuela de servicio, de la Bajada al rellano de la sacristía;
    - la reja del Pasadizo de los Viejos. Su escalera sale **al Osario de Lázaro**, en la Necrópolis: ahora tiene
      escalera en su plano, y `plantas` admite sitios como lado de una escalera.
  - **Enemigos y piezas nuevas**:
    - la élite **Hermana Clemencia, la de los Baños** (`banera`), y 23 enemigos más en el laboratorio (63 en toda la
      Catedral);
    - dos piezas: **la tina de cera** con su polea (`D_VAT`, da luz) y **el molde roto** (`D_MOLD`).
  - **Ocho cosas nuevas que mirar**: los nombres, la tina, la sangre, la carta de Lucan, Tilo, el molde, los carros de
    los viejos y el Coro.
  - **Diario**: misión «Bajo la Catedral» (de Bastian a Ilse; `ct:` en las condiciones). El rombo lleva por la sacristía
    a la escalera de la Santa.
  - `t_catedral` lo comprueba todo: las escaleras, los atajos de un solo lado, que se llega a todo andando, la gracia,
    Clemencia y lo que se mira.

- **2026-12-11** — **La Catedral de la Llama Velada, escenario entero** (decisión del usuario: «que los castillos sean
  escenarios enteros, que sean gigantes», unos 30 minutos la primera vez; el diseño y el porqué, en **`CATEDRAL.md`**, y
  el plano en `docs/catedral_plano.png`).
  - **`catedral.py` rehecho**: 240×180 casillas (antes 80×50) y alturas propias. Todo el recinto está en alto; las
    Galerías Altas y el Coro Alto, en 3.
  - **El recorrido**, como en Dark Souls 3: rodeas la Catedral por fuera y por arriba antes de entrar.
    - La Escalinata sube al **Atrio** (gracia). La **Puerta Grande** está atrancada por dentro.
    - Después, el **Cementerio de los Hermanos**.
    - El **Claustro de los Cantores** tiene gracia junto al pozo del jardín. Alrededor: el dormitorio de los niños con
      sus cintas, el aula de canto, la celda del Hermano Odo y el refectorio.
    - La **Cerería**, con calderos, secaderos y moldes del tamaño de un niño. Allí está el **Hermano Fabián, el Cerero
      Mayor**, un élite: fue el maestro de Cirilo.
    - El **Patio de las Campanas** y el **Campanario**, con dos plantas: las cuerdas y las campanas, con nombres de
      niños.
    - El paso del tejado lleva a las **Galerías Altas**, sobre la nave, y de ahí al **Coro Alto**, con el órgano.
    - Se baja al **Nártex** (gracia). Desde allí se quita la tranca de la Puerta Grande: es el atajo, y se guarda.
    - Al lado, la **nave** con Bastian.
  - **Fuera del camino** quedan el **Quemadero** y la **Casa de la Inquisición**, con el tribunal, las celdas y el libro
    de herejes. Detrás están el presbiterio (II-e3), el rastrillo de atrás y el **Patio de los Peregrinos**, de donde
    sale el camino al desierto.
  - **Diez cosas que mirar con [E]**, cada una con su texto: las camas, la celda de Odo, el libro de pedidos, los
    moldes, el órgano, las campanas, el libro de herejes, más el libro de la sacristía y los santos.
  - **La guarnición**: 40 enemigos colocados en el plano (`server_catedral.py`). Cada uno aparece al acercarte y vuelve
    al descansar.
    - Hay dos nuevos: el **Hermano de la Llama** (`llama_hermano`, monje de hábito pardo) y el **Cerero Mayor**.
    - El resto son penitentes, ballesteros, templarios, inquisidores y cantoras (banshees).
  - **Piezas nuevas**: el órgano (`D_ORGAN`) y la campana (`D_BELL`).
  - **Gracias nuevas**: Claustro de los Cantores y Nártex de la Catedral (`mundo.EXTRA_GRACES`).
  - **La arena de Bastian** pasa a ser la nave nueva con el crucero (`jefes.ARENAS['nave']`).
  - **Los caminos** llegan a la Escalinata, a la puerta del coro y a la salida de los peregrinos.
  - **No se puede rodear por fuera**:
    - la Catedral está sobre la roca del monte (`@` → `T_ROCK`) y está en `planos.ZTIGHT`, así que el mundo lineal no
      le pone margen andable alrededor (`mundo.zcover`);
    - la zona de la Necrópolis acaba en la Escalinata;
    - antes se podía ir por fuera de la Escalinata a la puerta del coro y entrar a la nave sin hacer nada.
  - **Detalles técnicos**: el carácter `"` en un plano es hierba (`planos.CH_TILE`). `mundo.VERSION` pasa a 32.
  - **`pruebas/t_catedral.py`** (en la batería) comprueba:
    - que se llega a cada parte andando, y que a la parte de arriba solo se llega subiendo al Campanario;
    - las escaleras, las gracias y la Puerta Grande (solo desde dentro);
    - lo que se mira y la guarnición (el Cerero Mayor vuelve al descansar);
    - además saca capturas `CT_*`.
  - `t_bastian` está al día. También se han ajustado otras pruebas:
    - `t_corrupcion` cuenta la carne podrida delante de la Catedral, porque dentro ahora está su plano;
    - `t_atajos` admite 15 gracias en los actos I y II;
    - `t_montanas` mira el llano de las arenas con caja dentro de la caja.
  - **Batería**:
    - todo OK, salvo `t_consumibles` y `t_herrero`, que nunca imprimen OK;
    - las dos pasadas de fuzz dan ERRS 0.

- **2026-12-11** — **Acto II, II-e1: la Catedral de la Llama Velada y el Hermano Bastian, el Inquisidor** (el usuario:
  «continua»; II-e va en tres partes).
  - **La Catedral por dentro** (`catedral.py`, plano propio de 80×50 en vez del castillo genérico): el atrio con la
    gracia, los santos fundadores y los cirios; la nave con columnas, bancos y braseros; el crucero con la
    **sacristía** al norte (reja con la llave de Bastian; dentro, el libro de la sacristía y la escalera que bajará al
    laboratorio) y el pasillo del coro al sur (allí llega el Camino del Coro); el **presbiterio** tras su reja, con el
    altar de la Santa y los **santos de cera** contra las paredes (no se abre desde la nave: se llegará por debajo); y
    la puerta de atrás con un rastrillo que sube al caer Ilse (si no, se entraba al presbiterio rodeando la Catedral).
  - Dos piezas nuevas (`data.D_WAX`, `D_CANDLES`; `gfx_pueblo`): **el santo de cera** (un niño de cera con una vela
    entre las manos; algunos con la boca abierta, cantando) y **los cirios** de la Iglesia. Los dos dan luz.
  - **Bastian** (`server_bastian.py`, `client_bastian.py`; `jefes.ARENAS['nave']`, que se cierra con **leña ardiendo**
    en la puerta grande y en la del pasillo del coro): mangual en la derecha y antorcha en la izquierda. Ataques:
    mangual, latigazo, remolino, **hogueras** que siguen ardiendo, **la marca del hereje** (una llama roja sobre tu
    cabeza) y, si te curas con la marca, **el castigo** (una columna de fuego casi sin aviso, que renueva la marca).
    Con rabia, el **auto de fe** (tres anillos de fuego). Habla mientras pelea; su epitafio cuenta por qué lo hacía.
  - **Lo que deja:** la Antorcha del Inquisidor (alma): el **Mangual del Inquisidor** o el milagro **Hoguera del
    Inquisidor** (columna de fuego que deja el suelo ardiendo). Su llave abre la sacristía (se guarda).
  - **Diario:** «La Catedral de la Llama Velada» (empieza al caer Osric). Cara propia (`caras.py`).
  - `pruebas/t_bastian.py` (en la batería); `t_historia` va a la gracia de un lugar si su centro cae en una arena (si
    no, empezaba la pelea con Bastian y la encerraba). `mundo.VERSION` 31. Pendiente que ya se ve: **dentro de los edificios
    llueve** (también en el Castillo Gris): el juego no sabe todavía qué sitios tienen techo.

- **2026-12-11** — **Mapa nuevo, paso 3: la Ciénaga y la Necrópolis** (`MAPA_NUEVO.md`, «Paso 3»).
  - **Ciénaga:** los **Cañaverales** (tres islas de monte cerrado, `zonas.HOLES`, con varios caminos entre ellas), la
    **Garita del Diezmo** como estrecho y la Choza de la Bruja en su rincón. **La Ciudad hundida** sale del camino de las
    barcas: rama opcional al noroeste (`mundo.PLACES` 2048, 736), con el Campanario del Arrabal por el camino.
  - **Caminos:** «Palafitos → Barca Varada» y «Barca Varada → Catedral» son el camino principal (antes iba por la
    Ciudad hundida) y la ciudad tiene el suyo. Casta y Cirilo andan por el de las barcas (`vecinos.py`).
  - **Necrópolis:** el **Monte de la Llama** (cordillera pequeña: la Catedral arriba, terrazas con escaleras) y **las
    Calles de los Panteones** (una manzana larga en medio: la calle del norte sube a la Catedral; la del sur, por la
    Cripta de los Cantores, acaba en el atajo).
  - **Atajo del Camino del Coro** (`zonas.LINKS` y `atajos.GATES['coro']`, reja que solo se abre desde la Catedral):
    Bastian la cerró cuando tapió a Ezequiel.
  - Grupos recolocados (`grupos.py`): templarios en la calle del norte, banshees al pie del Camino del Coro, ahogados en
    la rama de la ciudad, y los que el borde nuevo dejaba fuera. `t_atajos` mira también la Reja del Coro.
    `mundo.VERSION` 30.

- **2026-12-11** — **Mapa nuevo, paso 2: Limhaven y el Umbrío con la receta de Dark Souls 3** (`MAPA_NUEVO.md`, «Paso 2»).
  - **El Acto I se queda donde estaba:** las dos zonas ya tenían el tamaño (unos 5 minutos) y estaban en el anillo. Les
    faltaba forma: eran tubos anchos y llanos.
  - **Estrechos:** el **Estrecho del Vado** (la vereda del río se cierra entre riscos en el Puesto) y la **Hoz del Carro**
    (en el Carro Volcado, el camino se mete entre la espesura).
  - **Subidas** (cordilleras pequeñas en `mundo.RANGES`, con escaleras donde cruza el camino): las **Lomas del Brezo**,
    con la Atalaya arriba mirando a Brezal, y el **Otero de los Primeros**, con las Ruinas en lo alto. El Castillo Gris se
    queda en el llano porque sus patios ya tienen alturas propias (subirlo las cortaría por arriba).
  - **Monte cerrado en medio** (`zonas.HOLES`, nuevo): la **Espesura del Rey**, entre la Perrera y las Ruinas, que se
    rodea por los dos lados; y el camino de los Descendientes rodea la **Hondonada de las Raíces** por el oeste.
  - **Atajos de un solo lado** (`zonas.LINKS`, sendas estrechas entre riscos, y `atajos.GATES[k]['side']`): la **Trocha
    de los Lobos** (Carro Volcado → Granja de los Olmedo; las estacas de los Garra se arrancan desde el bosque) y la
    **Senda de las Raíces** (Árbol Hueco → Ruinas; la valla de los Descendientes se desata desde su lado). Desde fuera
    solo se miran (texto propio, `back`); el aviso dice «[E] Mirar las estacas» o «[E] Abrir la valla».
  - Fuera tres sendas del mundo abierto que acababan contra la roca (Puerto–Descendientes, Palafitos–Ruinas, Ciudad
    hundida–Descendientes). Los caminos del Umbrío van por puntos (`path`) para no meterse en el monte cerrado.
  - **Los caminos, con puntos fijos:** los que no tenían `path` se trazaban con un mismo azar en cadena, así que cambiar
    uno movía los de detrás. Ahora todos llevan sus puntos (los mismos de antes; comprobado que salen iguales). El
    **camino de la costa** al Puerto va por dentro de su zona (antes se salía por el norte y la costa no tenía camino).
  - **Grupos recolocados** (`grupos.py`) donde el borde nuevo los dejaba fuera: los cazarrecompensas del Vado esperan
    ahora en el Estrecho; los de la Atalaya, a su sombra; los lobos, los duendes y el oso del camino del norte, en el
    rodeo de la Hondonada; y las arañas del Árbol Hueco, donde el rodeo vuelve a subir hacia él.
  - `mundo.VERSION` 29. Prueba: `t_atajos` mira los dos atajos (desde fuera no se abren; desde dentro sí, y abiertos se
    pasa). Capturas de cada sitio revisadas.

- **2026-12-11** — **Mapa nuevo, paso 1: el esqueleto del anillo** (el usuario aprobó el anillo «pero que la forma tenga
  sentido en la historia, la ruta y todo»; `MAPA_NUEVO.md`, con el porqué de cada tramo).
  - **La mitad oeste ya seguía el anillo** (Limhaven al sur; el Umbrío, la Ciénaga y la Necrópolis subiendo por el oeste
    hasta el norte), así que se queda donde estaba. **La mitad este se recoloca en el orden de los actos:**
    - el **Desierto de Ceniza Dorada** con **Arena Eterna** y el Gran Coliseo, al noreste;
    - las **Fauces del Volcán** con la Fragua y la Forja, al este;
    - las **Cumbres Gélidas** con el **Bastión de las Cumbres** (antes «del Norte», decisión del usuario) y la
      Ciudadela, al este-sureste;
    - el **Bosque Cristalino** con la Torre de las Mil Lentes, al sureste.
  - Lo que se ha movido con ellos: las regiones, el volcán, las cordilleras (Cumbres, su falda, las Lomas de Ceniza, los
    Riscos de Cristal) y el oasis.
  - **Zonas y pasos nuevos** (`zonas.py`), cada paso con su cancela cerrada hasta que caiga el jefe de su tramo
    (`atajos.py`):
    - **Camino de los Peregrinos**, por detrás de la Catedral (Ilse);
    - **Paso de las Caravanas** (Ramiro);
    - **Subida de los Carros de Hierro** (Bruna);
    - **La Falda de las Cumbres** (Halvard);
    - **Senda del Alba**, de la Torre a la Puerta (Elías);
    - **Puerta de Solmeria**, que se ve cerrada desde el Acto I al final del Camino Real (Elías).
  - Los caminos del este van **por dentro de sus zonas y pasos** (`ROADS` admite `path`): así suben los riscos por
    escaleras.
  - **Fermín**, el pegacarteles, va ahora por la vereda del río, que pasa por el Puesto del Vado.
  - La corrupción, también en la mitad este: desierto seco, volcán quemado, Cumbres heladas, Cristal envenenado y
    Solmeria lo peor. Palmeras y cactus enfermos.
  - Las zonas de los actos III a V **solo tienen la forma**: su contenido va con su acto.
  - `mundo.VERSION` 26.
  - **Pruebas:** `t_zonas_fuga` (el anillo entero se alcanza con todo abierto, cada cancela del este corta su tramo, y
    los actos I y II quedan cerrados con la Cancela del Alba) y `t_atajos` (gracias de los actos I y II).
  - **Siguiente:** rehacer Limhaven y el Umbrío con la receta de Dark Souls 3.
- **2026-12-11** — **El mundo podrido, primera pasada: el aspecto** (el usuario: «veo demasiado verde, para ser un mundo
  reventado y corrupto»; decisión en «Decisiones del usuario»).
  - **`corrupcion.py` (nuevo):** lo podrido de cada casilla, de 0 a 1, **a peor por zonas**. Brezal es el refugio (0,12);
    Limhaven está enferma (0,5), el Umbrío podrido (0,63), la Ciénaga (0,86) y la Necrópolis (1) reventadas. Los pasos
    quedan entre las zonas que unen; el Castillo Gris, Espigal, la Perrera, la Catedral y la Ciudad hundida, peor.
  - **Suelo:** la tierra se desatura, se oscurece y tira hacia el color podrido de su zona. Hierba seca, tierra pelada
    con grietas y **agua negra y aceitosa**.
  - **Árboles** (por tramos): sanos, enfermos (amarillean), podridos (copa rala con las ramas a la vista) y **muertos**
    (tronco gris, ramas retorcidas, un hueco y musgo seco colgando; también los pinos). Además: arbustos pardos o zarzas
    secas, flores muertas, helechos y matas secas, y setas pálidas.
  - **Luz** de cada zona: apagada en el Umbrío, verdosa en la Ciénaga y morada en la Necrópolis. **Ceniza** que cae,
    **hojas secas**, sin polen en lo enfermo y **niebla baja** en lo reventado.
  - **Restos:** huesos, escombros y tocones según lo podrido. **Carne** (`D_FLESH`, nueva): bultos y raíces rojas
    alrededor de la Catedral, Espigal, la Perrera y el Castillo Gris, y alguna suelta en lo más reventado. Lo sólido
    (árboles, peñas) sigue en las mismas casillas: no se cierra ningún paso.
  - El minimapa y el mapa general, podridos también. `mundo.VERSION` 23.
  - **Prueba nueva:** `t_corrupcion` (el orden de las zonas, Brezal el refugio, la luz, la carne en la Catedral y no en
    Brezal, el mapa general y el dibujo).
  - **Siguiente:** el plan del **mapa nuevo** (estilo Dark Souls 3, medio explorable, con la gran ciudad del desierto y
    zonas opcionales), para que el usuario lo apruebe antes de rehacerlo.
- **2026-12-11** — **Acto II, II-d: las Puertas de la Necrópolis y Osric, el Sepulturero Mayor** (el usuario: «sigue con
  el II-d»).
  - **La Barca Varada** (sitio y gracia nueva antes del jefe): donde se acaba el agua; las barcas blancas dejan aquí a los
    niños, que siguen a pie. Velas en la borda (las encienden los de los Palafitos, una por niño) y huellas pequeñas hacia
    las Puertas, con las de unas botas muy grandes que van y vuelven.
  - **La Explanada del Sepulturero** (sitio y arena `puertas`, con niebla), delante de la verja: hileras de fosas
    pequeñas con números, la carretilla con sábanas de la Catedral y la chabola con **el libro de las fosas** («412. Pesaba
    poco. Traía una cinta verde»; en la primera hoja, de Bastian: «Son santos. Que duerman»), que va a la estantería.
  - **Osric, el Sepulturero Mayor** (jefe 9, `jefes.py`, `server_osric.py`, `client_osric.py`): enorme y lento, pala de
    sepulturero y un ataúd de niño a la espalda. Palada, barrido, tierra en abanico (frena), **fosas** que se abren en
    fila hacia ti (la última a tus pies; se ven como hoyos en el suelo), **levanta a los viejos muertos** (esqueletos, como
    mucho cuatro; vuelven a la tierra al acabar) y, con rabia, **hace girar el ataúd** con la cadena. Sin cinemática:
    dice sus frases mientras pelea («Cuatrocientos doce agujeros pequeños, y todos los he cavado yo»). Al caer: dentro
    del ataúd no hay huesos, hay cintas, una por fosa. Su llave abre la verja de la Necrópolis.
  - **Su alma, la Cinta del Sepulturero:** la **Pala del Sepulturero** (arma; el arte hace girar el ataúd) o el hechizo
    **Fosas del Sepulturero**. Cara para los diálogos.
  - **Diario:** «Las Puertas de la Necrópolis» (desde el libro de cargas hasta vencer a Osric), con objetivo.
  - **La Necrópolis:** el **Osario del Hermano Lázaro** (el nigromante de la Iglesia que levanta muertos de pie para la
    nave de la Catedral; la orden de Bastian, a la estantería; un cesto lacrado «Pequeños. Son de Osric») y la **Cripta de
    los Cantores** (los maestros del coro; un nicho tapiado sin placa). Eco **«Silencio»**: el Hermano Ezequiel, maestro
    del coro antes que Odo, vio a los niños en la cera y Bastian lo tapió en su nicho. Odo fue su sucesor.
  - **Arreglado:** `sitios.site()` quitaba las filas en blanco de en medio de los planos (se perdían filas de suelo
    despejado); ahora solo quita las de los bordes.
  - `mundo.VERSION` 22. **Pruebas:** `t_osric` nueva (la gracia fuera de la arena, el Diario, las frases, los ataques, las
    fosas, los muertos y que vuelven a la tierra, las poses, la fase 2 con el ataúd, el alma, el epitafio y la verja);
    `t_sitios` (20), `t_ecos` (10), `t_escritos` (los libros nuevos).
- **2026-12-11** — **Acto II, II-c: la Ciénaga, con sus sitios, ecos y vida** (el usuario: «si, continua con el II-c»).
  - **Cinco sitios con su historia** (`sitios.py`, leyenda propia de la Ciénaga: agua, juncos, tablas, estacas):
    - **El Islote de los Herejes**: monjes que huyeron de la Catedral cuando oyeron cantar a la cera. Tres herejes (los del
      grupo `c_herejes`, ahora aquí). Se mira el sermón del Hermano Teodulfo, que fue cantor, y los hábitos quemados.
    - **El Campanario del Arrabal**, junto a la Ciudad hundida: el agua subió en una noche; tres ahogados. La campana
      («Que el agua obedezca a la Reina»), las rayas de las horas en la puerta y un cimiento que es una piedra de los
      Primeros puesta del revés.
    - **El Árbol de los Zuecos**, frente a los Palafitos: cuando las barcas se llevan a un niño, su madre cuelga aquí sus
      zuecos (los de Garza y Pardal, tachados). Una cinta de lana nueva con «Tilo» y «Ébano» y «recuerda». El árbol se
      dibuja muerto y con los zuecos colgando (`gfx34._zuecos`).
    - **La Choza de la Bruja de los Juncos**: vende remedios a los Palafitos y a los barqueros de la Catedral; su recetario
      («para que un niño no llore en la barca… La Madre ya no quiere que duerman: quiere que canten»). La bruja y sus dos
      limos (antes el grupo `c_bruja`).
    - **La Garita del Diezmo de Cera**, en el camino: la Iglesia cobra cuarenta velas por casa cada luna nueva; quien no
      llega, paga en cantores. El libro del diezmo y el cartel que busca al Hermano Odo. La guardan los **penitentes de
      la Llama Velada** (`data.py`: `llama_penitente`, `llama_ballestero`; hábito blanco, capucha roja), la tropa de la
      Iglesia que saldrá también en la Catedral.
  - **Tres ecos** (`ecos.py`): «Recuerda» (Mirla y Junco, de niños, atan la cinta por Ébano y Tilo), «Treinta y siete»
    (a Casta le faltan tres velas y se llevan a su hija Alondra, que canta para que no le hagan daño a su madre) y
    «Maestro» (el Hermano Teodulfo oye a Tilo cantar dentro de la pared de cera; esa noche se van doce monjes).
  - **Escritos** (`escritos.py`): el cimiento del Campanario (Mirla lo traduce: «Debajo duerme el agua. Quien levante esta
    piedra, que sepa nadar») y dos libros para la estantería de la casa: el libro del diezmo y el recetario de la bruja.
  - **Vida en el camino** (`vecinos.VIAJEROS`): **Casta**, que anda cada día hasta la garita a preguntar por Alondra, y el
    **Hermano Cirilo, el cerero**, que sube la cera del diezmo a la Catedral, fue amigo de Odo y no baja al sótano. Con
    sus caras. Sin fauna nueva (la Ciénaga ya tiene sapos, sanguijuelas y mosquitos; nada de relleno).
  - **Arreglado:** Ébano decía que Junco no salió de la cera, pero Junco es el herbolario de los caminos. Ahora: a Tilo
    también se lo llevaron las barcas, y no salió.
  - `mundo.VERSION` 19. **Pruebas:** `t_sitios` (16 sitios), `t_ecos` (9), `t_escritos` (los dos libros nuevos),
    `t_caminos` (8 viajeros), `t_caras`.
- **2026-12-10** — **Mundo lineal, paso 5: la casa, a Arena Eterna** (el usuario: «continua»; su decisión: «que siga el
  sistema de construir tu casa en una ciudad intermedia del juego»).
  - **Fuera la casita de Brezal y la casa del Puerto.** Remedios ya no vende: el terreno de la valla era de los Ferrán
    «y hay cosas que un pueblo no vende». Maese Ordóñez tampoco: el solar del Barrio Alto «ya está vendido; alguien de
    fuera, por carta, en oro viejo y sin regatear» (y el pregonero lo grita).
  - **La casa por cuartos, ahora en Arena Eterna** (`casas.py`): el solar de la calle del Patrono, junto al palacio del
    Patrono de los Juegos, vallado y con tierra pisada (`pueblos._arena`). Lo vende **Casiano, el mayordomo del
    Patrono** (6.000 runas), que solo lleva las cuentas de un dueño que «prefiere no figurar». La **Maestra Ilduara** se
    muda allí: el Gremio la mandó a levantar la casa de apuestas, y se quedó. Los ocho cuartos y lo que hacen, igual que
    antes; con tejados de azotea, como el resto de la ciudad.
  - **El lacre de brezo:** al comprar, Casiano te da la escritura; el lacre no es del Patrono, es una ramita de brezo.
    Lo has visto antes: en el Castillo Gris, las cartas de la castellana al Rey ahora acaban en un «No» cerrado con un
    lacre que no es del Rey, una ramita de brezo. Remedios (Brezal, el brezo) es el Primer Velo; esto lo anuncia sin
    decirlo.
  - **Diario:** «Echar raíces» pasa a Arena Eterna; no sale hasta tener la casa (la ciudad es del Acto III y aún no se
    llega). La cama de la casa sigue haciendo que despiertes allí al morir.
  - **Pruebas:** `t_casa` (Remedios y Ordóñez sin opción de compra; Casiano vende, sale la escritura con el lacre de
    brezo; Ilduara levanta los cuartos; cama, capilla, biblioteca, jardín y guardado) y `t_misiones`.

- **2026-12-10** — **Mundo lineal, paso 4: los jefes** (el usuario: «sigue»).
  - **Cinemática solo para los siete** (`jefes.CINE`: Ulric, Gaspar, Madre Ilse, Ramiro, Sibila, Remedios y David Pons
    Thomas; de momento existen Ulric y Gaspar). La Bestia, Lady Corvina, Lisandro, el Ciervo y los Hermanos
    Sanguijuela ya no tienen escena: entras, se cierra la arena y empieza la pelea. **La primera vez dicen sus frases de
    presentación mientras pelean** (`jefes.first_lines`, `server_jefes.j_first`: sin las acotaciones entre paréntesis,
    una detrás de otra como subtítulos; en pareja, primero Senén y luego Abdón). Las otras frases esperan a que acabe,
    y si pasa algo (cambio de fase, muerte) se corta. Fuera los efectos de sus escenas (`client_jefes.jf_scene_fx`).
  - **El Ciervo de Musgo no habla**: ni frases ni acotaciones (`say={}`, sin intro). Su historia sigue en el epitafio.
  - **La cinemática de Gaspar, pulida** (`jefes.SCENES['gaspar']`):
    1. Noche azul ante la Puerta: la cámara baja desde la Puerta del Castillo Gris hasta él, arrodillado de espaldas
       mientras dobla la campana. A ti te pone en tu marca, delante de él (`you`), para que quepáis los dos en el plano.
    2. Se levanta (polvo) y se gira.
    3. «Te he buscado por media isla…», con la cámara acercándose.
    4. «Me llaman el Heraldo Cojo…», mientras viene cojeando (polvo a cada paso) y suben brasas a vuestro alrededor
       (Valdris, que ardió), con el plano teñido de fuego.
    5. Un plano de ti.
    6. «No sabes quién eres…», con el martillo en alto.
    7. La luz que el Rey le prestó: columna de luz, destello, chispas por la armadura, la campana y un tono dorado.
    - Su nombre sale en un cartel **dorado** (antes, morado como todos: `jefes.CINE_CARD`).
    - **Música propia**, `musica.mus_heraldo`: el motivo de la Guardia Gris del cuartel muy despacio, con la trompa, una
      campana grave que dobla, bordón y un coro que va subiendo («suena a la Guardia, pero a funeral»).
    - Nuevo en las escenas: la cámara se mueve dentro del plano (zoom inicial y final, `off2`), color por plano
      (`grade`), efectos que se repiten (`rep`) y tu marca (`you`).
  - En cualquier cinemática de jefe ya no se ven el minimapa, el nombre de la zona ni el objetivo.
  - **Pruebas:** `t_ciervo` (sin escena y sin una palabra en toda la pelea), `t_lisandro` y `t_corvina` (sin escena;
    dicen sus frases en orden), `t_sanguijuela` (se presentan los dos hablando, sin escena) y `t_h3` (las dos
    cinemáticas).
  - **Dos pruebas que fallaban a veces**, arregladas:
    - `t_sanguijuela`: si Abdón te enganchaba dos veces seguidas, comparaba con dónde estabas en el primer enganche.
    - `t_fauna`: ponía al jugador a 150 px de la oveja más cercana, pero las ovejas de Brezal se asustan a 130; pasaba
      solo si otra quedaba más cerca por casualidad.
    - `t_corvina`: exigía que en 30 s de fase 2 saliera uno de sus ataques nuevos (al azar); ahora espera hasta 60 s.

- **2026-12-10** — **Mundo lineal, paso 3: Ébano, la Dama de Cera** (`ebano.py`, `client_ebano.py`), decisión del usuario
  («que la que te suba de nivel sea una mujer gótica como siempre ha sido en los souls»).
  - **Su historia:** una niña de los Descendientes (su nombre está tallado en las raíces del Árbol Hueco con los de
    Junco, Mirla y Tilo) que cantaba mejor que nadie. Hace veinte años se la llevaron las barcas blancas «para cantarle
    a la Santa» y la metieron en la cera bajo la Catedral; la cera le selló los ojos. Una noche se rajó y echó a andar.
    Mirla la encontró en la linde de la Ciénaga y la esconde desde entonces en Brezal. No ve, pero oye los Resquicios:
    si les canta su trozo de la canción del dios muerto, despiertan (subir de nivel). Viste de luto por los que siguen
    en la cera. A Tilo también se lo llevaron las barcas, y no salió (Junco sigue vivo: es el herbolario de los
    caminos de los Descendientes).
  - **Su casa:** la casa de las velas, detrás del huerto de Mirla, junto al camino del norte (`pueblos._brezal`). Ella
    está al fondo, entre velas encendidas que dan luz (`client_ebano.CANDLES`).
  - **Su muñeco y su cara:** vestido de luto con una cinta granate, velo de encaje negro y la máscara de cera sobre los
    ojos (`client_ebano.veil_hair`); en el retrato (`caras.py`, `retrato.headgear`: 'wax' y 'lace'), la máscara tapa los
    ojos del todo, con el borde derretido y dos goterones.
  - **Lo que dice** cambia con la historia (vecinos 'by'): su presentación; la Bestia del Molino («lo oía llorar desde
    aquí»); Odo en la posada («huele a la Catedral»); los niños de la cera («yo estuve dentro»); el libro de cargas
    («Bastian. Él me puso la vela en las manos»).
  - **Subir de nivel solo con ella:** en su diálogo, [1] «Canta para mí» abre el panel de subir de nivel con su nombre,
    su cara y lo que canta (`ebano.SING`, y al acabar `ebano.DONE`). El servidor solo deja subir de nivel junto a ella
    (`server_story.eb_near`). En el menú de la gracia, «Subir de nivel» pasa a ser **«Volver a Brezal»** (viaja a la
    gracia de la plaza si ya está encendida). Los consejos del prólogo, el aviso del HUD y el Diario lo cuentan.
  - **Pruebas:** nueva `pruebas/t_ebano.py` (su casa se alcanza andando desde la gracia, habla, tiene cara, sube de
    nivel con ella y no en otra gracia, «Volver a Brezal», lo que dice en el Acto II); `t_h2` sube de nivel con ella.
  - **Arreglo de paso** (`server_sanguijuela.py`): al soltarte el garfio de Abdón, el cliente seguía viéndote
    «Enganchado» un instante mientras el golpe final te apartaba (la prueba fallaba a veces). Ahora el servidor avisa de
    que te suelta antes del golpe.

- **2026-12-10** — **Mundo lineal, paso 2: gracias, enemigos a mano y cancelas** (`grupos.py`, `atajos.py`,
  `server_atajos.py`, `client_atajos.py`).
  - **Gracias** (`mundo.EXTRA_GRACES`): fuera las de «Camino de A a B» a media ruta (eran genéricas). En las zonas
    quedan 12, como las hogueras de Dark Souls: las de los pueblos, la Encrucijada del Heraldo, la capilla del castillo,
    la Linde, la Puerta de la Perrera y tres nuevas con su razón: la **Hoguera de Aldren** en el Recodo (el caballero
    se queda ahí con Ceniza; en el Acto II te cuenta tu origen junto a ese fuego), el **Farol del Espinazo** (el que
    cuelgan los de los Palafitos al final del desfiladero) y el **Banco de los Dolientes** (pasadas las Puertas de la
    Necrópolis, donde se dejaba a los muertos para el Sepulturero).
  - **Enemigos colocados a mano** (`grupos.py`, `server_puestos.pu_make`): se acabó el sorteo por celdas. 50 grupos
    (17 en Limhaven, 14 en el Umbrío, 12 en la Ciénaga y 7 en la Necrópolis), cada uno con su razón en el comentario:
    los cuervos de la Castellana vigilando el camino de su castillo, los cazarrecompensas que leyeron tu cartel en el
    Puesto, los lobos de la granja quemada de los Olmedo, los monteros de Lisandro con sus sabuesos, los herejes que
    huyeron de la Catedral, la gente de los Sanguijuela en su pasarela, los ahogados de la ciudad hundida, los templarios
    del camino de la Catedral... El servidor busca cerca de cada uno el primer sitio donde se pueda estar. Fuera
    `server_story.PACKS`.
  - **Cancelas que abre la historia** (`atajos.py`): cortan el paso de risco a risco, como la capa 'atajos' del mapa.
    La **cancela del Espinazo** (de la Iglesia, para que nadie de la Ciénaga suba a contar lo de las barcas): el
    Hermano Odo te da su llave al aceptar ir a los Palafitos (frase nueva y entrada nueva del Diario). Las **Puertas de
    la Necrópolis**: la verja que abrirá la llave de Osric, el Sepulturero (II-d). Antes de tener la llave, [E] la mira.
    Se guarda en la partida ('atajos').
  - **El nombre de la zona** al entrar (y en el mapa, el guardado...) sale ahora de `zonas.py` («Paso del Espinazo»,
    «Ciénaga Podrida»...); donde se tocan dos, tiene que durar 2 s para que no parpadee.
  - **Pruebas:** nueva `pruebas/t_atajos.py` (las cancelas se miran, se abren con la llave, se guardan y el cliente las
    ve; las gracias nuevas); `t_zonas_fuga` comprueba que con la cancela del Espinazo cerrada no se llega a la Ciénaga y
    con la de las Puertas no se llega a la Necrópolis; `t_puestos` comprueba que todos los grupos tienen sitio en su
    zona, lejos de pueblos, gracias y sitios, y a más de 40 casillas unos de otros.

- **2026-12-10** — **Mundo lineal, paso 1: el mapa** (`zonas.py`, `mundo.py`), decisión del usuario («hacer uno como el
  dark souls 3, lineal pero con zonas opcionales»).
  - **Zonas** (`zonas.ZONES`): cada una es una unión de «valles» (cadenas de puntos con radio); el borde serpentea con
    ruido. En orden: **Espigal** (el prólogo, cerrado: solo se sale por el Salto), **Praderas de Limhaven** (el río del
    Recodo al Puesto del Vado y a Brezal, el camino real hasta el Castillo Gris, y ramas opcionales: la granja de los
    Olmedo, la Garra y el Túmulo, la costa hasta el Puerto y la Ermita), **Bosque Umbrío** (la linde por el carro
    volcado, el claro del Ciervo como puerta del bosque, la Perrera, la cabaña, las Ruinas, el altar, y al norte el Árbol
    Hueco y los Descendientes), **Ciénaga Podrida** (los Palafitos, el embarcadero y la Ciudad hundida) y **Necrópolis**
    (hasta la Catedral). **Pasos** estrechos entre zonas: el **Paso del Espinazo** (un desfiladero entre riscos, del
    Umbrío a la Ciénaga) y las **Puertas de la Necrópolis**. Las zonas de los Actos III–V se hacen con sus actos.
  - **Fuera de las zonas** (`mundo._gen_iter`): la tierra sube al nivel más alto y el borde es siempre roca (riscos de
    cara al sur, rebordes a los lados, sin escaleras ni rampas); dentro, junto al muro, el suelo se queda un escalón por
    debajo. Encima, espesura de su bioma (`THICKET`) y, en las primeras casillas, un seto cerrado (`HEDGE`) para que se
    vea que por ahí no se pasa. El mar de fuera es hondo. Los lugares y sitios que caen en una zona cuentan enteros como
    dentro. `mundo.zone_d` da la distancia al borde igual que la generación.
  - **Fuera:** el **caballo** en la historia (Aldren se queda a Ceniza: «es viejo, como yo. Tú irás a pie, que se ve
    menos»; el Diario y los consejos del prólogo, cambiados), el **mapa grande** (la M no hace nada; el viaje rápido
    enseña el nombre de la zona en vez del mapita) y la **fauna de relleno** (`server_puestos.P_FAUNA = 0`; las ovejas
    de Brezal y los perros de la Perrera siguen). Los enemigos sueltos solo salen dentro de las zonas, lejos del muro.
    Las patrullas y los viajeros recorren solo el tramo de su camino que queda dentro (`mundo.road_inside`).
  - **Arreglo de paso:** los Palafitos no tenían entrada andando (la pasarela de la orilla daba contra la pared de atrás
    del palafito del norte); ahora tiene puerta.
  - **Partidas:** copiadas en `~/.local/share/nocturna/copia_mundo_abierto_2026-12-10/` y borradas (se empieza de cero).
  - **Prueba nueva** `pruebas/t_zonas_fuga.py`: desde Brezal, andando, no se sale nunca de las zonas (relleno de 1,3
    millones de casillas), se llega a todas las zonas, gracias, lugares, sitios y arenas de dentro, y Espigal está
    cerrado.

- **2026-12-10** — **Acto II, II-b: los Hermanos Sanguijuela** (`server_sanguijuela.py`, `client_sanguijuela.py`).
  - **El embarcadero** (`sitios.py`, junto al Camino de la Ciénaga entre los Palafitos y la Ciudad hundida): una
    plataforma de tablas sobre agua honda, con la pasarela al norte, tinajas de sanguijuelas, la jaula de los niños,
    garfios colgados y dos barcas blancas amarradas. Piezas nuevas: la barca blanca (`D_BOAT`, encalada, con la llama
    roja de la Iglesia en la proa) y las estacas del camino con su trapo blanco (`D_STAKE`), en `gfx_pueblo.py`.
  - **Jefe 7, en pareja** (primer jefe doble: `jefes.ARENAS[...]['pair']`, `jefes.PAIRS`). Abdón, el Barquero (grande,
    calvo, botas de pescador), con el garfio: lo echa muy lejos y, si te engancha, te arrastra y **te sujeta** (no te
    mueves, ni ruedas ni atacas; se ve la cuerda) mientras **Senén**, el Sangrador (flaco, capucha granate), corre a
    **sangrarte**: cada mordisco te quita vida y se la da a él. Abdón también barre, da con el remo, embiste y te echa
    una red que te frena; Senén pincha con la lanceta, te tira sanguijuelas (las que muerden le curan) y salta atrás
    si te pegas. Con rabia: la ahogadilla de Abdón (salta y caen las tablas) y la tinaja que vuelca Senén (sanguijuelas
    en corro). **Si cae uno, el otro se arrodilla junto a él y se levanta enfurecido** (Senén, además, se bebe una
    tinaja). Dos barras de vida. Se cierra con estacas y redes en la pasarela. Si pierdes, vuelven los dos.
  - Presentación con los dos hablando, caras diseñadas (gemelos: la misma cara, uno gordo y otro chupado), alma
    «Tinaja de los Sanguijuela» → el **Garfio del Barquero** o el hechizo **Las niñas de Senén** (sanguijuelas que te
    devuelven lo que chupan).
  - **Después**: en la barca blanca, [E] → **Pardal**, el hijo de Fidel el anguilero, en una jaula (no cantó), y el
    **libro de cargas** («Al Muelle de la Catedral, para el Hermano Bastian: tres niños que cantan; doce cubos de sangre
    de santo... La Madre pide más»). Pardal vuelve a los Palafitos; Fidel, Marisma, Odo y Garza lo comentan. Misión
    «Las barcas blancas». Etapas nuevas del Acto II: 'barcas' y 'libro' (`llama.py`).
  - Prueba nueva `pruebas/t_sanguijuela.py`. Batería entera bien (fuzz ERRS 0 dos veces); puestas al día `t_sitios` (11
    sitios) y `t_lisandro` (tras Lisandro, los vecinos ya están en la etapa de Odo).
- **2026-12-10** — **Acto II, II-a: el Hermano Odo y Garza** (`llama.py`, `server_llama.py`, `client_llama.py`). Al caer
  Lisandro, la historia del Acto II pasa a 'odo': Odo y Garza se esconden junto a la Oveja Negra, en Brezal, y la misión
  «La niña que cantaba» se abre en el Diario. Odo cuenta su historia en seis frases (maestro del coro de la Catedral;
  las barcas blancas se llevan a los niños que cantan bien «para cantarle a la Santa»; bajo la Catedral los vio dentro
  de la cera; se quemó las manos con las velas al sacar a Garza) y solo en la última ofrece «[1] Iré a los Palafitos».
  En los Palafitos, Marisma («[1] Garza está viva») cuenta lo de los Hermanos Sanguijuela y el Camino de la Ciénaga.
  Lo que responden se pasa con [E]. Fermina, Remedios, Marisma, Fidel y Garza tienen frases nuevas según la etapa; Odo
  y Garza, su cara diseñada. Se guarda como 'acto2'. Prueba nueva `pruebas/t_llama.py`.
- **2026-12-10** — **Arreglo: el juego se congelaba al entrar** (avisado por el usuario: «me peta antes de entrar… ahora
  de repente va»). `server_puestos.pu_tick` decidía de golpe los grupos de las 25 celdas de alrededor, y eso obligaba a
  generar en ese momento todo el terreno que tocaban (unos 0,2 s por trozo, decenas de trozos). Ahora una celda solo se
  decide cuando su trozo de terreno ya está hecho (lo va haciendo `mundo.prefetch` poco a poco), y su grupo sale en
  cuanto lo está. Además, `main.py` apunta en `errores.log` los cierres de golpe (faulthandler).
- **2026-12-10** — **Retoque antes del Acto II: enemigos en su sitio y caras al hablar** (pedido por el usuario).
  **Puestos fijos** (`server_puestos.py`): el mundo se parte en celdas de 32 casillas y cada una decide, siempre igual
  (con su semilla), si tiene un grupo de enemigos (de `server_story.PACKS`) y/o uno de animales (`server_fauna.GROUPS`),
  dónde y quiénes; aparecen al acercarse y se retiran al alejarse, pero siempre en su sitio y con los mismos miembros.
  Ya no salen grupos al azar alrededor del jugador. Los muertos quedan muertos (`st_dead`, se guarda con la partida,
  también los de la guarnición del Castillo y la Perrera) hasta descansar en una gracia o morir: entonces vuelve todo y
  los vivos regresan sanos a su sitio (`story_reset`). Lo mismo para los sitios pequeños (siempre los mismos enemigos),
  las patrullas y el rebaño de Brezal. Un enemigo que te persigue a más de 1000 px de su sitio lo deja y vuelve.
  **Caras** (`caras.py`): 71 personajes con la cara diseñada a mano (edad, peinado, barba, gesto, cicatrices, pinturas)
  y los colores, la ropa y lo que llevan en la cabeza sacados de su muñeco del juego; `retrato.py` dibuja ahora
  capuchas, tocas, pañuelos y yelmos. `retrato_bestias.py` dibuja a Ruperto (oso con el delantal y harina), a Lisandro
  (lobo con el jubón de la Corona y el collar de oro) y al Ciervo de Musgo. La cara sale junto al texto en el cuadro de
  los vecinos y viajeros (también Mirla cuando traduce), en el del prólogo y en lo que dicen los jefes
  (`client_caras.py`). Pruebas nuevas `pruebas/t_puestos.py` y `pruebas/t_caras.py`.
- **2026-12-09** — **Paso 6: ecos, murales y libros del Acto I** (todo del cliente; se guarda con el mapa de la ranura).
  **Ecos** (`ecos.py`, `client_ecos.py`): una mancha de luz azul en el suelo; con [E] se ve una escena de 20–30 s del
  pasado con figuras fantasmales (los vecinos dibujados y teñidos de azul) que andan, se miran y hablan con subtítulos,
  mientras el mundo se tiñe de azul ([E] otra vez o alejarse la corta; la mancha de los vistos queda más tenue). Seis:
  **La última primavera** (la Horca: «cinco niños o cinco cuerdas», Ferrán y Remedios), **Cuarenta y tres** (la Granja:
  la hija de los Olmedo y la mujer con capucha del bosque), **Los dientes pequeños** (el Carro: la niña que hace morder la
  cerradura; «que digan que fueron los lobos»), **Otra vez el agua** (el Recodo: el viejo que te saca del río y no dice
  quién es), **La sonrisa** (la Ermita: el cura que manda pintar la sonrisa sobre el original de los Primeros) y **Mil
  almas pequeñas** (el Altar de las Raíces: los Primeros hacen a Manolo con almas). **Murales** (`escritos.MURALES`): al
  mirar la piedra del Túmulo, el altar partido o los nombres del Árbol Hueco se calcan; la próxima vez que hablas con
  Mirla te los traduce frase a frase ([E] pasa a la siguiente) en vez de abrir su menú: los Primeros hicieron a Manolo,
  los Resquicios son sus mil almas, «recuerda» bajo cada nombre. **Libros** (`escritos.LIBROS`): el libro de guardia de
  la Atalaya, el libro de piezas de los monteros, el Libro de la Cosecha y las cartas de la castellana se guardan al
  leerlos y luego se leen en la estantería de la casa, junto con lo que sabes de los jefes. Los planos de `sitios.py`
  son ahora rectángulos enteros (lo que no se escribe es suelo del bioma, sin árboles al azar encima). Pruebas nuevas
  `pruebas/t_ecos.py` y `pruebas/t_escritos.py`.
- **2026-12-09** — **Paso 5c: diez sitios pequeños con historia en el Acto I** (`sitios.py`: plano, historia, enemigos con
  su razón y cosas que se miran con [E]; `client_sitios.py`, todo del cliente). Al descubrir un sitio se cuenta su
  historia en el cuadro de diálogo. En Limhaven: **la Horca del Camino** (los cinco de Brezal que no entregaron a sus
  hijos; tumbas y cuervos de la Castellana), **la Granja quemada de los Olmedo** (escondieron a su hija; el hueco bajo las
  tablas, el pozo con 43 rayas y «me voy con la señora del bosque»; lobos), **el Campamento de los Garra** (cazarrecompensas
  con un jefe élite; el tablón con tu cartel, el de la Enmascarada y el de Pim; la jaula), **la Atalaya del Brezo** (la
  Guardia cuenta los niños de Brezal; el libro de guardia con el caballo gris sin jinete), **el Túmulo de los Primeros**
  (sin enemigos; letras que Mirla sabría leer) y **la Ermita de la Llama Velada** (sin enemigos; el cuadro de Manolo y los
  siete velos, con la sonrisa repintada; el cepillo). En el Umbrío: **la Cabaña de los monteros** (sabuesos y ballestero;
  el libro de piezas con un desertor y la oreja para Lisandro; los collares), **el Árbol Hueco** (un roble gigante con
  raíces; los nombres de Junco y Mirla tallados; arañas), **el Altar de las Raíces** (la misma escena que la ermita, pero
  el hombre grita; enredaderas y hongos) y **el Carro Volcado** (un carro de la Cosecha abierto desde dentro; lobos).
  Se añaden al final de `mundo.DESIGNED_SITES` (los ids de antes no cambian; `abs=True` = ya en casillas de 6.144) y
  `mundo.VERSION` pasa a 15. Las marcas de estos planos que llevan algo encima (horca, carro, valla…) quedan sobre el
  suelo de alrededor (camino, losas o la tierra del bioma: `planos.GROUND` calculado y `stamp` sabe usar la del bioma).
  El Puesto del Vado ya tiene soldados de la Guardia Gris (antes espadachín, lancero y ballestero genéricos).
  Arreglos: los soldados de las patrullas usaban `e.pt`, que ya era el tiempo de la pose de los jefes: en el prólogo el
  servidor fallaba en cada paso (ahora `e.pt_id` y `self.pt_list`). Los viajeros paran en el borde de los pueblos y de
  los sitios y recorren el tramo libre más largo (Fermín va de la Arena Eterna al Puesto del Vado). `t_historia` ya no
  recorre las arenas de jefe (desde la parte B, entrar andando empieza la pelea y te encierra). Prueba nueva
  `pruebas/t_sitios.py`.
- **2026-12-09** — **Paso 5b: patrullas y viajeros por los caminos.** `server_caminos.py` (CaminosMixin): tres patrullas
  de la Guardia Gris que buscan al desertor (tú) desde la Cosecha: la del camino real (Brezal–Castillo Gris), la escolta
  del camino del Sol (Castillo–Puerta de Solmeria, con ballestero) y la ronda del bosque (Castillo–Ruinas, con un
  sabueso). Recorren su tramo de ida y vuelta en formación (el jefe delante, los demás de dos en dos) y se dan la vuelta
  antes de los pueblos. Su sitio depende solo del reloj, así que siguen andando aunque nadie las vea; los soldados
  aparecen al acercarte (2000 px) y se retiran al alejarte. Si te ven (430 px) o les pegas, rompen la formación, gritan
  («¡Ahí va quien bajó el arma en Espigal!») y pelean; si te pierden (1300 px), vuelven a formar. Si las acabas, tardan
  7 minutos en volver a salir. Viajeros amistosos (del cliente, `vecinos.VIAJEROS`, como los vecinos pero por un camino
  entero y andando aunque estén lejos): **Ondina**, arriera del Gremio (Brezal–Puerto: la Guardia no entra en el Puerto
  porque el Gremio paga), **Fermín**, el pegacarteles (que pega tu «Se busca» y no te reconoce), **Sor Brígida** y la
  novicia **Inés**, peregrinas de la Llama Velada a Solmeria, **Junco**, herbolario de los Descendientes (conoce a
  Mirla) y **Tadeo**, el pescador que vio la hoguera del Recodo la noche de la Cosecha. Prueba nueva `pruebas/t_caminos.py`.
- **2026-12-09** — **Paso 5a: la fauna y los grupos con su razón.** `server_fauna.py` (FaunaMixin): ciervos (con cuerna)
  y ciervas, conejos y zorros en las praderas y el Umbrío, cabras monteses en la montaña (altura ≥ 2) y el rebaño de
  ovejas de Brezal al sur del pueblo. Aparecen por grupos fuera de la vista (hasta ~10 animales cerca de cada jugador,
  nunca dentro de los pueblos), pastan, dan unos pasos por su sitio y huyen todos juntos cuando te acercas (antes si vas a
  caballo) o cuando a uno le pegan; no atacan y se retiran como los enemigos. Al cazarlos dejan **carne de caza**
  (consumible nuevo: recupera un 30 % de vida en 10 s; solo de los animales, no sale en el botín al azar).
  Dibujo nuevo `gfx34.draw_critter` (ciervo, cierva, conejo, zorro, oveja y cabra, que pastan agachando la cabeza).
  Los grupos sueltos del Acto I ya no mezclan al azar todo el bioma (lobo + bandido + arquero): `server_story.PACKS` da
  grupos con su razón: en las praderas manadas de lobos, jabalíes, **los cuervos de la Castellana** y **cazarrecompensas**
  (nuevos: el Rey paga por tu cabeza desde la Cosecha); en el Umbrío lobos, osos, arañas, duendes, rincones podridos
  (hongos y enredaderas), entes jóvenes y **la partida de caza del Rey** (sabuesos y un ballestero de la Perrera Real).
  Fuera del Acto I sigue la tabla del bioma de momento. Los grupos que tienen algo que decir lo gritan una vez al verte,
  en un globo sobre la cabeza (evento `say`). Prueba nueva `pruebas/t_fauna.py` (también en `todas.sh`).
- **2026-12-09** — **Escenas de presentación animadas (parte C; usuario: «que si los jefes hablan, que sea animación larga,
  no pantalla de cine y punto»).** `jefes.SCENES`: cada jefe tiene una escena de 27–32 s por planos (cámara que va del
  jefe a la arena o entre los dos, zoom por plano, el jefe aparece, anda, se gira y hace sus poses mientras dice sus
  frases, con efectos: Ulric afila las hoces y las hace girar; Gaspar mira al castillo, cojea hacia ti y se enciende con
  la luz del Rey; la Bestia, agachada entre harina, se levanta y ruge; Corvina, junto a la estatua con sus cuervos, baja
  por la alfombra y se pone en guardia; el Ciervo pace, olfatea, brama y le florece la cornamenta; Lisandro roe un hueso
  junto al poste, tira de la cadena y aúlla). Se salta con [E] (`['jskip']`: el jefe va a donde acaba la escena y sale su
  nombre). Las frases largas se parten en líneas; los avisos esperan a que acabe. `server_jefes.jm_scene`,
  `client_jefes.jf_beat/jf_camera/jf_zoom/jf_scene_fx`.

- **2026-12-09** — **Arenas con personalidad (parte B; usuario: «no me gusta que las arenas sean un círculo blanco»).**
  Cada arena tiene la forma de su sitio (`jefes.ARENAS`: círculo ajustado a sus árboles o muros, o `rect` para el salón de
  Corvina) y su cierre (`close`). Se entra andando: cuando estás bien dentro, el jefe te ve y la arena se cierra con algo
  de su historia, solo en los huecos del sitio (`jefes.gate_pts`): los Grises cierran la plaza de Ulric con carros de la
  Cosecha y estacas con gavillas; caen lanzas de luz alrededor del patio de Gaspar; un remolino de cuervos tapa la
  escalera del salón (y en pelea no se huye por la escalera); raíces y zarzas cierran los huecos entre los árboles del
  claro y el camino; cae una reja en la entrada del foso. Solo el prado del Molino conserva la niebla clásica (de harina,
  en los huecos del matorral, con [E]). Si la pelea ya ha empezado, [E] en el borde para unirse (cooperativo).
  Geometría en `jefes.edge/inside/clamp_in/push_out`; los jefes rodean lo que les corta el paso (rocas, carros).

- **2026-12-09** — **Jefes más duros (parte A del pedido del usuario: «quitan poco, y sus patrones son simples»).**
  Decisión del usuario: dificultad «tipo Margit».
  - Doble de daño y +40% de vida (Ulric, jefe del prólogo, ×1,6 y +20%).
  - Combos que enlazan: todos los ataques acaban en `server_jefes.j_recover`, que a veces no se recupera y sigue con otro
    elegido según dónde estés (hasta 2 enlaces, 3 con rabia; casi siempre si te curas). Recuperaciones más cortas (×0,78,
    ×0,6 con rabia) y menos respiro entre ataques.
  - Fase 2 con un ataque propio de cada jefe (`jefes.P2_MOVES`, como mucho cada 8 s): la Gran Siega de Ulric (tres
    embestidas con giro y cruz), el Juicio del Heraldo de Gaspar (cinco columnas de luz donde estás y martillo de luz),
    el Hambre de la Bestia (6–7 zarpazos cada vez más rápidos y caída), la Tormenta de plumas de Corvina (tres veces a tu
    espalda y la bandada), la Estampida del Ciervo (tres cruces dejando raíces y pisotón) y la Cacería de Lisandro
    (aullido, tres saltos y mordisco).

- **2026-12-09** — **Paso 4d: pulido del castillo.** El Salón de los Cuervos ya no está vacío: la alfombra roja de la
  Castellana de la escalera a la estatua del cuervo (`D_RUG`, pieza de suelo con orla y el cuervo bordado,
  `gfx_pueblo.rug`) y seis perchas de hierro con sus cuervos contra los muros (`D_PERCH`, `gfx_pueblo._perch`), con el
  centro libre para el duelo. La terraza del Gran Salón sube a nivel 3 y la torre del homenaje y las torres de la
  muralla a nivel 4, con escalinatas. `mundo.VERSION` 14.

- **2026-12-09** — **Paso 4c: el Castillo Gris nuevo** (`castillo.py` rehecho, 150×126 casillas arriba y 4 plantas).
  - Arriba, tres patios a tres alturas unidos por escalinatas: el **Patio de los Carros** (nivel 0: los carros de la
    Cosecha, uno con la tablilla de Brezal [E], cocina, despensa, cuadras, herrería y el pozo), el **Patio de Armas**
    (nivel 1: capilla con la gracia, el sello y el misal; cementerio; la horca de Aldric con su espada; dormitorio y
    cuerpo de guardia) y el **Patio Alto** (nivel 2: el Gran Salón sobre su terraza, la torre del homenaje en lo más
    alto y el jardín de los cuervos). Adarve a nivel 3 alrededor y torres a nivel 4. Suelo propio por patio (losas,
    empedrado, tierra) y, bajo lo que hay encima, el suelo de alrededor (`planos.GROUND`, marcas con casilla `None`).
  - El rastrillo del Heraldo al sur (Encrucijada a 112 casillas del centro) y una **poterna** al oeste que solo se
    abre desde dentro (quitas la tranca y queda como atajo).
  - **Plantas:** los **calabozos** (celdas, la de los niños, Bodo y la reja del atajo, a los que se baja desde el
    cuerpo de guardia y desde el patio), y la torre del homenaje piso a piso: el **Archivo** (estanterías y el Libro de
    la Cosecha [E]), los **aposentos** de la Castellana (sus cartas [E], la gracia «Antesala de la Castellana») y el
    **Salón de los Cuervos**, donde espera Lady Corvina.
  - La guarnición (46) aparece por cercanía a cada soldado, no al castillo entero. Las gracias de las plantas salen de
    la `G` de su plano (`plantas.floor(..., grace=)`). El rombo del objetivo, si está en otra planta, señala la escalera
    por la que se va (`plantas.route_pt`). Al cambiar de planta ya no sale además el letrero de región.
  - Los vecinos pueden vivir en una planta (los niños, en `VECINOS['cg_calabozos']`); `mundo.anchor`/`place_pt`
    aceptan claves de planta.
  - `pruebas/t_castillo.py` ampliada: la guarnición recorriendo el castillo, la poterna, lo que se lee con [E] y las
    escaleras hasta el salón de Corvina.

- **2026-12-09** — **Paso 4b: alturas dentro de los planos** (para patios a distintos niveles y adarves).
  - `planos.HEIGHTS[plano]`: una capa del tamaño del plano con la altura de cada casilla sobre el suelo del sitio. La
    generación la suma al nivel de la zona llana (`Plan.hstructs`, `hstruct_at`); dentro no salen escaleras automáticas
    (solo las del plano) y, al estampar el plano, los escalones que salen de las alturas se quedan (salvo donde el plano
    pone muro o escalera).
  - En un castillo los escalones se dibujan como muros de sillería (`gfx.Terrain.ashlar`: hiladas a matajunta, parapeto
    almenado arriba, zócalo abajo, esquinas) y los rebordes como adarve enlosado con pretil almenado.
  - Las flechas, virotes y hechizos pasan por encima de los escalones, y desde lo alto se ve lo de abajo
    (`worldgen.line_clear`): los ballesteros del adarve pueden disparar al patio.

- **2026-12-09** — **Paso 4a: las plantas** (`plantas.py`, `server_plantas.py`), la base de los castillos de varias plantas.
  - Debajo del mundo hay una franja de 512 filas (`mundo.HWORLD`, `BigMap.h`; `ih` sigue siendo donde acaba el mundo de
    arriba). En ella, cada planta registrada (`plantas.floor`) se coloca sola, separada de las demás por 72 casillas de
    nada (`T_VOID`, maciza y negra), y se genera de su plano (lo blanco del plano no es nada).
  - Escaleras (`plantas.stairs` y `link`): un carácter del plano es una escalera que baja (`D_STAIR_DN`, boca oscura) o
    sube (`D_STAIR_UP`); pisarla te lleva delante de la escalera con la que está unida, en otra planta o en el plano de un
    lugar de arriba. La escalera por la que llegas no te devuelve hasta que te alejas de ella.
  - Dentro: la luz de la planta (ni día ni noche), sin lluvia ni bandadas, el eco de la piedra, sin enemigos al azar, su
    nombre al entrar y en el minimapa. En el mapa del mundo apareces en su lugar de arriba, y al morir vuelves a la gracia
    más cercana a ese lugar.
  - Prueba: `pruebas/t_plantas.py` (dos plantas de prueba unidas: se generan, se baja, no rebota, se sube; sin lluvia ni
    enemigos; la gracia al morir).

- **2026-12-09** — **Paso 3: el contenido recolocado, comprobado.** Los 18 pueblos y lugares y los 9 sitios están en llano,
  sin acantilados dentro ni solapes (el agua honda de los Palafitos, el Puerto, el Salto y el Recodo y la lava de la
  Fragua son de sus planos); capturas de la Puerta de Solmeria, los Palafitos, la Aldea de los Descendientes, la
  Ciudadela, el Recodo y el Puesto. Arreglos:
  - **Costuras del suelo** (`gfx.Terrain.render_chunk`): `smoothscale` lleva el píxel x al x·(n−1)/m del original, así que
    el color de fondo se corría hasta media casilla hacia los bordes de cada bloque de 16×16 y no casaba con el de al
    lado (se veían rectas en el suelo, sobre todo hierba suelta en la arena). Ahora se escala a TILE·(n−1) y se desplaza
    media casilla: cada centro de casilla cae en su sitio.
  - El borde entre desierto y pradera también lleva el ruido fino en la temperatura (`classify`).
  - `pruebas/vista.py` acepta cualquier lugar o sitio por su clave.

- **2026-12-09** — **Paso 2 del plan nuevo: el mapa nuevo** (`mundo.py`, `mundo.VERSION` 12).
  - **Más pequeño y más lleno**: 6.144 casillas de lado (antes 9.216). Los lugares y sitios «sueltos» se escalan (`SC`);
    lo que va pegado a otro sitio se escribe relativo a él con `at=(ancla, dx, dy)` (`mundo.anchor`, `anchor_pt`): así
    Espigal con su plaza, su salto y su cuartel, el castillo con su patio, Brezal con el prado, la Perrera con su foso…
    se mueven juntos. Las arenas de los jefes (`jefes.ARENAS`) y las gracias sueltas (`EXTRA_GRACES`) también van
    ancladas. El Puerto encaja en la costa escalada (`pueblos.PUERTO_ORIGIN`) y el río de Limhaven entra por donde lo
    dibuja su plano (`PUERTO_RIVER`).
  - **Biomas por clima** (`REGION_CLIMATE`, `Plan.climate`, `classify`): cada región tiene temperatura, humedad, volcán,
    maldición y cristal; el clima de cada casilla es una mezcla suave de las regiones cercanas, deformada cientos de
    casillas y con ruido. Hay bosque en las praderas, claros en el bosque, ciénaga que se mete en el Umbrío, desierto que
    se come la pradera poco a poco y nieve en lo alto.
  - **Red de caminos** (`ROADS` con `via` y `main`): los 18 de antes más 8 que cruzan el mapa (la senda de la costa, la
    pasarela de la Ciénaga, la vereda del río, el camino de los peregrinos…). El camino del castillo a las Ruinas pasa por
    el Claro del Ciervo; el de Brezal a Arena Eterna, por el Puesto del Vado. Los sitios con puerta (`spur`) sacan un
    sendero hasta el camino más cercano (la Perrera).
  - **Montañas que se suben** (`RANGES`, `CONES`, `Plan.mountain`): cada casilla tiene altura 0–4 (`BigMap.hgt`). Las
    Cumbres Gélidas, el espolón del Cristal, el Espinazo (Ciénaga/Umbrío), la sierra de la Necrópolis, las Lomas de
    Ceniza, los Riscos de Cristal, los Cerros del Umbrío, el volcán (con su cráter de lava) y el anillo de Solmeria (se
    sube por fuera; por dentro cae a pico, sin escaleras). Además, colinas y mesetas por todas partes. Los ríos y lagos
    excavan su valle, los caminos buscan los pasos, y los pueblos, sitios, arenas y gracias quedan llanos a la altura de
    alrededor (`Plan.flats`, `base_level`). Al sur de cada escalón, acantilado de frente (2 filas por nivel); a los lados
    y detrás, reborde (`T_CLIFF`, macizo). Se sube por escaleras (`T_STAIRS`): donde cruza un camino, por sendas de
    pastores y por rampas en los rebordes. Lo alto se ve más claro y con sombra al pie; los acantilados tienen grietas,
    estratos, musgo, hierba que cuelga y piedras al pie (`gfx.Terrain.cliff_detail`). Las rocas sueltas de antes ya no
    están.
  - **Árboles grandes y menos** (`D_GIANTTREE`, `gfx34._giant`): robles y hayas con copa de 4–5 casillas, uno como mucho
    por cuadro de 6×6 (siempre queda paso). El Bosque Umbrío pasa de hasta un 64 % de casillas macizas a menos de un 5 %;
    debajo, helechos (`D_FERN`), troncos caídos (`D_LOG`), setas y flores.
  - Pruebas: `pruebas/t_montanas.py` (los 27 caminos se recorren enteros, gracias y arenas en llano, se sube por unas
    escaleras y no se atraviesa un acantilado). La batería está ahora en `pruebas/todas.sh`.

- **2026-12-09** — **Paso 1 del plan nuevo: el caballo rehecho** (`gfx34.draw_horse`, pelajes en `HORSE_COATS`). En la
  historia, **Ceniza** es un tordo rodado de verdad: pecho, grupa y barriga con sombra, cuello alto y arqueado, cabeza
  con orejas, ojo y hocico oscuro, crin y cola tupidas que ondean, patas con rodilla y corvejón, cascos, y dos aires
  (al paso y al galope, con la cabeza más estirada). Lleva manta, silla con borrén, cincha, estribo, bridas y riendas.
  Al galope levanta polvo. El corcel espectral de Expedición usa el mismo dibujo con sus colores.

- **2026-12-09** — **Plan nuevo pedido por el usuario** («el mundo se siente muy vacío», bosques que no se pueden cruzar, caballo
  mejor, castillos enormes con varias plantas «como el de Godrick», montañas que se puedan subir, biomas menos separados y
  rutas que no sean un círculo). Decisiones del usuario:
  - Mapa reducido a **~6.000 casillas** de lado (unos 10 min a caballo).
  - Para llenarlo: **naturaleza y vida sin historia propia** (animales, flores, troncos, viajeros y patrullas) **y muchos
    lugares pequeños, cada uno con su historia**.
  - Castillos con **alturas en el mapa** (murallas, patios, torres que se recorren) **y plantas aparte** (salones, pisos
    de torre, sótanos) unidas por escaleras.
  - Las partidas de la historia **pueden empezar de cero**.
  - Orden: 1) caballo, 2) mapa nuevo (biomas por clima, red de caminos, alturas y montañas que se suben, árboles grandes
    y menos), 3) volver a colocar lo hecho, 4) Castillo Gris enorme, 5) llenar el Acto I de lugares y vida, 6) ecos,
    murales y libros.

- **2026-12-08** — **Ejecutable** (pedido por el usuario: «hazlo un ejecutable y súbelo todo a GitHub»): `crear_ejecutable.sh`
  hace con PyInstaller un solo archivo para Linux (`dist/Nocturna`, ~19 MB). Subido como versión `v0.4-h4f` en GitHub
  (Releases). Para Windows hay que crearlo desde Windows (PyInstaller no compila para otro sistema).

- **2026-12-08** — **H4f: la Perrera Real, Lisandro y el primer Don divino** (el usuario: «continua»).
  - **El sitio** (`perrera.py`, plano propio de 52×46; lugar 'perrera' sin gracia propia en `mundo.PLACES`, gracia nueva
    **Puerta de la Perrera Real** al final de `EXTRA_GRACES`, sendero sin gracia en `mundo.EXTRA_PATHS` hasta el camino
    del castillo a las Ruinas; `mundo.VERSION` 11): pabellón de caza amurallado con torretas; en el patio el **carro de la
    Cosecha** (jaula con marcas de dientes pequeños) y la hoguera de los perreros; la **casa del montero** con el **libro
    de la Perrera** (mil años de Cosechas, los dos últimos nombres: Nico y Liebre); las **perreras**, jaulas demasiado
    pequeñas para perros, una con un **zapato de niño**; y el **foso**, redondo, cerrado con un rastrillo.
  - **La guarnición** (`server_perrera.py`): perreros de la Guardia Gris, **Sabuesos del Rey** (`sabueso_rey`) e **Ilario,
    el montero mayor** (`gris_montero`, élite). Vuelven al descansar. Ilario lleva la **llave del foso**: cuando cae, [E]
    en el rastrillo lo abre (se guarda en 'perrera').
  - **Lisandro, el Lobo de la Corona** (arena 'foso', `need='pe:foso'`): medio caballero, medio lobo; jubón de la Corona
    en jirones, collar de oro con el sello del Rey y una cadena al poste del foso. **Fase 1**: encadenado (no se aleja más
    de `chain`=230 del poste, la cadena se dibuja tensa): zarpazos, mordisco con embestida, saltos, latigazo con la cadena
    y aullido que te frena. **Fase 2**: arranca la cadena (`jchain`), más rápido, salto doble, frenesí de zarpazos y, cuando
    está herido, **suplica** de rodillas («¿Hermano? ...hueles a casa»). Dibujo: KF y STYLE propios, cabeza de lobo
    (`jf_wolf_head`) y cadena (`jf_lis_chain`).
  - **Lo que deja**: «Collar del Lobo» → **Cadena del Lobo** (`u_cadena`: latigazos, molinete, salto del lobo y el arte
    «Aullido») o el hechizo **Aullido del foso** (movimiento `howl`). Trofeo para la casa: el collar abierto.
  - **El primer Don divino** (`dones.py`, `server_dones.py`, `client_dones.py`): el Resquicio de Lisandro no te pudre: te
    da el **Paso del Alba** ([G]; con mando, LT mantenido + LB): te deshaces en luz y reapareces hasta 330 px más allá,
    sin que nada te toque, y lo que atraviesas arde con luz sagrada y se tambalea; 12 s de espera. Icono en la cruz junto a
    Q, R y V. Se guarda (`dones`, `don_eq`). En la historia, [G] deja de ser el aviso «aquí» (quedan T y Z).
  - **Lo demás**: el Diario («El perro del Rey» con sus entradas y objetivos: entrar en la Perrera, la llave del montero,
    bajar al foso; condición nueva 'pe:'), lo que dicen en Brezal tras Lisandro y Mirla cuando te ve con un Don dentro.
  - Prueba nueva `pruebas/t_lisandro.py` (capturas L_*).

- **2026-12-08** — **H4e: el Ciervo de Musgo**, en la linde del Bosque Umbrío (el usuario: «continua»).
  - **Dónde**: el camino del Castillo Gris a las Ruinas de los Primeros entra en el bosque y cruza el **Claro del Ciervo**
    (`mundo.DESIGNED_SITES` 'claro_ciervo', plano `planos 'claro_ciervo'`): siete piedras de los Primeros en corro con
    setas que brillan, la estatua de un ciervo, los huesos de los perros de caza del Rey y las lanzas rotas de sus
    cazadores; el bosque lo cierra todo menos el camino. Gracia nueva al final de `EXTRA_GRACES`: **Linde del Bosque
    Umbrío**. `mundo.VERSION` 10.
  - **La historia**: es el guardián que dejaron los Primeros. Desde que el Rey levantó la Perrera Real en su bosque, sus
    cazadores y Lisandro le han matado la manada; embiste a todo el que huela al Rey, y tú hueles a la Guardia Gris. Lleva
    flechas viejas en el costado y un trozo de cadena con el sello del Rey en la cornamenta (la de Lisandro). No habla:
    sus frases son lo que hace, entre paréntesis y sin comillas.
  - **La pelea** (`server_jefes.j_choose_ciervo`): cornada (`jm_gore`), barridos de cornamenta (`jm_antlers`), coz si te
    pones detrás (`jm_kick`), embestida que cruza el claro (`jm_dcharge`, doble con rabia), se encabrita y pisa con un corro
    de raíces (`jm_stomp`), raíces en fila hacia ti y una bajo tus pies (`jm_roots`, en abanico con rabia); con rabia, salta
    sobre ti (`jm_bound`) y la espesura: tres corros de raíces cada vez más anchos con huecos para pasar rodando
    (`jm_thicket`). Las raíces son círculos de peligro con `root=1` (tipo 7 en el cliente) que al salir mandan `jroots`.
  - **Dibujo**: un cuadrúpedo propio (`client_jefes.jf_draw_deer`): cuerpo, cuatro patas que trotan, cuello, cabeza y
    cornamenta con musgo (con flores rosas y blancas cuando tiene rabia), flechas y cadena; se encabrita, baja la cabeza,
    da coces, salta y se arrodilla al caer (sale musgo y flores en vez de cenizas). Las raíces salen del suelo (`jf_fx`
    'roots').
  - **Lo que deja**: «Corazón de musgo» → **Asta del Ciervo de Musgo** (`u_asta`, lanza: cornadas, barrido, embestida y
    el arte «Raíces del claro») o el hechizo **Raíces del Umbrío** (milagro, `spikes` con `root=1`). Trofeo: un trozo de
    cornamenta. Mirla dice algo propio si le traes su alma.
  - **Diario**: «El perro del Rey» pasa de rumor a misión cuando cae Lady Corvina, con objetivo en el claro y luego «Busca
    la Perrera Real» (H4f). En Brezal, un momento nuevo ('corvina' en `vc_beat`): lo que se dice del bosque y su guardián.
  - **Arreglos**: el Bosque Umbrío está al noroeste (los textos decían «al este»); el epitafio de un jefe ya no se pinta
    encima del Diario.
  - Prueba: `pruebas/t_ciervo.py` (capturas U_*, poses del Ciervo de frente, de lado y de espaldas).
- **2026-12-08** — **H4d: Lady Corvina, la Castellana Cuervo**, en la torre del homenaje del Castillo Gris.
  - **El castillo crece al norte**: `castillo._torre()` añade 22 filas encima del plano (ahora 64×72). El salón de los
    cuervos es una casa de 38×22 con columnas, faroles y la estatua del Rey; una escalera de dos casillas lo une al
    vestíbulo de la torre (detrás del rastrillo 'K'), atravesando la muralla. El sitio sube 11 px de `y` (`mundo` 5669,
    `road=(0,81)`) para que la puerta y el camino sigan en la misma casilla; se movieron los objetos con desplazamiento
    (sello y bendición de la capilla, espada de Aldric). `mundo.VERSION` 9.
  - **Cuándo**: al volver a Brezal con los niños (`cg` 'vuelta') un cuervo trae una nota («Sube a mi torre y paga tú») y
    el rastrillo de la torre aparece subido (`DOORS['torre']`). La arena `ARENAS['torre']` tiene `need='cg>=vuelta'`
    (`j_open` entiende ahora condiciones `cg>=`).
  - **La pelea** (`jefes.DEFS['corvina']`, `server_jefes.j_choose_corvina`): esgrima de 2 a 5 cortes alternos con el
    último retrasado (`jm_fence`), estocadas que cruzan media sala (`jm_thrusts`), se deshace en cuervos, es invulnerable
    y vuelve a tu espalda con una estocada (`jm_vanish`, poses 'vanish'/'gone'/'appear', evento `jcrows`), una bandada
    que espera en el aire y se lanza cuervo a cuervo (`jm_murder`, con las dagas de Gaspar, proyectil 'cuervo') y, con
    rabia, un remolino de plumas de tres vueltas (`jm_flurry`). Se burla («¿Eso es esgrima?»).
  - **Dibujo** (`client_jefes`): KF/STYLE de 'corvina' (vestido negro, capa de plumas, mano libre a la espalda, pelo
    recogido, ojos rojos), estoque con cazoleta y pluma, `jf_crow_swirl` (los cuervos al desaparecer) y `jf_draw_crow`.
  - **Lo que deja**: el alma «Pluma de la Castellana» → **Estoque de la Castellana** (`u_estoque`: estocadas, picotazos,
    estocada a fondo, arte «Paso del cuervo») o el hechizo **Bandada** (`pdaggers` con `pk='cuervo'`, cinco cuervos); el
    trofeo «pluma» en el tintero de la casa.
  - **Diario**: misión «La castellana de los cuervos» (con objetivo en la torre) y el rumor «El perro del Rey» (la
    Perrera Real, en el Bosque Umbrío), que da paso a lo siguiente.
  - Prueba: `pruebas/t_corvina.py` (capturas V_*, poses de Corvina).
- **2026-12-08** — **El Diario (registro de misiones)**, pedido por el usuario («haz que haya un registro de misiones»).
  - `misiones.py` (datos) y `client_misiones.py` (pantalla, `MisionesUI`). Se abre con [J]; con mando, Y desde el
    mapa (`mando.MENU['y']`).
  - **Tres secciones**: misiones en curso, rumores (lo que has oído y aún no has aceptado) y cumplidas. Cada misión es un
    diario con entradas escritas por el protagonista, que salen según condiciones (`pro>=`, `mol>=`, `cg>=`, `jd:`,
    `open:`, `casa:`), y arriba lo que toca hacer ahora.
  - **Estado**: no guarda nada propio; todo sale del estado que ya manda el servidor.
  - **Seguir una misión**: [Intro] la marca, y su objetivo es el que sale arriba en el juego (`qs_tracked_goal`, que usa
    `mol_draw_hud`).
  - **Avisos**: «MISIÓN NUEVA», «MISIÓN CUMPLIDA», y una nota cuando hay una entrada nueva o un rumor.
  - **Misiones**: la Cosecha de Espigal, la luz del molino, el diezmo de Brezal y Echar raíces (secundaria: la casita).
  - Prueba: `pruebas/t_misiones.py` (capturas Q_*).
- **2026-12-07** — **H4c: el Castillo Gris y el diezmo de Brezal.**
  - **Historia** (`castillo.py`): la Guardia baja a Brezal la noche después de la Bestia y se lleva a Nico y a Liebre como
    «diezmo» de la Cosecha (al orfanato de la Guardia, donde te criaste). Sir Gaspar deja dicho: «Que venga el desertor a
    por ellos». Hay cinco etapas, que se guardan como `castillo` = {s, open}: `antes` → `diezmo` (al descansar después de
    la Bestia) → `castillo` (al volver a Brezal te lo cuentan) → `libres` (abres la celda) → `vuelta` (en Brezal te dan
    800 runas, lo que guardaban para el diezmo).
  - **El castillo**: un plano propio de 64×50 (`castillo.PLAN`) en lugar del castillo genérico. Tiene:
    - la puerta con su rastrillo, que se sube cuando cae Gaspar;
    - el patio de armas, con la horca de Aldric (su espada a los pies), muñecos y la hoguera de la guardia;
    - la capilla, con una gracia, el sello y el misal del capellán;
    - el cementerio de la guarnición y la cocina;
    - las cuadras, que llevan al dormitorio, y este al pasillo de los calabozos;
    - los calabozos: tres celdas, y los niños en la de en medio;
    - la reja al patio, que se abre con la palanca de dentro (es el atajo);
    - la torre del homenaje, cerrada (Lady Corvina, H4d).
  - **Guarnición** de 15, todos con historia (`data.py` `gris_*`, sus frases de muerte y su descripción):
    - soldados, ballesteros y lanceros de la Guardia Gris;
    - Bodo, el carcelero (élite), que lleva las llaves: la celda no se abre hasta que cae.

    Vuelven al descansar, como en los Souls; las puertas abiertas se quedan abiertas.
  - **Caminos**: los de Brezal, las Ruinas y la Puerta de Solmeria llegan a la **Encrucijada del Heraldo**, una gracia
    nueva delante del Patio del Heraldo (`mundo.EXTRA_GRACES`, al final de la lista para no mover las otras). Los lugares
    pueden tener `road` (dónde acaba su camino). `mundo.VERSION` 8.
  - **Motor**:
    - `planos.LOCAL`: marcas propias de un plano;
    - `BigMap.set_over(cells, layer)`: capas, `casa` y `castillo`;
    - piezas nuevas `D_PORTCULLIS`, `D_GALLOWS`, `D_LEVER`, `D_BARS` en `gfx_pueblo.py`;
    - vecinos con `only` / `hide` según el momento de la historia (`vc_beat`, `vc_shown`);
    - el objetivo de arriba sirve para todas las misiones (`mol_draw_hud` con `mol_goal` / `cg_goal`).
  - **Brezal**: los vecinos dicen otras cosas durante el diezmo y a la vuelta. Nico y Liebre desaparecen del pueblo y
    salen en la celda. Al liberarlos cuentan que la castellana de los cuervos los iba a mandar a la Perrera Real, «a ver
    al perro del Rey»: así se anuncia a Lisandro.
  - Prueba: `pruebas/t_castillo.py` (capturas G_*).
- **2026-12-07** — **Paso 5 (H4b) terminado**: Brezal y la Bestia del Molino.
  - **Historia** (`molino.py`): Ruperto, el molinero, compró barato trigo de la Cosecha de Espigal y en un saco venía el
    Resquicio del pozo. Se lo tragó con la harina y se ha ido convirtiendo en oso. Hay cuatro etapas, que se guardan en la
    partida como `molino`: `rumor` → `llave` (Benita te da la llave al elegir [1] «Iré a ver a Ruperto») → `prado` (al
    abrir la puerta revienta la pared y huye) → `hecho` (cuando cae el jefe).
  - **Servidor** (`server_molino.py`, `MolinoMixin`): la acción `['mol','acepto']`, [E] en la puerta del molino (en cada
    etapa pasa una cosa) y `me['mol']` en la instantánea. Las arenas pueden tener `need` (`jefes.ARENAS`): hasta esa
    etapa no hay jefe, ni niebla, ni icono en el mapa (`j_open`).
  - **El jefe** (`jefes.DEFS['bestia']`, `server_jefes.py`): un oso enorme (escala 2,05) que anda a trompicones.
    Ataques: tandas de zarpazos alternos con el último retrasado, embestida a cuatro patas, se alza y cae con las dos
    zarpas, y se revuelve si te pones detrás. En la segunda fase salta desde lejos, ruge (empuja a todos, evento
    `jroar`) y a veces se arrodilla a llorar: es la ventana para pegarle. Lleva su presentación y su epitafio.
  - **Dibujo** (`client_jefes.py`): poses propias (KF), delantal blanco, orejas redondas, hocico, garras en las zarpas,
    el Resquicio que late en el pecho, y ojos rojos con rabia.
  - **El sitio**: el Prado del Molino (`planos.prado_molino`), el redil roto al noreste del molino, con huesos, cajas,
    heno y la valla rota (`mundo.VERSION` 7).
  - **Recompensas**: alma «Resquicio del molino». Con ella se hacen las Garras de la Bestia (`u_garras`, puños: zarpazos,
    salto y el arte «Rugido del molino») o el hechizo `rugido_molino`. Además, un trofeo en la casa.
  - **Cliente** (`client_molino.py`): el aviso de la puerta, la escena al abrir (rugido, temblor, nube de harina, la
    cámara se va al prado y los gritos de Benita), el objetivo arriba con su rombo y, cuando la Bestia sale, se apaga la
    luz roja del ventanuco. Benita, Remedios, Nico, Liebre, Ambrosio, Fermina y Casilda dicen otras cosas en cada etapa
    (`vecinos.BY_BREZAL`).
  - **Arreglo**: los diálogos de `pr_dlg` no se dibujaban después del prólogo (`pr_draw_dlg`).
  - Prueba: `pruebas/t_molino.py` (capturas B_*). Pasa la batería completa.
- **2026-12-07** — **Paso 4 terminado**: pantalla de muerte, música del prólogo, mando y la escena de Marta y Nela.
  - **Pantalla de muerte** (`muerte.py`, `client_muerte.py`, `story_death_screen` en `server_story.py`):
    - el mundo se apaga con un borde rojo;
    - la luna de Nocturna se tiñe de sangre y la tapa un eclipse;
    - «HAS MUERTO» se escribe letra a letra;
    - debajo va una frase según quién o qué te mató: los jefes dicen su frase de `kill`, 21 enemigos con historia
      tienen la suya y, si no, habla la región (dos frases por cada una de las 9). La primera muerte y las 10, 25, 50
      y 100 tienen frase propia;
    - las cuentas: quién te mató, las runas que se quedan en el suelo y dónde, y en qué gracia o casa despiertas;
    - el contador de muertes (`st_deaths`) se guarda en la partida.
  - **Música de la historia** (`musica.py`; la elige `story_audio` en `client_story.py`):
    - `cuartel`: marcha de caja con el motivo de la Guardia en una trompa;
    - `espigal`: dron en tritono, latido, trémolo y la campana a rebato desafinada;
    - `aldren`: guitarra sola junto a la hoguera;
    - `pueblo`: arpa cálida para pueblos y ciudades;
    - fuera de los pueblos, día o noche; en los jefes, su tema;
    - ambientes: fuego en Espigal y con Aldren, el mar en el Puerto;
    - al saltar al torrente, el golpe contra el agua.
  - **Mando** (`mando.py`): mandos con el mapeo estándar de SDL, traducidos a las mismas teclas, así que los menús
    funcionan sin tocarlos.
    - Mapeo tipo Souls: RB/RT ataque y ataque fuerte, LB/LT Q/R, A interactuar, B voltereta, X frasco, Y arte; la
      cruceta para hechizo, consumibles y frasco azul; Start pausa, Back inventario, L3 montar, R3 mapa.
    - Stick izquierdo analógico y stick derecho para apuntar; si no se usa, apuntas hacia donde andas.
    - En los menús: A, B, flechas con repetición.
    - Los avisos dicen [A] en vez de [E]. El ratón devuelve el control al teclado.
  - **Escena de Marta y Nela** (`client_prologo.py`, `pr_scene_*`): medio cinemática.
    - Franjas negras, sin HUD, la casa sin tejado y la cámara que se acerca con zoom (`cam_zoom` en `client.py`).
    - Gestos al ritmo de las tres frases: Marta se pone delante con los brazos abiertos, Nela se asoma, Marta se
      arrodilla y le tapa los ojos.
    - Al acabar, [E] Bajar el arma.
  - **Pruebas nuevas:** `t_muerte.py` y `t_mando.py`; `t_prologo.py` comprueba la escena con capturas.

- **2026-12-07** — **La casa del jugador** (paso 3 terminado). `casas.py` (datos y casillas), `server_casas.py`
  (comprar, construir, muebles y guardado) y `client_hogar.py` (menú de la constructora, avisos, libros y trofeos).
  - **Brezal:** el terreno de la valla del sureste se le compra a Remedios, la alcaldesa (1.500 runas), con [E] → [1]
    en su diálogo. Allí se levanta una casita de paja con cama, hogar, mesa y banco.
  - **Puerto de Limhaven:** el solar del Barrio Alto se le compra a Maese Ordóñez (6.000 runas). La Maestra Ilduara,
    constructora del Gremio (nueva vecina, junto al solar), levanta cuartos en una cuadrícula de 3 × 2, como en Tears of
    the Kingdom. Los cuartos comparten muros y se abren puertas entre ellos y a la calle.
  - **Los ocho cuartos y lo que hacen con [E]:**
    - Salón: el hogar cura y rellena los frascos.
    - Dormitorio: la cama cura, rellena y hace de la casa el sitio donde despiertas al morir.
    - Armería: armeros.
    - Forja: tu yunque abre el menú de reforzar armas de Anselmo.
    - Jardín: un frasco cada 5 minutos.
    - Sala de trofeos: un recuerdo de cada jefe vencido en su pedestal.
    - Biblioteca: relees la historia de cada jefe vencido.
    - Capilla: rezar a Santa Brea da un frasco más para siempre, una vez.
  - **Muebles nuevos dibujados:** cama, mesa, hogar con luz, estantería, pedestal y altar con la red de la santa.
  - **En el mapa:** la casa es una capa (`BigMap.set_over`) que levantan igual el servidor y el cliente a partir del
    estado guardado (`casas` en la partida). Los tejados (paja en Brezal, teja en el Puerto) se apartan al entrar.
  - **Prueba nueva:** `pruebas/t_casa.py`.

- **2026-12-07** — **Arena Eterna**, la segunda ciudad grande (paso 2 terminado): ciudad del desierto amurallada en
  arenisca, con cuatro puertas que salen a sus caminos (Brezal al oeste, Solmeria al norte, la Fragua al este y el Gran
  Coliseo al sureste); el Gran Zoco con hileras de puestos, el aljibe y la gracia; el oasis con su estanque y
  palmeras; el palacio del Patrono de los Juegos; la escuela de gladiadores (patio de arena con muñecos y armeros,
  barracón); el caravasar; el templo de la Llama; la casa de apuestas del Gremio; y el Zoco Bajo, un laberinto de
  callejones con la puerta del mercado negro. 69 casas con azotea (terrado plano con pretil, alfombras tendidas,
  tinajas, trampillas y ropa al sol: `client_casas.flat_roof`). Piezas nuevas: muñeco de entrenamiento, armero y
  tinajas; las palmeras en el plano ('*'). 14 vecinos nuevos (el aguador, el mayordomo, la lanista Sabina, dos
  gladiadores, el padre Benigno, el caravanero, el corredor de apuestas, el hombre de la puerta del mercado negro, la
  de las especias, niños que juegan a Ramiro y a Kesh, un aficionado y el guardia), con pistas del Acto III (Ramiro,
  los Gemelos de Bronce, Kesh, Zahir, Pim). mundo.VERSION = 6.

- **2026-12-07** — **Vecinos**: gente amigable que pasea por los pueblos y ciudades y habla con [E] (`vecinos.py` con
  los datos, `client_vecinos.py` en el cliente; todo en el cliente, sin servidor). Cada uno tiene su ruta por marcas del
  plano, su aspecto, lo que dice al hablarle (en orden; un cuadro abajo con su nombre, letra a letra) y frases sueltas
  en bocadillo cuando pasas cerca. Se para y te mira mientras habláis. 33 vecinos: en Brezal la alcaldesa Remedios, la
  posadera Fermina, los niños Nico y Liebre, la viuda Casilda junto a la horca, el hortelano Tomé, Benita la del
  molinero (pistas de la Bestia del Molino) y el pastor Ambrosio; en el Puerto el Contador Mayor, Rufina la Desdentada,
  sor Anís de las Redes, el carpintero de ribera, guardias del Gremio, el pregonero, niños, un desertor de la Guardia
  en un banco, pescadores, estibadores con cajas, un escribiente, una dama del Barrio Alto y un marinero borracho; y uno
  o dos en cada otro pueblo. Prueba `t_vecinos.py` (las rutas no cruzan muros, agua ni muebles).

- **2026-12-07** — **El Puerto de Limhaven** (paso 2, primera ciudad grande): lugar nuevo en la desembocadura del río,
  a la costa de verdad (plano de 140×110 en `pueblos._puerto`, encajado con la costa en diagonal y el río), con camino
  desde Brezal. Muralla por tierra y la Puerta del Gremio; Plaza de la Balanza con la fuente de la balanza, mercado y
  la gracia; la Casa de la Bolsa; el Barrio Alto con el solar en venta (la casa grande); los muelles con pantalanes y
  barcos amarrados (se mecen y ondean la bandera), la lonja, la posada de la Sirena Desdentada y la capilla de Santa
  Brea de las Redes; el espigón con el faro (de noche alumbra y el haz barre el mar); los almacenes del Gremio, el
  barrio del río y el astillero con un barco a medio hacer. 47 casas con tejado de teja (los edificios grandes, de
  pizarra) y calles empedradas (`D_COBBLE`). Piezas nuevas en `gfx_ciudad.py` (faro, barcos, grada) y `D_FOUNTAIN`.
  El mar del plano solo es hondo junto al muelle y en los atraques; el resto es el mar del mundo. mundo.VERSION = 5.

- **2026-12-07** — El molino de Brezal ya no es una casa con aspas encima: torre redonda encalada y desconchada, con
  hiedra, manchas de humedad, ventanucos, la puerta clavada con tablones en aspa y el capirote de paja con un boquete
  (`client_casas.mill_surface`, dibujada en la marca X). Las aspas, de enrejado con la lona arrancada y una partida,
  están paradas; a ratos se ve una luz roja moverse en el ventanuco de arriba (anuncia la Bestia del Molino). El pie
  de la torre es macizo (`D_MILLBASE`, marca 'z'). La torre se aclara si pasas por detrás. mundo.VERSION = 4.

- **2026-12-07** — Cada pueblo con su plano y su historia (paso 1 del plan acordado). `pueblos.py` construye los planos
  por código (casas con puertas, vallas, caminos, plazas) y se suman a `planos.PLANOS`; `gfx_pueblo.py` dibuja 14 piezas
  nuevas de decoración con colisión (vallas, pozo, puesto, barril, cajas, almiar, carro, farola con luz, banco, tablón,
  yunque, bancal de hierbas, bancal de huerta). `mundo.place_pt(lugar, marca)` sitúa NPCs y objetos por marcas del plano
  (Mirla '4', Anselmo '5', la horca '8', el altar '9' en Brezal). mundo.VERSION = 3.
  - **Brezal:** plaza con gracia, pozo, tablón, horca, altar y mercader; casa de la alcaldesa Remedios, posada de la
    Oveja Negra, casa y bancales de Mirla, fragua abierta de Anselmo, el molino vallado con las aspas paradas y rotas,
    huertas, granero, casas de vecinos y el terreno en venta.
  - **Aldea de los Descendientes:** casas en corro alrededor del Árbol de los Nombres, círculo de monolitos con la gracia,
    estatuas rotas de los gigantes, muros caídos de los Primeros, huertos de hierbas y setas que brillan.
  - **Aldea de los Palafitos:** casas sobre el agua con pasarelas, la lonja en la plataforma central, embarcadero, techos
    de junco.
  - **Fragua de los Juramentos:** fraguas abiertas a la calle con yunques, canal de lava con puentes, plaza del Yunque.
  - **Bastión del Norte:** muralla con puerta al sur y torres, cuartel, plaza y casas de pizarra en la nieve.
  - Arena Eterna sigue con el plano viejo de aldea: será ciudad grande en el paso 2. Prueba nueva: `t_pueblos.py`.

- **2026-12-07** — Resto de las mejoras pedidas tras probar el prólogo:
  - **Una sola arma en la mano** (decisión del usuario): las armas nuevas van a la bolsa; ya no se cambia con 1-2-3. Las
    partidas viejas con tres armas se arreglan solas (`mg_one_hand`).
  - **Inventario por categorías** como en los Souls (`client_hud.py`): a la izquierda, casillas de Arma, Armadura (4),
    Objeto rápido, Hechizos y Almas y materiales; entras en una y en el centro eliges entre lo que tienes; a la derecha,
    la ficha de lo que señalas o tu personaje. Ratón, rueda, flechas/WASD + Intro; Esc cierra primero la categoría.
  - **HUD propio** (elegido por el usuario: barras arriba, cruz abajo): medallón con tu retrato y una luna que se apaga
    con la vida; barras de vida, PM y aguante que crecen con los máximos; cruz con hechizo [X], arte del arma [C], arma y
    objeto [4]; frascos rojo y azul; Q, R y caballo pequeños; runas abajo a la derecha en un marco lunar. Ayuda [H] con
    los controles de la historia.
  - **Casas con tejado** (`client_casas.py`): las casas de los pueblos y sitios habitados (planos.ROOFS: paja en las
    aldeas, pizarra en el cuartel) tienen tejado a dos aguas con musgo, remiendos, chimeneas con humo y ventanas con
    luz; tapa lo que hay detrás y se vuelve transparente al entrar. Las ruinas siguen sin tejado. En Espigal las llamas
    arden encima del tejado.
  - **Presentación de los jefes** (`jefes.LORE`): la primera vez que cruzas su niebla, el jefe habla con la cámara encima
    y bandas negras, luego sale su nombre con una línea de su historia; al caer, su epitafio bajo «Gran enemigo
    abatido». Se guarda qué jefes ya se han presentado ('jseen'). En el prólogo Ulric ya habla antes de la niebla.

- **2026-12-07** — Prólogo rehecho tras probarlo el usuario («apareces de repente… que pasen las cosas con calma, que los
  NPCs te expliquen… nada más tirarte al río tienes que recorrer mucha distancia en un mundo vacío… que haya
  cinemáticas cortas y transiciones»). Decisiones del usuario: empezar en el Cuartel de la Guardia; te rescata Aldren sin
  decir quién es; una sola arma; HUD con barras arriba y cruz abajo (estos dos, en la parte siguiente).
  - Etapas nuevas: cuartel (Tobías te despierta) → patio (lecciones de la sargento Brask con muñecos, contadas en el
    servidor: `pr_note`) → arenga de Bertrán con la columna formada → fundido de la marcha → Espigal → … → campamento del
    caballero sin blasón (te explica el mundo, te da el caballo) → misión: Mirla en Brezal. Sitios nuevos: Cuartel de la
    Guardia Gris, Puesto del Vado (tablón con tu «Se busca»); el Recodo es ahora el campamento.
  - Cinemáticas: cámara con bandas negras (Ulric antes de la pelea), fundido con texto (la marcha), aparecer desde negro
    con el nombre del lugar (el cuartel). Transiciones: viajar entre gracias funde a negro con el nombre del destino;
    reaparecer o cualquier salto largo aparece desde negro; al descansar sube la luz de la gracia.
  - Sin caballo hasta que te lo da el caballero sin blasón. Ya no sale la introducción de Expedición en la historia.

- **2026-12-07** — H4a, el prólogo (pedido: «comienza» con H4). `prologo.py` (datos), `server_prologo.py`, `client_prologo.py`;
  sitios nuevos Espigal, Salto del Segador y Recodo del Náufrago (`planos.py`, `mundo.DESIGNED_SITES`). Partida nueva:
  introducción (Noche Roja, Resquicios, la Cosecha y por qué estás ahí según tu origen), noche en Espigal con casas
  ardiendo, el capitán Bertrán, Marta y Nela, la traición de la Guardia (tutorial con pistas de teclas), escolta hasta la
  plaza, Ulric, la huida, el salto al torrente y el despertar en la orilla del río (Limhaven) junto a una hoguera que
  encendió otro (Aldren). Termina al llegar a Brezal. Las partidas que ya existían no lo juegan. Cambio sobre
  HISTORIA.md: caes a un torrente que baja al río (no al mar), porque la costa queda lejísimos de Brezal. Las pruebas
  antiguas usan `NOCTURNA_SIN_PROLOGO=1`.
  - Retoques tras ver las capturas: trigales dorados (marca `y` del plano, los dibuja el cliente), llamas más grandes,
    humo más suave, diálogo por encima del aviso de [E], las conversaciones viejas se acortan cuando empieza otra,
    objetivo «Derrota a Ulric» durante la pelea, Aldren con algo de luz, Marta y Nela corren al Salto, quitado el trozo de
    muro al norte de la plaza (cortaba el camino de Espigal) y la introducción del modo Expedición ya no sale en la historia.

- **2026-12-07** — Armas de la historia como en los Souls (pedido por el usuario: «que cada arma tuviese una historia, por
  ejemplo espadas largas de la guardia de David… que la mayoría tengan movimientos especiales con sentido en la historia»;
  eligió armas fijas que se mejoran en el herrero, conseguidas de enemigos, sitios y mercaderes, unas 35 y [C] fijo):
  - `armas_historia.py`: **38 armas** de la Guardia Gris, la Guardia de la Aurora (la del Rey David), el Alba Rota, el
    Gremio de la Bolsa, los Descendientes y los Primeros, los palafitos y la ciudad hundida, la Llama Velada, la Necrópolis,
    la Arena Eterna y el Gran Coliseo, la Forja y la Fragua de los Juramentos, el Bastión del Norte y la Torre de las Mil
    Lentes, más las de los orígenes. Cada una: daño, requisitos, escalado, combo, fuerte y [C] (los de su familia o propios),
    descripción e historia. Los movimientos de familia que eran magia (ondas de acero, lanzas de tierra) se cambian por
    acero (estocada a fondo, desvío, lanzada...).
  - Movimientos nuevos (`server_armas.AR_MOVES`): encender el arma (fuego, sangrado), penitencia, cobrar la deuda (marca
    con moneda; si muere marcado, doble de runas), bomba de humo (salto atrás e invisible), juramento roto (los golpes
    siguientes son críticos) y hierbas (cura poco a poco). Además usan los que ya había (golpe retrasado, arponazo, red...).
  - Se consiguen: 17 las suelta su enemigo (5 %, élite 35 %), 9 están colocadas con su historia y 5 se venden en su
    pueblo. Los orígenes empiezan con la suya (el caballero desertor, con la espada de la Guardia Gris).
  - **Anselmo, el herrero de Brezal**: menú para reforzar de +1 a +10 (+10 % de daño cada nivel) con esquirlas de hierro
    gris (hasta +5) y de juramento (+6 a +10) y runas. Las esquirlas las sueltan las patrullas de la Guardia y los del
    volcán, y las venden algunos pueblos. Los mercaderes ya no afilan.
  - Sin los requisitos, el arma hace un 60 % y no escala. En la historia no hay armas al azar: cofres y eventos dan
    esquirlas. Las armas al azar de partidas antiguas se convierten en la de su familia (probado con la de Pons).
  - Cada arma tiene su dibujo (`gfx_armas.py`: hojas, guardas, astas, cabezas, adornos) y su ficha con la historia en el
    inventario (al pasar el ratón) y en el herrero.
  - Pruebas: `pruebas/t_armas.py` (nueva); `t_h2` y `t_magia` actualizadas.

- **2026-12-07** — Magia como en los Souls, almas de jefe y muerte de los jefes (pedido por el usuario: «que al matar jefes
  te den su alma y la puedas intercambiar por cosas», «varitas con estadísticas y que encuentres hechizos», «que los jefes no
  suelten las cosas, que te las den directamente y que haya alguna animación cuando te maten»):
  - **Catalizadores** (`magia.CATALYSTS`): 4 bastones y 3 sellos, cada uno con potencia, requisitos, bono por familia de
    hechizo, escalado (`personaje.SCALING`) y dibujo propio (`gfx.draw_catalyst`). Con un catalizador el clic izquierdo
    lanza el hechizo elegido; el fuerte es un empujón y [C] «Concentración» devuelve PM.
  - **14 hechizos** (`magia.SPELLS`): 6 hechicerías, 6 milagros y 2 que salen de almas, con coste de PM, requisitos,
    huecos de memoria, descripción e historia. Movimientos nuevos en `server_magia.mg_move` (cura, onda, bendición,
    dagas que esperan, diezmo...) y proyectiles y efectos en `client_magia`.
  - **PM y frascos azules**: barra azul bajo el aguante; [B] bebe un frasco azul; [X] cambia de hechizo. En la gracia,
    «Memorizar hechizos» (huecos según la Mente) y «Repartir frascos» (rojos y azules).
  - **18 objetos con historia** repartidos por Brezal, el Castillo Gris, las ruinas de los Primeros, la Torre de las Mil
    Lentes, la catedral, la ciudadela y los palafitos (`magia.PICKUPS`); se recogen una vez y se guardan (`picked`).
  - El hechicero empieza con el Bastón de aprendiz y la Saeta de estrella, y el clérigo con el Sello de la llama, Llama
    sanadora y Lanza de luz; ambos con 1 de sus 3 frascos en azul.
  - **Almas de jefe**: los jefes ya no sueltan su arma. Caen (tambaleo, rodillas y cenizas; Gaspar se va en una columna de
    luz) y, al terminar, su alma vuela hacia quien peleaba y se le da directamente (`server_jefes.j_rewards`).
  - **Mirla, la herbolaria**, en Brezal: menú con sus frases, tus almas y tres formas para cada una (arma con los ataques
    del jefe, hechizo suyo o runas), con confirmación. Armas: **Hoces del Cosechador** (tajos del verdugo, la Siega, Salto
    de la Cosecha) y **Martillo de luz del Heraldo** (martillazo retrasado, martillo de luz, dagas de luz).
  - Las armas que no caben en las manos van a la **bolsa de armas** del inventario (clic para cambiarlas).
  - Pruebas: `pruebas/t_magia.py` (nueva) y `t_h3` (ahora comprueba el alma en vez del arma soltada).
  - El fuzz encontró dos fallos y están arreglados: `make_weapon` ya crea catalizadores, y las almas de jefe viajan al
    cliente como `me['bsouls']` (`me['souls']` ya era el contador del Segador de Expedición).

- **2026-12-07** — Mapa del mundo: los nombres ya no se pisan (pedido por el usuario). Los de los lugares prueban debajo,
  encima o a los lados de su marca; los de las regiones buscan el hueco libre más cercano a su centro que quede dentro de la
  región (con la misma frontera ondulada que dibuja `mundo.overview`), en una o dos líneas y con letra menor si no caben.
  Evitan gracias, lagos y sitios. La colocación se guarda mientras no cambie la vista (`client_story.story_label_layout`).

- **2026-12-07** — `pruebas/desbloquear_mapa.py <ranura>`: desbloquea todo el mapa, los lugares y las 28 gracias de una
  ranura (pedido por el usuario para ver el mapa sin explorarlo). Aplicado a la ranura 1 (Pons).

- **2026-12-07** — H3: motor de jefes «de verdad» y los dos primeros jefes de la historia:
  - **Arenas con muro de niebla** (`jefes.ARENAS`, planos `plaza_cosecha` y `patio_heraldo`, sitios en `mundo.DESIGNED_SITES`;
    `mundo.VERSION = 2`). Se entra con [E]; dentro no se sale; si caen todos, el jefe vuelve a su sitio entero. El cliente
    frena al jugador en la niebla y el servidor lo recoloca con `tp` si se cuela.
  - **Ataques como poses** (`jefes.POSES`): preparación (el jefe te sigue con la mirada), espera variable, golpe instantáneo
    sin aviso en el suelo y recuperación (la ventana para castigar). El servidor manda pose, avance y duración; el cliente
    pasa de una pose a otra moviendo manos y armas del muñeco de `gfx34` (ganchos nuevos `hands`, `wdraw`, `crouch`).
  - **Lectura del jugador**: si bebes del frasco te castiga, si te alejas cierra distancia, si te pones a su espalda gira
    con un tajo, si ruedas mucho retrasa más los golpes. Nunca repite el mismo ataque dos veces seguidas.
  - **Ulric, el Cosechador** (verdugo, hoces gemelas): corte en cruz, cadenas de 2–5 tajos con el último retrasado, la
    Siega (giro), embestida y, con rabia, salto con siega. Deja las Hoces del Cosechador.
  - **Sir Gaspar, el Heraldo Cojo** (martillo y daga, cojea): martillazo retrasado (espera 0,1–0,8 s), barridos,
    puñalada, dagas de luz que esperan en el aire y salen a destiempo, salto. Fase 2 con martillo de luz (golpe y onda),
    cadena larga y más dagas. Se burla. Al caer se retira en luz. Deja la Daga de luz del Heraldo.
  - Frases como subtítulos, postura y rotura de guardia como los jefes de la fase D, «GRAN ENEMIGO ABATIDO», runas y
    jefes vencidos guardados (`bosses` en el guardado).
  - Prueba nueva `pruebas/t_h3.py` (niebla, pelea, poses, fase 2, reinicio, victoria, botín y guardado).

- **2026-12-07** — Creador de personajes rehecho (el usuario: «los pelos se ven muy mal», quiere caras y cuerpos muy personalizables):
  - **`aspecto.py`** (solo datos): 61 opciones en 7 pestañas, con deslizadores 0–100, listas y paletas.
    - Cuerpo: complexión, musculatura, altura, hombros, cuello, 16 pieles y voz.
    - Rostro: 7 formas de cara más anchura, largo, frente, pómulos, mandíbula, anchura y largo de barbilla; 4 tipos de orejas
      y su tamaño; edad (arrugas), rubor, pecas y ojeras.
    - Ojos: 7 formas, 15 colores, tamaño, separación, altura, inclinación, pestañas; 7 cejas con grosor, altura y ángulo.
    - Nariz y boca: 7 narices con largo, anchura y punta; boca con anchura, labios de arriba y abajo, expresión, altura y
      color de labios.
    - Pelo: 32 peinados descritos por partes (casquete, línea del pelo, flequillo, largo por detrás, mechones, textura lisa,
      ondulada, rizada, salvaje o rastas, recogidos), 20 colores, volumen, largo, raya y canas.
    - Barba: 12 barbas y 7 bigotes, color (también de las cejas), densidad y largo.
    - Marcas: 9 cicatrices y su lado, ojo ciego o parche, 9 pinturas y 7 tatuajes con su color.
    - `random_look` sale con sentido (colores naturales casi siempre) y puede limitarse a una pestaña.
    - Los aspectos del formato antiguo pasan al de por defecto.
  - **`retrato.py`**: retrato de frente dibujado al doble de tamaño (o más en los pequeños) y suavizado al reducir, por capas
    con máscaras.
    - Pelo de detrás, cuello y ropa del origen (o de la armadura del torso), orejas, cara con sombras y luces suaves, ojos
      con iris, brillo y pestañas, cejas pelo a pelo, nariz, labios, arrugas, pecas, cicatrices, pintura, tatuajes, barba,
      sombra del pelo en la frente y pelo de delante con mechones, brillo y sombra en el borde.
    - Las rastas se dibujan como cuerdas y los rizos como espirales.
    - Se guarda en caché. Parpadea con los ojos guardados. Cuesta unos 60–90 ms al cambiar (mientras se arrastra un
      deslizador va a menos resolución).
  - **`heroe.py`**: el personaje en el juego usa el mismo aspecto.
    - Los 32 peinados están dibujados de frente, de lado y de espaldas; hay barbas, bigotes, pintura, cicatriz, ojo ciego y
      parche.
    - Complexión y musculatura cambian el torso, los hombros y el grosor de los brazos (nuevos `shw` y `armw` en
      `gfx34.draw_humanoid`); la altura cambia la escala.
    - Reexporta las opciones de `aspecto` para el código que las usaba desde aquí.
  - **`creador.py`**: 9 pestañas en columna (Origen, Cuerpo, Rostro, Ojos, Nariz y boca, Pelo, Barba, Marcas, Recuerdo) y
    panel con desplazamiento.
    - Controles: deslizadores que se arrastran (marca del valor por defecto), flechas y muestras de color.
    - Clic derecho vuelve al valor por defecto; Ctrl+Z deshace; botones Todo al azar, Pestaña al azar y Reiniciar pestaña.
    - Teclado: ↑↓ elegir, ←→ cambiar (Mayús: de 1 en 1).
    - Retrato grande (320×384) y figura que gira (se arrastra o con la rueda).
  - `personaje.clean_sc` valida el aspecto con `aspecto.clean`. El retrato del HUD muestra la ropa de la armadura del torso.
  - Prueba nueva `pruebas/t_creador.py` (ratón, teclado, deshacer, azar por pestaña, nombre). Pasan t_h2, t_historia,
    t_vista34_jug, t_menus y t_anim_cli; fuzz HISTORIA 41/40 y 77/40 sin errores.

- **2026-12-07** — H2 (personaje del modo historia):
  - **Ranuras** (`historia_guardado.py`): 5 ranuras `historia_<n>.json` + `historia_mapa_<n>.json`, cada una un personaje con
    su mundo. Pantalla de ranuras (`creador.slots`) con retrato, origen, nivel, lugar y tiempo; borrar con confirmación.
  - **Creador** (`creador.py`): pestañas Origen (nombre y 7 orígenes), Cuerpo (complexión, altura, piel, voz), Cara (forma,
    ojos, cejas, nariz, boca), Pelo (22 peinados, 14 colores, 9 barbas), Marcas (cicatrices, pinturas y su color) y Recuerdo.
    Retrato frontal grande y figura girando, ficha del origen con atributos y escalado del arma. Botón aleatorio.
    La voz se guarda; sonará cuando haya voces.
  - **Personaje** (`personaje.py`): Vigor, Mente, Aguante, Fuerza, Destreza, Inteligencia, Fe y Arcano; nivel = suma − 79
    (como Elden Ring). Cada origen usa las habilidades Q/R/C de una clase de Expedición. Escalado de armas por letras con topes
    blandos en 40 y 60. Recuerdos: frasco extra, 600 runas, amuleto o Piedra de afilar (arma +1); el caballo ya lo tiene todo el mundo.
  - **Lugares de Gracia**: se encienden al acercarte (aviso «LUGAR DE GRACIA» y su nombre: el lugar o «Camino de A a B»).
    Al descansar: menú con Subir de nivel (repartir puntos con +/−, coste total, vista previa de vida, aguante y daño del
    arma) y Viajar (lista de gracias encendidas con mapa). El servidor comprueba runas, gracia cercana y gracias conocidas.
  - **Armaduras** (`armaduras.py`): cabeza, torso, brazos y piernas, que se ven en el personaje (casco, colores, hombreras,
    capa, guantes, botas). 12 conjuntos con dueño: el de cada origen (Guardia Gris, mercenario, Torre, cazador de Limhaven,
    Llama Velada, callejones, harapos) y el de cada pueblo que vende su mercader (Descendientes, Palafitos, desierto,
    Forja, Bastión; Brezal vende el de cazador). Defensa = reducción de daño; carga máxima = 20 + 1,6 × Aguante;
    voltereta ligera / media / pesada / sobrecargado (velocidad, invulnerabilidad y aguante distintos).
  - **Recogida estilo DS3**: en la historia los objetos del suelo son un brillo blanco («[E] Coger objeto») y al cogerlos
    sale una ficha abajo a la izquierda. Inventario propio (Tab): personaje con su armadura, atributos, estado, carga,
    armas, armadura puesta (clic para quitar) y bolsa (clic para poner).
  - **Runas**: al morir se pierden todas y quedan en la mancha; la mancha se guarda al cerrar el juego.
  - HUD: retrato redondo del personaje, su nombre y su origen.
  - `pruebas/t_h2.py` (nuevo): crea una ranura, comprueba origen, arma +1, gracias, subir 4 puntos, viajar, armaduras,
    compra en el Bastión, voltereta, mancha y que todo se guarda. `t_historia.py` adaptado.

- **2026-12-07** — El usuario no quiere contenido genérico: se quitan los 1.265 sitios al azar. Se conservan el motor
  (plantillas de sitio, enemigos al acercarse, cofres guardados, iconos y avisos) y los mercaderes de las aldeas.
  Los sitios irán en `mundo.DESIGNED_SITES`, cada uno con su historia. Decisión anotada en `HISTORIA.md` (sección 1).

- **2026-12-07** — Relleno del mundo (entre H1 y H2, opción 2 elegida por el usuario):
  - `mundo.SITES`: 9 tipos de sitio pequeño (campamento de bandidos, ruinas, torre de vigía, cementerio, santuario, círculo
    de piedras, mina abandonada, mercader ambulante, guarida) con planos en `planos.py`; se colocan siempre igual, uno cada
    ~150 casillas (1.265 en total), lejos de caminos, ríos, lagos, pueblos, macizos y montañas de frontera, con preferencia
    por bioma (cementerios en la Necrópolis, minas en montaña...). Índices por trozo para estampar y buscar rápido.
  - Servidor: al acercarse aparecen los enemigos del sitio (gente, muertos, bestia o los de la región; a veces élite);
    al matarlos todos «LUGAR DESPEJADO» y runas; vuelven a aparecer al descansar en una gracia. 1.200 cofres (nivel según
    región y tipo de sitio), guardados al abrirlos. 70 mercaderes (sitios de mercader y las aldeas).
  - Cliente: aviso «Descubierto: …» y iconos por tipo en el mapa y el minimapa (atenuados si ya abriste su cofre).
  - `GameMap.chests_near` / `BigMap.chests_near` y `sites_near`: el cliente y el servidor solo miran los cofres cercanos.
  - `t_historia.py` visita un sitio de cada tipo (enemigos, despejar, cofre, descubrimiento, guardado de cofres).
    Fuzz historia 42 y Expedición 34 → 0 errores.

- **2026-12-07** — H1 (mundo grande del modo historia):
  - `mundo.py`: plano fijo (regiones con fronteras deformadas y manchas del bioma vecino, costa, caminos y ríos con curvas,
    lagos, anillo de montañas de Solmeria con su puerta al sur) y generación determinista por trozos de 64×64: macizos
    rocosos, mesetas con acantilado y huecos para subir, arboledas y claros, charcas por bioma (lava, hielo, agua, oasis),
    puentes donde un camino cruza agua. `BigMap` imita a `GameMap` (capas perezosas) y solo guarda los trozos cercanos.
    Los trozos se generan a pedazos (4 filas) antes de llegar a ellos, en el cliente y en el servidor → sin tirones.
  - `planos.py`: planos en texto (aldea, castillo, ruina, coliseo, puerta) que se estampan en el mundo.
  - `server_story.py`: modo sin tormenta ni días; grupos de enemigos según la región alrededor de cada jugador (no en
    pueblos ni junto a gracias; no reaparecen enseguida donde se limpió), se retiran si nadie está cerca; aviso al cambiar
    de región; al morir se pierden todas las runas y se vuelve a la última gracia en la que se descansó.
  - `client_story.py`: minimapa a 1 casilla por píxel hecho con los trozos, mapa del mundo («Las Tierras de Manolo») con
    niebla por zonas descubiertas, nombres de regiones y lugares, gracias y % explorado.
  - `historia_guardado.py`: `historia.json` (cambios del mundo y jugadores por nombre; cada 30 s y al salir) y
    `historia_mapa.json` (zonas descubiertas, en cada cliente).
  - Menú principal: «Modo historia (en pruebas)». Expedición sigue con su isla al azar.
  - A caballo (178×1,8 px/s) se cruza el mundo en ~15,5 min. Prueba nueva `pruebas/t_historia.py` (11 lugares, 9 regiones,
    cabalgar 600 fotogramas: peor 17 ms, guardar y restaurar). Fuzz admite `HISTORIA=1`: semilla 41 → 0 errores;
    fuzz 33 de Expedición → 0 errores; demás pruebas pasan. `t_anim_cli` ya no falla si la isla no tiene nieve.

- **2026-12-06** — H0: montañas de pie (`gfx34.rock_strips`: peñascos levantados y acantilado delante, ordenados con todo lo demás).
  Prueba `pruebas/t_vista34_montana.py`. Fuzz 32 → 0 errores.

- **2026-12-06** — H0 (vista 3/4), primera parte. Nuevo `gfx34.py`:
  - decoración alta como figuras (con copa que se mece y se aclara si tapa al jugador) y muros con techo y cara, todo ordenado
    por la y de su base junto a criaturas y jugadores (`client.draw_entities`);
  - `draw_humanoid` de pie con 4 vistas continuas (frente, espalda, lados) y todos los cascos/estilos; `draw_quad`, `draw_big`
    y `draw_horse` de perfil; los antiguos siguen como `*_top`;
  - el resto de criaturas y los jefes no humanos se dibujan en un lienzo y se «inclinan» (`gfx34.Tilt`);
  - 5 jefes de mazmorra de pie (`gfx34.BOSS_STYLES`, cascos nuevos); retratos, NPC, estatuas, nombres y barras ajustados.
  Pruebas nuevas `pruebas/t_vista34.py [jefes]` y `pruebas/t_vista34_jug.py`; fuzz 31 → 0 errores; demás pruebas pasan.

- **2026-12-06** — El usuario elige la vista 3/4 y pide que la historia principal dure 15–20 h: `HISTORIA.md` pasa a 26 jefes
  obligatorios (4.2) con reparto de horas por acto (4.3); nueva fase H0 (vista 3/4) antes de la H1.

- **2026-12-06** — `HISTORIA.md`: todos los jefes de la historia son nuevos (tabla 4.2; los Hijos Encadenados sustituyen a
  los Señores de la Noche), propuestas de Claude aprobadas, opciones de vista (sección 7) con maquetas en `docs/vistas/`.

- **2026-12-06** — Diseño del modo historia en `HISTORIA.md`: decisiones del usuario, historia ampliada (mito, Deicidio,
  Hijos de Dios, facciones, actos, finales), regiones, ciudades, casa, sistemas, jefes y plan por fases H1–H8.

- **2026-12-06** — Sonido nuevo: efectos variados y posicionales, música por fases y ambientes por bioma/clima. Prueba `pruebas/t_sonido.py` (dibuja las formas de onda en `S_ondas.png`).

- **2026-12-03** — Repositorio subido a GitHub (privado): https://github.com/MarcAlmodovar/Nocturna (`git push` para subir cambios; en otro ordenador `gh repo clone MarcAlmodovar/Nocturna`).

- **2026-12-03** — D18 personajes y encargos. Prueba `pruebas/t_encargos.py`. fuzz.py ahora también salta a zonas, catacumbas y personajes.

- **2026-12-03** — D11 enemigos nuevos por bioma. Prueba `pruebas/t_enemigos_d.py` (rasgos y retratos). Ojo: en las pruebas `g.frame` ya hace avanzar el servidor local; no llamar también a `srv.update`.

- **2026-12-03** — D4 zonas especiales. Prueba `pruebas/t_zonas.py`. El estado de las zonas va en la instantánea cada 10 ticks (`zs`); el aviso al entrar es solo del cliente.

- **2026-12-03** — D3 catacumbas con trampas. Prueba `pruebas/t_catacumbas.py`. Las trampas también dañan a los enemigos (los pinchos). El mapa las marca con un cuadrado.

- **2026-12-03** — D16 obras del Bastión. Prueba `pruebas/t_obras.py` (restaura los Ecos del guardado de pruebas al acabar).

- **2026-12-03** — D14 reto diario. Prueba `pruebas/t_diario.py`.

- **2026-12-03** — D12 cazadores de la noche. Prueba `pruebas/t_cazador.py`.

- **2026-12-03** — D17 clima que afecta al juego. Prueba `pruebas/t_clima.py`; el fuzz empieza con tormenta.

- **2026-12-03** — D7 familias de talismanes. Prueba `pruebas/t_talismanes.py`.

- **2026-12-03** — D6 consumibles y D8 invocaciones. Prueba `pruebas/t_consumibles.py`; el fuzz usa 4/5/G/T/Z.

- **2026-12-03** — D19 señales y gestos. Prueba `pruebas/t_senales.py` (dos jugadores). Tanda 1 de la fase D terminada.

- **2026-12-03** — D13 bestiario. Prueba `pruebas/t_bestiario.py`.

- **2026-12-03** — D5 herrera. Prueba `pruebas/t_herrero.py`.

- **2026-12-03** — D2 pactos y D15 niveles de Noche. Prueba `pruebas/t_pactos.py`.

- **2026-12-03** — D1 eventos del mundo. Prueba `pruebas/t_eventos.py`; el fuzz fuerza un evento a los 5 s.

- **2026-12-03 (Arch)** — Fase D: postura y élites con rasgos (`contenido_d.py`, `server_d.py`, `client_d.py`).
  Pruebas `pruebas/t_d_srv.py` y `pruebas/t_d_cli.py`.

- **2026-12-03 (Arch)** — Fase C empezada: `ui.py`, `ajustes.py`, `client_menus.py`; título, opciones, pausa, controles y
  pantalla final nuevos; respaldo de fuentes para símbolos. Prueba nueva `pruebas/t_menus.py` (capturas de todos los menús
  + navegación de la pausa con teclado).
  Después: teclado en menús de clic, animación de apertura, mapa con zoom y marcador, comparar armas. Fase C terminada.

- **2026-12-03 (Arch)** — Fase B: lanzador de escritorio; escenario vivo y vegetación animada. Prueba nueva
  `pruebas/t_amb_cli.py` (capturas por bioma y ms por fotograma: 3,6–5,1 ms).
  Después: animaciones de personajes, golpes y muertes (`client_anim.py`). Prueba `pruebas/t_anim_cli.py`. Fase B terminada.

- **2026-12-03 (Arch)** — Fase A terminada (parte cliente): dibujo y cinemáticas de los 8 jefes de mazmorra, fondos animados
  con cambio en fase 2, clima, proyectiles y estilos de peligro nuevos, arenas únicas de los 4 Señores de la Noche.
  Además: la barra de vida no sale con el jefe dormido; no se ven jefes de otras arenas; la franja de arenas se tapa desde la isla.
  Pruebas en `pruebas/` (ver `pruebas/LEEME.md`): `t_dg_srv`, `t_dg_cli`, `t_fin_cli`, `fuzz` (3 semillas × 25) → 0 errores.

- **2026-12-03 (Arch)** — Fase A, parte servidor: franja de arenas, mapa 432, `server_dungeon.py` con los 8 jefes.
  Probado con `t_dg_srv.py` (despiertan, 37 ataques, fase 2, sueltan su arma, 0 errores).
  Pendiente: todo lo del cliente (dibujo de jefes, cinemáticas, fondos, proyectiles nuevos: `onda_f`, `rayo_e`, `luna_e`,
  `petalo`, `lanza_hielo`, `murcielago`, `estrella_e`; campos `hielo`; eventos `dphase`, `dclear`, `iai`, `islash`, `bats`, `gust`;
  estilos de peligro: círculo 6=rayo, línea 3=rayo 4=iaido 5=estrella; `me['dgs']=[id, 0 dormido|1 lucha|2 fase2|3 vencido]`).

- **2026-12-03** — Arreglado el cierre con habilidades (Q/R/C). Añadido registro de errores. Creado `mazmorras.py`.
  Proyecto pasado del disco de clase (Mint) a este Arch; `.venv` recreado con Python 3.14 + pygame-ce 2.5.8.
