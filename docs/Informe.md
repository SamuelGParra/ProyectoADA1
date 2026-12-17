### Lista doblemente enlazada

Cada nodo guarda su dato y referencias al anterior y al siguiente. La lista
mantiene cabeza, cola y tamaño. Se usa como cola FIFO y como lista de
solicitudes por estado (una por cada uno de los 4 estados).

| Operación        | Costo | Motivo                                  |
|------------------|-------|-----------------------------------------|
| `agregar_final`  | O(1)  | Se tiene referencia a la cola           |
| `quitar_primero` | O(1)  | Se tiene referencia a la cabeza         |
| `quitar_nodo`    | O(1)  | El nodo conoce a sus vecinos            |
| `recorrer`       | O(n)  | Visita cada elemento una vez            |
| `tamano`         | O(1)  | Se mantiene un contador                 |

El espacio usado es O(n). Cada nodo recuerda a qué lista pertenece, para
rechazar la eliminación de un nodo ajeno o ya quitado.

# Modelo, estados, errores, pila y gestor de solicitudes

**Responsable:** Scarllys

## 1. Clase `Solicitud` y máquina de estados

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

## 2. Jerarquía de errores (`errores.py`)

Las excepciones del dominio se centralizaron en `src/errores.py` bajo una clase base común `SolicitudError`. Esto evita clases duplicadas entre módulos (y los imports circulares que provocaría) y permite que la interfaz capture cualquier error de dominio con un solo `except`. Cada situación tiene su propio error:

| Error | Cuándo se lanza |
|---|---|
| `EstadoInvalidoError` | Estado desconocido al convertir un texto |
| `TransicionNoPermitidaError` | Cambio no válido según el flujo (por ejemplo, PENDIENTE a RESUELTA) |
| `SolicitudCerradaError` | Operación sobre una solicitud resuelta o cancelada |
| `IdDuplicadoError` | Registrar un ID que ya existe |
| `SolicitudNoExisteError` | Consultar, cambiar o cancelar un ID inexistente |
| `NoHayPendientesError` | Pedir la siguiente solicitud sin pendientes |

## 3. Pila de historial (`pila.py`)

Se implementó manualmente una pila LIFO con nodos enlazados (sin usar `list.append` ni `list.pop`), con las operaciones `apilar`, `desapilar`, `esta_vacia` y `tamano`, todas O(1). Desapilar sobre una pila vacía lanza `IndexError`.

**Justificación.** Deshacer exige revertir primero el cambio más reciente, que es exactamente el comportamiento LIFO. Una cola (FIFO) revertiría el cambio más antiguo, lo cual sería incorrecto, y una lista enlazada o un árbol permitirían acceso arbitrario que aquí no se necesita. Una pila con nodos enlazados no tiene capacidad fija ni requiere redimensionar, y cada operación toca solo la cima.

## 4. Gestor de solicitudes (`gestor.py`)

`GestorSolicitudes` coordina tres estructuras:

- **Árbol rojinegro** para indexar las solicitudes por ID (clave = ID normalizado).
- **Cuatro listas doblemente enlazadas**, una por estado.
- **Pila de historial** con los cambios de estado.

Además mantiene contadores incrementales por estado.

**Justificación de las estructuras.**

- **Árbol rojinegro:** garantiza búsqueda e inserción en O(log n) incluso en el peor caso, porque su altura es a lo sumo 2·log₂(n+1). Un árbol binario de búsqueda simple podría degenerar a O(n) si los IDs llegan ordenados. Además, su recorrido inorden entrega las solicitudes ordenadas por ID sin ordenar aparte. No se implementó borrado porque ningún requerimiento elimina solicitudes: cancelar es un cambio de estado.
- **Lista doblemente enlazada por estado:** permite sacar un nodo de cualquier posición en O(1) (con `ant` y `sig`) y agregar al final en O(1). Con una lista simple, sacar un nodo del medio costaría O(n). Las listas por estado hacen que listar por estado y elegir la siguiente pendiente no requieran recorrer todas las solicitudes.
- **Contadores incrementales:** el resumen se responde en O(1) sin recorrer nada.

