# Sistema de Gestión de Solicitudes de Soporte Técnico Universitario

Proyecto del curso **Análisis y Diseño de Algoritmos I** — Universidad del Valle, Sede Tuluá (período agosto – diciembre de 2026).

## Integrantes y módulos

- **Samuel:** Árbol rojinegro por ID (`src/arbol_rn.py`, `test/test_arbol_rn.py`)
- **Valentina:** Lista doblemente enlazada (`src/lista_doble.py`, `test/test_lista_doble.py`)
- **Scarllys (con Samuel y Valentina):** Modelo `Solicitud`, errores de negocio, `Pila` enlazada y orquestador `GestorSolicitudes` (`src/solicitud.py`, `src/errores.py`, `src/pila.py`, `src/gestor.py`, `test/test_pila.py`, `test/test_gestor.py`)
- **Juan:** Menú de consola (`main.py`), lectura/escritura CSV (`src/csv_io.py`, `test/test_csv_io.py`), datos de prueba en `data/`, `README.md` y coordinación de `docs/Informe.md` y `docs/Uso_IA.md`

## Requisitos y dependencias

- **Lenguaje:** Python 3.13.7
- **Dependencias externas:** ninguna (solo biblioteca estándar: `csv`, `datetime`, `enum`, `math`, `pathlib`, `tempfile`, `unittest`).

Las estructuras de datos centrales (`ArbolRN`, `ListaDoble` y `Pila`) están implementadas manualmente con nodos enlazados, sin delegar búsqueda por ID, ordenamiento ni indexación a colecciones integradas de Python. En `Solicitud` y `GestorSolicitudes` se usan diccionarios pequeños únicamente para reglas fijas de transición, acceso por los 4 valores de `Estado`, contadores y formato del resumen.

## Estructura del proyecto

```text
ProyectoADA1/
├── main.py                      # Menú de consola
├── README.md
├── data/
│   ├── solicitudes_demo.csv     # 4 registros válidos (incluye coma entre comillas)
│   ├── solo_encabezado.csv      # Caso límite: 0 registros
│   ├── solicitudes_errores.csv  # 5 filas inválidas + 1 fila válida (id=108)
│   └── x.csv                    # Caso de error: archivo vacío (0 bytes)
├── docs/
│   ├── Informe.md               # Fuente del informe final (exportar a PDF)
│   └── Uso_IA.md                # Declaración de uso de IA del equipo
├── src/
│   ├── __init__.py
│   ├── arbol_rn.py              # Árbol rojinegro (sin borrado)
│   ├── csv_io.py                # Carga y guardado CSV
│   ├── errores.py               # Excepciones de negocio
│   ├── estado.py                # Enum Estado
│   ├── gestor.py                # Orquestador principal
│   ├── lista_doble.py           # Lista doblemente enlazada genérica
│   ├── pila.py                  # Pila enlazada para deshacer
│   └── solicitud.py             # Modelo Solicitud y transiciones válidas
└── test/
    ├── __init__.py
    ├── test_arbol_rn.py         # 26 pruebas
    ├── test_csv_io.py           # 9 pruebas de integración CSV + gestor
    ├── test_gestor.py           # 22 pruebas
    ├── test_lista_doble.py      # 7 pruebas
    └── test_pila.py             # 12 pruebas
```

## Ejecución

Desde la raíz del proyecto (`ProyectoADA1/`):

```powershell
python main.py
```

## Pruebas unitarias

Ejecutar la suite completa (76 pruebas):

```powershell
python -m unittest discover -s test -v
```

## Comportamiento clave del sistema

- **Transiciones válidas:** `PENDIENTE -> EN_ATENCION | CANCELADA` y `EN_ATENCION -> RESUELTA | CANCELADA`. `RESUELTA` y `CANCELADA` son estados terminales.
- **Siguiente pendiente (FIFO):** la opción `5` (`siguiente_pendiente()`) extrae la solicitud más antigua en `PENDIENTE` y la pasa a `EN_ATENCION`.
- **Deshacer:** la opción `9` (`deshacer()`) revierte el último cambio de estado registrado en la pila (no deshace registros nuevos; al revertir a un estado previo, la solicitud se agrega al final de la lista de ese estado).
- **Ordenamiento de IDs:** `main.py` y `src/csv_io.py` validan enteros positivos al ingresar o cargar; sin embargo, `Solicitud` y `GestorSolicitudes` normalizan el `id` como cadena de texto (`str(id).strip()`), por lo que el recorrido inorden ordena lexicográficamente (por ejemplo, `"10"` aparece antes que `"2"` salvo que se usen ceros a la izquierda o se cambie a `int`).

## Formato de archivo CSV

- **Codificación:** UTF-8 (tolera BOM al leer con `utf-8-sig`)
- **Separador:** `,` (coma; encerrar entre comillas dobles si un campo contiene comas)
- **Encabezado obligatorio (línea 1):** `id,fecha_hora,solicitante,tipo,descripcion,estado`

| Columna | Tipo / formato | Regla de validación |
| :--- | :--- | :--- |
| `id` | Entero positivo | Único en el sistema |
| `fecha_hora` | ISO-8601 (`YYYY-MM-DDTHH:MM:SS`) | Fecha y hora válidas |
| `solicitante` | Texto no vacío | Nombre y/o código |
| `tipo` | Texto no vacío | Ej.: `FALLA_EQUIPO`, `CONECTIVIDAD`, `PLATAFORMA`, `SOFTWARE` |
| `descripcion` | Texto no vacío (1 línea) | Admite comas entre comillas dobles |
| `estado` | Enum `Estado` | `PENDIENTE`, `EN_ATENCION`, `RESUELTA`, `CANCELADA` |

**Política ante errores en carga CSV:** carga parcial; las filas mal formadas o duplicadas se omiten y se reportan con número de línea y motivo sin cerrar el programa.