# Informe Final — Sistema de Gestión de Solicitudes de Soporte Técnico Universitario

**Universidad del Valle — Sede Tuluá**
**Facultad de Ingeniería — Análisis y Diseño de Algoritmos I**
**Profesor:** Mauricio López Benítez
**Período:** Agosto – Diciembre de 2026
**Fecha de entrega:** `[Completar, máximo martes 22 de diciembre de 2026]`

**Integrantes y responsabilidades:**
- **Juan** (`[Juan Sebastian Navarrete Rada]`): Menú de consola (`main.py`), lectura/escritura CSV (`src/csv_io.py`), datos de prueba (`data/`), `test/test_csv_io.py`, `README.md` y coordinación del informe.
- **Samuel** (`[Nombre completo]`): Árbol rojinegro (`src/arbol_rn.py`, `test/test_arbol_rn.py`).
- **Valentina** (`[Nombre completo]`): Lista doblemente enlazada (`src/lista_doble.py`, `test/test_lista_doble.py`).
- **Scarllys** (`[Nombre completo]`): Modelo `Solicitud`, `Estado`, errores de negocio, `Pila` enlazada y orquestador `GestorSolicitudes` (`src/solicitud.py`, `src/estado.py`, `src/errores.py`, `src/pila.py`, `src/gestor.py`, `test/test_pila.py`, `test/test_gestor.py`).

---

## 1. Descripción del problema y requerimientos implementados

Una universidad requiere administrar las solicitudes de soporte técnico recibidas de estudiantes, profesores y funcionarios, relacionadas con fallas de equipos, conectividad, acceso a plataformas institucionales e instalación/configuración de software, desde su registro hasta su cierre. Cada solicitud incluye como mínimo identificador único, fecha y hora de registro, solicitante, tipo de requerimiento, descripción breve y estado (`PENDIENTE`, `EN_ATENCION`, `RESUELTA` o `CANCELADA`).

La solución se implementó en **Python 3.13.7** con interfaz de consola continua y persistencia opcional en archivos CSV.

| ID | Requerimiento / alcance | Opción de menú | Módulo y estructura principal |
| :--- | :--- | :--- | :--- |
| RF-01 | Registrar solicitud con ID único y atributos mínimos | `1. Registrar solicitud` | `GestorSolicitudes.registrar` + `ArbolRN` + `ListaDoble` |
| RF-02 | Consultar solicitud por ID | `2. Consultar solicitud por ID` | `GestorSolicitudes.consultar` + `ArbolRN.buscar` |
| RF-03 | Cambiar estado respetando transiciones válidas | `3. Cambiar estado de solicitud` | `Solicitud.cambiar_estado` + `Estado` + `ListaDoble` + `Pila` |
| RF-04 | Cancelar solicitud no resuelta | `4. Cancelar solicitud` | `GestorSolicitudes.cancelar` (delega en `cambiar_estado`) |
| RF-05 | Seleccionar siguiente solicitud pendiente (política FIFO) | `5. Atender siguiente solicitud pendiente (FIFO)` | `GestorSolicitudes.siguiente_pendiente` + `ListaDoble` (`PENDIENTE`) |
| RF-06 | Consultar y listar solicitudes por estado | `6. Listar solicitudes por estado` | `GestorSolicitudes.listar_por_estado` + `ListaDoble.recorrer` |
| RF-07 | Listar solicitudes ordenadas por ID | `7. Listar solicitudes ordenadas por ID` | `GestorSolicitudes.listar_por_id` + `ArbolRN.inorden` |
| RF-08 | Mostrar resumen (total y cantidad por estado) | `8. Ver resumen` | `GestorSolicitudes.resumen` (contadores incrementales) |
| RF-09 | Deshacer último cambio de estado *(valor agregado)* | `9. Deshacer último cambio de estado` | `GestorSolicitudes.deshacer` + `Pila` |
| RF-10 | Cargar y guardar archivos CSV *(persistencia opcional)* | `10` y `11` | `src/csv_io.py` (`cargar_csv`, `guardar_csv`) |
| RF-11 | Ejecución continua y manejo controlado de errores | Bucle de `main.py` + `0. Salir` | `main.py` + `src/errores.py` |

---

## 2. Análisis de requerimientos, justificación de estructuras y alternativas descartadas

Para atender simultáneamente búsqueda rápida por ID único, listado ordenado por ID, atención FIFO por orden de llegada, listado filtrado por estado, cancelación sin búsquedas lineales, resumen inmediato y reversión del último cambio, se combinaron tres estructuras implementadas manualmente (`ArbolRN`, cuatro `ListaDoble` y `Pila`) junto con contadores incrementales.

### Estructuras descartadas (estudiadas en el curso)

