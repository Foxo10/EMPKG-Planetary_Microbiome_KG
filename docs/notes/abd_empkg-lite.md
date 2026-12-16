# Apuntes de Administración de Bases de Datos aplicados a EMPKG-lite

Estos apuntes recogen el primer boceto del grafo a partir de `sample_table.csv`. Los nombres de entidades y relaciones de las secciones 1–3 pertenecen a esa propuesta. El [diseño vigente](../design/ontology_design.md) utiliza directamente el BIOM y el TSV.

## Tema ABD 1 — NoSQL y grafos aplicados a EMPKG-lite

El modelo relacional representa los datos como tablas, filas y columnas. Es útil para la limpieza inicial del EMP, pero el objetivo del TFG requiere representar relaciones entre muestras, estudios, localizaciones, entornos, taxones y ontologías. Por eso el proyecto evoluciona desde `sample_table.csv` hacia un Knowledge Graph.

### Primer boceto

El boceto inicial partía de `sample_table.csv` y contemplaba los siguientes tipos de nodos.

- `Sample`
- `Study`
- `Location`
- `EnvironmentalFeature`
- `EnvironmentalMaterial`
- `Biome`
- `Taxon`
- `TaxonOccurrence`

Relaciones iniciales:

- `belongsToStudy`
- `wasCollectedAt`
- `hasEnvironment`
- `hasMaterial`
- `hasBiome`
- `hasObservation`
- `taxon`
- `relativeAbundance`

### Criterio de modelado

Un campo se convierte en nodo cuando representa una entidad reutilizable, enlazable o mapeable a una ontología. Un campo se deja como literal cuando es un valor simple, como `ph`, `temperature_deg_c`, `latitude_deg` o `longitude_deg`.

## Tema ABD 2 — Modelado inicial del grafo EMPKG-lite

### Objetivo

Diseñar el modelo conceptual del Knowledge Graph antes de generar RDF o cargar datos en GraphDB.

### Modelo mínimo

Nodos iniciales:

- `Sample`
- `Study`
- `Location`
- `Environment`
- `Taxon`
- `TaxonOccurrence`

Relaciones iniciales:

- `Sample -> Study` mediante `belongsToStudy`
- `Sample -> Location` mediante `wasCollectedAt`
- `Sample -> Environment` mediante `hasEnvironment`
- `Sample -> TaxonOccurrence` mediante `hasTaxonOccurrence`
- `TaxonOccurrence -> Taxon` mediante `observedTaxon`

### Alternativas estudiadas para el prototipo

- Los campos `ph`, `temperature_deg_c`, `salinity_psu` y `oxygen_mg_per_l` se plantearon inicialmente como propiedades numéricas de `Sample`.
- Las coordenadas y datos espaciales se agrupaban en un nodo `Location`.
- Los campos `env_biome`, `env_feature`, `env_material` y `empo_3` se contemplaron inicialmente como texto original dentro de `Environment`.
- El mapeo a ENVO se aplazó para evitar crear nodos duplicados a partir de cadenas no normalizadas.
- Las abundancias microbianas se propusieron como atributos de un nodo intermedio `TaxonOccurrence`, porque la relación entre muestra y taxón tiene propiedades propias como `abundance` o `relative_abundance`.

## Tema ABD 3 — RDF aplicado a EMPKG-lite

### Idea principal

Una tripleta RDF tiene sujeto, predicado y objeto. Se pueden usar IRIs para identificar muestras y estudios, y literales tipados para representar mediciones.

### Decisión inicial

El diseño preliminar limitaba el RDF a los metadatos de cuatro tipos de recursos.

- `Sample`
- `Study`
- `Location`
- `Environment`

### Mapeo inicial

- `sample_id` → URI de `Sample`
- `study_id` → URI de `Study`
- `country`, `latitude_deg`, `longitude_deg` → `Location`
- `env_biome`, `env_feature`, `env_material`, `empo_3` → `Environment`
- `ph`, `temperature_deg_c`, `salinity_psu`, `oxygen_mg_per_l` → literales numéricos de `Sample`

### Criterio de generación

Cuando una medición falta en el TSV, se omite la tripleta de esa propiedad. Un cero explícito sí se conserva.

### Del prototipo al modelo vigente

La [transformación actual](../design/data_mapping.md) conserva el recuento por muestra, ASV y conjunto de datos en `ReadCountObservation`. La anotación taxonómica se representa por separado en `TaxonomicAssignment`. Las [consultas CQ02 y CQ04](../design/requirements.md) permiten comprobar esa distinción.
