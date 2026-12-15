# Nocturna: Sons of God — diseño del modo historia

Documento vivo. Recoge lo que pidió el usuario (2026-12-06) y lo que propone Claude para completarlo.
Lo marcado con **(usuario)** es decisión suya; lo demás son propuestas que se pueden cambiar.

---

## 1. Decisiones del usuario

- **(usuario)** Mapa fijo y enorme: unos **15 minutos a caballo de punta a punta**.
  Con el caballo actual (~10 casillas/s) son **~9.000 casillas de lado** (el mapa de las expediciones tiene 432).
- **(usuario)** Coliseos, ciudades, palacios tipo Anor Londo, castillos.
- **(usuario)** Ciudades y aldeas con **NPCs amistosos** (algo que Elden Ring no tiene).
- **(usuario)** **Casa propia** en una aldea o ciudad, construida por módulos como en Zelda: Tears of the Kingdom
  (nada de bloques libres tipo Minecraft).
- **(usuario)** Progresión por **niveles y atributos**.
- **(usuario)** Al morir **pierdes las runas** y puedes recuperarlas donde caíste (como Elden Ring).
- **(usuario)** **Cooperativo** también en la historia.
- **(usuario)** **Mucho contenido opcional**: mazmorras, secretos, historia del pasado antiguo.
- **(usuario)** Recogida de objetos **como Dark Souls 3**: un brillo blanco en el suelo; al recogerlo ves qué es.
- **(usuario)** **Creador de personajes** muy personalizable.
- **(usuario)** **Jefes carismáticos y desafiantes** como Gael (DS3) o Margit (Elden Ring): combate cuerpo a cuerpo
  con lectura de ataques, no un bullet hell.
- **(usuario)** Historia: eres un **caballero olvidado** que huyó del **Rey David Pons Thomas** cuando el mundo se corrompía
  buscando los **resquicios del alma de Manolo**, el dios original al que mataron. Descubres poco a poco que eres
  **el último hijo de Manolo**. En la última fase del jefe final David reúne los trozos del alma y parece invencible;
  **el espíritu de Manolo aparece, te conviertes en el verdadero dios** y le haces frente.
- **(usuario)** Complejidad tipo One Piece: corrupción, líderes ocultos, la historia se descubre con objetos y NPCs.
- **(usuario)** Nombre: algo como **Nocturna: Sons of God**.
- **(usuario, 2026-12-06)** **Todos los jefes de la historia son nuevos**: no se reutiliza ningún jefe del modo Expedición
  (ni los 4 Señores de la Noche ni los 8 jefes de mazmorra).
- **(usuario, 2026-12-06)** Le gustan las propuestas de Claude: Dones divinos, ecos, murales, libros en la biblioteca,
  paredes falsas, puzles, mapa por fragmentos, armadura visible, compañeros como «ecos de otros hijos», invasiones.
- **(usuario, 2026-12-06)** Pregunta si se puede cambiar la vista cenital: opciones en la sección 7.
- **(usuario, 2026-12-06)** **Elige la vista 3/4.** También se pasa a ella el modo Expedición, para que todo el juego se vea igual.
- **(usuario, 2026-12-06)** **La historia principal sola debe durar 15–20 horas** → 26 jefes obligatorios (sección 4.2).
- **(usuario, 2026-12-07)** **Nada de contenido genérico.** El mundo debe ser denso, pero **cada sitio** (ruina, campamento,
  torre, cueva…) **tiene su historia y su razón de estar ahí**. Los sitios se diseñan a mano región por región en H4 y
  H6–H8 (lista `DESIGNED_SITES` de `mundo.py`); se descartó un relleno de 1.265 sitios al azar.

---

## 2. La historia ampliada

### 2.1 El mito (lo que pasó antes)

- **La Noche Primera.** Antes de todo había solo oscuridad con voluntad propia. No es un dios: es hambre.
- **Los Primeros.** Una civilización antigua (gigantes de piedra y estrella) que vivía en la poca luz que había.
  Para sobrevivir crearon con sus propias almas a **Manolo**, el Padre de la Llama, y se extinguieron al hacerlo.
- **Manolo** encerró a la Noche Primera bajo el mundo, encendió la **Llama del Alba** y creó el día.
  Tuvo **nueve hijos**, medio dioses: los **Hijos de Dios**. Cada uno guardaba una parte del mundo.
- **El Pacto de la Llama.** Los mortales vivían bajo la protección de Manolo. Su campeón mortal era el capitán de su guardia:
  **David Pons Thomas**.

### 2.2 El Deicidio (hace ~1000 años)

- La Noche Primera, encerrada, no podía actuar, pero podía **susurrar**. Creó una avatar con forma humana:
  **Velia, la Dama sin Rostro**. Velia sedujo a David con una idea: «¿Por qué un dios decide por todos? Tú podrías ser eterno».
- Siete nobles se unieron en secreto: **el Concilio de los Siete Velos**. Ellos planearon el crimen; David lo ejecutó.
- En la **Noche Roja** David mató a Manolo con la **Espada sin Nombre** (forjada con el hueso de un Primero).
  El alma de Manolo estalló en **Resquicios** que cayeron por todo el mundo.
- David se coronó **Rey de la Aurora**. Velia es su **reina consorte**. El Concilio gobierna desde las sombras.
- Desde entonces la Llama se apaga poco a poco: **cada noche dura un poco más** (la Larga Noche).
- **Los Resquicios corrompen a los mortales** que los absorben: dan poder pero los convierten en monstruos.
  Por eso el mundo está lleno de criaturas. Solo la **sangre de Manolo** puede llevar un Resquicio sin pudrirse.

### 2.3 Los Hijos de Dios (el giro del título)

David cazó a los nueve hijos para que nadie pudiera heredar el alma de su padre.

