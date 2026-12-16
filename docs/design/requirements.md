# EMPKG-lite — Requisitos ontológicos iniciales

## Alcance

Las seis preguntas relacionan los recuentos y las anotaciones del BIOM con los metadatos de las muestras del TSV de EMP Release 1. Cada observación corresponde a una combinación de conjunto de datos, muestra y ASV. Los [criterios de transformación](data_mapping.md) especifican la procedencia de cada propiedad.

## Preguntas de competencia

| ID | Pregunta | Consultas | Referencia para la comprobación |
|---|---|---|---|
| CQ01 | ¿A qué estudio pertenece cada muestra y cuál es su clasificación EMPO? | [Estudio y EMPO](../../queries/CQ01_sample_study_empo.rq) | `study_id` y niveles EMPO 3, 2 y 1 del TSV. |
| CQ02 | ¿Qué ASV tienen recuento positivo en una muestra y cuántas lecturas tiene cada una? | [Recuentos por ASV](../../queries/CQ02_sample_asv_read_counts.rq) | Columna de la muestra en el BIOM. |
| CQ03 | ¿En qué muestras aparece una ASV y cómo se distribuyen sus lecturas por ambiente? | [Detalle por muestra](../../queries/CQ03a_asv_reads_by_sample.rq) · [Resumen por EMPO 1](../../queries/CQ03b_asv_distribution_by_empo1.rq) | Fila de la ASV en el BIOM y clasificación ambiental del TSV. |
| CQ04 | ¿Qué linaje tiene asignado una ASV y de dónde procede? | [Anotación y procedencia](../../queries/CQ04a_asv_taxonomy_provenance.rq) · [Rangos conocidos](../../queries/CQ04b_asv_taxonomic_lineage.rq) | Lista taxonómica del BIOM y referencia de trabajo documentada. |
| CQ05 | ¿Dónde se recogió cada muestra y qué datos ambientales y fisicoquímicos tiene? | [Localización y ambiente](../../queries/CQ05_sample_location_environment.rq) | Etiquetas, coordenadas, mediciones y ausencias del TSV. |
| CQ06 | ¿Cuál es la riqueza observada de ASV y el total de lecturas por muestra y conjunto de datos? | [Riqueza y lecturas](../../queries/CQ06_sample_richness_total_reads.rq) | Número de ASV con recuento positivo y suma de lecturas por columna del BIOM. |

## Resultados de referencia de P6

CQ02 utiliza `1001.SKB2`. CQ03 y CQ04 comparten la secuencia de 90 bases indicada en `hasSequence`. Para cambiar el ejemplo hay que usar la misma secuencia en los cuatro archivos. CQ02 y CQ03 restringen las observaciones al conjunto `emp-release1-deblur-90bp-subset2k-rare5000`. CQ06 agrupa por conjunto de datos.

| Comprobación | Nivel 3 | Nivel 4 |
|---|---:|---:|
| CQ01 · muestras / estudios | 17 / 10 | 2.000 / 95 |
| CQ02 · ASV / lecturas de `1001.SKB2` | 1.051 / 5.000 | 1.051 / 5.000 |
| CQ03a · muestras con la ASV / lecturas | 10 / 272 | 614 / 41.566 |
| CQ03b · muestras positivas / lecturas en Free-living | 7 / 256 | 344 / 30.782 |
| CQ03b · muestras positivas / lecturas en Host-associated | 3 / 16 | 270 / 10.784 |
| CQ04a · asignaciones de la ASV | 1 | 1 |
| CQ04b · rangos con etiqueta de la ASV | 7 | 7 |
| CQ05 · muestras devueltas / con pH | 17 / 3 | 2.000 / 284 |
| CQ06 · muestras / lecturas totales | 17 / 85.000 | 2.000 / 10.000.000 |

Los valores de referencia proceden de una comprobación sin inferencias con RDF4J 5.3.1 para el nivel 3 en Turtle y Oxigraph 0.5.14 para el nivel 4 regenerado en N-Triples. Ambos grafos incluían la ontología. Las pruebas de GraphDB Desktop se hicieron en repositorios separados con poblaciones Turtle. La evaluación de configuración y rendimiento de GraphDB queda abierta.

### Interpretación

- CQ03a conserva el ambiente específico de cada muestra (EMPO 3). CQ03b agrupa por EMPO 1. La suma de ambos grupos reproduce el número de muestras positivas y las lecturas de CQ03a. Para calcular la prevalencia se necesita además el total de muestras de cada grupo.
- CQ04a conserva el linaje original. Greengenes 13.8 es la referencia de trabajo documentada. El BIOM no especifica la versión. CQ04b devuelve los rangos consecutivos conocidos hasta el primer hueco. Una asignación sin clasificación puede tener una fila en CQ04a y ninguna en CQ04b.
- CQ05 usa `OPTIONAL` para conservar los registros con metadatos parciales. La columna `?region` elimina el prefijo inicial `GAZ:` solo en la presentación.
- CQ06 cuenta ASV distintas y suma lecturas. Solo devuelve grupos con observaciones positivas. Las 5.000 lecturas esperadas por muestra se aplican a las muestras completas de esta tabla rarefaccionada.

## Requisitos de calidad

- Preservar identificadores, secuencias, etiquetas y anotación taxonómica original; conservar procedencia y distinguir referencia documentada de verificación interna.
- Recuentos son lecturas procesadas, no células; no interpretar ausencia de triple como cero biológico. En un fragmento parcial no esperar 5.000 lecturas por muestra.
- No imputar ausencias; distinguir cero y desconocido; truncar linajes estructurados al primer rango desconocido y registrar etiquetas descartadas.
- IRIs deterministas, unicidad de la clave de observación y separación ontología/ABox/shapes; verificar contra fuentes, OWL y SHACL según responsabilidades.
- Ingesta completa y preguntas verificadas: criterios cuantitativos en [data_mapping.md](data_mapping.md). Medir volumen, tiempos y recursos antes de escalar.

## Límites

El análisis se limita al subconjunto `subset_2k` y a las columnas descritas en el mapeo. Las consultas permiten comprobar datos y describir patrones. La evaluación de explicaciones ecológicas, el reprocesamiento de secuencias y las equivalencias con ontologías externas quedan fuera de estas seis preguntas.
