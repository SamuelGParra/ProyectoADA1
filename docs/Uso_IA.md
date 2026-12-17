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
  - la función `a_estado` para convertir texto (CSV/menú) a `Estado`.Las adopté;
  -  Sugerir ideas de casos de prueba para `test/test_gestor.py` y `test/test_pila.py`, que revisé, ajusté y ejecuté.
  
La implementación, la adaptación a los módulos de mis compañeros y la validación final con los 67 tests unitarios aprobados (`OK`) fueron realizadas y verificadas de forma independiente.