- **Cuatro fueron capturados y corrompidos** a la fuerza con Resquicios: son los **Hijos Encadenados**.
  Cada uno guarda un gran Resquicio para el Rey (jefes nuevos, nada que ver con el modo Expedición):
  - **Lisandro, el Lobo de la Corona.** El pequeño. David lo convirtió en su perro de caza: medio caballero, medio bestia,
    con el collar del Rey. Ya no recuerda que fue humano; en la segunda fase te suplica que pares.
  - **Madre Ilse, la Santa de Cera.** Cuidaba de los huérfanos. La Iglesia la convirtió en una «santa viviente» de cera
    y velas que nunca se apagan; ahora «protege» a los niños sellándolos en cera.
  - **Ramiro, el Campeón Eterno.** El orgulloso. Lleva mil años encadenado a la arena del Gran Coliseo, obligado a ganar
    cada combate para entretener a la nobleza. Quiere perder y no puede.
  - **Elías, el Astrónomo Ciego.** El mayor. Aceptó servir a David para proteger a los demás y se arrancó los ojos para no
    ver lo que hizo. Sabe toda la verdad; te pone a prueba antes de dejarse vencer.
- **Tres murieron** en la cacería. Sus ecos aparecen en zonas opcionales (historia del pasado).
- **Uno desapareció**: **el Peregrino de Ceniza**. Lleva mil años devorando las cenizas de sus hermanos muertos para
  hacerse con su poder. Jefe opcional final, estilo Gael.
- **El noveno eres tú.** Eras un bebé la Noche Roja. **Sir Aldren** (caballero de David) recibió la orden de matarte
  y no pudo. Te escondió en un orfanato de la **Guardia Gris**, la orden de caballeros del Rey, con tu memoria sellada.
  - Cómo se explican los mil años (II-f3, 2026-12-12, `llama.ORIGEN`): los Descendientes te sellaron la memoria y la luz
    con letras de los Primeros, y sin luz no crecías. Dormiste mil años en una cuna de piedra **debajo del Árbol
    Hueco**, donde los niños (Ébano, Mirla, Junco y Tilo, entre otros) aprendían las letras encima de ti. Hace
    veintitantos años la Larga Noche pesó demasiado, el sello se rajó y empezaste a crecer. Aldren te dejó en la puerta
    del orfanato de la Guardia Gris: el último sitio donde el Rey buscaría al hijo de Manolo.
  - Aldren sigue vivo porque **la Noche Roja se tragó un Resquicio** para tener tiempo de guardarte. Lo pudre despacio
    desde dentro: tiene media cara gris y rajada como la ceniza, y la esconde con la capucha.

### 2.4 El protagonista

- Eres un caballero de la Guardia Gris. En el **prólogo** te ordenan participar en la **Cosecha**: arrasar una aldea
  para sacar el Resquicio que llevaban sus habitantes. Te niegas, huyes y caes al mar.
- Despiertas en la costa de **Limhaven**. Nadie te recuerda: eres el **Caballero Olvidado**.
- Al absorber tu primer Resquicio (al vencer a Lisandro) **no te corrompes**: en lugar de eso ganas un **Don divino**.
  A partir de ahí el Concilio sabe que existes.

### 2.5 Facciones (la parte «One Piece»: cada una oculta algo)

| Facción | Lo que parece | Lo que esconde |
|---|---|---|
| **La Corona** (David) | Un rey eterno que protege del caos | Mató a Dios; mantiene la Noche para seguir vivo |
| **El Concilio de los Siete Velos** | Nadie sabe que existe | Los verdaderos dueños del reino; sirven a la Noche Primera |
| **Iglesia de la Llama Velada** | Predica que Manolo murió por voluntad propia | El **Pontífice Lucan** cría «santos» con Resquicios en laboratorios bajo las catedrales |
| **La Guardia Gris** | La orden de caballeros del Rey | Sus comandantes saben la verdad; la tropa no |
| **El Alba Rota** | Rebeldes y bandidos | La resistencia contra la Corona. Su líder enmascarada es **Vex** |
| **El Gremio de la Bolsa** | Mercaderes neutrales | Subastan Resquicios en el mercado negro. **Pim** les debe dinero y sabe demasiado |
| **Los Descendientes** | Una aldea de herbolarios rara | Últimos herederos de **los Primeros**. **Mirla** lee su idioma antiguo |

### 2.6 Los personajes que ya existen, con su papel

- **Sir Aldren, el caballero caído.** Fue él quien te salvó de bebé. Te sigue desde el principio sin decírtelo.
  Te lo confiesa al final del Acto II. Puede morir protegiéndote si no completas su misión.
- **Hermano Odo, el penitente.** Monje que descubre las mentiras de la Iglesia. **Decisión:** o lo ayudas a denunciarlas
  (se convierte en mártir y la gente se levanta), o le convences de huir (sobrevive, pero la Iglesia sigue).
- **Vex, la cazarrecompensas.** Líder secreta del Alba Rota. Al principio te caza por la recompensa del Rey.
- **Mirla, la herbolaria.** Traduce las inscripciones de los Primeros: con ella desbloqueas la historia antigua. Vive en
  **Brezal** y sabe «escuchar» las almas: transforma las **almas de los jefes** en un arma con sus ataques o en un hechizo
  suyo (los Primeros hicieron a Manolo con almas; ella solo sabe hacerlo con almas pequeñas). En Solmeria la quemarían.
- **Pim, el buhonero.** Cómico, cobarde y clave: conoce las subastas de Resquicios. Puede traicionarte para pagar sus deudas.
- **Irina, la cartógrafa.** Su padre cartografió la **tumba de Manolo** y desapareció. Sus mapas revelan zonas secretas.
- **Sir Gaspar, el Heraldo Cojo** (nuevo). Comandante de la Guardia Gris que te persigue. Primer gran jefe (tipo Margit).
  Sabe quién eres. Vuelve más adelante y, si cumples su misión oculta, muere dándote su martillo y su confesión.

