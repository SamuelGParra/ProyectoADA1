# Declaración de uso de Inteligencia Artificial

## Valentina: lista doblemente enlazada

Utilicé Claude (IA de Anthropic) de manera puntual como herramienta de consulta y apoyo durante el desarrollo:

- Revisar posibles casos borde en la implementación propia de `src/lista_doble.py`.
- Sugerir ideas adicionales de casos de prueba para complementar `test/test_lista_doble.py`.
- Verificar la redacción y claridad de la descripción de la estructura y la tabla de complejidad.
- Consultar dudas específicas al depurar errores en las pruebas y recordar comandos de Git.

La lógica, las pruebas y la validación final ejecutando las 7 pruebas unitarias (todas aprobadas) fueron realizadas y verificadas de forma independiente.

*(Nota: indicar si se modificó o descartó alguna sugerencia puntual antes de la entrega final.)*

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