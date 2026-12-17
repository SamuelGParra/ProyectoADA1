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