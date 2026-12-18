# Sistema de gestión de solicitudes de soporte técnico universitario

**Informe final del proyecto de curso** — Análisis y Diseño de Algoritmos I
Universidad del Valle, Sede Tuluá · Facultad de Ingeniería · Período agosto – diciembre de 2026
**Profesor:** Mauricio López Benítez · **Entrega:** martes 22 de diciembre de 2026

| Integrante | Módulo principal |
|---|---|
| Samuel Garcia Parra - 2459476 | Árbol rojinegro por ID |
| Valentina Betancourt Caicedo - 2459411 | Lista doblemente enlazada |
| Scarllys Vallecilla Caicedo - 2459608 | Modelo `Solicitud`, estados, errores, pila y gestor |
| Juan Sebastián Navarrete Rada - 2459562 | Menú de consola, CSV, datos de prueba, README e integración |

**Lenguaje:** Python (versión y dependencias en `README.md`). **Dependencias externas:** ninguna.


## 1. Descripción del problema y requerimientos implementados

### 1.1 El problema

Una universidad recibe solicitudes de soporte técnico de estudiantes, profesores y funcionarios: fallas de equipos, conectividad, acceso a plataformas institucionales e instalación o configuración de software. El sistema debe registrarlas y administrarlas desde su recepción hasta su cierre, simulando el funcionamiento cotidiano del servicio mediante varias operaciones consecutivas, y manejando identificadores inexistentes o duplicados, solicitudes cerradas y operaciones no permitidas según el estado.

### 1.2 Atributos de una solicitud

| Atributo | Descripción |
|---|---|
| `id` | Identificador único |
| `fecha_registro` | Fecha y hora de registro |
| `solicitante` | Nombre o identificación del solicitante |
| `tipo` | Tipo de requerimiento (por ejemplo `FALLA_EQUIPO`, `CONECTIVIDAD`, `PLATAFORMA`, `SOFTWARE`) |
| `descripcion` | Descripción breve |
| `estado` | `PENDIENTE`, `EN_ATENCION`, `RESUELTA` o `CANCELADA` |
| `nodo_lista` *(atributo adicional, interno)* | Referencia al nodo de la solicitud en la lista de su estado actual; permite moverla entre listas en O(1) (ver sección 3.2) |

### 1.3 Requerimientos funcionales y dónde se atienden

| Requerimiento del enunciado | Opción de menú | Estructura que lo atiende | Costo |
|---|---|---|---|
| Registrar una solicitud y validar un identificador único | 1 (y 10 al cargar CSV) | Árbol rojinegro (detecta el duplicado al insertar) | O(log n) |
| Consultar una solicitud por identificador | 2 | Árbol rojinegro | O(log n) |
| Cambiar el estado respetando las transiciones válidas | 3 | Tabla `TRANSICIONES` + listas por estado | O(log n) |
| Cancelar una solicitud que no esté resuelta | 4 | Delega en el cambio de estado | O(log n) |
| Seleccionar la siguiente pendiente según una política (orden de llegada) | 5 | Lista de pendientes usada como cola FIFO | O(1) |
| Consultar y presentar las solicitudes según su estado | 6 | Una lista doblemente enlazada por estado | O(k) |
| Presentar las solicitudes en un orden determinado (por identificador) | 7 | Recorrido inorden del árbol | O(n) |
| Mostrar el resumen: total y cantidad por estado | 8 | Contadores por estado | O(1) |
| *Valor agregado:* deshacer el último cambio de estado | 9 | Pila de historial | O(log n) |
| *Valor agregado:* persistencia en archivos CSV | 10 y 11 | Módulo `csv_io` | ver sección 5.5 |

*(n = número de solicitudes; k = número de solicitudes en el estado consultado.)*

### 1.4 Condiciones y alcance

- Los datos se ingresan por **menú de consola** y/o **archivo CSV** (formato documentado en la sección 3.8 y en `README.md`).
- La información se mantiene en memoria; la persistencia en CSV es opcional y se implementó como valor agregado.
- No se desarrolló interfaz gráfica ni aplicación web.

---

## 2. Análisis de requerimientos y justificación de las estructuras

### 2.1 Resumen: necesidad → estructura

| Necesidad | Estructura | Por qué | Costo |
|---|---|---|---|
| Registrar y consultar por ID | **Árbol rojinegro** (clave = ID) | Garantiza altura O(log n). No hay que implementar borrado, porque cancelar solo cambia el estado | O(log n) |
| Listar ordenado por ID | Recorrido inorden del árbol | Ya sale ordenado, sin usar funciones de ordenamiento (prohibidas) | O(n) |
| Listar por estado y elegir la siguiente | **4 listas doblemente enlazadas**, una por estado | Cambiar de estado es sacar un nodo de una lista y agregarlo a otra en O(1) | O(1) |
| Siguiente solicitud | La lista de pendientes funciona como **cola FIFO** (política: orden de llegada) | Sacar la cabeza es O(1) | O(1) |
| Resumen | Contadores por estado | No hace falta recorrer nada | O(1) |
| Valor agregado | **Pila** de historial/deshacer + persistencia CSV | Usa otra estructura del curso con sentido | O(1) |

### 2.2 Justificación detallada

*Responsable: Scarllys.*

- **Árbol rojinegro:** garantiza búsqueda e inserción en O(log n) incluso en el peor caso, porque su altura es a lo sumo 2·log₂(n+1). Un árbol binario de búsqueda simple podría degenerar a O(n) si los IDs llegan ordenados. Además, su recorrido inorden entrega las solicitudes ordenadas por ID sin ordenar aparte. No se implementó borrado porque ningún requerimiento elimina solicitudes: cancelar es un cambio de estado.
- **Lista doblemente enlazada por estado:** permite sacar un nodo de cualquier posición en O(1) (con `ant` y `sig`) y agregar al final en O(1). Con una lista simple, sacar un nodo del medio costaría O(n). Las listas por estado hacen que listar por estado y elegir la siguiente pendiente no requieran recorrer todas las solicitudes.
- **Contadores incrementales:** el resumen se responde en O(1) sin recorrer nada.
- **Pila para el historial:** deshacer exige revertir primero el cambio más reciente, que es exactamente el comportamiento LIFO. Una cola (FIFO) revertiría el cambio más antiguo, lo cual sería incorrecto, y una lista enlazada o un árbol permitirían acceso arbitrario que aquí no se necesita. Una pila con nodos enlazados no tiene capacidad fija ni requiere redimensionar, y cada operación toca solo la cima.

### 2.3 Por qué no se eligieron otras estructuras

- **Arreglo o lista ordenada:** aunque permite almacenar las solicitudes de manera secuencial y mantenerlas ordenadas por ID, insertar una solicitud en la posición correcta puede requerir desplazar varios elementos, con un costo O(n). Además, buscar una solicitud por ID mediante búsqueda binaria sería O(log n), pero mantener el orden durante las inserciones seguiría teniendo un costo lineal. Por esta razón, se eligió el árbol rojinegro, que permite insertar y buscar en O(log n) en el peor caso.

- **Tabla hash:** permite buscar solicitudes por ID en O(1) promedio, pero no garantiza ese costo en el peor caso y no mantiene las claves ordenadas. Además, el árbol rojinegro es la estructura requerida para este propósito en el proyecto y permite obtener las solicitudes ordenadas mediante un recorrido inorden, sin implementar un mecanismo adicional de ordenamiento.

- **Cola para el historial:** una cola trabaja bajo el principio FIFO, por lo que al retirar un elemento se obtiene el más antiguo. Sin embargo, la operación `deshacer` debe revertir el cambio más reciente, no el primero que ocurrió. Por eso se utiliza una pila, cuyo comportamiento LIFO permite recuperar primero el último cambio registrado.

---

## 3. Diseño de la solución

### 3.1 Componentes

```text
ProyectoADA1/
├── main.py                      # Menú de consola
├── README.md                    # Instalación, ejecución, formato de entrada
├── data/                        # Archivos CSV de prueba
├── docs/Informe.md              # Este documento (fuente del PDF)
├── src/
│   ├── arbol_rn.py              # Árbol rojinegro (sin borrado)
│   ├── lista_doble.py           # Lista doblemente enlazada genérica
│   ├── pila.py                  # Pila enlazada para deshacer
│   ├── solicitud.py             # Modelo Solicitud y transiciones válidas
│   ├── estado.py                # Enum Estado
│   ├── errores.py               # Excepciones de negocio
│   ├── gestor.py                # Orquestador principal
│   └── csv_io.py                # Carga y guardado CSV
└── test/                        # Pruebas unitarias (unittest)
```

### 3.2 Relación entre las estructuras

`GestorSolicitudes` coordina tres estructuras y un conjunto de contadores:

```text
                      ┌─────────────────────────────┐
   ID ───────────────►│  Árbol rojinegro (ID → Solicitud)
                      └──────────────┬──────────────┘
                                     │ guarda la Solicitud completa
                                     ▼
                      ┌─────────────────────────────┐
                      │  Solicitud                   │
                      │   · estado                   │
                      │   · nodo_lista ──────────────┼──► nodo en la lista de su estado
                      └─────────────────────────────┘
   Listas doblemente enlazadas:  PENDIENTE · EN_ATENCION · RESUELTA · CANCELADA
   Pila de historial:            último cambio de estado en la cima
   Contadores:                   uno por estado, actualizados en cada cambio
```

Cada solicitud guarda una referencia a su propio nodo en la lista de su estado actual (`nodo_lista`). Así, un cambio de estado se resuelve con una búsqueda en el árbol (O(log n)) y un movimiento entre listas (O(1)); sin esa referencia habría que buscar el nodo en la lista y el cambio costaría O(n).

### 3.3 Representación de los datos: `Solicitud`, estados y errores

*Responsable: Scarllys.*

La clase `Solicitud` representa una solicitud individual con los atributos mínimos requeridos: identificador único, fecha y hora de registro, solicitante, tipo, descripción y estado. La fecha es opcional en el constructor para permitir inyectar fechas en pruebas o cargar solicitudes desde un CSV. El identificador se normaliza (`str(id).strip()`) y no puede quedar vacío.

El ciclo de vida se modela con una máquina de estados cuyas transiciones válidas se almacenan como datos en un diccionario `TRANSICIONES`:

| Estado actual | Transiciones permitidas |
|---|---|
| PENDIENTE | EN_ATENCION, CANCELADA |
| EN_ATENCION | RESUELTA, CANCELADA |
| RESUELTA | ninguna (estado terminal) |
| CANCELADA | ninguna (estado terminal) |

Usar un diccionario en lugar de cadenas de `if/else` permite consultar la validez de una transición en O(1) y modificar las reglas editando una sola línea. Los estados se definen con un `Enum` (`Estado`) para evitar errores de digitación, y la función `a_estado` convierte textos (por ejemplo, leídos de un CSV) a `Estado`, lanzando un error propio si el valor no existe.

El método `cambiar_estado` valida primero si la solicitud está cerrada y luego si la transición existe; devuelve la tupla `(anterior, nuevo)` para que el gestor actualice listas, contadores y pila. El método `restaurar_estado` permite al gestor revertir cambios durante `deshacer` sin validar la máquina de estados, ya que revertir va "hacia atrás" (por ejemplo, de EN_ATENCION a PENDIENTE), un movimiento que no es una transición válida del flujo normal.

**Jerarquía de errores (`errores.py`).** Las excepciones del dominio se centralizaron en `src/errores.py` bajo una clase base común `SolicitudError`. Esto evita clases duplicadas entre módulos (y los imports circulares que provocaría) y permite que la interfaz capture cualquier error de dominio con un solo `except`. Cada situación tiene su propio error:

| Error | Cuándo se lanza |
|---|---|
| `EstadoInvalidoError` | Estado desconocido al convertir un texto |
| `TransicionNoPermitidaError` | Cambio no válido según el flujo (por ejemplo, PENDIENTE a RESUELTA) |
| `SolicitudCerradaError` | Operación sobre una solicitud resuelta o cancelada |
| `IdDuplicadoError` | Registrar un ID que ya existe |
| `SolicitudNoExisteError` | Consultar, cambiar o cancelar un ID inexistente |
| `NoHayPendientesError` | Pedir la siguiente solicitud sin pendientes |

### 3.4 Árbol rojinegro (`arbol_rn.py`)

*Responsable: Samuel.*

Cada nodo (`NodoRN`) guarda seis campos: `clave` (el ID), `valor` (una referencia a la `Solicitud`, no una copia), `color`, `izq`, `der` y `padre`. `ArbolRN` guarda la raíz y un contador `_tamano`. El árbol mantiene en todo momento las cinco propiedades siguientes:

| # | Propiedad |
|---|---|
| 1 | Cada nodo es rojo o negro |
| 2 | La raíz es negra |
| 3 | Las hojas (`None`) son negras |
| 4 | Un nodo rojo tiene sus dos hijos negros (no hay dos rojos seguidos) |
| 5 | Todos los caminos de un nodo a sus hojas tienen el mismo número de nodos negros |

Las operaciones públicas son `insertar(clave, valor)`, `buscar(clave)`, `inorden()`, `tamano()` y `verificar_propiedades()`; esta última solo se usa en las pruebas.

**Decisiones de diseño.**

- **Hojas como `None`, sin nodo centinela.** Un nodo centinela (el NIL clásico) simplifica sobre todo el borrado, donde se manipula el «doble negro» sobre hojas vacías, y evita comprobar `None` en cada caso. Como este árbol no borra, ese beneficio casi no existe. Con `None` no se gasta un objeto extra, los nodos vacíos cuentan como negros por definición (en `verificar_propiedades`, un `None` devuelve 1) y las pruebas pueden armar árboles a mano sin nada especial. El costo es que hay que escribir `tio is not None and tio.color == ROJO` en cada comprobación.
- **Sin borrado.** El sistema no necesita eliminar solicitudes: cancelar es un cambio de estado a `CANCELADA`, no un borrado, así que la solicitud sigue existiendo y se conserva el historial. Además, el borrado en un árbol rojinegro es la parte más compleja y propensa a errores, y no aporta valor al problema.
- **ID duplicado.** Cuando `insertar` devuelve `False`, el gestor lanza `IdDuplicadoError` antes de tocar las listas o los contadores. Así el sistema queda intacto: el árbol no creció, la solicitud no entró a ninguna lista y ningún contador cambió.

### 3.5 Lista doblemente enlazada (`lista_doble.py`)

*Responsable: Valentina.*

Cada nodo guarda su dato y referencias al anterior y al siguiente. La lista mantiene cabeza, cola y tamaño. Se usa como cola FIFO y como lista de solicitudes por estado (una por cada uno de los 4 estados). Cada nodo recuerda a qué lista pertenece, para rechazar la eliminación de un nodo ajeno o ya quitado.

### 3.6 Pila de historial (`pila.py`)

*Responsable: Scarllys.*

Se implementó manualmente una pila LIFO con nodos enlazados (sin usar `list.append` ni `list.pop`), con las operaciones `apilar`, `desapilar`, `esta_vacia` y `tamano`, todas O(1). Desapilar sobre una pila vacía lanza `IndexError`. La justificación de usar una pila está en la sección 2.2.

### 3.7 Gestor de solicitudes (`gestor.py`)

*Responsable: Scarllys.*

`GestorSolicitudes` coordina tres estructuras:

- **Árbol rojinegro** para indexar las solicitudes por ID (clave = ID normalizado).
- **Cuatro listas doblemente enlazadas**, una por estado.
- **Pila de historial** con los cambios de estado.

Además mantiene contadores incrementales por estado. La justificación de cada estructura está en la sección 2.2 y su funcionamiento en la sección 4.3.

### 3.8 Interfaz de consola y formato CSV

*Responsable: Juan.*

La interacción con el usuario se reparte en dos archivos:

- **`main.py`:** menú de consola con las opciones del sistema. Valida las entradas antes de pasarlas al gestor y captura los errores de dominio (`SolicitudError`) para mostrarlos sin cerrar el programa.
- **`csv_io.py`:** lectura y escritura de archivos CSV. Valida fila por fila el formato de entrada y escribe el archivo ordenado por ID.

**Menú (`main.py`).** Se muestran las siguientes opciones:

| Opción | Acción |
|---|---|
| 1 | Registrar solicitud |
| 2 | Consultar solicitud por ID |
| 3 | Cambiar estado de solicitud |
| 4 | Cancelar solicitud |
| 5 | Atender siguiente solicitud pendiente (FIFO) |
| 6 | Listar solicitudes por estado |
| 7 | Listar solicitudes ordenadas por ID |
| 8 | Ver resumen |
| 9 | Deshacer último cambio de estado |
| 10 | Cargar solicitudes desde CSV |
| 11 | Guardar solicitudes en CSV |
| 0 | Salir |

**Validación de entradas en consola.** Antes de llamar al gestor:

- **ID:** `_leer_entero_positivo` repite hasta recibir un entero positivo; si el usuario escribe `cancelar` o deja vacío, vuelve al menú sin error.
- **Texto (solicitante, tipo, descripción):** `_leer_texto` repite si el campo está vacío. El tipo se convierte a mayúsculas.
- **Estado:** `_elegir_estado` muestra los cuatro estados numerados (1 a 4) y `0` para cancelar; si la opción no es válida, repite.
- **Opción de menú:** si no es un número del 0 al 11, se informa "Opción inválida" y se vuelve al menú.