### 2.7 Actos

La lista completa de jefes obligatorios por acto está en la sección 4.2.

1. **Prólogo — La Cosecha de Espigal** (hecho, H4a; rehecho más pausado a petición del usuario el 2026-12-07).
   Despiertas en el **Cuartel de la Guardia Gris** la mañana de la Cosecha: **Tobías** (tu amigo del orfanato) te cuenta
   qué pasa, la **sargento Brask** te entrena en el patio (muñecos: ataque, fuerte, voltereta, especial, frasco) y el
   capitán Bertrán arenga a la columna. Fundido: la columna baja a Espigal al anochecer. Tobías te ve bajar el arma y te
   deja ir. Ulric tiene su escena antes de la pelea. Tras el torrente despiertas en el campamento del **caballero sin
   blasón** (Aldren, que no dice quién es): te explica el mundo, te regala su caballo **Ceniza** (hasta entonces no hay
   caballo) y te manda a Brezal con Mirla («dile que te manda el viejo del río»). En el camino, el Puesto del Vado con tu
   cartel de «Se busca». Espigal, la aldea que cultiva el trigo de Solmeria, de noche: el
   Resquicio cayó en su pozo. El capitán Bertrán te manda registrar las casas; no matas a Marta ni a su hija Nela, la
   Guardia se vuelve contra ti (tutorial), Ulric te cierra la plaza y saltas al torrente del Salto del Segador. El agua
   te deja en el Recodo del Náufrago (orilla del río, Limhaven) junto a una hoguera que encendió otro (Aldren); Nela
   promete acordarse de ti. Cambio sobre el plan: caes a un torrente que baja al río, no al mar (la costa queda muy lejos
   de Brezal). Cada origen tiene su razón para estar esa noche (todos os criasteis en el orfanato de la Guardia Gris).
2. **Acto I — El Caballero Olvidado** (Limhaven y Bosque Umbrío).
   - La aldea de **Brezal** te acoge: primeros NPCs amigos y la casa.
   - Sir Gaspar en el **Castillo Gris**.
   - El Castillo Gris, escenario entero (2026-12-12, `CASTILLO.md`). Es la fortaleza donde se juntan los carros de la
     Cosecha de todo Limhaven. Cuando cae Gaspar, la guarnición traba el rastrillo, y se entra rodeando la muralla:
     - por **el real de los carreteros**, que cobran cuatro reales por cada niño que llega vivo a Solmeria;
     - por **la obra de la Cuervera**: la castellana quiere una torre para doscientos cuervos que se vean desde el camino
       de Brezal;
     - y por **la Cuervera**. Allí vive **Tobías**, su cuervero, que fue un niño de la Cosecha. Su cuaderno dice qué
       cuervo llevó tu cara a qué puesto; la castellana pregunta cada noche por uno que no ha vuelto.

     Dentro están **Ivo**, el sargento que cuenta a los niños con tiza, y la celda donde **Aldric** pasó su última noche:
     rayó «No me lo llevo» en la pared. El muro de los escudos del Gran Salón lleva cinta negra en los pueblos que ya no
     tienen niños que dar, y la de Espigal es reciente.
   - **Lisandro, el Lobo de la Corona**: primer Resquicio y tu primer Don.
3. **Acto II — La Llama Velada** (Ciénaga Podrida y Necrópolis).
   - Catedrales, laboratorios de santos, la decisión de Odo; la **Reina Ahogada** de la ciudad hundida (opcional).
   - La Ciudad hundida (II-g, 2026-12-12, `HUNDIDA.md`) se llamaba **Aguaclara**: la ciudad del lago, antes de que
     hubiera Ciénaga. La Noche Roja cayó un Resquicio en su lago. Doscientos años después el Rey mandó a la Guardia Gris
     a hacer la Cosecha de Aguaclara, y su reina, **Nerea**, se tragó el Resquicio para que no se lo sacaran a su gente
     y le mandó al agua que subiera para ahogar a la columna en la Calzada. El agua le obedeció y ya no paró: se tragó a
     la Guardia, a la ciudad y a ella. **La marea es su respiración**; con la Larga Noche respira peor y el agua llega
     cada luna más arriba en los Palafitos. Es mortal (no es una de los Hijos): al caer da su alma, no un Don.
     Pelea en el Salón del Trono (II-g2) creyendo que todavía es la noche de la Cosecha; al caer, la marea de la ciudad
     baja para siempre y deja ver la escalera de los Primeros.
     Las piedras de los Primeros que avisaban del agua («Debajo duerme el agua») están en la ciudad, y en el fondo del
     puerto hay una escalera de los Primeros que baja hacia las Raíces del Dios.
   - **Madre Ilse, la Santa de Cera**, en la Catedral de la Llama Velada.
   - **Aldren revela tu origen.**
4. **Acto III — El precio del oro** (Desierto de Ceniza Dorada y Fauces del Volcán).
   - La ciudad del **Gran Coliseo** y su torneo, el mercado negro, la traición o lealtad de Pim.
   - **Bruna, la Forjadora de Juramentos**, que forja las cadenas de los Hijos.
   - **Ramiro, el Campeón Eterno**, final del torneo.
   - Descubres que existe **el Concilio**.
   - **Canon del desierto (2026-12-15, `desierto.py`):**
     - La Catedral **vende sus santos** a Arena Eterna y **alquila a Ramiro**. En el libro del Fielato pone: «El Hijo no se
       vende. Se alquila». El último encargo es una santa de doce años para el palco del Patrono.
     - **Alondra**, la hija de Casta, la que «canta regular», iba en un carro de santos. El sol derritió la cera y tres de
       los cinco se levantaron. La cuida **Don Eladio**, un peregrino al que el Fielato dejó sin zapatos.
     - **Zahir** era el mejor guía de caravanas. Hace treinta y cuatro años llevaba un encargo del Patrono: doce niños para
       la escuela de gladiadores y un cofre sellado del Gremio con un Resquicio. Al cuarto día oyó a uno de los niños silbar
       la canción de su casa: era su hijo **Hamid**, de catorce años, cobrado por la deuda de Zahir. Rompió la jaula, le
       mandó correr al Costillar («no mires») y abrió el cofre pidiéndole al viento que no pasara nadie.
     - Desde entonces es **el Simún**: para a todo el que cruza la Garganta y le mira la cara, buscando a un niño.
     - **Hamid** es hoy el caravanero de Arena Eterna. Tiene cuarenta y ocho años. Una vez Zahir lo tuvo delante y pasó de
       largo.
     - **Los Reyes del Sol** gobernaron el desierto antes que el Patrono. Su puerta está sellada (III-f).