- **Arreglo / cola sobre arreglo (Tema 07):** exige capacidad fija (o redimensionamientos costosos) y, si se cancela una solicitud que no está en la cabeza, eliminarla del medio cuesta O(n) por desplazamientos (o requiere borrado perezoso). Con `ListaDoble`, quitar cualquier nodo con referencia directa cuesta O(1).
- **Lista enlazada simple (Tema 07):** no permite eliminar un nodo arbitrario en O(1) sin conocer al predecesor; buscar el nodo previo costaría O(n).
- **Árbol binario de búsqueda sin balanceo — ABB (Tema 08):** aunque permite recorridos ordenados, puede degenerar en una lista de altura O(n) si los identificadores llegan ordenados de forma ascendente o descendente.
- **Tabla de direccionamiento directo (Tema 08):** inviable en memoria cuando el universo de IDs enteros posibles es grande frente a las solicitudes efectivamente almacenadas.
- **Tabla hash con encadenamiento (Tema 08):** ofrece búsqueda promedio O(1 + α), pero no mantiene orden total sobre las claves (listar por ID exigiría además implementar un ordenamiento como *Merge-Sort* en O(n log n)) y en el peor caso con colisiones degrada a O(n).
- **Cola de prioridad (mencionada en anotaciones de Tema 07):** no aplica porque la política definida por el equipo es orden de llegada (FIFO), no prioridad por categoría o urgencia.

---

## 3. Diseño e implementación de módulos y relación con el material del curso

### 3.1 Árbol rojinegro (`src/arbol_rn.py`)

**Responsable:** Samuel

`[PENDIENTE: Samuel — completar con sus palabras la descripción de NodoRN, inserción, casos de recoloreo y rotaciones (tío rojo, tío negro en triángulo y línea), búsqueda y recorrido inorden.]`

**Alineación con el curso y adaptaciones justificadas:**
Las diapositivas de `Tema 08` cubren árboles binarios de búsqueda (ABB), incluyendo búsqueda iterativa (`ITERATIVE-TREE-SEARCH`), inserción (`TREE-INSERT`) y recorrido `INORDER-TREE-WALK` recursivo, pero **no incluyen árboles rojinegros**. Las reglas de balanceo (propiedades rojo-negro, colores `ROJO`/`NEGRO`, rotaciones izquierda/derecha y recoloreo) se implementaron según la literatura estándar (p. ej., Cormen et al. / CLRS), permitidas por el enunciado del curso. Adicionalmente:
- **Claves estrictamente únicas:** a diferencia del ABB de `Tema 08` (que usa `<=` y admite repetidos), `insertar` rechaza claves duplicadas devolviendo `False` para garantizar unicidad de IDs.
- **Representación de nulos:** se usa `None` de Python en lugar de un nodo centinela `T.nil`.
- **Recorrido `inorden()` iterativo:** en lugar de la versión recursiva de `Tema 08`, se usa una pila local auxiliar (`list`) para evitar desbordar el límite de recursión de Python en árboles grandes.
- **Sin borrado ni operaciones `Minimum`/`Maximum`/`Successor`/`Predecessor`:** ningún requerimiento elimina solicitudes (cancelar es un cambio de estado) ni solicita sucesores/mínimos.
- **Verificación de invariantes (`verificar_propiedades`):** comprueba las 5 propiedades rojo-negro, enlaces padre-hijo, ausencia de ciclos (usando tope `_tamano`) y orden ABB mediante rangos `(minimo, maximo)` en O(n), idea relacionada con el ejercicio 5 del taller de tablas y árboles.

### 3.2 Lista doblemente enlazada (`src/lista_doble.py`)

**Responsable:** Valentina

Cada nodo guarda su dato y referencias al anterior y al siguiente. La lista mantiene cabeza, cola y tamaño. Se usa como cola FIFO y como lista de solicitudes por estado (una por cada uno de los 4 estados).

| Operación        | Costo | Motivo                                  |
|------------------|-------|-----------------------------------------|
| `agregar_final`  | O(1)  | Se tiene referencia a la cola           |
| `quitar_primero` | O(1)  | Se tiene referencia a la cabeza         |
| `quitar_nodo`    | O(1)  | El nodo conoce a sus vecinos            |
| `recorrer`       | O(n)  | Visita cada elemento una vez            |
| `tamano`         | O(1)  | Se mantiene un contador                 |

El espacio usado es O(n). Cada nodo recuerda a qué lista pertenece, para rechazar la eliminación de un nodo ajeno o ya quitado.

**Alineación con el curso y adaptaciones justificadas:**
La operación `quitar_nodo` sigue exactamente la lógica de `List-Delete(L, x)` de `Tema 07`, extendida para mantener la referencia `_cola`. Mientras que `List-Insert(L, x)` en `Tema 07` y el taller de repaso inserta en la **cabeza**, `agregar_final` inserta en la **cola** para que la misma estructura funcione como cola FIFO (`ENQUEUE` al final, `DEQUEUE` = `quitar_primero` al inicio) sin capacidad fija ni nodo centinela. Además:
- Mantiene `_tamano` para consultar la cantidad en O(1) (análogo a la nota de `size()` en `Tema 07`).
- Agrega el atributo `nodo.lista` como guarda de integridad (evita corromper contadores si se intenta quitar un nodo ajeno o ya eliminado).
- No implementa `List-Search(L, k)` ni `front()`/`peek()`, ya que las búsquedas por ID van por `ArbolRN` y `siguiente_pendiente()` extrae el elemento directamente.
- `recorrer()` se implementa como generador (`yield`) guardando `siguiente = actual.sig` antes de entregar el elemento, permitiendo eliminar nodos de forma segura durante la iteración.