**Manejo de errores y salida.** Las excepciones de dominio (`EstadoInvalidoError`, `IdDuplicadoError`, `NoHayPendientesError`, `SolicitudCerradaError`, `SolicitudNoExisteError`, `TransicionNoPermitidaError`) y las de entrada/salida (`ValueError`, `RuntimeError`, `OSError`) se capturan en el bucle del menú y se muestran como "No se pudo completar la operación: …" sin cerrar el programa. El menú lleva un indicador `hay_cambios`: se marca al registrar, cambiar estado, cancelar, atender la siguiente pendiente, deshacer o cargar CSV, y se limpia al guardar con la opción 11. Si el usuario elige salir (0) con cambios sin guardar, se pide confirmación (`S/N`). `KeyboardInterrupt` y `EOFError` se capturan al final para una salida limpia.

**Formato del archivo CSV (`csv_io.py`).**

- **Codificación:** UTF-8 (tolera BOM al leer con `utf-8-sig`).
- **Separador:** `,` (se encierra entre comillas dobles un campo que contenga comas).
- **Encabezado obligatorio (línea 1):** `id,fecha_hora,solicitante,tipo,descripcion,estado`. Se normaliza a minúsculas y se compara exactamente con las seis columnas; si no coincide, no se carga ninguna fila y se devuelve el motivo.

| Columna | Tipo / formato | Regla de validación (en `_parsear_fila`) |
|---|---|---|
| `id` | Entero positivo | Se convierte con `int()`; si no es numérico o es `<= 0`, se rechaza la fila. Debe ser único en el sistema (el duplicado lo detecta el gestor) |
| `fecha_hora` | ISO-8601 (`YYYY-MM-DDTHH:MM:SS`) | Se convierte con `datetime.fromisoformat`; si falla, se rechaza |
| `solicitante` | Texto no vacío | Se hace `strip()`; si queda vacío, se rechaza |
| `tipo` | Texto no vacío | Se hace `strip()`; si queda vacío, se rechaza |
| `descripcion` | Texto no vacío (1 línea) | Se hace `strip()`; admite comas entre comillas dobles del CSV |
| `estado` | Enum `Estado` | Se convierte con `a_estado`; si no es uno de los cuatro valores, se rechaza y se listan los permitidos |

**Política ante errores en la carga.** Carga parcial: las filas mal formadas, con columnas faltantes o duplicadas se omiten y se acumulan en una lista de mensajes con número de línea y motivo; las filas válidas se registran en el gestor. El programa no se cierra. Las líneas vacías se ignoran.

**Guardado (`guardar_csv`).** Obtiene las solicitudes mediante `gestor.listar_por_id()` (inorden del árbol), escribe el encabezado y luego cada fila con la fecha en formato ISO (`timespec="seconds"`) y el estado como texto (`estado.value`). Devuelve la cantidad de filas escritas.


## 4. Funcionamiento de las operaciones y algoritmos

### 4.1 Árbol rojinegro

*Responsable: Samuel.*

**`insertar`.** Baja desde la raíz comparando la clave, como en un árbol binario de búsqueda; si la clave ya existe devuelve `False` antes de crear nada. Si no existe, enlaza un nodo nuevo, sube `_tamano` en 1 y llama a `_arreglar_insercion`. El nodo nuevo nace **rojo** porque un nodo rojo no cambia el número de nodos negros de ningún camino (propiedad 5). Si naciera negro, los caminos que pasan por él tendrían un negro de más que los demás, y ese desequilibrio sería mucho más difícil de reparar. Con un nodo rojo solo puede romperse la propiedad 2 (si es la raíz) o la 4 (si su padre es rojo), y ambas se corrigen cerca del nodo nuevo. `_tamano` sube únicamente cuando se crea un nodo; las rotaciones y los recoloreos no cambian la cantidad de nodos.

**`_arreglar_insercion`.** Mientras el padre del nodo sea rojo (violación de la propiedad 4), se mira al tío, que es el otro hijo del abuelo (un `None` cuenta como negro):

| Caso | Condición | Qué se hace |
|---|---|---|
| Tío rojo | Padre y tío rojos | Padre y tío pasan a negro y el abuelo a rojo; el problema sube (`nodo = abuelo`) y el ciclo continúa. No hay rotaciones |
| Tío negro, línea | Nodo y padre del mismo lado | Padre a negro, abuelo a rojo y una rotación sobre el abuelo (a la derecha si están a la izquierda, y a la izquierda en el caso contrario). El ciclo termina |
| Tío negro, triángulo | Nodo y padre de lados contrarios | Una rotación sobre el padre convierte el triángulo en línea; después se aplica el caso línea. El ciclo termina |

En los casos de línea y de triángulo el ciclo termina porque, tras rotar, el padre queda negro y la condición `nodo.padre.color == ROJO` deja de cumplirse. Al final la raíz se pinta de negro, lo que corrige el caso en que el nodo nuevo es la raíz o un recoloreo la volvió roja.

**Rotación.** Con `_rotar_izq(nodo)` sube el hijo derecho D de `nodo`. Cambian estos punteros: `nodo.der` pasa a ser el antiguo `D.izq` (y el padre de ese subárbol pasa a ser `nodo`); `D.padre` toma el antiguo padre de `nodo`; el hijo correspondiente de ese padre (o `self.raiz`, si `nodo` era la raíz) pasa a apuntar a D; y por último `D.izq = nodo` y `nodo.padre = D`. Se conserva el orden de búsqueda (el subárbol que cambia de padre estaba entre `nodo` y D en clave, y sigue estando entre ellos), las claves y valores, la cantidad de nodos y el recorrido inorden. La rotación no toca colores: de eso se encarga `_arreglar_insercion`. `_rotar_der` es simétrica. Si el hijo necesario no existe, la rotación lanza `RuntimeError`, porque indicaría un error en el algoritmo de reparación.

**`buscar`.** Es iterativa: en cada nodo compara la clave, baja al hijo izquierdo o al derecho y devuelve el valor si la encuentra, o `None` si llega a una hoja vacía.

**`inorden`.** Baja por la izquierda apilando nodos. Cada vez que saca uno de la pila, lo visita (agrega su valor a la lista) y repite el proceso con su subárbol derecho. Sale ordenado por la clave porque en un árbol de búsqueda todo lo que está a la izquierda de un nodo es menor y todo lo que está a la derecha es mayor: el nodo que sale de la pila es siempre el menor de los que aún no se visitaron, así que el orden lo da la estructura y no hace falta comparar ni ordenar nada. Como el gestor guarda el ID como texto, el orden resultante es lexicográfico (`"10"` antes que `"2"`); ver la sección 8.2.

**`verificar_propiedades`.** Se usa solo en las pruebas, como comprobación independiente de la estructura: revisa que la raíz sea negra y no tenga padre, que el número de nodos alcanzables coincida con `_tamano`, que se cumpla el orden de búsqueda, que los enlaces `padre`–hijo sean coherentes, que no haya dos rojos seguidos y que todos los caminos tengan los mismos nodos negros.

**Traza a mano: inserción de 10, 30 y 20 (caso triángulo).**

- **Insertar 10.** Queda como raíz y nace rojo (viola la propiedad 2). El ciclo de reparación no entra porque no tiene padre; la línea final pinta la raíz de negro. Árbol: `10N`.
- **Insertar 30.** Va a la derecha de 10 y es rojo. Su padre es negro, así que no hay violación.

```text
10N
   \
   30R
```

- **Insertar 20.** Va a la izquierda de 30 y es rojo. Hay dos rojos seguidos (30R y 20R): se viola la propiedad 4. El padre (30) es hijo derecho del abuelo (10), así que el tío es `10.izq = None`, que cuenta como negro. El padre es hijo derecho y el nodo es hijo izquierdo: caso **triángulo**.
  - **Paso 1.** Se asigna `nodo = 30` y se hace `_rotar_der(30)`. Sube el 20, y el árbol queda en línea (los colores no cambian):

```text
10N
   \
   20R
      \
      30R
```

  - **Paso 2.** Se actualizan `padre = 20` y `abuelo = 10`, y se aplica el caso línea: 20 pasa a negro, 10 pasa a rojo y se hace `_rotar_izq(10)`. Árbol final:

```text
    20N
   /   \
 10R   30R
```

Con 10, 20 y 30 el tercer nodo cae en línea (derecha–derecha) y basta el paso 2, con el mismo árbol final. Lo más delicado del triángulo es que, después de la primera rotación, cambian los roles de `nodo`, `padre` y `abuelo` dentro del código: el triángulo se convierte en línea con una primera rotación y luego se aplica el caso línea.

### 4.2 Lista doblemente enlazada

En `quitar_nodo`, los enlaces se actualizan dependiendo de la posición del nodo que se desea retirar:

- **Único elemento:** si el nodo es simultáneamente la cabeza y la cola, ambas referencias se establecen en `None`.
- **Cabeza:** la referencia a la cabeza pasa al siguiente nodo y su puntero `ant` se establece en `None`.
- **Cola:** la referencia a la cola pasa al nodo anterior y su puntero `sig` se establece en `None`.
- **Nodo intermedio:** el nodo anterior apunta directamente al siguiente y el siguiente apunta al anterior, desconectando el nodo retirado de la lista.