5. **Acto IV — Hijos de Dios** (Cumbres Gélidas y Bosque Cristalino).
   - **Halvard, el Lobo Blanco**, comandante de la Guardia Gris, en la Ciudadela del Invierno.
   - La academia de la **Torre de las Mil Lentes**; los ecos de la Noche Roja.
   - **Elías, el Astrónomo Ciego**, que te cuenta toda la verdad antes y después del combate.
   - Sabes que David mató a tu padre y que detrás está la Noche Primera.
6. **Acto V — La Aurora Robada** (Solmeria, la Ciudad Dorada).
   - Subida a la ciudad-palacio tipo Anor Londo.
   - **Pontífice Lucan, el Santo Hambriento**, los Velos que quedan y Sir Gaspar si sigue vivo.
   - **David Pons Thomas** en tres fases:
     1. el rey caballero, técnico y orgulloso;
     2. el rey con la Espada sin Nombre;
     3. David absorbe todos los Resquicios y parece invencible. Manolo aparece, te transformas en el verdadero dios
        y cambia el combate (nueva barra, nuevos ataques).
7. **Epílogo y secretos.** Velia intenta robar el alma tras la muerte de David → final secreto (ver finales).

### 2.8 Finales

- **El Nuevo Dios.** Te quedas el alma y vuelves a encender la Llama. Final normal.
- **El Alba de los Mortales.** Devuelves el alma al mundo: no habrá más dioses. Requiere completar Odo y Vex.
- **El Rey de la Noche.** Aceptas la oferta de Velia y ocupas el trono de David. Requiere ayudar al Concilio en secreto.
- **Los Hijos de Dios** (secreto). Si liberas el alma de tus cuatro hermanos (misiones opcionales) y derrotas al Peregrino
  de Ceniza, tras David aparece **la Noche Primera** como jefe verdadero, y luchas junto a los ecos de tus hermanos.

### 2.9 Cómo se cuenta (sin cinemáticas largas)

- **Descripciones de objetos** con historia (armas, armaduras, Resquicios, llaves).
- **Ecos**: manchas de luz que, al tocarlas, reproducen una escena corta del pasado con figuras fantasmales.
- **Murales e inscripciones** de los Primeros (Mirla las traduce).
- **Libros** que se guardan en la biblioteca de tu casa.
- **Diálogos de los jefes** antes y durante el combate.
- **NPCs que cambian lo que dicen** según lo que has hecho.

---

## 3. El mundo

### 3.1 Regiones (cada una con ciudad o aldea, una mazmorra grande y contenido opcional)

| Región | Ciudad o aldea amiga | Mazmorra principal | Opcionales destacados |
|---|---|---|---|
| Limhaven (praderas) | **Brezal** (aldea inicial, casa) | Castillo Gris | Catacumbas, cuevas, torre de vigía |
| Bosque Umbrío | Aldea de los Descendientes | Ruinas de los Primeros | Árbol hueco, Perrera Real (guarida de Lisandro) |
| Ciénaga Podrida | — (aldea palafito) | **Ciudad hundida** | Laboratorio de santos |
| Necrópolis Maldita | — | **Catedral de la Llama Velada** | Criptas, eco de un hermano muerto |
| Desierto de Ceniza Dorada | **Arena Eterna** (ciudad del coliseo) | **Gran Coliseo** (torneo) | Mercado negro, tumbas reales |
| Fauces del Volcán | Fragua de los Juramentos | Forja de los Juramentos (Bruna) | Minas, dragón dormido |
| Cumbres Gélidas | **Bastión de las Cumbres** (ciudad fortaleza) | Ciudadela del Invierno (Halvard) | Lago helado, campamento del Alba Rota |
| Bosque Cristalino | — | **Torre de las Mil Lentes** (academia) | Observatorio, espejos |
| **Solmeria, la Ciudad Dorada** | (abandonada) | **Palacio de la Aurora** (tipo Anor Londo) | — |
| **Las Raíces del Dios** (subsuelo, opcional) | — | **La Tumba de Manolo** | Historia antigua, Peregrino de Ceniza |

También habrá **puerto**, **caminos con posadas**, **puentes**, **evergaols** (arenas selladas con jefe) y **coliseos menores**.

### 3.2 Ciudades con NPCs amistosos

- **Decisión del usuario (2026-12-07):** cada pueblo distinto, con su plano y su historia (nada de un plano de aldea
  repetido), y **dos ciudades grandes de verdad** (no pueblos con nombre de ciudad):
  - **El Puerto de Limhaven** (nuevo): ciudad portuaria libre del **Gremio de la Bolsa**, cerca del principio. La Guardia
    Gris no entra porque el Gremio paga al Rey para que la dejen en paz: por eso un desertor puede vivir allí. Muelles,
    mercado, posada, barrios. Aquí va la **casa grande**.
  - **Arena Eterna** (desierto): la ciudad del coliseo, a mitad de la historia.
