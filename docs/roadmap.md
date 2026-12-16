# Roadmap de EMPKG-lite

El objetivo del TFG es construir y evaluar un grafo de conocimiento a partir de las 2.000 muestras de EMP Release 1 `subset_2k`. El grafo integra las secuencias Deblur de 90 bases, los recuentos de la tabla rarefaccionada a 5.000 lecturas por muestra, las anotaciones taxonómicas y los metadatos de muestreo.

## Fases

| Fase | Objetivo | Estado al 16 de diciembre de 2026 |
|---|---|---|
| 0 | Explorar las fuentes | Completada |
| 1 | Definir requisitos, identidad y modelo OWL | Diseño inicial y P1–P2 completados |
| 2 | Probar el modelo con instancias | P3–P4 completados. Consultas de P6 disponibles. P5 pendiente |
| 3 | Generar e importar la población | P7 completado. Niveles 3 y 4 cargados en GraphDB |
| 4 | Consultar y evaluar el grafo | CQ01–CQ06 comprobadas para los casos de referencia. P8 pendiente |
| 5 | Evaluar la armonización semántica | Alcance por concretar |

Las fases agrupan objetivos. Los identificadores P1–P8 corresponden a tareas técnicas. Tras las pruebas de razonamiento se adelantó la generación de datos (P7) para poder ejecutar las consultas (P6) antes de la validación SHACL (P5).

## Fase 0 — Exploración y preparación

**Objetivo:** comprender las fuentes de datos y sus limitaciones.

- [x] Configurar el entorno Python y adquirir los datos de EMP.
- [x] Explorar BIOM/HDF5, ASVs, recuentos, métricas y taxonomía.
- [x] Explorar EMPO, ENVO, metadatos y valores ausentes.
- [x] Comprobar la correspondencia y unicidad de los identificadores de muestra.
- [x] Construir una prueba de concepto RDF v0 y extraer aprendizajes.
- [x] Reorganizar el notebook de exploración y documentar los fundamentos.
- [x] Cerrar la reorganización documental e integrarla en `develop`.

**Entregables:** `notebooks/00_explore_biom.ipynb`, scripts de adquisición/inspección, apuntes y documentación actualizada. El prototipo RDF v0 queda accesible en Git como antecedente, no como modelo activo.

## Fase 1 — Ingeniería ontológica

**Objetivo:** definir qué conocimiento debe representar EMPKG-lite antes de implementar el pipeline.

- [x] Estudiar fundamentos de ingeniería ontológica e instalar y aprender el uso básico de Protégé.
- [x] Estudiar entidades, axiomas, propiedades, OWA, identidad, razonamiento, consistencia y satisfacibilidad; realizar ejercicios introductorios.
- [x] Completar ejercicios de expresiones y restricciones OWL (propiedades avanzadas según necesidad).
- [x] Delimitar alcance inicial y documentar CQ01–CQ06 como requisitos de trabajo.
- [x] Diseñar módulos A, B y C, identidad y relaciones con atributos.
- [x] Formalizar `ontology/empkg.ttl` en Protégé y comprobar la consistencia del modelo inicial.
- [x] Adoptar reutilización ligera de SKOS; aplazar mapeos externos hasta fase 5.
- [x] P1: definir IRIs y comprobar identificadores deterministas.
- [x] Especificar y probar el mapeo y la normalización (P2).
- [x] Revisar e integrar la consolidación documental del diseño y los archivos P1/P2 en Git.

El diseño se describe en [el modelo ontológico](design/ontology_design.md), [la política de IRIs](design/iri_policy.md) y [el mapeo de datos](design/data_mapping.md).

## Fase 2 — Población experimental y validación

**Objetivo:** comprobar que la ontología puede representar correctamente los datos y responder a los requisitos.

- [x] Construir una ABox reducida con dos muestras y una ASV (P3).
- [x] Probar en Protégé la disjunción entre muestra y ASV, un segundo recuento y la ausencia de `hasSample` (P4).
- [x] Cargar las poblaciones de los niveles 3 y 4 en repositorios separados de GraphDB Desktop.
- [x] Implementar las [seis preguntas de competencia](design/requirements.md) en ocho consultas SPARQL (P6).
- [ ] Definir formas SHACL para los datos explícitos y probarlas con casos válidos e inválidos (P5).
- [ ] Registrar los resultados de la validación en las poblaciones reducida y completa.

**Criterio de cierre.** Las consultas deben reproducir los resultados de referencia y la validación debe detectar los incumplimientos introducidos en los casos de prueba sin rechazar mediciones opcionales ausentes.

