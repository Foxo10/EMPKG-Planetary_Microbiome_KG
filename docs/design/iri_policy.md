# EMPKG-lite — Política de identificación de recursos (P1)

La política de identificación se implementa en [identifiers.py](../../src/empkg/identifiers.py) y se comprueba en [01_resource_identity.ipynb](../../notebooks/01_resource_identity.ipynb). Las IRIs bajo `example.org` son provisionales.

## Namespaces

- Ontology IRI: `https://example.org/empkg/ontology`; vocabulario `https://example.org/empkg/ontology#` (`empkg:`).
- Recursos: `https://example.org/empkg/resource/` (`res:`).
- Ontología de pruebas: `https://example.org/empkg/test`; grafos nombrados futuros bajo `https://example.org/empkg/graph/` (pendiente de configuración).
- VersionInfo `0.1.0-draft`; Version IRI omitida. `example.org` no es un namespace público propio: decidir persistencia antes de publicar. No incluir la versión de la ontología en cada IRI de entidad.

## Claves y funciones

Constantes de P1: `EMP_SCOPE = "emp-release1"`, `ASV_CONTEXT = "16s-v4-deblur-90bp"`, `DATASET_ID = "emp-release1-deblur-90bp-subset2k-rare5000"`, `METADATA_ID = "emp-release1-subset2k"`, `EMPO_SCHEME_ID = "empo-emp-release1"`, `REFERENCE_ID = "greengenes-13.8"` (referencia de trabajo).

Rutas relativas a `res:` (los componentes entre llaves son variables, no texto literal). H significa SHA-256 completo de un array JSON ordenado.

| Entidad | Ruta / clave exacta | Función |
|---|---|---|
| Sample | `sample/{EMP_SCOPE}/{sample_id}` | `sample_iri(sample_id)` |
| Study | `study/{EMP_SCOPE}/{study_id}` | `study_iri(study_id)` |
| ASV | `asv/{ASV_CONTEXT}/{sequence}` | `asv_iri(sequence)` |
| Dataset | `dataset/{dataset_id}` | `dataset_iri(dataset_id)` |
| ReadCountObservation | `observation/H(dataset_id, EMP_SCOPE, sample_id, ASV_CONTEXT, sequence)` | `observation_iri(dataset_id, sample_id, sequence)` |
| EMPOCategory | `empo/H(scheme_id, path)` | `empo_iri(scheme_id, path)` |
| ConceptScheme | `empo/scheme/{scheme_id}` | `empo_scheme_iri(scheme_id)` |
| SamplingLocationRecord | `location/{metadata_id}/{sample_id}` | `location_iri(metadata_id, sample_id)` |
| TaxonomicReference | `reference/{reference_id}` | `reference_iri(reference_id)` |
| TaxonomicAssignment | `assignment/H(dataset_id, ASV_CONTEXT, sequence, reference_id)` | `assignment_iri(dataset_id, sequence, reference_id)` |
| Taxon | `taxon/H(reference_id, rank, lineage_path)` | `taxon_iri(reference_id, rank, lineage_path)` |

## Serialización y alcance de identidad

Segmentos directos codificados con `quote(value, safe="")`; no eliminar ni convertir IDs a minúsculas. Rechazar segmentos vacíos, `.` y `..`. Secuencias de este alcance: exactamente 90 caracteres A/C/G/T. Las funciones no consultan el grafo; una IRI igual reutiliza el nodo RDF, no implica que se haya comprobado su identidad biológica.

```python
payload = json.dumps(parts, ensure_ascii=False,
                     separators=(",", ":"), allow_nan=False)
identifier = hashlib.sha256(payload.encode("utf-8")).hexdigest()
```

La clave de identidad define el recurso; el hash codifica esa clave. No usar `hash()` de Python ni UUID aleatorios. Mantener el orden de componentes y la serialización; comprobar colisiones y unicidad de origen en la población. No confundir igualdad de IRI con `owl:sameAs` ni asumir UNA.

- Muestras y estudios: identidad limitada a EMP Release 1; usar `study_id` real, aunque el prefijo coincida en las 2.000 muestras.
- ASV: contexto y secuencia; no depende del dataset, clasificación ni recuento. Generalizar el contexto solo con evidencia de comparabilidad.
- Observación: una celda positiva por dataset/muestra/ASV. Diferentes versiones de tablas requieren IDs de dataset diferentes; no mezclar recuentos incompatibles.
- EMPO: camino desde raíz, esquema local versionado. Taxon: prefijo continuo desde reino hasta su rango y referencia. Ruminococcus en dos familias demuestra que nombre y rango no bastan. El parser P2 trunca y conserva la lista original.
- Localización: registro por muestra y fuente, no identidad de un lugar geográfico. 498 combinaciones textuales de coordenadas y país no implican 498 lugares.
- Asignación: una lista por ASV y dataset en esta fuente. Si hay varias ejecuciones/clasificadores, ampliar clave con contexto de ejecución.

## Control de cambios

Los checksums de los archivos se documentan en `data_mapping.md`; no son IDs biológicos. Cambiar claves o namespace requiere plan de migración, regenerar población y revisar consultas. No publicar como IRIs persistentes hasta acordar dominio/servicio y mantenimiento. No se han comprobado todavía todas las IRIs de la población completa.
