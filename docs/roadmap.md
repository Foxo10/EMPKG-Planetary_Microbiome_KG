# Roadmap de EMPKG-lite

Este documento sustituye a `workflow.md` y `workflow_v2.md`. Define la planificación vigente tras la reorganización de noviembre de 2026. La metodología es iterativa: los resultados de las pruebas pueden exigir revisar el modelo o los requisitos.

## Alcance y prioridades

El objetivo central del TFG es construir y evaluar un KG funcional de datos del EMP mediante RDF/OWL, con una ontología explícita y un pipeline reproducible. El primer alcance comprende las 2.000 muestras del conjunto Deblur 90 bp rarefaccionado a 5.000 lecturas, sus ASVs, recuentos, anotaciones taxonómicas y metadatos pertinentes. Las pruebas reducidas no limitan el alcance del diseño.

No se pretende representar cada columna del mapping file automáticamente, realizar un estudio ecológico exhaustivo, reprocesar FASTQ ni integrar todo EMP Release 1 desde el inicio.

## Fases

| Fase | Objetivo                                                     | Estado                            |
| ---- | ------------------------------------------------------------ | --------------------------------- |
| 0    | Exploración del dominio y de los datos                       | Completada                        |
| 1    | Ingeniería ontológica                                        | Diseño inicial completado (revisable)                          |
| 2    | Población experimental y validación del modelo               | P3/P4 completados; P5/P6 pendientes                         |
| 3    | Pipeline reproducible y población del conjunto completo      | Generación RDF completada; evaluación pendiente                         |
| 4    | Explotación del KG y evaluación                              | Pendiente                         |
| 5    | Armonización semántica asistida y evaluación de ampliaciones | Pendiente, según alcance acordado |

```mermaid
flowchart LR
    A[0. Exploración] --> B[1. Ontología]
    B --> C[2. Pruebas]
    C --> D[3. Población]
    D --> E[4. Evaluación]
    E --> F[5. Armonización y ampliaciones]
    C -. ajustes .-> B
    E -. ajustes .-> B
```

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
- [x] Formalizar `ontology/empkg.ttl` en Protégé; revisión estructural y razonamiento comunicado por el usuario antes de las pruebas ABox.
- [x] Adoptar reutilización ligera de SKOS; aplazar mapeos externos hasta fase 5.
- [x] P1: definir IRIs y comprobar identificadores deterministas.
- [x] P2: especificar mapeo y normalización; pruebas superadas por el usuario.
- [x] Revisar e integrar la consolidación documental del diseño y los archivos P1/P2 en Git.

**Avance (2 de diciembre de 2026):** diseño candidato, política de IRIs y mapeo documentados en [design/ontology_design.md](design/ontology_design.md), [design/iri_policy.md](design/iri_policy.md) y [design/data_mapping.md](design/data_mapping.md). P3 y P4 completados por el autor; no se ha verificado aún la evaluación del KG completo en GraphDB. El diseño no queda congelado ante fallos de evaluación.

**Entregables previstos:** ontología inicial (por ejemplo, `ontology/empkg.ttl`), preguntas de competencia, documentación del modelo y decisiones justificadas. Los nombres de clases y propiedades se definirán aquí, no se heredan automáticamente del RDF v0.

**Criterio de cierre:** alcance y preguntas documentados; modelo inicial coherente y preparado para probar sus casos de uso.

## Fase 2 — Población experimental y validación

**Objetivo:** comprobar que la ontología puede representar correctamente los datos y responder a los requisitos.

- [ ] Seleccionar un pequeño conjunto de casos de prueba, con metadatos completos e incompletos, coordenadas compartidas, múltiples ASVs por muestra, ASVs compartidas por muestras y anotaciones parciales.
- [x] Crear la ABox inicial de P3 y comprobarla en Protégé; realizar las tres pruebas negativas de P4 (disjunción, segundo recuento diferente y ausencia de hasSample).
- [ ] Configurar un repositorio de pruebas en GraphDB; seleccionar y documentar el régimen de inferencia compatible con el modelo.
- [ ] Escribir consultas SPARQL correspondientes a las preguntas de competencia y contrastar resultados esperados.
- [ ] Definir shapes SHACL para requisitos de calidad justificados, distinguiéndolos de axiomas OWL.
- [ ] Ajustar el modelo y registrar los resultados, incluidos casos negativos.