## Fase 3 — Pipeline reproducible y población del dataset

**Objetivo:** automatizar la creación del KG con las fuentes completas del alcance inicial.

- [x] Definir una especificación de mapeo entre BIOM/TSV y el vocabulario OWL (P2).
- [x] Leer las fuentes preservando identificadores y valores originales. Normalizar ausencias y tipos con reglas documentadas.
- [x] Generar las IRIs mediante las funciones de P1 y probar su estabilidad.
- [x] Procesar la matriz dispersa eficientemente, preservando recuentos positivos y procedencia del procesamiento; evitar densificar la matriz completa.
- [x] Representar anotaciones taxonómicas, metadatos y mediciones según el modelo candidato. No confundir valores ausentes con ceros ni inferir taxones no sustentados.
- [x] Generar N-Triples por bloques de ASV en `scripts/build_kg.py` con las funciones de identidad y normalización.
- [x] Ejecutar sobre casos de prueba y generar RDF para las 2.000 muestras, sin filtros de ASVs arbitrarios. Los totales de la ejecución completa coinciden con los previstos.
- [ ] Registrar las condiciones de carga e inferencia y medir tiempos y consumo de recursos en GraphDB (P8).

**Resultado de P7:** 6.007.252 tripletas de datos, 10.000.000 lecturas, 163,09 s y 1.478,62 MiB en la ejecución local del 2 de diciembre.

El [README](../README.md) describe la generación y la carga. Los datos originales y las poblaciones generadas se mantienen fuera del control de versiones.

**Criterio de cierre:** población del conjunto completo dentro del alcance definido, con errores y exclusiones (si las hay) explícitos, trazables y justificados.

## Fase 4 — Explotación y evaluación

**Objetivo:** demostrar el valor del KG y evaluar sus resultados.

- [x] Ejecutar consultas sobre muestras, estudios, ambientes, lecturas y taxonomía.
- [x] Contrastar los casos de referencia de CQ01–CQ06 con el BIOM y el TSV.
- [ ] Seleccionar preguntas analíticas y documentar sus unidades de análisis, denominadores y cobertura por estudio.
- [ ] Evaluar cobertura de representación, resultados SHACL, consistencia, volumen de triples y rendimiento de consultas representativas.
- [ ] Documentar configuración, versiones, limitaciones, resultados reproducibles y decisiones en la memoria.

**Entregables:** conjunto de consultas, evaluación de calidad y rendimiento, documentación para la memoria y KG funcional.

## Fase 5 — Armonización semántica y posibles ampliaciones

La propuesta original contempla el uso de modelos de lenguaje para armonizar metadatos. Un posible piloto consiste en revisar primero las etiquetas únicas de `env_biome` y evaluar su correspondencia con una versión concreta de ENVO. El alcance del componente LLM sigue abierto.

- Comparar reglas deterministas, búsqueda de términos y propuestas LLM sobre etiquetas únicas.
- Verificar identificadores y compatibilidad semántica con la versión de la ontología de referencia; conservar etiqueta original, procedencia y estado de revisión.
- Evaluar aciertos, errores, ambigüedad y abstenciones sobre casos revisados. No insertar afirmaciones no verificadas automáticamente ni inventar mediciones o identificadores.

Las pruebas con otras tablas del EMP o nuevas asignaciones taxonómicas requerirían documentar su procesamiento y repetir las comprobaciones de identidad y cobertura.

## Riesgos y medidas

| Riesgo                                     | Medida                                                                               |
| ------------------------------------------ | ------------------------------------------------------------------------------------ |
| Crecimiento del alcance                    | Priorizar preguntas de competencia y un KG funcional                                 |
| Gran tamaño del grafo                      | Procesamiento disperso, pruebas graduales y medición de recursos antes de escalar    |
| Mapeos taxonómicos o ambientales ambiguos  | Conservar originales, versiones y procedencia; revisión de correspondencias          |
| Datos incompletos                          | Representación parcial y validación explícita; no imputar ausencias sin fundamento   |
| Diferencias entre inferencia OWL y GraphDB | Seleccionar régimen de inferencia, contrastar con razonador y documentar diferencias |
| Desviación de la propuesta original        | Revisar alcance y papel del LLM con el tutor                                         |

## Gestión del desarrollo

- `main`: hitos estables y revisados.
- `develop`: integración de avances.
- Ramas temporales desde `develop`: tareas concretas (p. ej. `feature/ontology-v1`).
- Crear carpetas y entregables cuando sean necesarios; no modularizar por anticipado.
- Actualizar [decisions.md](decisions.md) ante decisiones relevantes y este roadmap cuando cambie la planificación.