- **Los pueblos (hechos el 2026-12-07, `pueblos.py`):** Brezal (plaza de la horca, alcaldesa Remedios, posada de la
  Oveja Negra, Mirla, la fragua de Anselmo, el molino cerrado, el terreno en venta); Aldea de los Descendientes (corro
  alrededor del Árbol de los Nombres, monolitos y estatuas de los Primeros); Palafitos (casas sobre el agua y pasarelas);
  Fragua de los Juramentos (fraguas abiertas y canal de lava); Bastión de las Cumbres (muralla, torres y cuartel).

- Habitantes con **rutina de día y noche**: trabajan, comen en la posada, duermen.
- Tiendas, herrería, posada, tablón de encargos, guardias y niños.
- Lo que dicen cambia con la historia; algunas ciudades se pueden **salvar o perder** según tus decisiones.
- Fiestas en fechas del juego y minijuegos sencillos (cartas, pesca, carreras de caballos).

### 3.3 La casa (como Tears of the Kingdom)

- **Decisión del usuario (2026-12-07):** casa en **Brezal** (pequeña, pronto) y en el **Puerto de Limhaven** (la grande).
- En **Brezal** compras un **terreno** a la alcaldesa.
- La **constructora** te ofrece **módulos**: salón, dormitorio, armería (expones armas), forja, jardín, establo,
  biblioteca (libros de historia), sala de trofeos (de cada jefe), capilla y torre de vigía.
- Los colocas en una **cuadrícula** (3×3 por planta, dos plantas) y luego decoras con **muebles** que encuentras o compras.
- Cada módulo da algo útil (descansar, mejorar armas, cultivar curas, guardar objetos…) y algunos NPCs pueden **mudarse**
  contigo.

---

## 4. Sistemas de juego

- **Atributos:** Vigor, Mente, Aguante, Fuerza, Destreza, Inteligencia, Fe y Arcano.
  - Subes de nivel con runas en los Lugares de Gracia; las armas escalan con atributos.
  - Hay un objeto raro para redistribuir puntos.
- **Equipo:** casco, peto, guanteletes y grebas que **se ven en el personaje**; el peso cambia la voltereta.
  - **Una sola arma en la mano** (usuario, 2026-12-07): se cambia en el inventario, que va **por categorías** como en los
    Souls (Arma, Armadura, Objeto rápido, Hechizos, Almas y materiales).
  - **HUD propio:** barras de vida, PM y aguante arriba junto a un medallón con la luna (crecen al subir de nivel); abajo
    a la izquierda la cruz (hechizo, arte del arma, arma, objeto) con los frascos; las runas en un marco lunar.
- **Dones divinos:** cada gran Resquicio te da un poder de dios (por ejemplo, Llama del Padre, Paso del Alba, Juicio).
  Se equipan dos.
- **Recogida estilo DS3:** brillo blanco en el suelo; al recogerlo aparece una tarjeta con el objeto y su descripción.
- **Muerte:** pierdes las runas, que quedan en una **mancha** donde caíste; si mueres antes de recogerlas, se pierden.
- **Lugares de Gracia:** descansar (reaparecen enemigos), subir nivel, memorizar hechizos, repartir frascos, viajar rápido.
- **Magia como en los Souls** (hecho el 2026-12-07, `magia.py`):
  - **Catalizadores con estadísticas:** bastones (hechicerías, escalan con Inteligencia) y sellos (milagros, escalan con Fe),
    con potencia, requisitos y bonos por familia de hechizo. El arma no «tira fuego»: lanza el hechizo que lleves memorizado.
  - **Hechizos que se encuentran:** cada uno está en un sitio con su porqué (el altar de Brezal, la Torre de las Mil Lentes,
    la catedral...). Se memorizan en una gracia; los huecos salen de la Mente.
  - **PM y frascos azules:** los PM salen de la Mente; los frascos se reparten entre rojos (vida) y azules (PM) en la gracia.
- **Armas como en los Souls** (hecho el 2026-12-07, `armas_historia.py`; decisiones del usuario: armas fijas que se
  mejoran en el herrero, se consiguen de enemigos, sitios y mercaderes, ~35 por ahora, ataque [C] fijo de cada arma):
  - Cada arma es única y fija (sin rarezas ni extras al azar), de una facción o un lugar, con requisitos, escalado,
    descripción e historia. Muchas tienen ataques propios con sentido: la espada de Aldric «rompe el juramento» (golpes
    críticos), el látigo del penitente te azota para pegar más, el estoque del cobrador marca la deuda (doble de runas),
    los cuchillos del Alba Rota tiran humo, el mandoble de capitán golpea tarde como enseñó Gaspar...
  - Se consiguen de su enemigo (un espadachín de la Guardia suelta su espada), colocadas en un sitio con su historia
    (la horca de la plaza de Brezal, la espada de Aldric a los pies de su horca...) o en mercaderes concretos.
  - **Anselmo, el herrero de Brezal** (antiguo armero de la Guardia Gris que se negó a forjar grilletes para la Cosecha)
    las refuerza de +1 a +10: hasta +5 con esquirlas de hierro gris; de +6 a +10 con esquirlas de juramento (del volcán).
  - Sin los requisitos, el arma pega mucho menos y no escala. Las armas al azar no existen en la historia: lo que las
    daría (cofres, eventos) da esquirlas.
- **Almas de jefe:** el jefe no suelta nada al caer: cae poco a poco (animación) y **te da su alma** directamente. Mirla la
  convierte en un **arma con los ataques del jefe** (como el espadón de Gael), en **un hechizo suyo** o en runas.
  - Ulric → Hoces del Cosechador (tajos del verdugo, la Siega, salto de la Cosecha) o Diezmo de la Cosecha.
  - Sir Gaspar → Martillo de luz del Heraldo (martillazo retrasado, martillo de luz, dagas de luz) o Dagas del Heraldo.