**Funcionamiento.** Al registrar, se normaliza el ID y se inserta en el árbol; si la clave ya existe, el propio árbol lo detecta y se lanza `IdDuplicadoError` (no hace falta un conjunto aparte). Luego se agrega la solicitud al final de la lista de su estado y se guarda en ella una referencia a su nodo (`nodo_lista`), lo que permite moverla entre listas en O(1) sin búsquedas adicionales. La normalización convierte cualquier entrada (incluso enteros o texto con espacios) a texto sin espacios extremos antes de buscar o insertar, evitando errores de tipo en las comparaciones del árbol.

En cada cambio de estado, primero se valida con `Solicitud.cambiar_estado`; si falla, no se modifica ninguna estructura. Si es válido, se mueve el nodo de la lista vieja a la nueva, se actualizan los contadores y se apila el evento en el historial.

La política de atención es **FIFO (orden de llegada)**: `siguiente_pendiente` extrae la cabeza de la lista de pendientes y la pasa a EN_ATENCION. `resumen` lee directamente los contadores. `deshacer` desapila el último cambio, busca la solicitud en el árbol y revierte su estado, su lista y los contadores; devuelve `False` si no hay nada que deshacer. Registrar una solicitud no se apila, porque no es un cambio de estado reversible.

## 5. Análisis de complejidad temporal

Sea **n** el número de solicitudes registradas y **k** el número de solicitudes en un estado dado.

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

## 6. Uso de memoria

El espacio total es O(n). Cada solicitud ocupa un nodo en el árbol rojinegro (clave, valor, color y tres referencias: izquierdo, derecho y padre) y un nodo en la lista doblemente enlazada de su estado (dato y dos referencias), además de la referencia `nodo_lista` guardada en la propia solicitud. La pila de historial ocupa O(c) adicional, donde c es el número de cambios de estado realizados; crece con cada cambio y no se recorta, lo cual es aceptable para una ejecución en memoria pero sería una limitación en un servicio de larga duración. Los contadores y las referencias a las cuatro listas ocupan espacio constante O(1).

## 7. Pruebas

Se implementaron pruebas unitarias en `[test/]test_gestor.py` (22 pruebas) y `[test/]test_pila.py` (12 pruebas), que cubren:

- **Casos normales:** registrar y consultar, flujo completo de transiciones, cancelación, FIFO en `siguiente_pendiente`, listados y resumen.
- **Casos límite:** pila vacía, un solo elemento, gestor sin solicitudes, deshacer repetido hasta vaciar el historial, muchas solicitudes registradas en distintos órdenes (verificando las propiedades del árbol).
- **Casos de error:** transición inválida, solicitud cerrada (resuelta y cancelada), ID inexistente, ID duplicado, estado desconocido, ausencia de pendientes y normalización de IDs con espacios o de tipo entero.

Tras cada operación, las pruebas comprueban que los contadores, las listas y el árbol coinciden entre sí. La ejecución conjunta del proyecto arrojó **67 pruebas aprobadas en 0.035 s (OK)**.

## 8. Limitaciones

- **`deshacer` y el orden de llegada.** Al deshacer un cambio, la solicitud se reinserta al final de la lista del estado anterior. Si se deshace un `siguiente_pendiente`, la solicitud vuelve a PENDIENTE pero pierde su turno original. Corregirlo exigiría reinsertarla según su fecha de registro, con costo O(k). [Eliminar o ajustar este punto si el equipo lo corrigió.]
- **Orden de los IDs.** Como el ID es texto, `listar_por_id` los ordena alfabéticamente (`"10"` antes que `"2"`), salvo que se usen IDs con relleno de ceros. [Ajustar según la decisión del equipo.]
- **Historial sin límite.** La pila crece con cada cambio de estado (ver sección 6).