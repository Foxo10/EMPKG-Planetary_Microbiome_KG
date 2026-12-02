# EMPKG-lite — Requisitos ontológicos iniciales

**Fecha:** 2026-12-02. **Estado:** requisitos de trabajo consolidados a partir del borrador de noviembre y las sesiones de diseño; pendientes de evaluación y ratificación final con el tutor.

## Propósito y alcance

Integrar muestras, estudios, ASVs, recuentos, contexto ambiental, anotaciones taxonómicas y procedencia de EMP Release 1 en un KG RDF/OWL consultable y reproducible. Fuentes: `emp_deblur_90bp.subset_2k.rare_5000.biom` y `emp_qiime_mapping_subset_2k.tsv`. Objetivo completo: 2.000 muestras, 155.002 ASVs, 858.173 pares positivos y 10.000.000 lecturas. El piloto no reduce ese alcance.

## Preguntas de competencia

| ID | Pregunta | Verificación |
|---|---|---|
| CQ01 | ¿A qué estudio pertenece una muestra y cuál es su categoría EMPO? | Comparar `study_id`, `empo_3` y jerarquía con TSV. |
| CQ02 | ¿Qué ASVs tienen recuento positivo en una muestra y cuántas lecturas tiene cada una? | Comparar pares y recuentos con BIOM en el dataset especificado. |
| CQ03 | ¿En qué muestras aparece una ASV y cómo se distribuyen sus recuentos por categoría ambiental? | Contrastar unión BIOM/TSV y agregados por categoría. |
| CQ04 | ¿Qué linaje taxonómico tiene asignado una ASV y cuál es la procedencia conocida? | Comparar lista original, prefijo interpretado, dataset y referencia documentada. |
| CQ05 | ¿En qué localizaciones se recogieron las muestras y qué información ambiental tienen disponible (incluido pH)? | Comparar etiquetas, coordenadas y mediciones disponibles con TSV. |
| CQ06 | ¿Cuál es la riqueza observada y el recuento total de lecturas de una muestra en un dataset? | Contar ASVs distintas con recuento positivo y sumar recuentos; comparar con BIOM. |

CQ01–CQ04 son el núcleo; CQ05–CQ06 añaden contexto y comprobaciones de integridad. CQ05 amplía el borrador anterior centrado en pH. CQ06 es una ampliación de trabajo, no una exigencia independiente confirmada por el tutor.

## Requisitos de calidad

- Preservar identificadores, secuencias, etiquetas y anotación taxonómica original; conservar procedencia y distinguir referencia documentada de verificación interna.
- Recuentos son lecturas procesadas, no células; no interpretar ausencia de triple como cero biológico. En un fragmento parcial no esperar 5.000 lecturas por muestra.
- No imputar ausencias; distinguir cero y desconocido; truncar linajes estructurados al primer rango desconocido y registrar etiquetas descartadas.
- IRIs deterministas, unicidad de la clave de observación y separación ontología/ABox/shapes; verificar contra fuentes, OWL y SHACL según responsabilidades.
- Ingesta completa y preguntas verificadas: criterios cuantitativos en [data_mapping.md](data_mapping.md). Medir volumen, tiempos y recursos antes de escalar.

## Fuera del alcance inicial

Reprocesamiento FASTQ, inferencias ecológicas no sustentadas, todas las columnas del TSV, equivalencias externas no verificadas y armonización LLM. Esta última queda para la fase posterior a un KG operativo, no se elimina de la propuesta.

## Estado del hito

Diseño candidato, P1/P2, ABox P3 y pruebas OWL P4 completados según las ejecuciones del autor. P7 ha generado el conjunto completo con los totales previstos. Pendientes validación SHACL, consultas sobre el KG completo y comprobación de carga en GraphDB. La revisión de la documentación y la reunión del 2 de diciembre no equivalen a aceptar automáticamente todos los axiomas ni a declarar un KG operativo.