### 3.3 Modelo, estados, errores, pila y gestor de solicitudes

**Responsable:** Scarllys

#### 3.3.1 Clase `Solicitud` y máquina de estados (`src/solicitud.py`, `src/estado.py`)

La clase `Solicitud` representa una solicitud individual con los atributos mínimos requeridos: identificador único, fecha y hora de registro, solicitante, tipo, descripción y estado. La fecha es opcional en el constructor para permitir inyectar fechas en pruebas o cargar solicitudes desde un CSV. El identificador se normaliza (`str(id).strip()`) y no puede quedar vacío.

El ciclo de vida se modela con una máquina de estados cuyas transiciones válidas se almacenan como datos en un diccionario `TRANSICIONES`:

| Estado actual | Transiciones permitidas |
|---|---|
| `PENDIENTE` | `EN_ATENCION`, `CANCELADA` |
| `EN_ATENCION` | `RESUELTA`, `CANCELADA` |
| `RESUELTA` | ninguna (estado terminal) |
| `CANCELADA` | ninguna (estado terminal) |

Usar un diccionario en lugar de cadenas de `if/else` permite consultar la validez de una transición en O(1) y modificar las reglas editando una sola línea. Los estados se definen con un `Enum` (`Estado`) para evitar errores de digitación, y la función `a_estado` convierte textos (por ejemplo, leídos de un CSV) a `Estado`, lanzando un error propio si el valor no existe.

El método `cambiar_estado` valida primero si la solicitud está cerrada y luego si la transición existe; devuelve la tupla `(anterior, nuevo)` para que el gestor actualice listas, contadores y pila. El método `restaurar_estado` permite al gestor revertir cambios durante `deshacer` sin validar la máquina de estados, ya que revertir va "hacia atrás" (por ejemplo, de `EN_ATENCION` a `PENDIENTE`), un movimiento que no es una transición válida del flujo normal.

#### 3.3.2 Jerarquía de errores (`src/errores.py`)

Las excepciones del dominio se centralizaron en `src/errores.py` bajo una clase base común `SolicitudError`. Esto evita clases duplicadas entre módulos (y los imports circulares que provocaría) y permite que la interfaz capture cualquier error de dominio con un solo `except`. Cada situación tiene su propio error:

| Error | Cuándo se lanza |
|---|---|
| `EstadoInvalidoError` | Estado desconocido al convertir un texto |
| `TransicionNoPermitidaError` | Cambio no válido según el flujo (por ejemplo, `PENDIENTE` a `RESUELTA`) |
| `SolicitudCerradaError` | Operación sobre una solicitud resuelta o cancelada |
| `IdDuplicadoError` | Registrar un ID que ya existe |
| `SolicitudNoExisteError` | Consultar, cambiar o cancelar un ID inexistente |
| `NoHayPendientesError` | Pedir la siguiente solicitud sin pendientes |

#### 3.3.3 Pila de historial (`src/pila.py`)

Se implementó manualmente una pila LIFO con nodos enlazados (sin usar `list.append` ni `list.pop`), con las operaciones `apilar`, `desapilar`, `esta_vacia` y `tamano`, todas O(1). Desapilar sobre una pila vacía lanza `IndexError`.

**Justificación y relación con `Tema 07`.** Las diapositivas presentan `PUSH`, `POP`, `STACK-EMPTY` y el caso clásico de *Undo Stack* para deshacer acciones. Mientras el curso ilustra la pila sobre un **arreglo** con índice `TOPE` (con límite fijo y riesgo de *overflow*), aquí se usaron nodos enlazados (`NodoPila`) para crecer dinámicamente sin redimensionar. Deshacer exige revertir primero el cambio más reciente (LIFO), por lo que una cola (FIFO) sería incorrecta. No se implementó `peek()`/`top()` ni pila de *Redo* al no ser requeridos por `GestorSolicitudes`.

#### 3.3.4 Gestor de solicitudes (`src/gestor.py`)

`GestorSolicitudes` coordina el árbol rojinegro (índice por ID normalizado), las cuatro listas doblemente enlazadas (una por estado), los contadores incrementales por estado y la pila de historial.

