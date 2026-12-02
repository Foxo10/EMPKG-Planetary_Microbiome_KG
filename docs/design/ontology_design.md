# EMPKG-lite — Diseño ontológico inicial

**Fecha:** 2026-12-02. **Estado:** candidato `0.1.0-draft`, pendiente de evaluación ABox, SHACL y GraphDB. Fuente de este inventario: `empkg(7).ttl` (copia adjunta; guardar localmente como `ontology/empkg.ttl`). 315 tripletas, 12 clases (10 locales y 2 externas), 13 Object Properties (10 locales y 3 externas), 22 Data Properties, 18 restricciones. No hay individuos nombrados en la ontología principal.

## Diseño por módulos

![Modelo integrado](diagrams/02_modelo_global.svg)

- **A:** Sample, Study, ASV, Dataset y ReadCountObservation. Una observación n-aria preserva una celda positiva de una tabla procesada; no confundir lecturas y organismos.
- **B:** EMPOCategory y SamplingLocationRecord. Clasificación local como conceptos SKOS con jerarquía explícita; etiquetas ambientales y medidas como literales, registros geográficos por fuente y muestra. El campo country también contiene regiones y océanos; aclarar comentario en una revisión posterior, sin cambiar ahora la ontología.
- **C:** Taxon, TaxonomicAssignment y TaxonomicReference. Asignación n-aria por ASV y dataset, referencia, anotación original y conceptos locales organizados en SKOS. No afirmar equivalencia con taxones biológicos externos. Greengenes 13.8 como referencia de trabajo, no configuración histórica confirmada.

## Clases y definiciones

Las definiciones siguientes se extraen de los comentarios de la ontología (inglés). No se modifica la TBox.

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

No se amplía la disjunción a todas las superclases externas de SKOS. Domain/Range infieren tipos; las cardinalidades son semánticas y, bajo OWA, no exigen que las tripletas estén explícitamente presentes. SHACL y Python verificarán datos observables, tipos, rangos, unicidad y cobertura. Los términos SKOS se declaran con IRIs oficiales sin importar todos sus axiomas; SPARQL recorrerá `skos:broader*`. No se presupone inferencia SKOS completa.

## Documentación y evaluación

[Diagramas explicados](diagrams/diagramas_empkg.md), [requisitos](requirements.md), [identidad](iri_policy.md), [mapeo](data_mapping.md). La evaluación del esquema con HermiT comunicada por el usuario no sustituye pruebas con datos. P3 utiliza un fixture independiente; P4 comprobará coherencia y contradicciones; P5/P6 comprobarán calidad y consultas. P7/P8 verificarán el dataset completo. Las correspondencias ENVO y NCBITaxon y la armonización LLM quedan para una fase posterior.
