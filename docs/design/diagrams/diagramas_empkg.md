# EMPKG-lite — Diagramas de diseño ontológico

**Versión:** 0.1.0-draft · 1 de diciembre de 2026

Recopilación reconstruida de los diagramas de las sesiones de diseño, contrastada con `empkg(5).ttl`. No es una nueva versión de la ontología ni una certificación de razonamiento. Se han simplificado o redibujado los gráficos para su consulta y uso en GitHub. Las flechas de propiedades describen relaciones entre individuos, no axiomas de inclusión.

## 1. Integración de las fuentes EMP

![1. Integración de las fuentes EMP](01_fuentes.svg)

El BIOM aporta 155.002 ASVs de 90 bases y 858.173 pares positivos (10.000.000 lecturas); el TSV aporta metadatos de 2.000 muestras. Las cifras proceden de las salidas guardadas del notebook. Se une por el ID completo de muestra, no por el ID de estudio. Una ASV no es una especie ni un microorganismo individual.

## 2. Modelo conceptual integrado (módulos A, B y C)

![2. Modelo conceptual integrado (módulos A, B y C)](02_modelo_global.svg)

Las flechas son relaciones entre individuos de las clases, no relaciones de subclase. El esquema resume las Object Properties del archivo revisado; skos:inScheme se reutiliza sin dominio/rango local. Se omiten los literales y los enlaces jerárquicos para facilitar la lectura. Los módulos son conceptuales, no tres ontologías independientes.

## 3. Módulo A — Observaciones y cardinalidades

![3. Módulo A — Observaciones y cardinalidades](03_modulo_a.svg)

Cada observación representa una celda positiva de una tabla BIOM: una muestra, una ASV, un dataset y un recuento. Todas las relaciones a recursos de este esquema son N:1 desde su origen. El número de lecturas es un literal, no un recurso. Sample, Study y ASV tienen también exactamente un identificador de muestra, de estudio o secuencia, respectivamente. La clave lógica de generación propuesta para observaciones es (dataset, muestra, ASV); no se ha declarado owl:hasKey.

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

La primera ASV tiene seis rangos conocidos y s__ vacío. No se crea un taxón Unknown ni se afirma que la especie no exista. Las flechas entre taxones son skos:broader; todas las flechas de la asignación son hasAssignedTaxon. Si falta un rango intermedio, el enlace puede representar el ancestro conocido más próximo, no necesariamente el padre inmediato. Identidad propuesta de cada concepto: referencia, rango y ruta completa hasta ese rango, conservando posiciones ausentes.

## 9. Arquitectura de población y evaluación

![9. Arquitectura de población y evaluación](09_arquitectura.svg)

Arquitectura prevista, no ingesta realizada. HermiT comprueba consistencia y satisfacibilidad en el esquema y datos pequeños; SHACL comprueba presencia, cardinalidad y tipo de literales en el grafo. GraphDB debe configurarse con un régimen de inferencia apropiado y no se presupone que reproduzca toda la semántica OWL DL de HermiT. Las consultas SPARQL se contrastarán con el BIOM y TSV originales.

## Antes de la ingesta

- Sustituir el grupo de disjunción ampliado por el grupo local ASV, Taxon, TaxonomicAssignment y TaxonomicReference; mantener el grupo original y la disjunción ReadCountObservation/TaxonomicAssignment.
- Revisar consistencia y satisfacibilidad tras guardar en Protégé.
- Fijar namespaces y política determinista de IRIs; `example.org` sigue siendo provisional.
- Probar una pequeña ABox con casos positivos, ausentes y taxonomía incompleta; validar con SHACL y contrastar con SPARQL.

Fuentes: `empkg(5).ttl`, `00_explore_biom(2).ipynb` (resultados recogidos en los apuntes), `emp_bioinformatics_fundamentals(2).md`, [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/), [SKOS Reference](https://www.w3.org/TR/skos-reference/), [W3C N-ary Relations](https://www.w3.org/TR/swbp-n-aryRelations/).