**Funcionamiento.** Al registrar, se normaliza el ID y se inserta en el árbol; si la clave ya existe, el propio árbol lo detecta y se lanza `IdDuplicadoError` (no hace falta un conjunto aparte). Luego se agrega la solicitud al final de la lista de su estado y se guarda en ella una referencia a su nodo (`nodo_lista`), lo que permite moverla entre listas en O(1) sin búsquedas adicionales. La normalización convierte cualquier entrada (incluso enteros o texto con espacios) a texto sin espacios extremos antes de buscar o insertar, evitando errores de tipo en las comparaciones del árbol.

En cada cambio de estado, primero se valida con `Solicitud.cambiar_estado`; si falla, no se modifica ninguna estructura. Si es válido, se mueve el nodo de la lista vieja a la nueva, se actualizan los contadores y se apila el evento en el historial.

La política de atención es **FIFO (orden de llegada)**: `siguiente_pendiente` extrae la cabeza de la lista de pendientes y la pasa a `EN_ATENCION`. `resumen` lee directamente los contadores. `deshacer` desapila el último cambio, busca la solicitud en el árbol y revierte su estado, su lista y los contadores; devuelve `False` si no hay nada que deshacer. Registrar una solicitud no se apila, porque no es un cambio de estado reversible.

### 3.4 Interfaz de consola y persistencia CSV (`main.py`, `src/csv_io.py`)

**Responsable:** Juan

- **Menú de consola (`main.py`):** bucle continuo con opciones `0` a `11`. Valida textos no vacíos, IDs enteros positivos (permitiendo `cancelar` o entrada vacía para regresar), selección numérica de estados y confirmación (`S/N`) si el usuario intenta salir con cambios sin guardar. Captura excepciones de `src/errores.py`, errores de E/S (`ValueError`, `RuntimeError`, `OSError`) e interrupciones (`KeyboardInterrupt`, `EOFError`).
- **Formato CSV (`src/csv_io.py`):** codificación UTF-8 (`utf-8-sig` al leer para tolerar BOM), separador coma `,` (comillas dobles RFC 4180 para descripciones con comas) y encabezado obligatorio:
  `id,fecha_hora,solicitante,tipo,descripcion,estado`
  - `id`: entero positivo único.
  - `fecha_hora`: ISO-8601 (`YYYY-MM-DDTHH:MM:SS`), validado con `datetime.fromisoformat`.
  - `solicitante`, `tipo`, `descripcion`: texto no vacío.
  - `estado`: convertido con `a_estado()` contra `Enum Estado`.
- **Política de errores (carga parcial):** si el archivo no existe, está vacío, no está en UTF-8 o su encabezado no coincide, `cargar_csv` retorna `(0, [mensaje])` sin alterar el gestor. Durante la lectura se omiten líneas en blanco y cada fila mal formada o duplicada se descarta reportando número de línea y motivo; las filas válidas sí se registran. Cada `Solicitud` se construye con su estado original, de modo que cargar un CSV no llena la pila de `deshacer`.
- **Guardado (`guardar_csv`):** escribe el encabezado y todas las solicitudes entregadas por `gestor.listar_por_id()`, devolviendo la cantidad escrita.

---

## 4. Herramientas, bibliotecas y recursos de Python utilizados

En cumplimiento de las reglas del curso, ninguna estructura central ni algoritmo de búsqueda, ordenamiento o indexación se delega a bibliotecas externas ni a colecciones integradas (`sorted`, `list.sort`, `bisect`, `collections.deque` o `queue` no se usan en `src/`).

| Categoría | Herramienta / recurso | Módulo(s) donde se usa | Propósito |
| :--- | :--- | :--- | :--- |
| Biblioteca estándar (E/S) | `csv` (`reader`, `writer`) | `src/csv_io.py` | Lectura y escritura RFC 4180 de filas CSV |
| Biblioteca estándar (fechas) | `datetime` (`now`, `fromisoformat`, `isoformat`, `replace`) | `solicitud.py`, `gestor.py`, `csv_io.py`, `main.py`, `test_csv_io.py` | Sellos temporales y validación ISO-8601 |
| Biblioteca estándar (tipos) | `enum.Enum` | `src/estado.py` | Conjunto cerrado de los 4 estados válidos |
| Biblioteca estándar (pruebas) | `unittest`, `math.log2`, `tempfile`, `pathlib.Path` | `test/*.py` | Pruebas automatizadas, verificación de cota de altura y archivos temporales |
| Contenedores integrados (uso acotado) | `dict` / `set` | `solicitud.py`, `gestor.py`, `test_arbol_rn.py` | Reglas fijas de transición (4 claves), 4 listas/contadores indexados por `Estado`, formato de `resumen()`, registro de evento en `Pila` y verificación de claves únicas en pruebas. **No** indexan solicitudes por ID |
| Contenedores integrados (uso auxiliar interno) | `list` | `arbol_rn.py`, `gestor.py`, `csv_io.py`, `main.py` | Pila local auxiliar en `inorden()` y `verificar_propiedades()` para emular la recursión sin usar la pila de llamadas de Python; recolección de resultados de salida y errores |
| Características del lenguaje | `__slots__`, `yield`, `__len__`, `__repr__`, `@staticmethod`, `with open(..., encoding="utf-8-sig")`, `try/except`, anotaciones de tipo | `src/*.py`, `main.py` | Reducción de memoria en nodos, recorrido seguro, manejo de excepciones propias y lectura UTF-8 con tolerancia a BOM |

