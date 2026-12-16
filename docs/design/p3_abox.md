# P3 — Primera ABox experimental

## Objetivo

La [ABox experimental](../../tests/fixtures/empkg_test.ttl) reúne un ejemplo de los tres módulos del modelo. Importa [la ontología](../../ontology/empkg.ttl) y contiene las observaciones de una sola ASV en dos muestras.

## Caso de prueba

La primera ASV del BIOM tiene 90 bases, dos celdas positivas y 19 lecturas. El TSV registra ambas muestras en el estudio 1627, categoría Sediment (saline) y camino EMP sample / Free-living / Saline / Sediment (saline).

| Campo | 1627.LMC | 1627.ZCCK1 |
|---|---|---|
| Recuento para esta ASV | 1 | 18 |
| pH | 8.4 | 8.72 |
| Latitud / longitud | 34.59 / 80.37 | 32.58 / 82.21 |
| País | GAZ:China | GAZ:China |
| Bioma / feature / material | Small lake biome / lake / sediment | Small lake biome / lake / sediment |
| Profundidad / altitud / elevación (m) | 0.025 / 0.0 / 4933 | 0.025 / 0.0 / 4400 |
| Temperatura, salinidad y oxígeno | ausentes | ausentes |

Taxonomía: Bacteria / Proteobacteria / Gammaproteobacteria / Alteromonadales / Alteromonadaceae / Marinimicrobium; especie ausente. Conservar lista original JSON y referencia de trabajo Greengenes 13.8 (procedencia documental, no confirmada internamente en BIOM).

## Construcción incremental

1. Crear una ontología nueva con IRI `https://example.org/empkg/test`, importar la ontología principal seleccionando su archivo local (no depender de una descarga de example.org), guardarla como fixture de prueba. Alternativamente, usar el fixture preparado y resolver su `owl:imports` al mismo archivo. No añadir individuos a la ontología principal. Si Protégé ofrece importar o resolver una IRI, comprobar que el documento importado tiene la IRI `https://example.org/empkg/ontology`. El mecanismo exacto de resolución depende de la instalación; se puede crear un catálogo local mediante Protégé.
2. Crear Dataset, Study y dos Sample. Usar IRIs de P1 (véase prefijos del fixture); declarar tipos, IDs y relación belongsToStudy. La cardinalidad de EMPO todavía no estará materializada al principio; no es error lógico automático bajo OWA.
3. Crear una ASV, conservar hasSequence, y dos ReadCountObservation con hasSample, hasASV, sourceDataset, readCount. Usar `xsd:positiveInteger` explícito, no un número sin tipo. Comparar IRIs generadas por identifiers.py.
4. Crear esquema EMPO y cuatro categorías, empoLevel con `xsd:nonNegativeInteger`, skos:broader del hijo al padre, inScheme y hasTopConcept. Enlazar cada Sample solo a la categoría terminal. Añadir etiquetas ambientales y registros geográficos independientes. Conservar cero y omitir valores ausentes.
5. Crear TaxonomicReference y TaxonomicAssignment, guardar los siete valores originales como JSON xsd:string y conectar los seis conceptos de Taxon con la asignación y su esquema. Reutilizar cada concepto por camino; no crear un taxón de especie vacío.
6. Guardar la ABox y comprobar que la ontología principal no ha cambiado. Seleccionar la ontología de pruebas como activa y verificar su clausura de imports. No usar la ABox experimental como población completa.

## Criterios de aceptación del fixture inicial

| Entidad | Cantidad |
|---|---:|
| Sample | 2 |
| Study | 1 |
| ASV | 1 |
| ReadCountObservation | 2 |
| Dataset | 1 |
| EMPOCategory | 4 |
| ConceptScheme EMPO | 1 |
| SamplingLocationRecord | 2 |
| TaxonomicAssignment | 1 |
| Taxon | 6 |
| TaxonomicReference | 1 |
| Total | 22 |

116 tripletas explícitas (114 datos/anotaciones y dos axiomas de cabecera). El total puede variar al guardar con Protégé si añade declaraciones `owl:NamedIndividual` u otras anotaciones; comprobar hechos, no solamente el número. 3 enlaces EMPO broader, 5 taxonómicos broader, 6 enlaces hasAssignedTaxon; suma de recuentos 19. El esquema y los conceptos se tipifican explícitamente con sus clases locales; sus supertipos SKOS se infieren con la ontología. 1 lectura y 18 son recuentos parciales por muestra, no riqueza ni profundidad de las muestras completas.

Se ha comprobado lectura Turtle, igualdad de tripletas tras reserializar, dominios y rangos de propiedades locales explícitas, restricciones de cardinalidad de los individuos presentes, grupos de disjunción sobre tipos explícitos y suma de recuentos contra la fuente. No es una comprobación completa de consistencia OWL, ni validación SHACL.

## Pruebas de razonamiento (P4)

HermiT comprobó la consistencia de la ABox original en Protégé. Las pruebas sobre copias del ejemplo cubrieron tres modificaciones.

| Modificación | Propiedad examinada |
|---|---|
| Declarar la misma instancia como `Sample` y `ASV` | Disjunción entre clases. |
| Añadir un segundo valor numérico distinto a `readCount` | Cardinalidad máxima de un recuento por observación. |
| Retirar el enlace `hasSample` de una observación | La falta de un enlace explícito es compatible con el supuesto de mundo abierto. |

El tercer caso permite contrastar OWL con una futura forma SHACL que exija al menos un enlace explícito a la muestra. El nivel 1 del generador reproduce las 114 tripletas de datos de la ABox.
