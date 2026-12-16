# Registro de decisiones de EMPKG-lite

El registro recoge las decisiones aplicadas al modelo y al procesamiento de EMP Release 1. La planificación se mantiene en el [roadmap](roadmap.md).

## Decisiones vigentes

| ID | Decisión | Justificación |
|---|---|---|
| D01 | RDF/OWL, GraphDB y SPARQL | El modelo utiliza identificadores y vocabularios RDF/OWL para representar y consultar los datos del EMP. |
| D02 | EMP Release 1 `subset_2k`, Deblur 90 bp, rarefacción a 5.000 lecturas | Dataset inicial manejable y ambientalmente variado. Las ASVs y las OTUs son unidades distintas; las bases taxonómicas no son alternativas directas a Deblur. |
| D03 | Diseñar para las 2.000 muestras y probar por niveles | El nivel 3 cubre las 17 categorías EMPO terminales. El nivel 4 permite evaluar el subconjunto completo. |
| D04 | Metodología Ontology First, iterativa | Definir requisitos, preguntas de competencia y modelo OWL antes del nuevo pipeline; las pruebas retroalimentarán el diseño. |
| D05 | Separar ontología, datos RDF y validación | Protégé/OWL para formalización y razonamiento; Python/RDFLib para población; GraphDB/SPARQL para explotación; SHACL para requisitos de calidad. |
| D06 | Python 3.11 y entorno Conda `empkg` | Las dependencias de exploración y generación se declaran en `environment.yml`. |
| D07 | Usar biom-format como interfaz principal y h5py para inspección | Aprovechar abstracciones del formato BIOM y conocer el almacenamiento sin implementar acceso disperso manualmente. |
| D08 | Evitar densificar la matriz BIOM completa | Solo 858.173 pares tienen recuento positivo de 310.004.000 posiciones posibles; las operaciones dispersas reducen costes de memoria. |
| D09 | Preservar datos originales e identificadores | Facilitar trazabilidad, reproducibilidad y uniones verificables; no truncar identificadores usados como claves. |
| D10 | Separar exploración de pipeline y pruebas automatizadas | El notebook ayuda a comprender los datos; las transformaciones estables pertenecen al pipeline y las comprobaciones reproducibles a las pruebas. |
| D11 | No versionar raw, processed ni inspection | Son datos descargados o artefactos generados; conservar localmente y documentar su reproducción. |
| D12 | Retirar RDF v0 | La nueva generación utiliza el BIOM y el TSV directamente. El prototipo basado en CSV se conserva en el historial. |
| D13 | `main` estable, `develop` de integración y ramas temporales por tarea | Mantener hitos limpios y aislar el trabajo incremental. Preferir merges explícitos para conservar la estructura de ramas. |
| D14 | Preservar etiquetas originales y distinguir desconocimiento de cero | La ausencia de anotación o medición no constituye una afirmación negativa. No exigir completitud general para representar una muestra. |
| D15 | Distinguir ASV, taxón y asignación taxonómica | Una secuencia no equivale a una especie; la anotación depende del método y la referencia. Preservar su procedencia. |
| D16 | Tratar recuentos y métricas con su contexto | El recuento corresponde a un par ASV-muestra en un conjunto procesado; riqueza, prevalencia y abundancia relativa tienen denominadores y significado específicos. |
| D17 | LLM tras establecer un modelo y KG básicos | Evitar que propuestas de mapeo no verificadas determinen el esquema o introduzcan afirmaciones sin respaldo. Acordar con el tutor la contribución final. |

## Consolidación del diseño inicial — 2026-12-02

Las decisiones D18–D26 se aplican al [diseño ontológico](design/ontology_design.md) y a la generación de recursos y propiedades (P1 y P2).

| ID | Decisión | Justificación / consecuencias |
|---|---|---|
| D18 | Dos relaciones n-arias: ReadCountObservation y TaxonomicAssignment | Conservar el contexto del recuento y la procedencia de la anotación; separar ASV, registro, dataset y referencia. Desarrolla D15–D16. |
| D19 | Clasificaciones locales mediante SKOS | EMPO y Taxon como individuos de conceptos; TaxonomicReference especializa ConceptScheme. Reutilización de IRIs sin imports completos; ninguna equivalencia externa no verificada. |
| D20 | Etiquetas y medidas como literales; registro geográfico por fuente y muestra | Conservar originales y unidades reportadas; coordenadas iguales no identifican un lugar físico. Country conserva regiones y océanos. |
| D21 | Cardinalidades OWL locales y disjunciones justificadas | 18 restricciones en la ontología candidata; validar requisitos explícitos mediante SHACL, no mediante OWA. |
| D22 | IRIs deterministas de alcance explícito | IDs naturales, secuencia completa con contexto y SHA-256 de claves JSON. Política experimental en `design/iri_policy.md`. No usar sameAs para suplir errores de identidad. |
| D23 | Normalización estricta y trazable | Marcadores de ausencia explícitos, Decimal finito y recuentos positivos enteros sin redondeo. Conservar ceros y originales; registrar errores. |
| D24 | Truncar linaje al primer rango desconocido | Preservar JSON original completo y registrar etiquetas posteriores; seis casos afectados. No es una regla biológica universal. |
| D25 | Greengenes 13.8 como referencia de trabajo | Respaldo documental de EMP/QIIME; configuración histórica exacta no confirmada. No asumir correspondencias con NCBITaxon. |
| D26 | Modularización incremental y pruebas pequeñas versionadas | P1 identifiers.py, P2 normalization.py y unittest; P3 fixture independiente con imports local. Desarrolla D10, D12 y D05 sin versionar la población masiva. |