Después de actualizar los enlaces, se reduce el contador de elementos y se desvincula el nodo de la lista.

`quitar_primero` reutiliza esta lógica: verifica si la lista está vacía y, si no lo está, llama a `quitar_nodo` con la referencia a la cabeza. De esta manera, no es necesario duplicar el código para actualizar los punteros.

**Traza de ejemplo:** considérese la lista:

A ⇄ B ⇄ C

Al retirar B, se actualizan los enlaces para que A apunte a C y C apunte a A. El resultado es:

A ⇄ C

El nodo B queda desconectado de la lista y el tamaño disminuye de tres a dos elementos.

### 4.3 Gestor: registro, cambio de estado, siguiente pendiente y deshacer

*Responsable: Scarllys.*

Al registrar, se normaliza el ID y se inserta en el árbol; si la clave ya existe, el propio árbol lo detecta y se lanza `IdDuplicadoError` (no hace falta un conjunto aparte). Luego se agrega la solicitud al final de la lista de su estado y se guarda en ella una referencia a su nodo (`nodo_lista`), lo que permite moverla entre listas en O(1) sin búsquedas adicionales. La normalización convierte cualquier entrada (incluso enteros o texto con espacios) a texto sin espacios extremos antes de buscar o insertar, evitando errores de tipo en las comparaciones del árbol.

En cada cambio de estado, primero se valida con `Solicitud.cambiar_estado`; si falla, no se modifica ninguna estructura. Si es válido, se mueve el nodo de la lista vieja a la nueva, se actualizan los contadores y se apila el evento en el historial.

La política de atención es **FIFO (orden de llegada)**: `siguiente_pendiente` extrae la cabeza de la lista de pendientes y la pasa a EN_ATENCION. `resumen` lee directamente los contadores. `deshacer` desapila el último cambio, busca la solicitud en el árbol y revierte su estado, su lista y los contadores; devuelve `False` si no hay nada que deshacer. Registrar una solicitud no se apila, porque no es un cambio de estado reversible.

### 4.4 Carga y guardado de CSV

*Responsable: Juan.*

El módulo `src/csv_io.py` se encarga de la lectura y escritura de archivos CSV para la persistencia (valor agregado). El formato obligatorio está documentado en la sección 3.8 y en `README.md`.

**Carga (`cargar_csv(ruta, gestor)`).** Abre el archivo con `encoding="utf-8-sig"` (tolera el BOM de UTF-8) y `newline=""`. Lee la primera línea como encabezado, la normaliza a minúsculas y quita espacios; si no coincide exactamente con `ENCABEZADO` (`id,fecha_hora,solicitante,tipo,descripcion,estado`), no se carga ninguna fila y se devuelve el motivo. Si el archivo está vacío (sin encabezado), también se informa.

Para cada fila de datos (numerada desde la línea 2), se ignora si está vacía (`all(campo.strip() == "" for campo in fila)`). Si no, se llama a `_parsear_fila(fila, num_linea)`, que valida en este orden:

1. **Número de columnas:** debe ser exactamente 6; si no, se rechaza la fila con un mensaje.
2. **ID:** se convierte con `int()`; debe ser numérico y `> 0`. Si falla, se rechaza.
3. **Fecha:** se convierte con `datetime.fromisoformat`; si no es ISO válida (`YYYY-MM-DDTHH:MM:SS`), se rechaza.
4. **Campos de texto (`solicitante`, `tipo`, `descripcion`):** se aplica `strip()`; si alguno queda vacío, se rechaza.
5. **Estado:** se convierte con `a_estado` (función de `solicitud.py`); si no es uno de los cuatro valores de `Estado`, se rechaza y se listan los permitidos.
6. **Construcción de la solicitud:** se llama a `Solicitud(...)` con los datos validados; si el constructor lanza `EstadoInvalidoError` o `ValueError`, se rechaza.

Si la fila es válida, se intenta `gestor.registrar(solicitud)`. Si el gestor lanza `IdDuplicadoError` (porque el ID ya existe en el árbol), la fila se reporta como error. La función acumula los errores con número de línea y motivo, y devuelve la tupla `(cargadas, errores)`.

**Manejo de errores de archivo.** La carga captura y reporta sin cerrar el programa:

- `FileNotFoundError`: no se encontró el archivo.
- `UnicodeDecodeError`: el archivo no está en UTF-8.
- `OSError`: error general de lectura.
- `csv.Error`: error de formato CSV; se devuelven las filas cargadas hasta ese punto más el mensaje.

La política es de **carga parcial**: las filas inválidas se omiten y reportan, mientras las válidas se registran en el gestor.

**Guardado (`guardar_csv(ruta, gestor)`).** Obtiene todas las solicitudes con `gestor.listar_por_id()` (recorrido inorden del árbol rojinegro, por lo que el archivo sale ordenado por ID). Abre el archivo en modo escritura (`utf-8`, `newline=""`), escribe el encabezado `ENCABEZADO` y luego cada solicitud con:

- `fecha_registro.isoformat(timespec="seconds")` (o `str(...)` si no es un `datetime`),
- `estado.value` (o `str(...)` si no es un `Estado`).

Devuelve la cantidad de filas escritas. El guardado no está apilado en el historial de deshacer (es una operación de persistencia, no un cambio de estado).

**Complejidad.** `cargar_csv` es \(O(m \log(n + m))\), donde \(m\) es el número de filas del archivo y \(n\) las solicitudes ya en el gestor: cada fila se valida en \(O(1)\) y cada registro cuesta \(O(\log(n+m))\) en el árbol. `guardar_csv` es \(O(n)\): el inorden visita cada nodo una vez y la escritura es \(O(1)\) por solicitud.

## 5. Análisis de complejidad temporal

**Tamaño de entrada.** Sea **n** el número de solicitudes registradas y **k** el número de solicitudes en un estado dado.

### 5.1 Árbol rojinegro

*Responsable: Samuel.*

**Tamaño de entrada.** n es la cantidad de nodos ya guardados en el árbol. Cada comparación y cada cambio de puntero o de color se cuenta como una operación de costo O(1). La altura h se mide en nodos.

**Altura: h ≤ 2·log₂(n+1).** Sea b la altura negra: la cantidad de nodos negros reales (sin contar los `None`) en un camino de la raíz a una hoja vacía. Por la propiedad 5 es la misma en todos los caminos.

1. **Cota de b (propiedad 5).** Todos los caminos tienen b nodos negros, así que todo camino de la raíz a un `None` tiene al menos b nodos. Por eso ningún nodo de un nivel menor que b puede carecer de un hijo: si le faltara uno, habría un camino a un `None` con menos de b nodos. El árbol está entonces completo al menos hasta el nivel b, lo que da n ≥ 2^b − 1 y, al despejar, b ≤ log₂(n+1).
2. **Cota de h (propiedades 2 y 4).** La raíz es negra y no hay dos rojos seguidos, así que en cualquier camino cada nodo rojo tiene un nodo negro justo antes. El camino más largo tiene como máximo b negros y b rojos intercalados, y por tanto h ≤ 2b.
3. **Combinación.** h ≤ 2b ≤ 2·log₂(n+1).

Dicho de otro modo: el camino más corto tiene como mínimo b nodos (todos negros) y el más largo como máximo 2b (alternando negro y rojo), así que ningún camino es más del doble de otro y el árbol no puede degenerar en una cadena.

**`buscar`: O(log n).** Hace lo mismo que la búsqueda de un árbol binario de búsqueda común: en cada nodo compara y baja a un hijo, con costo O(1) por nivel y como máximo h niveles. La diferencia está en h. En un árbol común, si los IDs llegan ya ordenados (1, 2, 3, ...), el árbol se vuelve una cadena de altura n y buscar cuesta O(n). En este árbol, cada inserción repara las propiedades y mantiene vigentes la 4 y la 5, que garantizan h ≤ 2·log₂(n+1). Por eso `buscar` cuesta O(h) = O(log n) en el **peor caso** y no solo en promedio. La prueba `test_altura_con_muchas_claves_es_logaritmica` lo comprueba: inserta 2048 claves ascendentes (el peor caso para un árbol común, que tendría altura 2048) y la altura queda por debajo de 2·log₂(2049), aproximadamente 22.

**`insertar` = descenso + reparación: O(log n).**

- **Descenso:** baja como máximo h ≤ 2·log₂(n+1) niveles, con una comparación por nivel: O(log n).
- **Ciclo de reparación:** cada vuelta cuesta O(1) (cambia colores y, como mucho, hace una o dos rotaciones de pocos punteros). El ciclo solo se repite en el caso del tío rojo, donde `nodo = abuelo` sube dos niveles; como la altura es O(log n), hay como máximo h/2 = O(log n) vueltas. En los casos de línea y de triángulo el ciclo termina, porque tras rotar el padre queda negro. Total: O(log n) vueltas de O(1) cada una = O(log n).
- **Rotaciones:** como máximo 2 por inserción, y solo ocurren en la vuelta final (el triángulo usa 2 y la línea usa 1; el caso del tío rojo no rota, solo recolorea y sube).
- **Total:** O(log n) + O(log n) = O(log n).