- **Mapa por fragmentos:** el mapa de cada región se descubre al encontrar su fragmento (o los mapas de Irina).
- **Ciclo de día y noche y clima** (ya existe el clima de la fase D).
- **Secretos:**
  - paredes falsas que se rompen con un golpe;
  - caminos escondidos y puzles sencillos (palancas, espejos);
  - jefes ocultos y objetos únicos.
- **Cooperativo LAN:**
  - el anfitrión lleva su mundo;
  - los invitados conservan su personaje (nivel y equipo);
  - en la historia, los compañeros son «ecos de otros hijos»;
  - invasiones PvP opcionales.
- **Creador de personajes:**
  - **Cuerpo:** complexión y altura, piel.
  - **Cara:** forma, ojos y color, cejas, nariz, boca.
  - **Pelo:** 20+ peinados y colores; barba, cicatrices, pinturas y tatuajes.
  - **Inicio:** voz (sonido al atacar o ser golpeado), origen (clase inicial: Caballero, Mercenario, Hechicero,
    Explorador, Clérigo, Ladrón, Desdichado) y recuerdo inicial.
  - **Cómo se ve:** con vista grande de **retrato frontal** (dibujado por código) y vista del muñeco en el juego.
    Cuánto se ve la cara en el juego depende de la vista elegida (sección 7).

### 4.1 Jefes «de verdad» (tipo Margit / Gael)

- La primera vez que cruzas su niebla, cada jefe **se presenta**: habla con la cámara encima (unas frases sobre quién
  es) y sale su nombre con una línea de su historia. Al caer, su **epitafio** (usuario, 2026-12-07).

- **Combos cuerpo a cuerpo** con **retrasos** (el golpe tarda en caer para castigar a quien rueda pronto),
  **cadenas variables** y **ventanas de castigo** claras.
- Pocos proyectiles, y solo como complemento.
- **Lectura del jugador:** si te curas, castigan; si te alejas, cierran distancia.
- **Fases con transformación** y cambio de música; **frases** al empezar, al cambiar de fase y al morir.
- **Arenas propias** y una **barra de postura** (ya existe).
- Ejemplos:
  - **Sir Gaspar, el Heraldo Cojo.** Martillo y daga, golpes retrasados, dagas de luz que te cortan la voltereta.
    Se burla de ti.
  - **El Peregrino de Ceniza** (tipo Gael), tres fases:
    1. espada y capa;
    2. invoca las cenizas de sus hermanos, más rápido;
    3. el cielo se oscurece y sus ataques dejan rastro de sangre.
  - **Lisandro, el Lobo de la Corona.** Saltos y embestidas rapidísimas; en la segunda fase suplica que pares.
  - **David Pons Thomas.** Esgrima real, paradas que te castigan, la Espada sin Nombre que corta la luz.
    Al final, la transformación divina.

### 4.2 Todos los jefes de la historia (nuevos)

**Obligatorios: 26 jefes** (la historia principal sola debe durar **15–20 horas**, decisión del usuario)

| # | Acto | Jefe | Dónde | Estilo de combate |
|---|---|---|---|---|
| 1 | Prólogo | **Ulric, el Cosechador** | Aldea de la Cosecha (Solmeria) | Verdugo de la Guardia Gris con hoz doble; jefe tutorial |
| 2 | I | **La Bestia del Molino** ✔ | Molino de Brezal (Prado del Molino) | Ruperto, el molinero, convertido en oso por un Resquicio que venía en el trigo de la Cosecha de Espigal; hecho en H4b (`molino.py`) |
| 3 | I | **Sir Gaspar, el Heraldo Cojo** ✔ | Puerta del Castillo Gris (Patio del Heraldo) | Tipo Margit: martillo y daga, golpes retrasados, dagas de luz. Guarda el rastrillo; dentro, el diezmo de Brezal (H4c, `castillo.py`) |
| 4 | I | **Lady Corvina, la Castellana Cuervo** ✔ | Torre del homenaje del Castillo Gris (Salón de los Cuervos) | Esgrima rápida; se deshace en cuervos y reaparece a tu espalda; bandadas. Manda a los niños de la Cosecha a la Perrera Real (H4d) |
| 5 | I | **El Ciervo de Musgo** ✔ | Claro del Ciervo, en la linde del Bosque Umbrío | Guardián de los Primeros: cornadas, coces, embestidas, raíces que salen del suelo. Embiste a todo el que huela al Rey (H4e) |
| 6 | I | **Lisandro, el Lobo de la Corona** ✔ | Foso de la Perrera Real (Bosque Umbrío) | Encadenado al poste: zarpazos, mordiscos, saltos, latigazo de cadena, aullido que te frena; arranca la cadena y al final suplica. Da el primer Don, el Paso del Alba (H4f, `perrera.py`, `dones.py`) |
| 7 | II | **Los Hermanos Sanguijuela** ✔ | Embarcadero del Camino de la Ciénaga | Pareja: Abdón te engancha con el garfio y te sujeta, Senén te sangra y se cura; si muere uno el otro se enfurece (II-b, `server_sanguijuela.py`) |
| 8 | II | **La Reina Ahogada** | Ciudad hundida | Lucha en agua poco profunda; la marea sube y baja |
| 9 | II | **Osric, el Sepulturero Mayor** | Puertas de la Necrópolis | Pala y ataúd a la espalda; entierra la arena y saca muertos |
| 10 | II | **Bastian, el Inquisidor** | Nave de la Catedral | Mangual y hogueras; te marca y castiga si te curas |
| 11 | II | **Madre Ilse, la Santa de Cera** | Altar de la Catedral de la Llama Velada | Lenta y enorme; la cera te pega los pies; velas que estallan |
| 12 | III | **Zahir, el Jinete del Simún** | La Garganta, entre las dunas y Arena Eterna | Él va a caballo y tú a pie, dentro de una tormenta de arena |
| 13 | III | **Los Gemelos de Bronce** | Torneo del Gran Coliseo (ronda 1) | Escudo y lanza; se cubren el uno al otro |
| 14 | III | **Kesh, la Lanza Roja** | Torneo del Gran Coliseo (ronda 2) | Duelista rapidísima; esquiva y contraataca |
| 15 | III | **Ramiro, el Campeón Eterno** | Final del torneo | Gladiador con red, tridente y escudo; el público cambia el combate |
| 16 | III | **Gorm, el Capataz** | Minas del Volcán | Pico gigante y explosiones de gas; derrumba el techo |
| 17 | III | **Bruna, la Forjadora de Juramentos** | Forja de los Juramentos | Gigante con martillo y yunque; cadenas al rojo que atan la arena |
| 18 | IV | **El Coloso de Escarcha** | Lago helado de las Cumbres | Enorme y lento; el hielo se rompe bajo sus golpes |
| 19 | IV | **Halvard, el Lobo Blanco** | Ciudadela del Invierno | Duelo con espadón y su loba Nieve: pelean en pareja |
| 20 | IV | **Sibila, la Archimaga** | Biblioteca de la Torre de las Mil Lentes | Rectora de la academia. **Se revela que es uno de los Siete Velos** |
| 21 | IV | **Elías, el Astrónomo Ciego** | Cima de la Torre | Esgrima de luz y espejos; crea copias de ti con tus propios ataques |
| 22 | V | **Los Centinelas, Sol y Ceniza** | Puente de Solmeria | Pareja de guardianes del palacio, uno rápido y otro pesado |
| 23 | V | **Sir Gaspar, el Heraldo Caído** (o Redimido) | Jardines del Palacio | Revancha; si cumpliste su misión pelea a tu lado contra el siguiente |
| 24 | V | **Pontífice Lucan, el Santo Hambriento** | Catedral Mayor de Solmeria | Clérigo que se transforma con Resquicios robados; milagros y mordiscos |
| 25 | V | **Remedios, el Primer Velo** | Sala del Concilio | **La alcaldesa de Brezal**, la que te vendió el terreno: líder oculta del Concilio |
| 26 | V | **David Pons Thomas, Rey de la Aurora** | Palacio de la Aurora | Tres fases; la última es tu transformación en dios |