**Orden de trabajo:** P3 y P4 completados; se adelantó P7 antes de P5/P6 para disponer de datos generados automáticamente. SHACL y las consultas de competencia quedan como propuestas para comentar con el tutor y comprobar después sobre el KG.

**Entregables:** datos de prueba, consultas, shapes y resultados de validación. No se reutiliza automáticamente el antiguo conjunto de 17 muestras.

**Criterio de cierre:** casos representativos correctamente expresados, consultas con resultados verificables y validaciones acordes con los requisitos.

## Fase 3 — Pipeline reproducible y población del dataset

**Objetivo:** automatizar la creación del KG con las fuentes completas del alcance inicial.

- [x] Definir una especificación de mapeo entre BIOM/TSV y el vocabulario OWL (P2).
- [x] Leer las fuentes preservando identificadores y valores originales. Normalizar ausencias y tipos con reglas documentadas.
- [x] Implementar y probar funciones de IRIs estables (P1); verificar la población completa después.
- [x] Procesar la matriz dispersa eficientemente, preservando recuentos positivos y procedencia del procesamiento; evitar densificar la matriz completa.
- [x] Representar anotaciones taxonómicas, metadatos y mediciones según el modelo candidato. No confundir valores ausentes con ceros ni inferir taxones no sustentados.
- [x] Desarrollar `scripts/build_kg.py`, reutilizando identidad y normalización. Escribir RDF por bloques en N-Triples; aplazar refactorización amplia.
- [x] Ejecutar sobre casos de prueba y generar RDF para las 2.000 muestras, sin filtros de ASVs arbitrarios. Los totales de la ejecución completa coinciden con los previstos.
- [ ] Verificar el RDF completo mediante carga en GraphDB, consultas y validación; registrar configuración y resultados (P5/P6/P8).

**Resultado de P7:** 6.007.252 tripletas de datos, 10.000.000 lecturas, 163,09 s y 1.478,62 MiB en la ejecución local del 2 de diciembre. Véase el README.

**Entregables:** pipeline reproducible, mapeo documentado, tests, datos RDF generados y futuro registro de carga. Se podrá usar un archivo intermedio si resulta necesario, pero el antiguo `sample_table.csv` no es un requisito arquitectónico.

**Criterio de cierre:** población del conjunto completo dentro del alcance definido, con errores y exclusiones (si las hay) explícitos, trazables y justificados.

## Fase 4 — Explotación y evaluación

**Objetivo:** demostrar el valor del KG y evaluar sus resultados.

- [ ] Ejecutar consultas SPARQL sobre datos ambientales, microbiológicos y taxonómicos.
- [ ] Contrastar resultados con BIOM y TSV, incluyendo recuentos y métricas agregadas.
- [ ] Evaluar cobertura de representación, resultados SHACL, consistencia, volumen de triples y rendimiento de consultas representativas.
- [ ] Documentar configuración, versiones, limitaciones, resultados reproducibles y decisiones en la memoria.

**Entregables:** conjunto de consultas, evaluación de calidad y rendimiento, documentación para la memoria y KG funcional.

## Fase 5 — Armonización semántica y posibles ampliaciones

La propuesta original incluye armonización asistida por LLM. Tras disponer de un KG básico, se podrá desarrollar y evaluar un componente para proponer correspondencias entre etiquetas ambientales y conceptos de referencia. La priorización y el carácter obligatorio de esta contribución deberán ratificarse con el tutor; no se presupone que haya quedado descartada.

- Comparar reglas deterministas, búsqueda de términos y propuestas LLM sobre etiquetas únicas.
- Verificar identificadores y compatibilidad semántica con la versión de la ontología de referencia; conservar etiqueta original, procedencia y estado de revisión.
- Evaluar aciertos, errores, ambigüedad y abstenciones sobre casos revisados. No insertar afirmaciones no verificadas automáticamente ni inventar mediciones o identificadores.

Otras ampliaciones, condicionadas al tiempo y resultados: tablas OTU del EMP con SILVA/Greengenes, nuevas asignaciones de ASVs, otros subconjuntos del EMP, visualización o hipótesis ecológicas. No se compromete su implementación en esta fase.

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

No se fijan fechas artificiales: los criterios de cierre y los plazos académicos acordados determinarán el progreso.