**`inorden`: O(n).** Cada nodo entra a la pila exactamente una vez (al llegar a él bajando por la izquierda), sale una sola vez y se agrega una sola vez a la lista de valores. En total se hacen n apilados, n desapilados y n agregados, todos de costo O(1). Los accesos a `None` son como máximo n+1, así que no cambian el resultado. La pila auxiliar ocupa O(h) = O(log n) y la lista de resultados O(n).

| Operación | Costo | Motivo |
|---|---|---|
| `buscar` | O(log n) | Como máximo h niveles, con h ≤ 2·log₂(n+1) |
| `insertar` | O(log n) | Descenso O(h) + reparación O(h) con a lo sumo 2 rotaciones |
| `inorden` | O(n) | Cada nodo entra y sale de la pila una vez |
| `tamano` | O(1) | Se mantiene un contador |

### 5.2 Lista doblemente enlazada

*Responsable: Valentina.*

| Operación | Costo | Motivo |
|---|---|---|
| `agregar_final` | O(1) | Se tiene referencia a la cola |
| `quitar_primero` | O(1) | Se tiene referencia a la cabeza |
| `quitar_nodo` | O(1) | El nodo conoce a sus vecinos |
| `recorrer` | O(n) | Visita cada elemento una vez |
| `tamano` | O(1) | Se mantiene un contador |

`quitar_nodo` tiene complejidad O(1) porque recibe directamente la referencia al nodo que debe retirar. No necesita recorrer la lista para encontrarlo: únicamente consulta sus referencias `ant` y `sig` y actualiza los enlaces de sus vecinos. En cambio, si se necesitara localizar un elemento a partir de su valor, habría que recorrer la lista hasta encontrarlo, lo que tendría un costo O(n) en el peor caso.

### 5.3 Pila

*Responsable: Scarllys.*

`apilar`, `desapilar`, `esta_vacia` y `tamano` son O(1): cada operación toca solo la cima y mantiene un contador.

### 5.4 Gestor de solicitudes

*Responsable: Scarllys.*

| Operación | Costo | Justificación |
|---|---|---|
| `registrar(solicitud)` | O(log n) | Descenso por el árbol rojinegro (altura ≤ 2·log₂(n+1)) para detectar duplicado e insertar; el rebalanceo hace a lo sumo O(log n) recoloreos y 2 rotaciones; agregar a la lista y actualizar el contador son O(1) |
| `consultar(id)` | O(log n) | Búsqueda en el árbol: en cada nivel se descarta un subárbol y hay O(log n) niveles |
| `cambiar_estado(id, estado)` | O(log n) | Búsqueda en el árbol O(log n); validar en el diccionario, mover entre listas, actualizar contadores y apilar son O(1) |
| `cancelar(id)` | O(log n) | Delega en `cambiar_estado` |
| `siguiente_pendiente()` | O(1) | Extrae la cabeza de la lista de pendientes sin buscar en el árbol |
| `listar_por_estado(estado)` | O(k) | Recorre una vez la lista de ese estado |
| `listar_por_id()` | O(n) | Recorrido inorden: cada nodo entra y sale una vez de la pila |
| `resumen()` | O(1) | Lee cuatro contadores (tamaño fijo, independiente de n) |
| `deshacer()` | O(log n) | Desapilar es O(1); la búsqueda de la solicitud en el árbol es O(log n); el resto es O(1) |

### 5.5 Carga y guardado de CSV

Sea m la cantidad de filas de datos del archivo CSV.

**`cargar_csv`: O(m log(n + m)).** El procedimiento recorre las m filas del archivo y realiza una validación de costo O(1) por fila, considerando que la cantidad de columnas y las reglas de validación son fijas. Para cada fila válida se registra una solicitud en el gestor, operación que utiliza el árbol rojinegro y cuesta O(log(n + m)) en el peor caso. Por tanto, el costo acumulado de las inserciones domina el análisis y se obtiene O(m log(n + m)). Las filas inválidas se reportan y no se insertan.

**`guardar_csv`: O(n).** El procedimiento obtiene las solicitudes mediante el recorrido inorden del árbol, que visita cada nodo una sola vez y cuesta O(n). Posteriormente escribe cada solicitud en el archivo, realizando una cantidad constante de trabajo por registro. Por tanto, el recorrido y la escritura tienen un costo lineal respecto al número de solicitudes.

---

## 6. Uso de memoria (análisis cualitativo)

El espacio total es O(n). Cada solicitud ocupa un nodo en el árbol rojinegro (clave, valor, color y tres referencias: izquierdo, derecho y padre) y un nodo en la lista doblemente enlazada de su estado (dato y dos referencias, más la referencia a la lista a la que pertenece), además de la referencia `nodo_lista` guardada en la propia solicitud. La pila de historial ocupa O(c) adicional, donde c es el número de cambios de estado realizados; crece con cada cambio y no se recorta, lo cual es aceptable para una ejecución en memoria pero sería una limitación en un servicio de larga duración. Los contadores y las referencias a las cuatro listas ocupan espacio constante O(1).

**Árbol rojinegro** *(Samuel)*. Cada nodo guarda seis campos: `clave`, `valor` (una referencia a la `Solicitud`, no una copia), `color`, `izq`, `der` y `padre`; el árbol completo ocupa O(n). El campo `padre` permite que la reparación suba desde el nodo nuevo para ver a su padre, su abuelo y su tío, y que las rotaciones reenlacen al padre externo, todo en O(1). Su costo es una referencia extra por nodo (O(n) en total, solo un factor constante) y mantenerla correcta en cada rotación. Una alternativa habría sido guardar el camino del descenso en una pila de O(log n), pero el código habría sido más enredado. `__slots__` indica que los objetos `NodoRN` tienen exactamente esos seis atributos, de modo que Python no crea un diccionario `__dict__` por cada instancia: cada nodo ocupa menos memoria, el acceso a los atributos es algo más rápido y no se pueden agregar atributos por accidente. Como el árbol tiene muchos nodos, el ahorro se multiplica. El recorrido `inorden` usa además una pila auxiliar de O(h) = O(log n) y una lista de resultados de O(n).

**Lista doblemente enlazada** *(Valentina)*. Cada nodo almacena una referencia al dato, una referencia al nodo anterior (`ant`), una referencia al siguiente (`sig`) y una referencia a la lista a la que pertenece. En comparación con una lista simplemente enlazada, se utiliza una referencia adicional por nodo, lo que incrementa el consumo de memoria en O(n). A cambio, es posible retirar un nodo conocido en O(1), sin tener que recorrer la lista para encontrar su predecesor. Esto resulta especialmente útil cuando el gestor cambia una solicitud de estado, ya que puede retirar directamente su nodo de la lista actual y agregarlo a la nueva.

---

## 7. Pruebas

### 7.1 Organización

Las pruebas usan `unittest` (biblioteca estándar) y se ejecutan desde la raíz del proyecto con `python -m unittest discover -s test -v`.

| Archivo | Pruebas | Qué cubre | Responsable |
|---|---|---|---|
| `test/test_arbol_rn.py` | 26 | Árbol rojinegro | Samuel |
| `test/test_lista_doble.py` | 7 | Lista doblemente enlazada | Valentina |
| `test/test_pila.py` | 12 | Pila de historial | Scarllys |
| `test/test_gestor.py` | 22 | Gestor, estados y errores | Scarllys |
| `test/test_csv_io.py` | 9 | Integración CSV + gestor | Juan |
| **Total** | **76** | | |

### 7.2 Casos probados

**Gestor y pila** *(Scarllys)*. Se implementaron pruebas unitarias en `test/test_gestor.py` (22 pruebas) y `test/test_pila.py` (12 pruebas), que cubren:

- **Casos normales:** registrar y consultar, flujo completo de transiciones, cancelación, FIFO en `siguiente_pendiente`, listados y resumen.
- **Casos límite:** pila vacía, un solo elemento, gestor sin solicitudes, deshacer repetido hasta vaciar el historial, muchas solicitudes registradas en distintos órdenes (verificando las propiedades del árbol).
- **Casos de error:** transición inválida, solicitud cerrada (resuelta y cancelada), ID inexistente, ID duplicado, estado desconocido, ausencia de pendientes y normalización de IDs con espacios o de tipo entero.

Tras cada operación, las pruebas comprueban que los contadores, las listas y el árbol coinciden entre sí.

**Árbol rojinegro** *(Samuel)*. Las 26 pruebas de `test/test_arbol_rn.py` se agrupan así:

| Grupo | Cantidad | Pruebas |
|---|---|---|
| Normales | 7 | `test_insertar_y_buscar`, `test_inorden_ordenado`, `test_propiedades_tras_cada_insercion`, `test_inserciones_que_requieren_cada_tipo_de_rotacion`, `test_forma_exacta_de_insercion_10_20_30`, `test_rotaciones_con_subarboles_en_nodos_no_raiz`, `test_insercion_mezclada_fija` |
| Límite | 4 | `test_arbol_vacio_y_un_solo_nodo`, `test_insercion_ascendente_hasta_cien` (peor caso para un árbol común), `test_insercion_descendente_de_cien_a_uno`, `test_altura_con_muchas_claves_es_logaritmica` (2048 claves) |
| Error de operación | 2 | `test_duplicado_rechazado` (devuelve `False` y no cambia el árbol), `test_rotaciones_invalidas_muestran_error` (lanza `RuntimeError`) |
| Del verificador | 13 | Las pruebas `test_detecta_*`: se corrompe el árbol a mano y se comprueba que `verificar_propiedades` lo detecta (padre inexistente o inconsistente, referencias duplicadas, ciclo real, raíz roja, raíz con padre, color inválido, dos rojos seguidos por la izquierda y por la derecha, distinta cantidad de negros por camino, orden de búsqueda roto en ambos subárboles y tamaño incorrecto) |
| **Total** | **26** | |

Las 13 pruebas del verificador no prueban entradas incorrectas del usuario, sino que `verificar_propiedades` —el oráculo que usan las demás pruebas— realmente detecta un árbol dañado. Por eso se presentan como grupo aparte. `test_duplicado_rechazado` también podría considerarse caso límite; se clasificó como error porque la operación se rechaza.

**Lista doblemente enlazada** *(Valentina)*. Las 7 pruebas de `test/test_lista_doble.py` se agrupan así:

| Grupo | Cantidad | Pruebas |
|---|---|---|
| Normales | 4 | `test_quitar_cabeza` (quitar el primer nodo actualiza cabeza y enlaces), `test_quitar_cola` (quitar el último actualiza cola y enlaces), `test_quitar_medio` (quitar un nodo intermedio reconecta a sus vecinos), `test_fifo` (agregar_final + quitar_primero respeta el orden de llegada y deja la lista vacía) |
| Límite | 2 | `test_quitar_unico` (con un solo elemento, cabeza y cola quedan en `None` y luego se puede volver a agregar), `test_lista_vacia` (quitar_primero sobre lista vacía devuelve `None` sin error) |
| Error | 1 | `test_nodo_ajeno_o_ya_quitado` (quitar un nodo de otra lista o un nodo ya retirado lanza `ValueError`) |
| **Total** | **7** | |

Todas las pruebas usan el método auxiliar `verificar`, que comprueba el recorrido hacia adelante, el tamaño y los enlaces hacia atrás (`ant`), asegurando que la lista doble queda consistente después de cada operación.


**Integración CSV** *(Juan)*. Las 9 pruebas de `test/test_csv_io.py` verifican la interacción entre `csv_io.py` y el `GestorSolicitudes` con archivos reales de `data/` y archivos temporales. Se agrupan así:

| Grupo | Cantidad | Pruebas |
|---|---|---|
| Normales | 3 | `test_cargar_demo_valido` (carga 4 solicitudes válidas con distintos estados y verifica orden, descripción con comas y resumen), `test_guardar_y_recargar_roundtrip` (guarda una solicitud y la recupera con los mismos datos, incluida fecha ISO y estado), `test_cambio_estado_persiste_al_guardar_y_recargar` (cambia estado con `siguiente_pendiente`, guarda y verifica que el cambio persiste al recargar) |
| Límite | 2 | `test_solo_encabezado` (archivo sin filas: 0 cargadas, 0 errores), `test_archivo_vacio_cero_bytes` (sin encabezado: 0 cargadas y 1 error) |
| Error | 3 | `test_archivo_inexistente` (reporta error sin cerrar), `test_encabezado_invalido` (rechaza encabezado incorrecto), `test_csv_con_errores_mixtos_y_duplicados` (carga 1 fila válida, reporta 5 errores e incluye detección de duplicado) |
| Contrato | 1 | `test_encabezado_coincide_con_contrato` (verifica que `ENCABEZADO` sea exactamente `id,fecha_hora,solicitante,tipo,descripcion,estado`) |
| **Total** | **9** | |

Además, `test_cargar_demo_valido` comprueba que cargar desde CSV **no llena la pila de deshacer** (`gestor.deshacer()` devuelve `False`), lo cual es coherente con la decisión de no apilar eventos de creación.

### 7.3 Datos de prueba

| Archivo | Contenido | Para qué sirve |
|---|---|---|
| `data/solicitudes_demo.csv` | 4 registros válidos, uno con coma entre comillas, en los 4 estados | Caso normal |
| `data/solo_encabezado.csv` | Solo el encabezado, 0 registros | Caso límite |
| `data/solicitudes_errores.csv` | 5 filas inválidas (ID no numérico, fecha mala, columnas faltantes, estado desconocido, ID duplicado) y 1 fila válida (ID 108) | Casos de error |

### 7.4 Evidencias de resultados

**Ejecución de la suite completa:**

```text
$ python -m unittest discover -s test
............................................................................
----------------------------------------------------------------------
Ran 76 tests in 0.013s

OK
```

**Cobertura** (medida con `coverage`, con ramas):

| Módulo | Cobertura |
|---|---|
| `arbol_rn.py` | 99 % |
| `lista_doble.py` | 100 % |
| `pila.py` | 97 % |
| `gestor.py` | 99 % |
| `solicitud.py` | 85 % |
| `csv_io.py` | 80 % |
| `errores.py`, `estado.py` | 100 % |
| **Total** | **95 %** |

**Sesión de demostración del menú** (`python main.py`, con los archivos de `data/`):

| Paso | Opción y entrada | Resultado observado |
|---|---|---|
| 1 | 10 → `data/solicitudes_demo.csv` | Solicitudes cargadas: 4 |
| 2 | 7 (listar por ID) | Salen 101, 102, 103 y 104 en ese orden |
| 3 | 8 (resumen) | Total 4: una en cada estado |
| 4 | 5 (siguiente pendiente) | La 101 pasa de PENDIENTE a EN_ATENCION |
| 5 | 3 → ID 101 → RESUELTA | Solicitud 101 actualizada a RESUELTA |
| 6 | 4 (cancelar) → ID 101 | Error: La solicitud 101 ya está RESUELTA y no admite cambios |
| 7 | 3 → ID 104 → EN_ATENCION | Error: La solicitud 104 ya está CANCELADA y no admite cambios |
| 8 | 2 → ID 999 | Error: No existe la solicitud 999 |
| 9 | 9 (deshacer) | Último cambio de estado revertido (la 101 vuelve a EN_ATENCION) |
| 10 | 8 (resumen) | Total 4: 0 pendientes, 2 en atención, 1 resuelta, 1 cancelada |
| 11 | 10 → `data/solicitudes_errores.csv` | Cargadas: 1; 5 errores con número de línea y motivo |
| 12 | 1 → ID 101 | Error: Ya existe una solicitud con id 101 |
| 13 | 2 → `abc` | Entrada inválida. Ingresa un entero positivo (o 'cancelar') |
| 14 | `99` | Opción inválida. Elige un número del 0 al 11 |
| 15 | 0 con cambios sin guardar | Pide confirmación; con `s` termina con «Hasta luego.» |

# Capturas de la sesión del menú

## Menú principal
![Menú principal](imagenes/image.png)

## Opciones elegidas

### Opción 10
![Opción 10](imagenes/image-1.png)

### Opción 7
![Opción 7](imagenes/image-2.png)

### Opción 8
![Opción 8](imagenes/image-3.png)

### Opción 5
![Opción 5](imagenes/image-4.png)

### Opción 3
![Opción 3](imagenes/image-5.png)

### Opción 4
![Opción 4](imagenes/image-6.png)

### Opción 3 
![Opción 3, segunda vez](imagenes/image-7.png)

### Opción 2
![Opción 2](imagenes/image-8.png)

### Opción 9
![Opción 9](imagenes/image-9.png)

### Opción 8 
![Opción 8, segunda vez](imagenes/image-10.png)

### Opción 10 
![Opción 10, segunda vez](imagenes/image-11.png)

### Opción 1
![Opción 1](imagenes/image-12.png)

### Opción 2
![Opción 2, segunda vez](imagenes/image-13.png)

### Opción 0
![Opción 0](imagenes/image-14.png)


---

## 8. Conclusiones

### 8.1 Cumplimiento, ventajas y mejoras

**a) Cumplimiento.** Todos los requerimientos funcionales del enunciado quedaron implementados y comprobados mediante pruebas unitarias y de integración. La tabla siguiente resume dónde se atiende cada uno y cómo se verificó:

| Requerimiento | Implementado en | Cómo se comprobó |
|---|---|---|
| Registrar una solicitud y validar ID único | `GestorSolicitudes.registrar` + árbol rojinegro | `test_gestor.py` (registro, `IdDuplicadoError`), `test_arbol_rn.py` (`test_duplicado_rechazado`) |
| Consultar solicitud por ID | `GestorSolicitudes.consultar` (árbol rojinegro) | `test_gestor.py` (consulta y `SolicitudNoExisteError`) |
| Cambiar estado respetando transiciones válidas | `Solicitud.TRANSICIONES` + `GestorSolicitudes.cambiar_estado` | `test_gestor.py` (transiciones válidas e inválidas) |
| Cancelar solicitud no resuelta | `GestorSolicitudes.cancelar` (delega en `cambiar_estado`) | `test_gestor.py` (`test_cancelar_*`) |
| Seleccionar siguiente pendiente (FIFO) | `GestorSolicitudes.siguiente_pendiente` (cabeza de lista de pendientes) | `test_gestor.py` (`test_siguiente_pendiente_fifo`, `..._sin_pendientes`, `..._salta_canceladas`) |
| Listar por estado | `GestorSolicitudes.listar_por_estado` (lista de ese estado) | `test_gestor.py` (`test_listar_por_estado`) |
| Listar por ID | `GestorSolicitudes.listar_por_id` (inorden del árbol) | `test_gestor.py` (`test_listar_por_id_ordenado`) |
| Resumen (total y por estado) | `GestorSolicitudes.resumen` (contadores) | `test_gestor.py` (`test_contadores_consistentes`) |
| Valor agregado: deshacer | `GestorSolicitudes.deshacer` + pila LIFO | `test_gestor.py` (`test_deshacer*`) y `test_pila.py` |
| Valor agregado: persistencia CSV | `csv_io.py` (`cargar_csv`, `guardar_csv`) | `test_csv_io.py` (9 pruebas de integración) |
| Manejo de ID inexistente/duplicado, solicitud cerrada y operaciones no permitidas | Jerarquía en `errores.py` | `test_gestor.py` (casos de error) y captura en `main.py` |

La suite completa se ejecutó con `python -m unittest discover -s test -v` y todas las pruebas aprobaron (76 pruebas: 26 de árbol, 7 de lista doble, 12 de pila, 22 de gestor y 9 de CSV).

**b) Ventajas de la arquitectura elegida.** La combinación de árbol rojinegro + cuatro listas doblemente enlazadas + contadores incrementales + pila de historial equilibra costo, claridad y cumplimiento de las restricciones del curso:

- **Consultas e inserciones garantizadas en \(O(\log n)\)**: el árbol rojinegro mantiene altura \(\le 2\log_2(n+1)\) incluso en el peor caso (IDs ordenados), a diferencia de un BST simple, que degenera a \(O(n)\). Además, el recorrido inorden entrega las solicitudes ordenadas por ID sin usar funciones de ordenamiento (prohibidas).
- **Cambios de estado eficientes**: las listas por estado permiten listar en \(O(k)\) y sacar la siguiente pendiente en \(O(1)\). La referencia `Solicitud.nodo_lista` permite mover la solicitud entre listas en \(O(1)\) tras localizarla en el árbol, evitando recorrer la lista.
- **Resumen en \(O(1)\)**: los contadores incrementales evitan recorrer todas las solicitudes cada vez que se pide el resumen.
- **Deshacer natural con LIFO**: la pila revierte el último cambio de estado, que es exactamente lo que se necesita; una cola revertiría el cambio más antiguo y sería incorrecto.
- **Separación de responsabilidades**: `Solicitud` encapsula la máquina de estados; `GestorSolicitudes` orquesta las estructuras; `errores.py` centraliza las excepciones; `csv_io.py` y `main.py` se ocupan de la entrada/salida. Esto facilita las pruebas y el mantenimiento.
- **Cumplimiento de las restricciones**: las estructuras centrales (árbol rojinegro, lista doble, pila) fueron implementadas manualmente con nodos enlazados, sin usar `list` como estructura central ni funciones de ordenamiento o búsqueda de biblioteca.

**c) Posibles mejoras.**

- **Orden numérico de los ID**: hoy el ID se normaliza como texto, por lo que `listar_por_id` ordena lexicográficamente (`"10"` antes que `"2"`). Tratarlo como entero en la clave del árbol daría el orden numérico esperado por el usuario.
- **Preservar el turno FIFO al deshacer**: al deshacer un `siguiente_pendiente`, la solicitud vuelve a `PENDIENTE` pero al final de la lista, perdiendo su turno original. Reinsertarla según su `fecha_registro` costaría \(O(k)\) y requeriría un método adicional en `ListaDoble`.
- **Acotar el tamaño del historial**: la pila crece con cada cambio de estado y no se recorta; en una ejecución de larga duración convendría limitarla a los últimos \(N\) cambios.
- **Persistencia automática o carga por defecto**: reducir pasos manuales cargando un archivo al iniciar o guardando automáticamente al salir.
- **Interfaz gráfica o web** (fuera del alcance actual): el núcleo del gestor ya está separado de la consola, así que se podría conectar a otra interfaz sin cambiar la lógica de negocio.
- 
### 8.2 Limitaciones

- **`deshacer` y el orden de llegada.** Al deshacer un cambio, la solicitud se reinserta al final de la lista del estado anterior. Si se deshace un `siguiente_pendiente`, la solicitud vuelve a PENDIENTE pero pierde su turno original. Corregirlo exigiría reinsertarla según su fecha de registro, con costo O(k).
- **Orden de los IDs.** Aunque el menú y el CSV exigen que el ID sea un entero positivo, internamente `Solicitud` lo normaliza como texto (`str(id).strip()`) y el árbol rojinegro lo usa como clave de texto. Por eso `listar_por_id` ordena lexicográficamente (`"10"` antes que `"2"`); con las claves 2, 10, 1 y 9 el listado entrega `['1', '10', '2', '9']`. Se decidió mantener este comportamiento por coherencia con la clave del árbol y porque no afecta la unicidad ni la búsqueda; si en el futuro se requiere orden numérico, bastará con usar IDs con relleno de ceros o cambiar la clave del árbol a `int`.
- **Historial sin límite.** La pila crece con cada cambio de estado (ver sección 6). En una ejecución de larga duración convendría acotar su tamaño o vaciarla periódicamente.

## 9. Declaración de uso de inteligencia artificial

Todo uso de IA que contribuyó al diseño, escritura, depuración o documentación se declara aquí con la herramienta utilizada, el propósito y los aportes revisados, modificados o descartados, tal como exige el enunciado (sección 5). Los integrantes verificaron la corrección de las sugerencias; una respuesta de IA no demuestra que el programa sea correcto.

### 9.1 Samuel — árbol rojinegro

**Herramienta 1: Claude (Anthropic).**

| Propósito | Aporte de la IA | Qué se hizo con él |
|---|---|---|
| Planeación del proyecto | Estructura del repositorio, contrato de interfaces entre módulos, lista de funciones de Python prohibidas por el enunciado y plan por días | Revisado y adoptado |
| Esqueleto del repositorio | Archivos con firmas, docstrings y `NotImplementedError`, sin lógica | Revisado y adoptado |
| Aclarar conceptos del árbol | Las 5 propiedades, diferencia entre rotación y recoloreo, casos de inserción y representación del `nil` | Usado para estudiar; no entregó código |
| Revisión de mi código de `arbol_rn.py` | Señaló el `return` faltante en `inorden`, que `buscar` quedara recursivo, el `return` silencioso en las rotaciones y el chequeo de `padre` en `verificar_propiedades` | Modificado por mí según las observaciones |
| Depuración de `verificar_propiedades` | Cambio de la lista `visitados` por un tope de nodos igual a `_tamano` (O(n²) → O(n)) | Revisado y adoptado |
| Casos de prueba del árbol | Propuso pruebas adicionales: inserción descendente y mezclada, ciclo, raíz roja, color inválido, dos rojos seguidos, negros por camino y espejos del lado derecho | Revisado y adoptado |
| Revisión de mis respuestas para el informe | Señaló imprecisiones de redacción (definición de la altura negra, justificación de que el árbol está completo hasta el nivel b, uso de la propiedad 2, afirmaciones demasiado absolutas) y ordenó mi texto en las secciones 3.4, 4.1, 5.1, 6 y 7.2 | Revisado y adoptado; el análisis y las demostraciones los escribí yo |
| Reorganización de la documentación | Integración de `Informe.md` y `Uso_IA.md` en un solo documento ordenado según el enunciado | Revisado y adoptado |

**Descartado o modificado:** se descartó hacer `inorden` recursivo y usar la `Pila` del equipo (se mantuvo una lista auxiliar, declarada en el anexo). Claude sugirió lanzar `ValueError` en las rotaciones inválidas y se usó `RuntimeError`.

**Herramienta 2: GitHub Copilot.**