---

## 5. Análisis de complejidad temporal

Sea **n** el número de solicitudes registradas, **k** el número de solicitudes en un estado dado, **n₀** el número de solicitudes previas antes de cargar un archivo CSV y **m** el número de filas de datos del archivo CSV (asumiendo cadenas de longitud acotada en comparaciones y validaciones).

| Operación | Conteo / derivación paso a paso | Complejidad |
| :--- | :--- | :--- |
| `registrar(solicitud)` | Normalizar ID: $c_1$. Descender por `ArbolRN` de altura $h \le 2\log_2(n+1)$: a lo sumo $c_2 h$ comparaciones. Rebalanceo (`_arreglar_insercion`): hasta $O(h)$ recoloreos y a lo sumo 2 rotaciones de costo constante $c_3$. `ListaDoble.agregar_final` e incremento de contador: $c_4$. Total: $T(n) \le c_1 + c_2(2\log_2(n+1)) + c_3' + c_4$. | **O(log n)** |
| `consultar(id)` | Normalizar ID ($c_1$) y descender una rama de `ArbolRN` descartando un subárbol por nivel ($h \le 2\log_2(n+1)$ comparaciones). | **O(log n)** |
| `cambiar_estado(id, estado)` | Búsqueda en `ArbolRN` ($O(\log n)$) + validación en `TRANSICIONES` ($c_1$) + `quitar_nodo` ($c_2$) + `agregar_final` ($c_3$) + ajuste de 2 contadores ($c_4$) + `Pila.apilar` ($c_5$). | **O(log n)** |
| `cancelar(id)` | Delegación directa en `cambiar_estado(id, Estado.CANCELADA)`. | **O(log n)** |
| `siguiente_pendiente()` | `ListaDoble.quitar_primero` ($c_1$) + `cambiar_estado` en el objeto ($c_2$) + `agregar_final` en `EN_ATENCION` ($c_3$) + ajuste de contadores ($c_4$) + `apilar` ($c_5$), sin acceder al árbol. | **O(1)** |
| `listar_por_estado(estado)` | Recorre exactamente una vez los **k** nodos de la lista de ese estado ($c_1 k + c_2$). | **O(k)** (peor caso O(n)) |
| `listar_por_id()` | Recorrido `inorden` iterativo: cada uno de los **n** nodos se apila una vez, se desapila una vez y se agrega una vez a la lista resultado ($3 c_1 n + c_2$). | **Θ(n)** / **O(n)** |
| `resumen()` | Suma e impresión/copia de 4 contadores fijos (independiente de **n**). | **O(1)** |
| `deshacer()` | `Pila.desapilar` ($c_1$) + búsqueda en `ArbolRN` ($O(\log n)$) + `restaurar_estado` ($c_2$) + mover entre listas ($c_3$) + actualizar 2 contadores ($c_4$). | **O(log n)** |
| `cargar_csv(ruta, gestor)` | Validación de encabezado ($c_0$). Para cada una de las **m** filas: parseo/validación en $c_1$ y llamada a `registrar`, cuyo árbol tiene tamaño a lo sumo $n_0 + m$, costando $O(\log(n_0 + m))$ por fila. | **O(m log(n₀ + m))** |
| `guardar_csv(ruta, gestor)` | `listar_por_id()` ($O(n)$) + escritura secuencial de **n** filas ($c_1 n + c_0$). | **O(n)** |

---

## 6. Análisis cualitativo del uso de memoria

El espacio total en memoria de las solicitudes es **O(n)**: cada solicitud vive una sola vez como objeto `Solicitud`, referenciado simultáneamente desde un `NodoRN` (6 ranuras: `clave`, `valor`, `color`, `izq`, `der`, `padre`) y un `NodoLista` (4 ranuras: `dato`, `ant`, `sig`, `lista`), más la referencia `nodo_lista` guardada dentro de `Solicitud`. Como se señala en las desventajas de `Tema 07`, las estructuras enlazadas consumen memoria adicional en punteros y tienen menor localidad de caché que los arreglos contiguos; para mitigar la sobrecarga de Python, las tres clases de nodo (`NodoRN`, `NodoLista` y `NodoPila`) declaran `__slots__`, evitando instanciar un diccionario `__dict__` por nodo.

Adicionalmente, la pila de historial ocupa espacio **O(c)**, donde **c** es la cantidad acumulada de cambios de estado realizados en la sesión (crece sin tope ni política de recorte; aceptable para una ejecución en memoria, pero mejorable en un servicio continuo). Los contadores, la tabla `TRANSICIONES` y las referencias a las cuatro listas ocupan espacio constante **O(1)**. En `listar_por_id()`, la pila local auxiliar ocupa espacio proporcional a la altura del árbol, **O(log n)**, más la lista de salida **O(n)**.

