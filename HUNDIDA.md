# La Ciudad hundida, Aguaclara (II-g, opcional)

Es un escenario entero, como la Catedral (decisión del usuario del 2026-12-11: «que los castillos sean escenarios
enteros, que sean gigantes»). Está en la rama opcional del noroeste del camino de las barcas, en la Ciénaga.

- Los datos están en `hundida.py`, el servidor en `server_hundida.py` y el cliente en `client_hundida.py`.
- La prueba es `pruebas/t_hundida.py`.
- La Reina Ahogada (jefe 8) es la segunda parte, II-g2: `server_reina.py`, `client_reina.py` y `pruebas/t_reina.py`.

![plano](docs/hundida_plano.png)

## La historia

- **La ciudad.** Aguaclara era la ciudad del lago, antes de que existiera la Ciénaga. Tenía azoteas blancas, un puerto,
  una plaza con su fuente y el palacio de su reina, Nerea.
  - Los Primeros dejaron piedras escritas alrededor del lago: «Debajo duerme el agua. Quien levante esta piedra, que sepa
    nadar».
  - Los de Aguaclara las usaron de cimiento, del revés.
- **El Resquicio.** La Noche Roja cayó un Resquicio en el lago. Doscientos años después el Rey se enteró y mandó a la
  Guardia Gris a hacer **la Cosecha de Aguaclara**: «entregadlo o lo sacaremos de vuestros cuerpos, como en Espigal».
- **La noche que subió el agua.** La reina no lo entregó.
  - Bajó al lago, se tragó el Resquicio y le mandó al agua que subiera, para ahogar a la columna que venía por la Calzada.
  - El agua le obedeció y ya no paró: se tragó a la Guardia, a la ciudad y a ella.
- **La marea.** Desde entonces la reina respira debajo, y el agua sube y baja con ella. Es la marea: «la marea sube
  cuando la luna llora», dice Marisma.
  - Con la Larga Noche respira peor, y cada luna el agua llega un poco más arriba en los Palafitos.
  - Por eso te lo pide Marisma, en la misión «La Reina de Aguaclara» del Diario. Te lo cuenta cuando vuelve Pardal.

Lo que queda dentro, cada cosa con su porqué:

- **Los ahogados de Aguaclara** siguen andando por sus calles. Se hunden con la marea alta y vuelven al bajar.
- **La columna de la Guardia Gris** se ahogó en la Calzada, en fila de a cuatro y con la armadura puesta (`ahogado_gris`).
- **Los buzos del Gremio de la Bolsa** bajan a buscar el Resquicio de la reina para subastarlo (`buzo`, `buzo_ballestero`).
  - Tienen el campamento en la Lonja y en las azoteas.
  - La carta del Gremio avisa: «los que bajaron no han vuelto a cobrar». Al dorso: «Pim dice que es un Resquicio».
- **Ambrosio, el capitán del puerto** (élite, `capitan_ahogado`), está al final del muelle largo. Se ató a su ancla para no
  dejar su barco. Su ancla, el arma «Ancla del capitán hundido», está a su lado.
- **El barro** se levanta donde se hundió una manzana (`golem_lodo`). Las sanguijuelas viven en el agua.

## El recorrido

El plano mide 200×150 casillas, dentro de 10 de roca. Se entra por el sureste, desde el Campanario del Arrabal.

1. **La Calzada** sube del Arrabal a **la Puerta del Lago**, con la gracia «Ciudad hundida».
   - A los lados, en el agua, está la columna de la Guardia Gris.
   - Un trozo de la Calzada se hundió y se cruza por los tablones de los pescadores.
2. **El Patio de la Puerta.** De él sale **la Calle Mayor**, derecha a la Plaza, pero su reja tiene el pasador del otro
   lado. Se abre desde la Plaza: es el primer atajo.
3. **El Barrio de los Tejados**: manzanas de casas con azotea entre calles inundadas.
   - Con la marea baja se anda por las calles.
   - Con la alta, por las azoteas y los tablones que echaron los de los Palafitos, cada uno con el nombre de su barca.
   - Lleva al norte, a **la Casa de las Mareas**, con el libro de las mareas de la última noche y la regla pintada en la
     pared.
4. **La Cuesta de las Mareas** baja a **la Plaza de la Fuente** (gracia), con la estatua de la reina joven.
   - Al oeste está **el Paseo de la Reina**, que también cubre la marea. Acaba en la Puerta del Paseo del Palacio, que se
     abre desde dentro: es el segundo atajo.
5. **El Puerto**: el muelle, la Lonja con el campamento del Gremio y los embarcaderos sobre el agua honda.
   - En el embarcadero largo están Ambrosio y su ancla, y en el corto la campana de buzo del Gremio.
   - Por la Puerta del Agua se sube a los Jardines del Palacio.