| Propósito | Aporte de la IA | Qué se hizo con él |
|---|---|---|
| Autocompletado y sugerencias de código en `src/arbol_rn.py` | Sugerencias de estructura repetitiva de punteros en rotaciones y en el bucle de `buscar` | Revisado y adoptado en parte; la lógica de las rotaciones, el rebalanceo y la verificación de propiedades los escribí y ajusté yo |
| Sugerencias en `test/test_arbol_rn.py` | Ideas de nombres y estructura de algunos casos de prueba | Revisado y adaptado a los casos propios; los asserts y la verificación de propiedades los escribí y validé yo |

La escritura de `src/arbol_rn.py` y la validación final con las 26 pruebas del árbol las realizó y verificó Samuel.

### 9.2 Valentina — lista doblemente enlazada

**Herramienta:** Claude (Anthropic), usado de manera puntual como herramienta de consulta y apoyo durante el desarrollo.

**Propósito y aportes:**

| Propósito | Aporte de la IA | Qué se hizo con él |
|---|---|---|
| Revisar casos borde en `src/lista_doble.py` | Lista de casos a considerar: lista vacía, un solo elemento, quitar cabeza/cola/medio, nodo ajeno o ya quitado | **Adoptado:** se agregaron pruebas para esos casos y se reforzó la validación `nodo.lista is not self` en `quitar_nodo` |
| Sugerir casos de prueba para `test/test_lista_doble.py` | Ideas para pruebas de FIFO y de eliminación en posiciones extremas | **Adoptado parcialmente:** se incorporaron los casos de FIFO, cabeza, cola, medio y único; se descartaron sugerencias que implicaban simular la lista con `list` de Python |
| Verificar redacción de la descripción y la tabla de complejidad | Observaciones de claridad sobre la sección 3.5 y 5.2 | **Adoptado:** se ajustó la redacción y se explicitó por qué `quitar_nodo` es O(1) |
| Depurar errores en las pruebas y recordar comandos de Git | Apoyo para corregir enlaces en `quitar_nodo` y para manejar ramas/commits | **Adoptado:** se usó como guía para el flujo de Git; la corrección de punteros se hizo y verificó manualmente |

**Descartado:** sugerencias que implicaban usar `list` de Python como lista interna o recorrer la lista para quitar un nodo (contradicen la regla de implementación manual y la complejidad O(1) de `quitar_nodo`).

La lógica, las pruebas y la validación final ejecutando las 7 pruebas unitarias de `test/test_lista_doble.py` (todas aprobadas) fueron realizadas y verificadas de forma independiente.

### 9.3 Scarllys — modelo, estados, errores, pila, gestor y pruebas del gestor

**Herramienta:** Claude (Anthropic), usado como apoyo de consulta, revisión y generación de propuestas.

**Propósito y aportes:**

- **Revisión de código propio.** Escribí `solicitud.py`, `pila.py`, `gestor.py` y `errores.py`, y los revisé con Claude. Me señaló:
  - el uso de errores genéricos (`ValueError`/`KeyError`) en lugar de excepciones propias por caso,
  - un `deshacer` innecesariamente complejo por apilar eventos de creación (`CREACION`),
  - validación duplicada en `cancelar` (repetía lo que ya hace `Solicitud.cambiar_estado`),
  - falta de normalización de IDs en el gestor,
  - la conveniencia de declarar `nodo_lista = None` en `Solicitud.__init__`.

  **Adopté estos cambios:** reescribí `gestor.py` para usar `IdDuplicadoError`, `SolicitudNoExisteError` y `NoHayPendientesError`; eliminé el apilado de eventos `CREACION` y simplifiqué `deshacer` a un solo desapilado con búsqueda en el árbol; reduje `cancelar` a delegar en `cambiar_estado`; agregué `_normalizar_id` y su uso en `registrar`, `consultar` y `cambiar_estado`; y añadí `self.nodo_lista = None` al constructor de `Solicitud`.

- **Sugerencias de diseño.** Claude propuso:
  - centralizar las excepciones en `src/errores.py` con una jerarquía común (`SolicitudError`),
  - un método `restaurar_estado` en `Solicitud` para deshacer sin validar transiciones,
  - la función `a_estado` para convertir texto (CSV/menú) a `Estado`.

  Las adopté.

- **Casos de prueba.** Claude sugirió ideas de casos para `test/test_gestor.py` y `test/test_pila.py`, que revisé, ajusté y ejecuté.

La implementación, la adaptación a los módulos de mis compañeros y la validación final con las pruebas unitarias aprobadas (`OK`) fueron realizadas y verificadas de forma independiente.

### 9.4 Juan — menú, CSV, pruebas, README e integración

**Herramienta:** Claude (Anthropic), usado como apoyo de consulta, revisión y generación de propuestas.

**Propósito y aportes:**

| Propósito | Aporte de la IA | Qué se hizo con él |
|---|---|---|
| Diseño del menú y validación de entradas | Sugerencias para estructurar el bucle del menú y las funciones de lectura de ID, texto y estado para que una entrada inválida no cerrara el programa | **Adoptado:** se implementaron `_leer_entero_positivo`, `_leer_texto` y `_elegir_estado` con reintento y opción `cancelar`; se ajustó la redacción de los mensajes |
| Formato CSV y manejo de errores en la carga | Idea de encabezado obligatorio, política de carga parcial y reporte de errores con número de línea | **Adoptado:** se implementó `_parsear_fila`, `cargar_csv` y `guardar_csv` con `utf-8-sig` y separador coma; los mensajes de error y los casos cubiertos se ajustaron según el formato del equipo |
| Pruebas de integración CSV | Propuesta de casos: archivo válido, solo encabezado, archivo vacío, inexistente, encabezado inválido, errores mixtos con duplicados y verificación del contrato del encabezado | **Adoptado y ajustado:** se implementaron las 9 pruebas de `test/test_csv_io.py`; se descartaron casos que requerían dependencias externas o archivos fuera de `data/` |
| Diseño del guardado y roundtrip | Sugerencias sobre cómo serializar `fecha_registro` en ISO y `estado` como texto para que al recargar se mantuvieran los datos | **Adoptado:** `guardar_csv` usa `isoformat(timespec="seconds")` y `estado.value`; se verificó con `test_guardar_y_recargar_roundtrip` |
| Estructura del README y del informe | Plantilla de índice según el enunciado y recordatorio de la declaración de uso de IA | **Adoptado:** se usó como guía para `README.md` y para organizar `docs/Informe.md` |
| Revisión de la integración entre módulos | Señaló nombres de métodos de `ListaDoble`/`ArbolRN` que no coincidían con las llamadas del gestor y posibles errores de importación | **Adoptado:** se corrigieron imports y llamadas hasta que la suite completa pasó (76 pruebas) |

**Descartado:** sugerencias de usar librerías externas para validar el CSV o para formatear fechas (se usó `csv` y `datetime` de la biblioteca estándar, permitidas por el enunciado); también se descartó validar el CSV con expresiones regulares, porque las reglas son simples y se validan campo a campo en `_parsear_fila`.

La implementación de `main.py`, `csv_io.py`, los archivos de `data/`, el `README.md`, las 9 pruebas de integración y la coordinación del informe fueron realizadas y verificadas por mí.

### 9.5 Anexo: herramientas auxiliares declaradas

El enunciado permite herramientas auxiliares que no reemplacen las estructuras ni los algoritmos evaluados, y exige declararlas.

| Elemento | Dónde se usa | Por qué no sustituye una estructura evaluada |
|---|---|---|
| `dict` y `set` | `TRANSICIONES` en `solicitud.py`; contadores y lista por estado en `gestor.py`; formato del resumen | Tablas pequeñas de tamaño fijo (4 estados). La búsqueda por ID, el orden y las colas no dependen de ellos |
| `list` como pila auxiliar | `inorden` y `verificar_propiedades` en `arbol_rn.py` | Recorrido auxiliar interno del árbol propio; la pila de historial del sistema es la clase `Pila`, con nodos enlazados |
| `list` para acumular resultados | Valores de `inorden`, `listar_por_estado`, errores de `cargar_csv` | Solo recolectan datos ya obtenidos; no ordenan ni buscan |
| Generador (`yield`) | `ListaDoble.recorrer` | Recorre los nodos de la lista propia |
| `csv`, `datetime`, `enum`, `math`, `pathlib`, `tempfile` | Entrada/salida, fechas, estados y pruebas | Bibliotecas permitidas para entrada/salida, fechas y pruebas |
| `unittest` | Carpeta `test/` | Biblioteca de pruebas |
| `coverage` | Solo para medir cobertura (no se necesita para ejecutar el programa) | Herramienta de medición |

No se usaron funciones de ordenamiento (`sorted`, `sort`), búsqueda ni indexación (`bisect`, `heapq`), ni colecciones que oculten una pila, cola, lista enlazada o árbol (`deque`, `queue`).