(Las parejas cuentan como un jefe; cada ronda del torneo es un jefe aparte con su barra.)

### 4.3 Cómo salen las 15–20 horas de la historia principal

| Parte | Tiempo aproximado |
|---|---|
| Prólogo (tutorial, huida) | 0,5 h |
| Acto I (Limhaven, Brezal, Castillo Gris, Bosque Umbrío) | 3,5 h |
| Acto II (Ciénaga, ciudad hundida, Necrópolis, Catedral) | 3,5 h |
| Acto III (Desierto, Arena Eterna y torneo, Volcán y Forja) | 4 h |
| Acto IV (Cumbres, Ciudadela, Bosque Cristalino, Torre) | 3,5 h |
| Acto V (Solmeria, Palacio, final) | 2,5 h |
| **Total historia principal** | **~17,5 h** |

- **De dónde sale:**
  - ~26 jefes × 10–20 min con reintentos ≈ 6 h;
  - **10 mazmorras grandes obligatorias** (castillos, catedral, ciudad hundida, coliseo, forja, ciudadela, torre,
    palacio) de 30–50 min cada una ≈ 6 h;
  - viajes, ciudades, misiones obligatorias de la trama y subir de nivel ≈ 5 h.
- **Para que no sea relleno:**
  - cada región tiene una **misión principal con historia** (por ejemplo, liberar Brezal, el juicio de Odo, el torneo,
    el asedio de la Ciudadela), no solo «mata al jefe»;
  - entre jefes, **mazmorras con atajos** (puertas que se abren desde el otro lado, ascensores) al estilo Souls.
- **Contenido opcional** (otras 15–25 h):
  - jefes opcionales, catacumbas, cuevas, evergaols, secretos;
  - misiones de los personajes, la casa, las Raíces del Dios y el final secreto.

**Opcionales**

| Jefe | Dónde | Notas |
|---|---|---|
| **El Peregrino de Ceniza** | Raíces del Dios | Tipo Gael, tres fases; el más difícil del juego |
| **La Reina Ahogada** | Ciudad hundida (Ciénaga) | Lucha en agua poco profunda; la marea sube y baja |
| **Ignaroth, el Dragón Dormido** | Fauces del Volcán | Si lo despiertas por error te persigue por la región |
| **El Guardián de los Primeros** | Ruinas de los Primeros | Gigante de piedra y estrellas; puerta a la historia antigua |
| **Los campeones del torneo** | Gran Coliseo | Serie de duelos contra NPCs con armas y estilos distintos |
| **Los otros cinco Velos** | Escondidos en las ciudades | Cada Velo es un NPC «amigo» (un mercader, un capitán...). Descubrirlos con pistas da un duelo secreto |
| **Velia, la Dama sin Rostro** | Tras David (final secreto) | Antesala de la Noche Primera |
| **La Noche Primera** | Final secreto | Luchas junto a los ecos de tus hermanos |

---

## 5. Cómo construirlo (técnica)

- **Mundo por trozos (chunks)** de 64×64 casillas:
  - se generan siempre igual a partir de una semilla fija más un **plano hecho a mano**
    (regiones, caminos, ríos, ciudades y mazmorras colocadas por diseño);
  - el servidor solo simula los trozos cerca de los jugadores y envía al cliente los que tiene alrededor;
  - 9.000×9.000 casillas no caben enviadas de golpe (~80 millones).