---

## 7. Pruebas y evidencias

### 7.1 Pruebas automatizadas (`unittest`)

La ejecución completa mediante `python -m unittest discover -s test -v` aprobó **76 pruebas en 0.115 s (`OK`)**:

| Suite | Archivo | Pruebas | Cobertura principal |
| :--- | :--- | :--- | :--- |
| Árbol rojinegro | `test/test_arbol_rn.py` | 26 | Inserción, búsqueda, duplicados, rotaciones, invariantes RN, detección de ciclos y altura logarítmica |
| Lista doblemente enlazada | `test/test_lista_doble.py` | 7 | Cola FIFO, lista vacía, quitar cabeza/cola/medio/único y rechazo de nodo ajeno o ya quitado |
| Pila de historial | `test/test_pila.py` | 12 | LIFO, pila vacía (`IndexError`), `None` como dato válido, nodos enlazados sin `list` interna |
| Gestor de solicitudes | `test/test_gestor.py` | 22 | Transiciones válidas/inválidas, estados terminales, IDs duplicados/inexistentes, normalización, FIFO, contadores y deshacer |
| Integración CSV + gestor | `test/test_csv_io.py` | 9 | Carga de `solicitudes_demo.csv`, *round-trip* con comas/comillas, persistencia tras cambio de estado, `solo_encabezado.csv`, archivo de 0 bytes (`x.csv`), archivo inexistente, encabezado inválido y errores mixtos con duplicados (`solicitudes_errores.csv`) |

### 7.2 Evidencia de ejecución en consola

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 10
Ruta del CSV (ej: data/solicitudes_demo.csv): data/solicitudes_demo.csv
Solicitudes cargadas: 4

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 8

--- Resumen ---
  TOTAL: 4
  PENDIENTE: 1
  EN_ATENCION: 1
  RESUELTA: 1
  CANCELADA: 1

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 7
[ID 101] PENDIENTE | 2026-12-15T09:00:00 | Laura Gomez | CONECTIVIDAD | Sin Wi-Fi en bloque B, salon 203
[ID 102] EN_ATENCION | 2026-12-16T14:20:00 | Carlos Ruiz | FALLA_EQUIPO | Proyector no enciende en auditorio
[ID 103] RESUELTA | 2026-12-15T08:15:00 | Ana Torres | PLATAFORMA | Error de acceso al campus virtual
[ID 104] CANCELADA | 2026-12-16T10:30:00 | Mateo Diaz | SOFTWARE | Instalacion de Python en laboratorio 1

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 2
ID a consultar ('cancelar' para volver): 101
[ID 101] PENDIENTE | 2026-12-15T09:00:00 | Laura Gomez | CONECTIVIDAD | Sin Wi-Fi en bloque B, salon 203

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 6
Estado a listar:
  1. PENDIENTE
  2. EN_ATENCION
  3. RESUELTA
  4. CANCELADA
  0. Cancelar
Selecciona el número de estado: 1
[ID 101] PENDIENTE | 2026-12-15T09:00:00 | Laura Gomez | CONECTIVIDAD | Sin Wi-Fi en bloque B, salon 203

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 5
Siguiente solicitud tomada para atención (EN_ATENCION):
[ID 101] EN_ATENCION | 2026-12-15T09:00:00 | Laura Gomez | CONECTIVIDAD | Sin Wi-Fi en bloque B, salon 203

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 5
No se pudo completar la operación: No hay solicitudes pendientes.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 9
Último cambio de estado revertido.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 1
ID entero positivo ('cancelar' para volver): 200
Solicitante (nombre o código): Luis Vera
Tipos sugeridos: FALLA_EQUIPO, CONECTIVIDAD, PLATAFORMA, SOFTWARE
Tipo de requerimiento: software
Descripción breve: Instalar VS code
Solicitud 200 registrada correctamente.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 1
ID entero positivo ('cancelar' para volver): 200
Solicitante (nombre o código): Fernanda Doma
Tipos sugeridos: FALLA_EQUIPO, CONECTIVIDAD, PLATAFORMA, SOFTWARE
Tipo de requerimiento: Conectividad
Descripción breve: Falla del wifi
No se pudo completar la operación: Ya existe una solicitud con id 200.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 3
ID a actualizar ('cancelar' para volver): 200
Nuevo estado:
  1. PENDIENTE
  2. EN_ATENCION
  3. RESUELTA
  4. CANCELADA
  0. Cancelar
Selecciona el número de estado: 3
No se pudo completar la operación: Transición no permitida: PENDIENTE -> RESUELTA (solicitud 200)

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 3
ID a actualizar ('cancelar' para volver): 200
Nuevo estado:
  1. PENDIENTE
  2. EN_ATENCION
  3. RESUELTA
  4. CANCELADA
  0. Cancelar