## Cierre de la primera población — 2026-12-02

| ID | Decisión | Justificación / consecuencias |
|---|---|---|
| D27 | Adelantar P7 tras P4 | Las poblaciones generadas por niveles permiten probar las consultas y las reglas de validación con datos reales. |
| D28 | Serializar datos en N-Triples por bloques de ASVs | Evitar retener millones de tripletas en memoria; reutilizar taxones entre bloques y escribir metadatos una vez. Turtle para ontología y fixture. No versionar las salidas (D11). |

Para este BIOM, `biom-format` elimina posiciones vacías al final del linaje. El código de normalización las restaura hasta completar las siete posiciones originales (D23–D24).

## Consultas SPARQL — 2026-12-16

| ID | Decisión | Justificación |
|---|---|---|
| D29 | Mantener un repositorio GraphDB por nivel | Las poblaciones reducidas y la completa comparten identificadores. Separarlas permite comprobar los recuentos de cada nivel. |
| D30 | Separar el detalle y la agregación de CQ03, y el linaje original y estructurado de CQ04 | Las dos vistas de cada pregunta se pueden contrastar entre sí y con las fuentes. |
| D31 | Delimitar los recuentos por conjunto de datos | CQ02 y CQ03 fijan `sourceDataset`. CQ06 agrupa por muestra y conjunto de datos para conservar el contexto de la medición. |

## Antecedente: RDF v0 (retirado)

El prototipo inicial se construyó a partir de `sample_table.csv`, generado desde el BIOM y el mapping file. Se seleccionaron 17 muestras, una por categoría `empo_3`, favoreciendo la completitud de metadatos. El modelo RDFS representaba `Sample`, `Study`, `Location`, `EMPOCategory` y `EnvironmentDescription`.

El prototipo produjo 588 tripletas para 17 muestras, 15 estudios y 15 localizaciones. En julio de 2026 también se probó sobre las 2.000 muestras. El modelo v0 no incluía las ASV, los recuentos ni la taxonomía.

RDF v0 reutilizaba localizaciones mediante un hash de la clave geográfica y añadía el identificador de muestra cuando faltaban coordenadas. D20 identifica cada registro por fuente y muestra, incluso cuando coinciden las coordenadas.

### Trazabilidad histórica

La versión anterior a la reorganización se conserva en el commit [`aa5ad78`](https://github.com/Foxo10/EMPKG-Planetary_Microbiome_KG/tree/aa5ad784785655cb6535b4c9192671f44e411a3f). Allí se pueden consultar:

- [Diseño RDF v0](https://github.com/Foxo10/EMPKG-Planetary_Microbiome_KG/blob/aa5ad784785655cb6535b4c9192671f44e411a3f/docs/kg_design_v0.md).
- [Diario técnico anterior](https://github.com/Foxo10/EMPKG-Planetary_Microbiome_KG/blob/aa5ad784785655cb6535b4c9192671f44e411a3f/docs/annotations.md).
- [Roadmap anterior](https://github.com/Foxo10/EMPKG-Planetary_Microbiome_KG/blob/aa5ad784785655cb6535b4c9192671f44e411a3f/docs/workflow_v2.md).
- [Código Python de conversión RDF](https://github.com/Foxo10/EMPKG-Planetary_Microbiome_KG/blob/aa5ad784785655cb6535b4c9192671f44e411a3f/scripts/csv_to_rdf.py) y notebooks del prototipo.

Ejemplo de recuperación sin alterar el repositorio:

```bash
git show aa5ad78:scripts/csv_to_rdf.py
```

## Decisiones y comprobaciones pendientes

- Validar con SHACL las restricciones de los datos explícitos (P5) y registrar casos de prueba negativos.
- Decidir namespace público persistente antes de publicar; `example.org` sigue siendo experimental.
- Documentar el régimen de inferencia GraphDB, rendimiento y estrategia de carga; validar el dataset completo.
- Delimitar el piloto de armonización, las ontologías de referencia y el papel de los LLM. Conservar la procedencia de las correspondencias aceptadas.
- Revisar la procedencia taxonómica exacta y los metadatos de procesamiento que se quieran incorporar en futuras versiones.

## Hitos históricos

| Fecha o periodo | Hito |
|---|---|
| Etapa inicial | Configuración del entorno, adquisición de fuentes EMP y primeros análisis. |
| 2026-07-11 | Notebook de generación RDF v0 completado (según el diario anterior). |
| 2026-07-19 | Script `csv_to_rdf.py` completado y probado sobre ambos conjuntos (según el diario anterior). |
| Noviembre de 2026 | Revisión de la exploración, apuntes bioinformáticos, limpieza de artefactos y retirada del código RDF v0. |
| Noviembre de 2026 | Reorientación acordada hacia ingeniería ontológica y preparación del nuevo roadmap. |
| 2026-12-02 | Diseño ontológico, P1–P4 y primera ejecución de P7 sobre el nivel 4 (6.007.252 tripletas de datos). |
| 2026-12-16 | P6. Dos repositorios locales en GraphDB Desktop y ocho consultas SPARQL para CQ01–CQ06. |
