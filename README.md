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
| RDF, Turtle y RDFLib | Representación y generación automatizada de datos RDF |
| SKOS | Clasificaciones EMPO y taxonomía de origen |
| GraphDB | Almacenamiento y explotación del grafo |
| SPARQL | Consultas y comprobación de requisitos |
| SHACL | Validación de la calidad y estructura de los datos RDF |

Se reutilizan términos SKOS sin importar el vocabulario completo. Las correspondencias verificadas con ENVO y NCBITaxon, y la armonización LLM, se aplazan hasta disponer de un KG operativo.

## Reproducir la exploración

Desde la raíz del repositorio, con Conda instalado:

```bash
conda env create -f environment.yml
conda activate empkg
python scripts/download_data.py
python scripts/inspect_data.py
jupyter lab
```

Si el entorno `empkg` ya existe, basta con activarlo; para sincronizarlo con la definición del repositorio se puede ejecutar `conda env update -f environment.yml --prune`.

Abrir `notebooks/00_explore_biom.ipynb` y ejecutar sus celdas. El script de inspección genera informes de diagnóstico en `data/inspection/`; no constituye una validación exhaustiva. El notebook no modifica los datos de origen.

Los archivos originales se descargan en `data/raw/` desde [EMP Release 1](https://ftp.microbio.me/emp/release1/). Los datos de origen y los artefactos generados en `data/processed/` y `data/inspection/` no se versionan en Git.

## Estructura de trabajo (diseño inicial)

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
│   └── inspect_data.py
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

La estructura incluye los archivos locales de trabajo y la ABox de referencia P3, aún pendientes de integración y revisión en Git. La población completa y sus artefactos generados no se versionarán. El fixture pequeño y reproducible sí se propone versionar como prueba.

## Comprobar identidad y normalización

```bash
conda activate empkg
PYTHONPATH=src python -m unittest discover -s tests -v
```

Ejecutar también `notebooks/01_resource_identity.ipynb`. P1 y P2 se han ejecutado localmente sin errores.

## Estado y documentación

La exploración y el diseño inicial (módulos A, B y C) están completados. La ontología candidata `0.1.0-draft` contiene 10 clases propias, 2 externas, 13 propiedades de objeto, 22 propiedades de datos y 18 restricciones OWL. Se han definido la identidad y el mapeo estructural (P1 y P2). La ABox pequeña de P3 es una referencia comprobada estructuralmente, pendiente de evaluación en Protégé y GraphDB. No existe todavía una ingesta completa verificada ni un KG operativo en GraphDB.

- [Roadmap](docs/roadmap.md) y [decisiones](docs/decisions.md).
- [Requisitos y preguntas de competencia](docs/design/requirements.md).
- [Diseño de la ontología](docs/design/ontology_design.md).
- [Política de IRIs](docs/design/iri_policy.md) y [mapeo de datos](docs/design/data_mapping.md).
- [Diagramas](docs/design/diagrams/diagramas_empkg.md) y [prueba inicial P3](docs/design/p3_abox.md).
- [Fundamentos bioinformáticos](docs/notes/emp_bioinformatics_fundamentals.md), [ingeniería ontológica](docs/notes/ontology_engineering.md) y [apuntes ABD](docs/notes/abd_empkg-lite.md).
- [Propuesta original](docs/original_project_proposal.md): antecedente histórico, no especificación vigente.
