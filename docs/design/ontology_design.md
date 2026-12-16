# EMPKG-lite — Diseño ontológico inicial

La [ontología `0.1.0-draft`](../../ontology/empkg.ttl) contiene 315 tripletas, 12 clases (10 locales y 2 externas), 13 propiedades de objeto (10 locales y 3 externas), 22 propiedades de datos y 18 restricciones. Los individuos se almacenan en grafos de datos separados.

## Diseño por módulos

![Modelo integrado](diagrams/02_modelo_global.svg)

- **A. Observaciones.** `ReadCountObservation` relaciona una muestra (`Sample`), una variante (`ASV`) y un conjunto de datos (`Dataset`) con el recuento de lecturas. Cada muestra pertenece a un estudio (`Study`).
- **B. Contexto ambiental.** `EMPOCategory` representa la clasificación local como conceptos SKOS. Las etiquetas y las mediciones son literales. `SamplingLocationRecord` conserva el registro geográfico de cada muestra. El campo `country` también contiene regiones y océanos.
- **C. Taxonomía.** `TaxonomicAssignment` conserva la anotación original, su referencia (`TaxonomicReference`) y el linaje de conceptos locales (`Taxon`). Greengenes 13.8 es la referencia de trabajo. La configuración histórica exacta sigue sin confirmarse.

## Clases y definiciones

Las definiciones en inglés proceden de los comentarios de la ontología.

| Clase | Superclase nombrada | Definición |
|---|---|---|
| `skos:Concept` | owl:Thing (implícita) | Término externo reutilizado |
| `skos:ConceptScheme` | owl:Thing (implícita) | Término externo reutilizado |
| `empkg:ASV` | owl:Thing (implícita) | An amplicon sequence variant inferred from sequencing reads after error correction. |
| `empkg:Dataset` | owl:Thing (implícita) | A collection of processed data with a defined origin and processing context. |
| `empkg:EMPOCategory` | skos:Concept | A category in the environmental classification system used by the Earth Microbiome Project. |
| `empkg:ReadCountObservation` | owl:Thing (implícita) | A record representing the positive read count of an amplicon sequence variant in a particular sample and processed dataset. |
| `empkg:Sample` | owl:Thing (implícita) | A portion of biological or environmental material collected for analysis. |
| `empkg:SamplingLocationRecord` | owl:Thing (implícita) | A record of the geographical location associated with the collection of a sample, as reported in the source metadata. |
| `empkg:Study` | owl:Thing (implícita) | A scientific investigation from which one or more samples originate. |
| `empkg:Taxon` | skos:Concept | A taxonomic concept identified within a particular reference classification and its recorded lineage. |
| `empkg:TaxonomicAssignment` | owl:Thing (implícita) | A record of the taxonomic classification assigned to an amplicon sequence variant in a source dataset. |
| `empkg:TaxonomicReference` | skos:ConceptScheme | A versioned taxonomic classification scheme used as a reference for assigning taxonomy to sequences. |

## Object Properties

| Propiedad | Domain | Range |
|---|---|---|
| `skos:broader` | — | — |
| `skos:hasTopConcept` | — | — |
| `skos:inScheme` | — | — |
| `empkg:assignmentForASV` | empkg:TaxonomicAssignment | empkg:ASV |
| `empkg:assignmentSourceDataset` | empkg:TaxonomicAssignment | empkg:Dataset |
| `empkg:belongsToStudy` | empkg:Sample | empkg:Study |
| `empkg:hasASV` | empkg:ReadCountObservation | empkg:ASV |
| `empkg:hasAssignedTaxon` | empkg:TaxonomicAssignment | empkg:Taxon |
| `empkg:hasEMPOCategory` | empkg:Sample | empkg:EMPOCategory |
| `empkg:hasSample` | empkg:ReadCountObservation | empkg:Sample |
| `empkg:hasSamplingLocation` | empkg:Sample | empkg:SamplingLocationRecord |
| `empkg:sourceDataset` | empkg:ReadCountObservation | empkg:Dataset |
| `empkg:usesTaxonomicReference` | empkg:TaxonomicAssignment | empkg:TaxonomicReference |

## Data Properties

