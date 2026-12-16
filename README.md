# EMPKG-lite — Earth Microbiome Project Knowledge Graph

Trabajo de Fin de Grado orientado a la construcción de un grafo de conocimiento de comunidades microbianas a partir de datos del [Earth Microbiome Project (EMP)](https://earthmicrobiome.org/).

## Objetivo

Integrar información metataxonómica y metadatos ambientales en un modelo semántico consultable, que permita relacionar muestras, variantes de secuencia, anotaciones taxonómicas, recuentos de lecturas, estudios y contexto ambiental. El proyecto busca preservar la identidad, el significado y la procedencia de los datos, reutilizando ontologías de referencia cuando resulte adecuado.

EMPKG-lite cubre las 2.000 muestras del subconjunto `subset_2k` de EMP Release 1.

## Datos de partida

Las dos fuentes de `subset_2k` comparten el identificador de muestra.

| Archivo | Contenido |
|---|---|
| `emp_deblur_90bp.subset_2k.rare_5000.biom` | Matriz dispersa de recuentos de ASVs y anotaciones taxonómicas |
| `emp_qiime_mapping_subset_2k.tsv` | Metadatos de las muestras, estudios y ambientes |

El [notebook de exploración](notebooks/00_explore_biom.ipynb) recoge las características del subconjunto.

| Característica | Valor |
|---|---:|
| Muestras | 2.000 |
| ASVs distintas | 155.002 |
| Longitud de secuencia | 90 bases |
| Pares ASV-muestra con recuento positivo | 858.173 |
| Lecturas por muestra tras rarefacción | 5.000 |
| Categorías EMPO de nivel 3 | 17 |
| Columnas del mapping file | 76 |

Los recuentos corresponden a lecturas procesadas de amplicones del gen 16S rRNA. Una ASV es una variante de secuencia. Su detección no permite estimar directamente el número de células ni identificar por sí sola una especie.

## Metodología

El diseño sigue el enfoque *Ontology First* y parte de las [preguntas de competencia](docs/design/requirements.md). Las pruebas con instancias, el razonamiento en Protégé y las consultas SPARQL permiten contrastar el modelo con las fuentes.

```mermaid
flowchart TD
    A[Exploración de datos y dominio] --> B[Preguntas de competencia]
    B --> C[Ontología OWL en Protégé]
    C --> D[Instancias de prueba y razonamiento]
    D --> E[Mapeo de datos y generación RDF con Python]
    F[BIOM y mapping file] --> E
    E --> G[GraphDB]
    G --> H[Consultas SPARQL]
    E -.-> J[Validación SHACL pendiente]
    J -.-> I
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
| SHACL | Validación estructural prevista para P5 |

Las jerarquías EMPO y taxonómica se representan mediante conceptos locales y propiedades SKOS. El grafo conserva las etiquetas ambientales originales. El mapeo con ENVO y NCBITaxon y la posible intervención de modelos de lenguaje (LLM) quedan fuera de esta versión.

## Instalación y descarga de datos

La instalación requiere Conda. Ejecuta los comandos desde la raíz del repositorio.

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

Con las fuentes descargadas, el valor de `LEVEL` en `scripts/build_kg.py` determina la población que se genera.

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

## GraphDB y consultas SPARQL

Los repositorios locales `empkg-level3` y `empkg-level4` contienen las poblaciones de 17 y 2.000 muestras, respectivamente. Ambos niveles utilizan los mismos identificadores de origen.

Para reproducir la carga en GraphDB Workbench, crea un repositorio vacío para cada nivel. Importa [la ontología](ontology/empkg.ttl) y una única población del nivel elegido. El generador principal produce `data/processed/empkg_level3.nt` o `data/processed/empkg_level4.nt`. En las pruebas de GraphDB Desktop se usaron las poblaciones Turtle (`.ttl`) generadas con `scripts/build_kg_ttl.py`.

En la vista **SPARQL**, selecciona el repositorio y ejecuta el contenido de uno de los [ocho archivos de consulta](queries/). Las [seis preguntas de competencia](docs/design/requirements.md) incluyen los parámetros de ejemplo y los resultados de referencia.

Una comprobación rápida consiste en ejecutar CQ02 para `1001.SKB2` y localizar la misma muestra en CQ06. En ambos niveles, las 1.051 ASV de CQ02 suman 5.000 lecturas. La fila de CQ06 debe reproducir ambas cifras.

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

La medición corresponde a la generación local de N-Triples del nivel 4. El recuento excluye las tripletas de la ontología y las inferencias. El tiempo de importación en GraphDB se mide por separado. Véase el [mapeo de datos](docs/design/data_mapping.md).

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
├── queries/                   # CQ01–CQ06 en ocho archivos SPARQL
├── scripts/
│   ├── download_data.py
│   ├── inspect_data.py
│   ├── build_kg.py             # Pipeline principal (N-Triples)
│   ├── build_kg_nt.py          # Versión previa experimental
│   └── build_kg_ttl.py         # Generación alternativa en Turtle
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

El generador principal es `scripts/build_kg.py`. La [ABox experimental](tests/fixtures/empkg_test.ttl) está versionada para las pruebas. Las poblaciones generadas se guardan en `data/processed/`, fuera de Git.

## Comprobar identidad y normalización

```bash
conda activate empkg
PYTHONPATH=src python -m unittest discover -s tests -v
```

El [notebook de identidad](notebooks/01_resource_identity.ipynb) comprueba las claves de los recursos. Las pruebas unitarias cubren la normalización de los datos de entrada.

## Estado y documentación

La ontología `0.1.0-draft` se ha probado con una ABox reducida en Protégé. El generador cubre las 2.000 muestras y las consultas CQ01–CQ06 se han contrastado con el BIOM y el TSV para los casos descritos. Quedan pendientes la validación SHACL, el registro de la configuración de inferencia y la evaluación de rendimiento en GraphDB.

- [Roadmap](docs/roadmap.md) y [decisiones](docs/decisions.md).
- [Requisitos y preguntas de competencia](docs/design/requirements.md).
- [Diseño de la ontología](docs/design/ontology_design.md).
- [Política de IRIs](docs/design/iri_policy.md) y [mapeo de datos](docs/design/data_mapping.md).
- [Diagramas](docs/design/diagrams/diagramas_empkg.md) y [prueba inicial P3](docs/design/p3_abox.md).
- [Fundamentos bioinformáticos](docs/notes/emp_bioinformatics_fundamentals.md), [ingeniería ontológica](docs/notes/ontology_engineering.md) y [apuntes ABD](docs/notes/abd_empkg-lite.md).
- [Propuesta original del TFG](docs/original_project_proposal.md).