Selecciona el número de estado: 2
Solicitud 200 actualizada a EN_ATENCION.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 3
ID a actualizar ('cancelar' para volver): 200
Nuevo estado:
  1. PENDIENTE
  2. EN_ATENCION
  3. RESUELTA
  4. CANCELADA
  0. Cancelar
Selecciona el número de estado: 3
Solicitud 200 actualizada a RESUELTA.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 4
ID a cancelar ('cancelar' para volver): 200
No se pudo completar la operación: La solicitud 200 ya está RESUELTA y no admite cambios.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: abc
Opción inválida. Elige un número del 0 al 11.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 999
Opción inválida. Elige un número del 0 al 11.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 10
Ruta del CSV (ej: data/solicitudes_demo.csv): data/solicitudes_errores.csv
Solicitudes cargadas: 1
Errores encontrados (5):
  - Línea 2: id no numérico ('abc').
  - Línea 3: fecha_hora inválida ('fecha-mala'). Usa YYYY-MM-DDTHH:MM:SS.
  - Línea 4: se esperaban 6 columnas, se encontraron 5.
  - Línea 5: estado inválido ('ABIERTA'). Valores permitidos: PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA.
  - Línea 6: id duplicado (101).

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 10
Ruta del CSV (ej: data/solicitudes_demo.csv): data/solo_encabezado.csv
Solicitudes cargadas: 0

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 0
Hay cambios sin guardar. ¿Salir de todos modos? (S/N): N

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 11
Ruta de destino CSV (ej: data/salida.csv): data/salida_prueba.csv
Se guardaron 6 solicitudes en 'data/salida_prueba.csv'.

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 0
Hasta luego.
PS C:\Users\sebas\Documents\ADA\ProyectoADA1> python main.py

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 10
Ruta del CSV (ej: data/solicitudes_demo.csv): data/salida_prueba.csv
Solicitudes cargadas: 6

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 8

--- Resumen ---
  TOTAL: 6
  PENDIENTE: 2
  EN_ATENCION: 1
  RESUELTA: 2
  CANCELADA: 1

=== Sistema de Soporte Técnico Universitario ===
1. Registrar solicitud
2. Consultar solicitud por ID
3. Cambiar estado de solicitud
4. Cancelar solicitud
5. Atender siguiente solicitud pendiente (FIFO)
6. Listar solicitudes por estado
7. Listar solicitudes ordenadas por ID
8. Ver resumen
9. Deshacer último cambio de estado
10. Cargar solicitudes desde CSV
11. Guardar solicitudes en CSV
0. Salir
Elige una opción: 0
Hay cambios sin guardar. ¿Salir de todos modos? (S/N): S
Hasta luego.
---

## 8. Limitaciones conocidas

- **`deshacer` y el orden de llegada:** al deshacer un cambio, la solicitud se reinserta al final de la lista del estado anterior. Si se deshace un `siguiente_pendiente`, la solicitud vuelve a `PENDIENTE` pero pierde su turno FIFO original. Corregirlo exigiría reinsertarla según su fecha de registro (costo O(k)).
- **Orden de los IDs:** aunque `main.py` y `src/csv_io.py` validan enteros positivos y `src/arbol_rn.py` documenta clave entera, `Solicitud` y `GestorSolicitudes` normalizan el ID a texto (`str(id).strip()`). En consecuencia, `listar_por_id` ordena lexicográficamente (`"10"` antes que `"2"`), salvo que se usen ceros a la izquierda o se cambie la normalización a `int`.
- **Historial sin límite y sin *Redo*:** la pila crece con cada cambio de estado y no incluye pila secundaria para rehacer acciones.
- **Validación del campo `tipo`:** actualmente acepta cualquier texto no vacío (con las cuatro categorías sugeridas en consola), sin restringirlo aún a un `Enum`.

---

## 9. Conclusiones

`[PENDIENTE: Equipo — redactar conclusiones propias sobre el cumplimiento de requerimientos, ventajas de combinar ArbolRN + ListaDoble + Pila, aprendizajes y posibles mejoras futuras.]`

---

## 10. Declaración de uso de IA

# Declaración de uso de Inteligencia Artificial

## Valentina: lista doblemente enlazada

Utilicé Claude (IA de Anthropic) de manera puntual como herramienta de consulta y apoyo durante el desarrollo:

- Revisar posibles casos borde en la implementación propia de `src/lista_doble.py`.
- Sugerir ideas adicionales de casos de prueba para complementar `test/test_lista_doble.py`.
- Verificar la redacción y claridad de la descripción de la estructura y la tabla de complejidad.
- Consultar dudas específicas al depurar errores en las pruebas y recordar comandos de Git.

La lógica, las pruebas y la validación final ejecutando las 7 pruebas unitarias (todas aprobadas) fueron realizadas y verificadas de forma independiente.

