# EMPKG-lite — Diagramas de diseño ontológico

**Versión:** 0.1.0-draft · 1 de diciembre de 2026

Estos esquemas resumen el [modelo ontológico](../ontology_design.md). Las flechas de propiedades representan relaciones entre individuos.

## 1. Integración de las fuentes EMP

![1. Integración de las fuentes EMP](01_fuentes.svg)

El BIOM aporta 155.002 ASVs de 90 bases y 858.173 pares positivos (10.000.000 lecturas); el TSV aporta metadatos de 2.000 muestras. Las cifras proceden de las salidas guardadas del notebook. Se une por el ID completo de muestra, no por el ID de estudio. Una ASV no es una especie ni un microorganismo individual.

## 2. Modelo conceptual integrado (módulos A, B y C)

![2. Modelo conceptual integrado (módulos A, B y C)](02_modelo_global.svg)

Los tres módulos pertenecen a la misma ontología. El esquema omite los literales y los enlaces jerárquicos. La propiedad `skos:inScheme` se reutiliza sin declarar dominio ni rango locales.

## 3. Módulo A — Observaciones y cardinalidades

![3. Módulo A — Observaciones y cardinalidades](03_modulo_a.svg)

Cada observación representa una celda positiva de una tabla BIOM: una muestra, una ASV, un dataset y un recuento. Todas las relaciones a recursos de este esquema son N:1 desde su origen. El número de lecturas es un literal, no un recurso. Sample, Study y ASV tienen también exactamente un identificador de muestra, de estudio o secuencia, respectivamente. El generador identifica cada observación por el conjunto de datos, la muestra y la ASV. La ontología no declara `owl:hasKey`.

## 4. Patrón n-ario — Por qué no basta una relación directa

![4. Patrón n-ario — Por qué no basta una relación directa](04_relacion_naria.svg)

Ejemplo basado en la primera ASV del BIOM: 1 y 18 lecturas en dos muestras distintas. El nodo intermedio preserva qué recuento corresponde a qué pareja y a qué tabla. Una ausencia de observación no implica ausencia biológica; solo puede interpretarse como cero en la tabla si se conoce su dominio y completitud.

## 5. Módulo B — Clasificación y contexto ambiental

![5. Módulo B — Clasificación y contexto ambiental](05_modulo_b.svg)

EMPO se representa como clasificación asignada, mediante individuos SKOS. Las etiquetas env_* no se confunden con IRIs ENVO verificadas. La localización representa un registro de origen, no una identidad geográfica universal. Los valores ausentes no generan literales ni ceros ficticios. El requisito de categoría terminal de nivel 3 se validará mediante SHACL.

## 6. EMPO — Ejemplo de clasificación mediante SKOS

![6. EMPO — Ejemplo de clasificación mediante SKOS](06_empo_skos.svg)

Las categorías son individuos de EMPOCategory, subclase de skos:Concept. La jerarquía se recorre mediante skos:broader* en SPARQL (no equivale a rdfs:subClassOf). El esquema local reproduce los 24 conceptos observados en el subconjunto, incluidas 17 categorías terminales, no toda la ontología oficial. Las líneas discontinuas representan otras relaciones skos:inScheme.

## 7. Módulo C — Taxonomía y procedencia

![7. Módulo C — Taxonomía y procedencia](07_modulo_c.svg)

Una asignación es un registro de clasificación de una ASV en un dataset y referencia. Puede enlazar todos los taxones conocidos del linaje; no se exige un mínimo. Los taxones locales representan conceptos de la referencia, no organismos individuales ni equivalencias con NCBITaxon. La referencia Greengenes 13.8 está documentada en los apuntes del proyecto; debe conservarse su procedencia y comprobarse antes de atribuirla automáticamente a otras tablas. El linaje original se conserva como texto serializado.

## 8. Ejemplo taxonómico — Linaje incompleto

![8. Ejemplo taxonómico — Linaje incompleto](08_linaje.svg)

La primera ASV del BIOM tiene seis rangos conocidos. El campo `s__` está vacío. La asignación enlaza con cada taxón mediante `hasAssignedTaxon`. Los taxones consecutivos se conectan mediante `skos:broader`. El generador detiene la cadena en el primer rango desconocido y conserva el linaje original completo en `rawTaxonomicLineage`.

## 9. Arquitectura de población y evaluación

![9. Arquitectura de población y evaluación](09_arquitectura.svg)

El diagrama representa la arquitectura de diseño. En la implementación, la clasificación EMPO se genera dentro de cada población RDF. La validación SHACL está pendiente. Las comprobaciones con HermiT emplean una [ABox reducida](../p3_abox.md) y las consultas SPARQL se ejecutan sobre las [poblaciones de los niveles 3 y 4](../requirements.md).

## Referencias

- [Ontología de EMPKG-lite](../../../ontology/empkg.ttl) y [mapeo de las fuentes](../data_mapping.md).
- [Exploración del BIOM y del TSV](../../../notebooks/00_explore_biom.ipynb).
- [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/), [SKOS Reference](https://www.w3.org/TR/skos-reference/) y [W3C N-ary Relations](https://www.w3.org/TR/swbp-n-aryRelations/).
