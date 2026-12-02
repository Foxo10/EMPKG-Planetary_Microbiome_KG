# EMPKG-lite — Especificación de transformación de datos (P2)

**Estado:** mapeo implementado y población completa generada (P7). Pendiente evaluación del RDF mediante consultas y SHACL. **Actualizado:** 2026-12-02.

## 1. Contrato y alcance

Ontología: `ontology/empkg.ttl` (copia revisada `empkg(7).ttl`, 315 tripletas, 10 clases propias, 2 externas, 18 restricciones). Identidad: `src/empkg/identifiers.py` de P1. Mantener los namespaces experimentales y los criterios de identidad de P1. No modificar datos originales ni realizar armonización LLM, ENVO o NCBITaxon en esta iteración.

| Fuente de EMP Release 1 | SHA-256 |
|---|---|
| `emp_deblur_90bp.subset_2k.rare_5000.biom` | `90c4eb3e9223717b6c35b3d73ffb734083e3f7403f6951db4545c694879e92d6` |
| `emp_qiime_mapping_subset_2k.tsv` | `0e4a9d960ec7ccebc0dd4d7de9e4e4ab98abe52aad7f117ea3746d6ab2dd0d39` |

Fuente pública: [inventario EMP Release 1](https://github.com/biocore/emp/blob/master/data/ftp_contents.txt). BIOM HDF5 2.1, generado por QIIME 1.9.1, fecha 2016-09-28, tipo OTU table (en este dataset, variantes Deblur). Referencia de trabajo Greengenes 13.8 según la investigación de P1; el BIOM no especifica la versión y los scripts históricos de clasificación RDP no confirman por sí solos la configuración exacta. Documentar esta incertidumbre; no presentar el valor como un metadato interno del BIOM.

## 2. Ingesta y normalización previa

- TSV con `pd.read_csv(path, sep='\t', dtype=str, keep_default_na=False)`. Preservar el identificador completo, no inferir `study_id` desde su prefijo.
- BIOM: `biom-format` como interfaz principal del futuro pipeline (D07); `h5py` para auditoría. Matriz dispersa, nunca `toarray()` sobre toda la tabla. Recorrer una sola orientación de la matriz, no sumar las dos representaciones HDF5.
- Verificar unicidad de IDs, igualdad de conjuntos de muestras, forma, secuencias y recuentos; discrepancias en requisitos obligatorios abortan la población inicial.
- `normalization.py`: separar interpretación de datos de creación de IRIs y tripletas. Marcadores de ausencia documentados: vacío, nan, unknown, missing: not provided (comparación strip/casefold; None también). Para taxonomía añadir unclassified y prefijos sin nombre. No usar `if not value` para números. Conservar texto no ausente original. Decimal finito desde la cadena original, sin float intermedio. Valor inesperado: registrar fuente, ID, campo y texto, y detener en modo estricto; no confundir error con ausencia.
- Campos obligatorios: ID muestra, study_id, cuatro categorías EMPO, secuencia y los cuatro componentes de cada observación; anotación taxonómica original de siete posiciones. El resto de campos de muestra/localización son opcionales; se omite la tripleta de valor ausente. No afirmar ausencia biológica.

## 3. Mapeo TSV

Se utiliza `rdf:type` explícito para todos los individuos. Las propiedades locales tienen prefijo `empkg:`; `skos:` es el namespace oficial. Los textos de Data Properties son `xsd:string` sin etiqueta de idioma. Las etiquetas SKOS pueden llevar @en si corresponde (EMPO); los nombres taxonómicos se conservan sin etiqueta de idioma.

| Columna(s) | Sujeto | Predicado | Objeto / tipo |
|---|---|---|---|
| #SampleID | Sample | hasSampleID | string |
| study_id | Study | hasStudyID | string |
| #SampleID + study_id | Sample | belongsToStudy | Study |
| empo_0..3 | EMPOCategory | skos:prefLabel, empoLevel | etiqueta original, nonNegativeInteger (0..3) |
| prefijos de caminos EMPO | EMPOCategory | skos:broader | categoría superior inmediata |
| esquema EMPO | EMPOCategory | skos:inScheme | ConceptScheme |
| raíz EMPO | ConceptScheme | skos:hasTopConcept | categoría de nivel 0 |
| camino completo empo_0..3 | Sample | hasEMPOCategory | categoría de nivel 3 |
| env_biome | Sample | envBiomeLabel | string |
| env_feature | Sample | envFeatureLabel | string |
| env_material | Sample | envMaterialLabel | string |
| fuente metadatos + #SampleID | Sample | hasSamplingLocation | SamplingLocationRecord |
| country | SamplingLocationRecord | country | string original |
| latitude_deg | SamplingLocationRecord | latitude | decimal, grados |
| longitude_deg | SamplingLocationRecord | longitude | decimal, grados |
| ph | Sample | hasPH | decimal |
| temperature_deg_c | Sample | temperatureCelsius | decimal, °C |
| salinity_psu | Sample | salinityPSU | decimal, unidad reportada por la fuente |
| oxygen_mg_per_l | Sample | oxygenMgPerL | decimal, mg/L |
| depth_m | Sample | depthMeters | decimal, m |
| altitude_m | Sample | altitudeMeters | decimal, m |
| elevation_m | Sample | elevationMeters | decimal, m |

EMPO: usar `empo_scheme_iri()` y `empo_iri(EMPO_SCHEME_ID, path[:i+1])`. 24 categorías (1+2+4+17), 23 enlaces broader directos. No repetir jerarquía para cada muestra ni enlazar directamente todos los niveles con hasEMPOCategory. Afirmar también `skos:Concept` para categorías y taxones, y `skos:ConceptScheme` para TaxonomicReference si se desea consultar sin inferencia; es redundancia explícita de tipos, no redefinición de SKOS.

Localización: `location_iri(METADATA_ID, sample_id)` si al menos un campo geográfico está disponible. 2.000 registros esperados. `country` contiene 41 etiquetas, incluso `GAZ:Gulf of Mexico` y `GAZ:North Atlantic Ocean`; no todos son estados. Mantener la IRI actual y proponer aclarar su comentario: “The original geographical designation reported in the source country field.” No convertir etiquetas GAZ en IRIs ni normalizar coordenadas. Dos muestras carecen de ambas coordenadas pero conservan región.

Valores numéricos comprobados:

| Campo | Disponibles | Ausentes | Mínimo | Máximo | Ceros |
|---|---:|---:|---:|---:|---:|
| latitude_deg | 1998 | 2 | -78.135 | 78.933 | 0 |
| longitude_deg | 1998 | 2 | -158.0 | 175.267 | 0 |
| ph | 284 | 1716 | 3.45 | 12.3 | 0 |
| temperature_deg_c | 411 | 1589 | -15 | 91 | 0 |
| salinity_psu | 121 | 1879 | 0.0439 | 37.0659 | 0 |
| oxygen_mg_per_l | 26 | 1974 | 8.4 | 13.8 | 0 |
| depth_m | 1750 | 250 | 0 | 5329 | 1034 |
| altitude_m | 1919 | 81 | 0 | 200 | 1906 |
| elevation_m | 1981 | 19 | -6.28 | 4975 | 417 |

Todos los valores no ausentes de estos campos son decimales finitos. No eliminar ceros ni elevaciones negativas. Validar límites de latitud/longitud; no inventar límites biológicos ni interpretar ceros como mediciones verificadas. No convertir unidades sin respaldo documental.

## 4. Mapeo BIOM

| Fuente | Sujeto | Predicado | Objeto / tipo |
|---|---|---|---|
| ID de tabla registrado en P1 | Dataset | rdf:type | empkg:Dataset |
| ID de ASV | ASV | hasSequence | string exacto (90 bases) |
| celda positiva | ReadCountObservation | hasSample | Sample por ID BIOM |
| celda positiva | ReadCountObservation | hasASV | ASV por secuencia |
| celda positiva | ReadCountObservation | sourceDataset | Dataset |
| valor de celda | ReadCountObservation | readCount | positiveInteger |
| lista taxonomy | TaxonomicAssignment | assignmentForASV | ASV |
| lista taxonomy | TaxonomicAssignment | assignmentSourceDataset | Dataset |
| referencia de trabajo | TaxonomicAssignment | usesTaxonomicReference | TaxonomicReference |
| lista taxonomy | TaxonomicAssignment | rawTaxonomicLineage | string JSON exacto de siete posiciones |
| prefijo conocido del linaje | TaxonomicAssignment | hasAssignedTaxon | cada Taxon conocido |
| nombre/rango | Taxon | skos:prefLabel, taxonRank | texto original interpretado, string rango |
| camino | Taxon | skos:broader | padre conocido inmediato (prefijo continuo) |
| referencia | Taxon | skos:inScheme | TaxonomicReference |
| referencia | TaxonomicReference | referenceName, referenceVersion | Greengenes, 13.8 (strings, respaldo documental no interno) |

Usar funciones de P1 (`asv_iri`, `observation_iri`, `dataset_iri`, `assignment_iri`, `taxon_iri`, `reference_iri`). Una observación por celda positiva; `parse_read_count` valida entero antes de convertir. No incluir cero explícito en esta clase; una celda almacenada no positiva es inesperada en esta fuente. Literal RDFLib explícito `Literal(count, datatype=XSD.positiveInteger)`. No generar otro recuento desde las métricas TSV. En Dataset usar rdfs:label con nombre del archivo; detalles de procesamiento y checksums en documentación/manifiesto, sin inventar propiedades OWL.

Taxonomía: aceptar hasta siete cadenas devueltas por biom-format y restaurar las posiciones vacías terminales hasta siete (en este BIOM no hay cadenas vacías intermedias); validar posiciones y prefijos k__, p__, c__, o__, f__, g__, s__; `Unclassified` sin prefijo es marcador válido. Guardar JSON de las siete posiciones originales reconstruidas, incluidos los prefijos vacíos y cadenas vacías. La reconstrucción debe reevaluarse si cambia la fuente. Conservar prefijo continuo hasta primer rango desconocido. Si hay etiquetas posteriores, registrar incidencia con ASV, rango y valor; no corregirlas ni generar taxones para ellas. Los conceptos son locales a la referencia y al camino. Un individuo de asignación por ASV, incluso sin clasificación. No identificar organismos o NCBITaxon con estas etiquetas. No afirmar que truncar es una ley biológica.

Resultados de auditoría con el parser P2: 80 sin clasificación; 18.159 hasta reino; 16.529 hasta filo; 26.889 hasta clase; 37.268 hasta orden; 34.069 hasta familia; 19.278 hasta género; 2.730 hasta especie. Seis huecos internos (g__unclassified seguido de s__Pseudomonadales). 2.898 conceptos locales y 586.079 enlaces asignación-taxón. No son taxones biológicos verificados.

## 5. Evaluación y entregables siguientes

- P3: ABox pequeña separada que importa la IRI de la ontología mediante resolución local en Protégé. Primera ASV con dos observaciones (1627.LMC=1, 1627.ZCCK1=18), ambas Study 1627 y Sediment (saline); pH 8.4 y 8.72; país GAZ:China, coordenadas (34.59,80.37), (32.58,82.21). Linaje Bacteria / Proteobacteria / Gammaproteobacteria / Alteromonadales / Alteromonadaceae / Marinimicrobium. Añadir casos de hueco y asignación vacía, y una muestra con coordenadas ausentes (1197.SE.20101013.GY.FFMT2.BC.273). No esperar 5000 lecturas por muestra de un fragmento parcial.
- P4–P6: HermiT con ABox, casos negativos, SHACL sobre afirmaciones explícitas y consultas SPARQL de CQ01–CQ06. Requisitos SHACL: cardinalidades obligatorias, tipos RDF, EMPO nivel 0..3 y terminal 3, coordenadas dentro de límites, taxonRank de lista, consistencia de esquema, unicidad de clave y correspondencia contra las fuentes.
- P7–P8: procesar tablas completas, producir RDF separado y cargar GraphDB; registrar incidencias y comparar con fuente, no únicamente contar triples. Totales previstos: Sample 2000, Study 95, ASV 155002, ReadCountObservation 858173, Dataset 1, EMPOCategory 24, esquema EMPO 1, SamplingLocationRecord 2000, TaxonomicAssignment 155002, Taxon 2898, TaxonomicReference 1 (1.175.197 individuos con los criterios actuales). Total de lecturas 10.000.000; exactamente 5000 por muestra en la población completa; sumas por muestra y ASV deben coincidir con BIOM.
- Fuera de alcance: otras columnas TSV (host, nutrientes, métricas precomputadas, etc.), equivalencias externas, LLM y otras versiones. La riqueza se deriva contando ASVs con recuento positivo del dataset, no tomando métricas de otros procesamientos.

## 6. Estado de comprobaciones

P1/P2 y P3/P4 comprobados por el autor. El pipeline `scripts/build_kg.py` reproduce el fragmento inicial y genera la población completa por bloques en N-Triples. La ejecución local del nivel 4 del 2 de diciembre coincide con todos los totales previstos: 30.800 tripletas ambientales, 4.600.871 microbiológicas y 1.375.581 taxonómicas (6.007.252 en total), 80 ASVs sin clasificación y seis huecos registrados. No se han editado los archivos originales. Queda pendiente contrastar el RDF completo con las fuentes mediante consultas en GraphDB y SHACL; los contadores de generación no sustituyen esa evaluación.
