# EMPKG-lite — Especificación de transformación de datos (P2)

La transformación se implementa en `scripts/build_kg.py`. P7 generó el subconjunto completo y P6 comprobó los resultados de las consultas de referencia. La validación SHACL está pendiente.

## 1. Contrato y alcance

El mapeo utiliza la [ontología](../../ontology/empkg.ttl) y las funciones de [identidad de recursos](../../src/empkg/identifiers.py). Conserva las etiquetas de las fuentes y crea identificadores locales para las clasificaciones.

| Fuente de EMP Release 1 | SHA-256 |
|---|---|
| `emp_deblur_90bp.subset_2k.rare_5000.biom` | `90c4eb3e9223717b6c35b3d73ffb734083e3f7403f6951db4545c694879e92d6` |
| `emp_qiime_mapping_subset_2k.tsv` | `0e4a9d960ec7ccebc0dd4d7de9e4e4ab98abe52aad7f117ea3746d6ab2dd0d39` |

El [inventario de EMP Release 1](https://github.com/biocore/emp/blob/master/data/ftp_contents.txt) identifica los ficheros de origen. El BIOM HDF5 2.1 fue generado por QIIME 1.9.1 el 28 de septiembre de 2016. Aunque el tipo de la tabla es `OTU table`, sus filas contienen variantes Deblur. Greengenes 13.8 es la referencia de trabajo documentada en P1. El BIOM no especifica la versión y los scripts históricos de clasificación RDP no confirman la configuración exacta.

## 2. Ingesta y normalización previa

- TSV con `pd.read_csv(path, sep='\t', dtype=str, keep_default_na=False)`. Preservar el identificador completo, no inferir `study_id` desde su prefijo.
- La lectura del BIOM utiliza `biom-format`. La inspección con `h5py` permite contrastar los valores de la matriz dispersa. Las dos orientaciones HDF5 contienen los mismos recuentos.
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

La jerarquía EMPO consta de 24 categorías (1, 2, 4 y 17 por nivel) y 23 enlaces directos `skos:broader`. Cada muestra enlaza únicamente con su categoría terminal. La IRI se construye con el prefijo del camino hasta el nivel correspondiente. El generador declara los tipos locales `EMPOCategory`, `Taxon` y `TaxonomicReference`. Los supertipos SKOS se definen en la ontología.

Cada registro de localización se identifica por fuente de metadatos y muestra. El generador crea el registro si existe una región o al menos una coordenada. Las 2.000 muestras tienen región y dos carecen de ambas coordenadas. El campo `country` contiene 41 etiquetas, incluidas `GAZ:Gulf of Mexico` y `GAZ:North Atlantic Ocean`. CQ05 conserva el literal en el grafo y quita el prefijo `GAZ:` al presentar la región.

### Cobertura de los campos numéricos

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

Los valores disponibles son decimales finitos. La transformación conserva los ceros y las elevaciones negativas, y comprueba los límites de latitud y longitud. Las unidades corresponden a las de la fuente.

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

El generador crea una observación por celda positiva y utiliza `parse_read_count` antes de construir el literal `xsd:positiveInteger`. El nombre del archivo BIOM se almacena como `rdfs:label` del conjunto de datos. El TSV aporta los metadatos, mientras que los recuentos proceden de la matriz BIOM.

La anotación se conserva en JSON con siete posiciones. El parser reconstruye los campos vacíos finales omitidos por `biom-format` en este BIOM y verifica los prefijos `k__`, `p__`, `c__`, `o__`, `f__`, `g__` y `s__`. El valor `Unclassified` también se admite sin prefijo. La cadena de taxones termina en el primer rango desconocido. Las etiquetas posteriores se conservan en el JSON y se registran como incidencias. Cada ASV conserva su asignación, incluso si carece de taxones conocidos.

La auditoría de las 155.002 ASV identificó 80 sin clasificación. El último rango conocido fue reino en 18.159 casos, filo en 16.529, clase en 26.889, orden en 37.268, familia en 34.069, género en 19.278 y especie en 2.730. Se registraron seis huecos internos (`g__unclassified` seguido de `s__Pseudomonadales`). La taxonomía local contiene 2.898 conceptos y 586.079 enlaces entre asignaciones y taxones.

## 5. Comprobaciones de la transformación

La [ABox de prueba](p3_abox.md) contiene dos observaciones de una misma ASV. El nivel 1 reproduce esas 114 tripletas de datos. Al tratarse de una selección de celdas, los recuentos de 1 y 18 lecturas son parciales.

La ejecución de P7 del 2 de diciembre de 2026 produjo las siguientes tripletas explícitas de datos en el nivel 4.

| Bloque | Tripletas |
|---|---:|
| Muestras, estudios y contexto ambiental | 30.800 |
| ASV, conjunto de datos y recuentos | 4.600.871 |
| Taxonomía y procedencia | 1.375.581 |
| **Total** | **6.007.252** |

Los [resultados de referencia de las consultas](requirements.md) permiten contrastar las propiedades ambientales con el TSV y los recuentos con el BIOM. CQ06 suma 10.000.000 de lecturas en el nivel 4, con 5.000 por muestra. La riqueza se calcula a partir de las ASV con recuento positivo en la tabla seleccionada.

La validación de estructura, tipos y cardinalidades mediante SHACL sigue pendiente. La unicidad de la combinación de conjunto de datos, muestra y ASV y la comparación con las fuentes requieren comprobaciones específicas.