## Scarllys: modelo, estados, errores, pila, gestor y pruebas del gestor

**Herramienta:** Claude (Anthropic), usado como apoyo de consulta, revisión y generación de propuestas.

**Propósito y aportes:**

- **Revisión de código propio.** Escribí `solicitud.py`, `pila.py`, `gestor.py` y `errores.py`, y los revisé con Claude. Me señaló:
  - el uso de errores genéricos (`ValueError`/`KeyError`) en lugar de excepciones propias por caso,
  - un `deshacer` innecesariamente complejo por apilar eventos de creación (`CREACION`),
  - validación duplicada en `cancelar` (repetía lo que ya hace `Solicitud.cambiar_estado`),
  - falta de normalización de IDs en el gestor,
  - la conveniencia de declarar `nodo_lista = None` en `Solicitud.__init__`.

  **Adopté estos cambios**: reescribí `gestor.py` para usar `IdDuplicadoError`, `SolicitudNoExisteError` y `NoHayPendientesError`; eliminé el apilado de eventos `CREACION` y simplifiqué `deshacer` a un solo desapilado con búsqueda en el árbol; reduje `cancelar` a delegar en `cambiar_estado`; agregué `_normalizar_id` y su uso en `registrar`, `consultar` y `cambiar_estado`; y añadí `self.nodo_lista = None` al constructor de `Solicitud`.

- **Sugerencias de diseño.** Claude propuso:
  - centralizar las excepciones en `src/errores.py` con una jerarquía común (`SolicitudError`),
  - un método `restaurar_estado` en `Solicitud` para deshacer sin validar transiciones,
  - la función `a_estado` para convertir texto (CSV/menú) a `Estado`. Las adopté.
  - Sugerir ideas de casos de prueba para `test/test_gestor.py` y `test/test_pila.py`, que revisé, ajusté y ejecuté.

La implementación, la adaptación a los módulos de mis compañeros y la validación final con los 67 tests unitarios aprobados (`OK`) fueron realizadas y verificadas de forma independiente.

## Juan: integración (menú de consola, CSV, pruebas de E/S y documentación)

- **Fecha:** 2026-12-17
- **Herramienta:** Gemini (Google).
- **Propósito:** Mapear requerimientos del enunciado a opciones de menú y módulos; diseñar datos de prueba CSV; guiar paso a paso la escritura de `main.py`, `src/csv_io.py`, `test/test_csv_io.py`, `README.md` y la consolidación de `docs/Informe.md` y `docs/Uso_IA.md`; diagnosticar errores de importación, firma de `Solicitud` y estado de ramas en Git.
- **Aportes revisados:** Especificación del formato CSV y política de carga parcial, validaciones de consola (`_leer_entero_positivo`, `_elegir_estado`, confirmación al salir), análisis de complejidad de `cargar_csv`/`guardar_csv`, y organización de `docs/Informe.md` según el enunciado.
- **Aportes modificados:** Adaptación inicial de `csv_io.py`, `main.py` y `test_csv_io.py` tras integrar `origin/main`: se cambiaron los parámetros (`fecha_registro`, `estado` directo en `Solicitud`), se importaron las excepciones reales de `src/errores.py` (`IdDuplicadoError`, `SolicitudNoExisteError`, `NoHayPendientesError`, etc.), se ajustó `resumen()` al formato `{"total", "por_estado"}`, se reemplazaron los dobles temporales (`SolicitudFalsa` / `GestorFalso`) por pruebas de integración contra `GestorSolicitudes` real y se corrigió la versión de Python (`3.13.7`) y la ruta del proyecto (`ProyectoADA1/`).
- **Validación propia:** Ejecución local de `python -m unittest discover -s test -v` (**76 pruebas aprobadas en 0.115 s, `OK`**) y pruebas manuales en consola `[completar tras ejecutar el Paso 3]`.

## Samuel: árbol rojinegro

- **Herramienta:** `[Completar o indicar "No se utilizó"]`
- **Propósito:** `[Completar]`
- **Aportes revisados / modificados / descartados:** `[Completar]`
---

## 11. Referencias

- Material del curso *Análisis y Diseño de Algoritmos I*, Universidad del Valle — Sede Tuluá: `Tema 07 - ESTRUCTURAS DE DATOS.pdf`, `Tema 08 - ESTRUCTURAS DE DATOS HashingArboles.pdf`, `Taller Repaso PilasColasListas.pdf`, `Taller Repaso1.pdf` y `TallerRepaso Tablas y Arboles.pdf`.
- Enunciado del proyecto: `Proyecto2026-2.pdf` (Prof. Mauricio López Benítez, agosto – diciembre de 2026).
- `[PENDIENTE: Confirmar datos exactos de edición/año de Cormen, Leiserson, Rivest & Stein — Introduction to Algorithms (árboles rojinegros) y URL de documentación oficial de Python 3.13 utilizada.]`