| Propiedad | Domain | Range |
|---|---|---|
| `empkg:altitudeMeters` | empkg:Sample | xsd:decimal |
| `empkg:country` | empkg:SamplingLocationRecord | xsd:string |
| `empkg:depthMeters` | empkg:Sample | xsd:decimal |
| `empkg:elevationMeters` | empkg:Sample | xsd:decimal |
| `empkg:empoLevel` | empkg:EMPOCategory | xsd:nonNegativeInteger |
| `empkg:envBiomeLabel` | empkg:Sample | xsd:string |
| `empkg:envFeatureLabel` | empkg:Sample | xsd:string |
| `empkg:envMaterialLabel` | empkg:Sample | xsd:string |
| `empkg:hasPH` | empkg:Sample | xsd:decimal |
| `empkg:hasSampleID` | empkg:Sample | xsd:string |
| `empkg:hasSequence` | empkg:ASV | xsd:string |
| `empkg:hasStudyID` | empkg:Study | xsd:string |
| `empkg:latitude` | empkg:SamplingLocationRecord | xsd:decimal |
| `empkg:longitude` | empkg:SamplingLocationRecord | xsd:decimal |
| `empkg:oxygenMgPerL` | empkg:Sample | xsd:decimal |
| `empkg:rawTaxonomicLineage` | empkg:TaxonomicAssignment | xsd:string |
| `empkg:readCount` | empkg:ReadCountObservation | xsd:positiveInteger |
| `empkg:referenceName` | empkg:TaxonomicReference | xsd:string |
| `empkg:referenceVersion` | empkg:TaxonomicReference | xsd:string |
| `empkg:salinityPSU` | empkg:Sample | xsd:decimal |
| `empkg:taxonRank` | empkg:Taxon | xsd:string |
| `empkg:temperatureCelsius` | empkg:Sample | xsd:decimal |

## Restricciones OWL (SubClassOf)

| Clase | Expresión Manchester |
|---|---|
| empkg:ASV | `empkg:hasSequence exactly 1 xsd:string` |
| empkg:EMPOCategory | `empkg:empoLevel exactly 1 xsd:nonNegativeInteger` |
| empkg:ReadCountObservation | `empkg:hasASV exactly 1 empkg:ASV` |
| empkg:ReadCountObservation | `empkg:hasSample exactly 1 empkg:Sample` |
| empkg:ReadCountObservation | `empkg:readCount exactly 1 xsd:positiveInteger` |
| empkg:ReadCountObservation | `empkg:sourceDataset exactly 1 empkg:Dataset` |
| empkg:Sample | `empkg:belongsToStudy exactly 1 empkg:Study` |
| empkg:Sample | `empkg:hasEMPOCategory exactly 1 empkg:EMPOCategory` |
| empkg:Sample | `empkg:hasSampleID exactly 1 xsd:string` |
| empkg:Sample | `empkg:hasSamplingLocation max 1 empkg:SamplingLocationRecord` |
| empkg:Study | `empkg:hasStudyID exactly 1 xsd:string` |
| empkg:Taxon | `empkg:taxonRank exactly 1 xsd:string` |
| empkg:TaxonomicAssignment | `empkg:assignmentForASV exactly 1 empkg:ASV` |
| empkg:TaxonomicAssignment | `empkg:assignmentSourceDataset exactly 1 empkg:Dataset` |
| empkg:TaxonomicAssignment | `empkg:rawTaxonomicLineage exactly 1 xsd:string` |
| empkg:TaxonomicAssignment | `empkg:usesTaxonomicReference exactly 1 empkg:TaxonomicReference` |
| empkg:TaxonomicReference | `empkg:referenceName exactly 1 xsd:string` |
| empkg:TaxonomicReference | `empkg:referenceVersion exactly 1 xsd:string` |

## Disjunciones

- Grupo mutuamente disjunto: empkg:ASV, empkg:Dataset, empkg:ReadCountObservation, empkg:Sample, empkg:Study.
- Grupo mutuamente disjunto: empkg:ASV, empkg:Taxon, empkg:TaxonomicAssignment, empkg:TaxonomicReference.
- `empkg:ReadCountObservation` disjunto de `empkg:TaxonomicAssignment`.

Los dominios y rangos permiten inferir tipos. Bajo el supuesto de mundo abierto, una cardinalidad mínima en OWL no exige que el valor figure explícitamente en el grafo. Esa comprobación corresponde a SHACL. Las consultas recorren los enlaces `skos:broader` almacenados en los datos.

## Documentación y evaluación

El [caso de prueba P3](p3_abox.md) recoge las comprobaciones con HermiT. Los [diagramas](diagrams/diagramas_empkg.md), la [política de identidad](iri_policy.md) y el [mapeo](data_mapping.md) describen la generación de instancias. Los [requisitos](requirements.md) enlazan cada pregunta con su consulta SPARQL.
