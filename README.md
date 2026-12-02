# EMPKG-lite — Earth Microbiome Project Knowledge Graph

Trabajo de Fin de Grado orientado a la construcción de un grafo de conocimiento de comunidades microbianas a partir de datos del [Earth Microbiome Project (EMP)](https://earthmicrobiome.org/).

## Objetivo

Integrar información metataxonómica y metadatos ambientales en un modelo semántico consultable, que permita relacionar muestras, variantes de secuencia, anotaciones taxonómicas, recuentos de lecturas, estudios y contexto ambiental. El proyecto busca preservar la identidad, el significado y la procedencia de los datos, reutilizando ontologías de referencia cuando resulte adecuado.

EMPKG-lite constituye una primera implementación de alcance acotado de la propuesta original de un grafo microbiano a escala planetaria. La armonización asistida por modelos de lenguaje (LLM) forma parte de la motivación del proyecto, pero se abordará de forma controlada después de establecer un KG funcional y criterios de evaluación.

## Datos de partida

Se utiliza el subconjunto `subset_2k` de EMP Release 1:

| Archivo | Contenido |
|---|---|
| `emp_deblur_90bp.subset_2k.rare_5000.biom` | Matriz dispersa de recuentos de ASVs y anotaciones taxonómicas |
| `emp_qiime_mapping_subset_2k.tsv` | Metadatos de las muestras, estudios y ambientes |

Según la exploración realizada en el notebook del proyecto:

| Característica | Valor |
|---|---:|
| Muestras | 2.000 |
| ASVs distintas | 155.002 |
| Longitud de secuencia | 90 bases |
| Pares ASV-muestra con recuento positivo | 858.173 |
| Lecturas por muestra tras rarefacción | 5.000 |
| Categorías EMPO de nivel 3 | 17 |
| Columnas del mapping file | 76 |

El alcance inicial es el subconjunto completo de 2.000 muestras, no todo EMP Release 1. Los recuentos describen lecturas procesadas, no cantidades directas de microorganismos. La selección de muestras y el procesamiento limitan las conclusiones ecológicas que pueden extraerse.

## Metodología

Se adopta una estrategia iterativa **Ontology First**: comprender el dominio y establecer los requisitos, diseñar una ontología OWL, probarla con individuos representativos y desarrollar la transformación de datos conforme al modelo. El diseño se basa en toda la información disponible, sin reducirse a las columnas de una tabla ni exigir que todas se incorporen al grafo.

```mermaid
flowchart TD
    A[Exploración de datos y dominio] --> B[Preguntas de competencia]
    B --> C[Ontología OWL en Protégé]
    C --> D[Instancias de prueba y razonamiento]
    D --> E[Mapeo de datos y generación RDF con Python]
    F[BIOM y mapping file] --> E
    E --> G[GraphDB]
    G --> H[Consultas SPARQL y validación SHACL]
    H -. revisión del modelo .-> C
    H --> I[Evaluación y posibles ampliaciones]
```

## Tecnologías

| Tecnología | Responsabilidad |
|---|---|
| Python, biom-format, h5py, pandas | Exploración y tratamiento de datos |
| Protégé y OWL | Diseño, formalización y razonamiento sobre la ontología |
| RDF, Turtle, N-Triples y RDFLib | Representación y generación automatizada de datos RDF |
| SKOS | Clasificaciones EMPO y taxonomía de origen |
| GraphDB | Almacenamiento y explotación del grafo |
| SPARQL | Consultas y comprobación de requisitos |
| SHACL | Validación de la calidad y estructura de los datos RDF |

Se reutilizan términos SKOS sin importar el vocabulario completo. Las correspondencias verificadas con ENVO y NCBITaxon, y la armonización LLM, se aplazan hasta disponer de un KG operativo.

## Instalación y descarga de datos

Desde la raíz del repositorio, con Conda instalado:

```bash
conda env create -f environment.yml
conda activate empkg
python scripts/download_data.py
```

Si el entorno `empkg` ya existe, basta con activarlo. Para actualizarlo, se puede ejecutar `conda env update -f environment.yml --prune`.

Los archivos originales se descargan en `data/raw/emp/release1/` desde [EMP Release 1](https://ftp.microbio.me/emp/release1/). Sus checksums están documentados en [data_mapping.md](docs/design/data_mapping.md). Los datos originales y los artefactos generados no se versionan en Git.

## Exploración (opcional para generar el RDF)

```bash
python scripts/inspect_data.py
jupyter lab
```

Abrir `notebooks/00_explore_biom.ipynb` para reproducir los análisis. El script de inspección genera informes de diagnóstico en `data/inspection/`; no constituye una validación exhaustiva. El notebook no modifica los datos de origen.

## Generar la población RDF

Con el entorno `empkg` activo y las fuentes descargadas, seleccionar `LEVEL` en `scripts/build_kg.py` y ejecutar desde la raíz:

```bash
conda activate empkg
PYTHONPATH=src python scripts/build_kg.py
```

| Nivel | Selección | Tripletas esperadas |
|---|---|---:|
| 1 | Dos muestras y una ASV (fragmento P3) | 114 |
| 2 | Dos muestras completas | 15.750 |
| 3 | Una muestra completa por categoría EMPO terminal (17 muestras) | 81.699 |
| 4 | Dataset completo (2.000 muestras) | 6.007.252 |

El nivel 4 es el valor actual del script. La salida se escribe en `data/processed/empkg_level{LEVEL}.nt`, por bloques de ASVs (`BATCH_SIZE = 2000`), sin densificar la matriz. Los niveles reducidos conservan la identidad del dataset de origen y no son datasets nuevos. Se recomienda N-Triples para la población completa por su menor exigencia de memoria durante la generación.

## Carga en GraphDB (evaluación pendiente)

Para preparar la evaluación, crear un repositorio de pruebas en GraphDB e importar por separado los siguientes archivos mediante Workbench:

1. `ontology/empkg.ttl` (TBox/RBox).
2. `data/processed/empkg_level4.nt` (población RDF completa).

Para probar un subconjunto, usar un repositorio distinto e importar la ontología junto al archivo del nivel elegido. No mezclar poblaciones de prueba con la completa. La configuración de inferencia, las comprobaciones SPARQL y la validación SHACL se documentarán tras su evaluación; no se consideran completadas por la generación del archivo RDF.

## Resultados de la generación completa (2 de diciembre de 2026)

| Métrica | Resultado |
|---|---:|
| Muestras / estudios | 2.000 / 95 |
| ASVs / asignaciones taxonómicas | 155.002 / 155.002 |
| Observaciones positivas | 858.173 |
| Lecturas | 10.000.000 |
| Conceptos taxonómicos | 2.898 |
| ASVs sin clasificación / huecos registrados | 80 / 6 |
| Tripletas explícitas de datos | 6.007.252 |
| Tiempo de generación local | 163,09 s |
| Tamaño N-Triples | 1.478,62 MiB |

Resultados de la ejecución local comunicada por el autor, coincidentes con las previsiones de población. No incluyen la ontología ni inferencias; el tiempo es de generación del archivo, no de carga en GraphDB. Véase [mapeo de datos](docs/design/data_mapping.md) para criterios y limitaciones.

## Estructura de trabajo

```text
.
├── docs/
│   ├── notes/                   # Apuntes de aprendizaje
│   ├── design/
│   │   ├── requirements.md
│   │   ├── ontology_design.md
│   │   ├── iri_policy.md
│   │   ├── data_mapping.md
│   │   ├── p3_abox.md
│   │   └── diagrams/
│   ├── decisions.md
│   ├── original_project_proposal.md
│   └── roadmap.md
├── notebooks/
│   ├── 00_explore_biom.ipynb
│   └── 01_resource_identity.ipynb
├── ontology/
│   ├── tutorial.ttl             # Práctica independiente
│   └── empkg.ttl                 # TBox / RBox
├── scripts/
│   ├── download_data.py
│   ├── inspect_data.py
│   ├── build_kg.py             # Pipeline principal (N-Triples)
│   ├── build_kg_nt.py          # Versión previa experimental
│   └── build_kg_ttl.py         # Versión previa experimental
├── src/empkg/
│   ├── identifiers.py
│   └── normalization.py
├── tests/
│   ├── test_normalization.py
│   └── fixtures/empkg_test.ttl  # ABox experimental P3
├── environment.yml
├── LICENSE
└── README.md
```

El punto de entrada recomendado es `scripts/build_kg.py`; las versiones previas no son necesarias para reproducir la población. El fixture pequeño está versionado como prueba. Los archivos generados, incluidos los N-Triples completos, se mantienen fuera del historial Git.

## Comprobar identidad y normalización

```bash
conda activate empkg
PYTHONPATH=src python -m unittest discover -s tests -v
```

Ejecutar también `notebooks/01_resource_identity.ipynb`. P1 y P2 se han ejecutado localmente sin errores. Estas pruebas no sustituyen la evaluación del RDF completo.

## Estado y documentación

La exploración y el diseño inicial (módulos A, B y C) están completados. La ontología candidata `0.1.0-draft` contiene 10 clases propias, 2 externas, 13 propiedades de objeto, 22 propiedades de datos y 18 restricciones OWL. Se han definido la identidad y el mapeo estructural (P1 y P2). La ABox de P3 y las pruebas de razonamiento P4 se han comprobado en Protégé según la ejecución del autor. P7 ha generado la población completa en N-Triples, con las estadísticas previstas. Quedan pendientes la comprobación de carga y consultas sobre el KG completo en GraphDB, la validación SHACL y la evaluación final (P8). El namespace público y el alcance de la armonización se acordarán con el tutor.

- [Roadmap](docs/roadmap.md) y [decisiones](docs/decisions.md).
- [Requisitos y preguntas de competencia](docs/design/requirements.md).
- [Diseño de la ontología](docs/design/ontology_design.md).
- [Política de IRIs](docs/design/iri_policy.md) y [mapeo de datos](docs/design/data_mapping.md).
- [Diagramas](docs/design/diagrams/diagramas_empkg.md) y [prueba inicial P3](docs/design/p3_abox.md).
- [Fundamentos bioinformáticos](docs/notes/emp_bioinformatics_fundamentals.md), [ingeniería ontológica](docs/notes/ontology_engineering.md) y [apuntes ABD](docs/notes/abd_empkg-lite.md).
- [Propuesta original](docs/original_project_proposal.md): antecedente histórico, no especificación vigente.