6. **El Palacio de la Reina**:
   - **el Salón de la Corte**, con el banquete de aquella noche;
   - **los Aposentos**, con la orden de la Cosecha (y el «No» de la reina), su diario y la piedra de los Primeros junto a
     la cama («Sé nadar»);
   - **la Antesala** (gracia), con la Puerta del Paseo;
   - **el Salón del Trono**, hundido y con el suelo de agua, donde respira la Reina Ahogada (II-g2).

## La marea

Va en cuatro fases (`hundida.TIDE_T`):

| Fase | Dura | Qué pasa |
|---|---|---|
| Baja | 34 s | Las calles se andan |
| Sube | 6 s | Aviso, y el agua de las calles se oscurece |
| Alta | 26 s | Las calles son agua honda |
| Baja otra vez | 6 s | El agua se aclara |

- **Si te pilla en la calle**, la marea te arrastra hasta la escalera más cercana y te da un golpe (un 8 % de la vida).
- **Los ahogados de las calles** se hunden y se vuelven a levantar cuando baja.
- **Solo corre mientras hay alguien dentro**. Si no hay nadie, se queda baja.
- **Al caer la reina** (II-g2), el agua deja de subir y el puerto se vacía. Al fondo se ve **la Escalera de los
  Primeros**, que baja por debajo de la ciudad. Sus peldaños de abajo siguen tapados por el agua negra: más adelante
  llevará a las Raíces del Dios.

## Cómo está hecho

- **Las alturas.** El agua y las calles están a altura 0. Las azoteas, la Calzada, la Plaza, el Puerto y el Palacio están a
  altura 1.
  - El juego levanta un muro en el borde de lo alto. Por eso los tablones son de tres de ancho y se anda por el del medio.
  - Las escaleras que bajan hacia el sur siguen por las dos casillas de la cara del muro (en 3/4 son su pared).
- **La marea es una capa del mapa** (`gm.set_over(..., 'hundida')`). Cambia de agua somera a honda las casillas cuyo suelo
  es calle (`'t'`), sin las caras de los muros. Con la marea alta, la decoración de encima (los tejados que asoman) se
  queda.
- **La guarnición** se coloca con números en el plano (59 enemigos, nivel 4) y aparece al acercarse. Los muertos vuelven al
  descansar.
- **Pieza nueva**: el tejado que asoma del agua (`D_ROOF`).
- **Se guarda** qué atajos están abiertos y si ya has entrado (el Diario lo apunta).

## La Reina Ahogada (II-g2)

Pelea en el Salón del Trono (`jefes.ARENAS['trono']`). La caja deja fuera el trono y la escalera de la Antesala, y deja
dentro las seis columnas. Al entrar, una cortina de agua tapa la escalera. No tiene cinemática: sus frases de entrada
creen que todavía es la noche de la Cosecha («¿Ya están en la Calzada?»).

- **Cómo es**: enorme, gris azulada y blanda de tanto tiempo en el agua. Lleva el vestido verde de reina con algas, el
  pelo negro suelto que flota en las puntas y la corona de olas de la estatua. En la mano, el cántaro de bronce de la
  fuente («el lago le da de beber a la ciudad»). Con rabia le sale agua negra de la boca.
- **Lo que hace**:

| Ataque | Qué pasa |
|---|---|
| Cántaro | Un golpe a un lado y, a veces, de vuelta |
| Ola | Vuelca el cántaro y sale una ola en fila que empuja (con rabia, tres en abanico). Pega una vez a cada uno |
| Remolino | Se abre debajo de ti, tira hacia el centro y al final revienta |
| Agarre | Te abraza y te mete la cabeza en el agua: casi no te mueves y te ahogas un poco cada medio segundo; luego te suelta de un empujón |
| Hundirse | Se mete en el agua (no se le puede dar), las ondas van hacia ti y sale debajo de tus pies |
| Llamada | Le canta a su gente y se levantan ahogados del agua (como mucho cuatro; vuelven al agua al acabar) |
| Barrido | Si te pones detrás, gira y barre con el pelo y la cola del vestido |
| Marea (rabia) | Respira hondo y sube el agua de todo el salón. Solo se salva quien se arrima a una columna (un corro marcado alrededor de cada una) |

- **Al caer** se sienta en el agua, y debajo de lo gris queda la muchacha de la estatua. Respira una vez y la marea
  de la ciudad baja para siempre. Da su alma, la **Lágrima del lago**: con ella se puede tener el **Cántaro de
  Aguaclara** (arma de fuerza, escarcha, cada golpe se repite) o el **Aliento de la Reina** (hechicería: el agua sale de
  ti en corro, empuja y hiela). Es mortal, no una de los Hijos: no da un Don.
- **Después**: el Diario cierra «La Reina de Aguaclara» y Marisma ve las estacas de su abuelo, que llevaban cincuenta años
  bajo el agua.