- **Planos de edificios en texto** (ASCII) para castillos, ciudades, palacios y la casa: se «estampan» en el mapa.
  Así se diseñan a mano sin editor gráfico.
- **Mapa general** pequeño generado una vez y guardado.
- **Guardado de la historia** por ranuras: personaje, mundo (jefes muertos, puertas, cofres, objetos recogidos,
  decisiones), casa.
- Se mantiene el **modo Expedición** (el roguelite actual) como modo aparte en el menú de título.

## 6. Plan por fases

Orden pensado para que al final de cada fase haya algo que se pueda probar jugando.

| Fase | Qué se hace | Qué podrás probar al terminarla |
|---|---|---|
| **H0 — Vista 3/4** ✔ | Redibujar de pie todos los personajes (8 clases y sus formas), enemigos, jefes, árboles, rocas, muros, ruinas, cofres y estructuras. Orden por altura en pantalla, sombras, muros con fachada. Pasar también el modo Expedición entero | El juego actual completo (Expedición y LAN) en vista 3/4 |
| **H1 — Mundo enorme** ✔ | Mapa de ~9.000×9.000 casillas por trozos de 64×64: se genera siempre igual desde un plano de regiones, caminos y ríos. El servidor simula solo lo cercano y envía trozos al moverte. Planos de edificios en texto. Mapa general y guardado del mundo | Recorrer el mundo a caballo de punta a punta (~15 min) con regiones, caminos y ríos, sin tirones |
| **H2 — Personaje** ✔ | Creador de personajes (cuerpo, cara, pelo, barba, marcas, voz, origen). Atributos y niveles con runas. Armaduras por piezas visibles. Recogida estilo DS3. Al morir pierdes las runas y quedan en tu mancha. Lugares de Gracia (descansar, subir nivel, viaje rápido). Ranuras de guardado | Crear tu caballero, subir de nivel, morir y recuperar runas, viajar entre Gracias |
| **H3 — Jefes nuevos** ✔ | Motor de jefes «de verdad»: combos con retrasos, cadenas variables, lectura del jugador, fases, frases, barra de postura, arenas con niebla. Primeros jefes: **Ulric** y **Sir Gaspar** | Pelear contra Gaspar como en un Souls |
| **H4 — Prólogo y Acto I** | Prólogo en Solmeria (tutorial y huida). Limhaven, Brezal, Castillo Gris con atajos y el Bosque Umbrío. Jefes 1–6. Ecos, murales y libros. Primer Don divino. Opcionales de la zona | Unas 4 horas de historia jugable |
| **H5 — Ciudades y casa** | NPCs con rutinas de día y noche, tiendas, posada y tablón. Diálogos que cambian con la historia. Casa por módulos en Brezal (terreno, constructora, muebles, vecinos) | Vivir en Brezal y construirte la casa |
| **H6 — Acto II** | Ciénaga, ciudad hundida, Necrópolis y Catedral. Jefes 7–11. Decisión de Odo. Aldren revela tu origen | Unas 3,5 horas más |
| **H7 — Acto III** | Desierto, ciudad de Arena Eterna, torneo del Gran Coliseo, mercado negro, Volcán y Forja. Jefes 12–17. Combate a caballo. Pim | Unas 4 horas más |
| **H8 — Acto IV** | Cumbres, Ciudadela del Invierno, Bosque Cristalino, Torre de las Mil Lentes. Jefes 18–21. Revelación de Sibila y de la verdad | Unas 3,5 horas más |
| **H9 — Acto V y finales** | Solmeria tipo Anor Londo, Palacio de la Aurora. Jefes 22–26. David en tres fases con la transformación divina. Los 3 finales normales | La historia principal completa (~17,5 h) |
| **H10 — Opcionales y cooperativo** | Raíces del Dios, Peregrino de Ceniza, jefes opcionales, los 5 Velos ocultos, final secreto con la Noche Primera. Cooperativo de la historia por LAN e invasiones PvP. Pulido y equilibrio | El juego entero (~35–40 h con todo) |

Cada fase se probará con pruebas sin ventana y capturas, como hasta ahora, y se apuntará en DESARROLLO.md.

## 7. La vista (elegida: B, 3/4)

Maquetas en `docs/vistas/` (A es una captura real del juego; B y C son maquetas dibujadas por código).

- **A) Cenital (la actual).** Todo se ve desde arriba y los personajes giran hacia donde miran.
  - Ventaja: ya funciona.
  - Pega: no se ven caras, fachadas ni la altura de castillos y palacios.
- **B) Vista 3/4 (Zelda: A Link to the Past, Hyper Light Drifter, Eastward).** El suelo se ve desde arriba,
  pero personajes y edificios de frente.
  - Se ven fachadas, puertas, armaduras puestas y algo de la cara.
  - **La recomendada.** El servidor, el combate, las colisiones y la red no cambian; solo cambia el dibujo de
    personajes, enemigos y edificios, ordenados por altura en pantalla.
  - Trabajo: medio-alto (redibujar todo lo que está de pie). Encaja con el modo historia: ciudades, palacios tipo
    Anor Londo y la casa lucen mucho más.
- **C) Isométrica (Diablo, Hades).** Rombos en diagonal; los edificios son cajas con volumen.
  - Ventaja: lo más vistoso para castillos y ciudades.
  - Pegas: hay que rehacer todo el dibujo del mundo, y apuntar con el ratón y moverse en diagonal se complica.
  - Trabajo: alto.
- **D) Lateral (Hollow Knight, Blasphemous, Salt and Sanctuary).** Otro juego distinto: saltos y plataformas.
  - No encaja con un mundo abierto de 15 minutos a caballo; habría que rehacer la física y el combate.
  - No recomendada.
- **E) 3D de verdad.** pygame no hace 3D; habría que cambiar de motor (Godot) y rehacer todo el juego.
  - Sin modelos ni texturas quedaría pobre.
  - No recomendada.
