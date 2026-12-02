"""EMPKG-lite — incremental RDF pipeline (P7: bounded RDF serialization in ASV batches)."""
from pathlib import Path
from time import perf_counter

import numpy as np

import pandas as pd
from biom import load_table
from rdflib import Graph, Literal, RDF, RDFS, SKOS, XSD

from empkg.identifiers import (
    EMPKG, RES, METADATA_ID, EMPO_SCHEME_ID, DATASET_ID,
    dataset_iri, asv_iri, observation_iri,
    REFERENCE_ID, RANKS, reference_iri, assignment_iri, taxon_iri,
    sample_iri, study_iri, location_iri, empo_iri, empo_scheme_iri,
)
from empkg.normalization import optional_text, parse_decimal, parse_read_count, parse_taxonomy

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/emp/release1"
BIOM_PATH = RAW / "otu_tables/deblur/emp_deblur_90bp.subset_2k.rare_5000.biom"
MAPPING_PATH = RAW / "mapping_files/emp_qiime_mapping_subset_2k.tsv"

# 1: P3 fixture; 2: two complete samples; 3: one sample per EMPO path;
# 4: full dataset. Only the selection changes, not the source dataset identity.
LEVEL = 4
BATCH_SIZE = 2000  # Maximum number of ASVs per RDF block.


# Source columns and ontology properties (P2).
ENVIRONMENT_FIELDS = {
    "env_biome": EMPKG.envBiomeLabel,
    "env_feature": EMPKG.envFeatureLabel,
    "env_material": EMPKG.envMaterialLabel,
}
MEASUREMENT_FIELDS = {
    "ph": EMPKG.hasPH,
    "temperature_deg_c": EMPKG.temperatureCelsius,
    "salinity_psu": EMPKG.salinityPSU,
    "oxygen_mg_per_l": EMPKG.oxygenMgPerL,
    "depth_m": EMPKG.depthMeters,
    "altitude_m": EMPKG.altitudeMeters,
    "elevation_m": EMPKG.elevationMeters,
}


def add_sample_metadata(graph, mapping):
    """Populate samples, studies, EMPO and environmental metadata."""
    scheme = empo_scheme_iri()
    graph.add((scheme, RDF.type, SKOS.ConceptScheme))
    graph.add((scheme, SKOS.prefLabel,
               Literal("EMP Release 1 classification", lang="en")))

    for sid, row in mapping.iterrows():
        sample = sample_iri(sid)
        study_id = optional_text(row["study_id"])
        if study_id is None:
            raise ValueError(f"Missing study_id: {sid}")
        study = study_iri(study_id)
        graph.add((sample, RDF.type, EMPKG.Sample))
        graph.add((sample, EMPKG.hasSampleID, Literal(sid, datatype=XSD.string)))
        graph.add((study, RDF.type, EMPKG.Study))
        graph.add((study, EMPKG.hasStudyID, Literal(study_id, datatype=XSD.string)))
        graph.add((sample, EMPKG.belongsToStudy, study))

        # EMPO: identify each prefix and link it to its immediate parent.
        path = [optional_text(row[f"empo_{i}"]) for i in range(4)]
        if any(label is None for label in path):
            raise ValueError(f"Incomplete EMPO path: {sid}")
        parent = None
        for level, label in enumerate(path):
            category = empo_iri(EMPO_SCHEME_ID, path[:level + 1])
            graph.add((category, RDF.type, EMPKG.EMPOCategory))
            graph.add((category, SKOS.prefLabel, Literal(label, lang="en")))
            graph.add((category, SKOS.inScheme, scheme))
            graph.add((category, EMPKG.empoLevel,
                       Literal(level, datatype=XSD.nonNegativeInteger)))
            if parent is None:
                graph.add((scheme, SKOS.hasTopConcept, category))
            else:
                graph.add((category, SKOS.broader, parent))
            parent = category
        graph.add((sample, EMPKG.hasEMPOCategory, category))

        for column, predicate in ENVIRONMENT_FIELDS.items():
            value = optional_text(row[column])
            if value is not None:
                graph.add((sample, predicate, Literal(value, datatype=XSD.string)))

        # One geographic record per source/sample, even if coordinates are absent.
        country = optional_text(row["country"])
        latitude = parse_decimal(row["latitude_deg"])
        longitude = parse_decimal(row["longitude_deg"])
        if latitude is not None and not -90 <= latitude <= 90:
            raise ValueError(f"Invalid latitude: {sid}")
        if longitude is not None and not -180 <= longitude <= 180:
            raise ValueError(f"Invalid longitude: {sid}")
        if any(value is not None for value in (country, latitude, longitude)):
            location = location_iri(METADATA_ID, sid)
            graph.add((location, RDF.type, EMPKG.SamplingLocationRecord))
            graph.add((sample, EMPKG.hasSamplingLocation, location))
            if country is not None:
                graph.add((location, EMPKG.country, Literal(country, datatype=XSD.string)))
            if latitude is not None:
                graph.add((location, EMPKG.latitude, Literal(latitude, datatype=XSD.decimal)))
            if longitude is not None:
                graph.add((location, EMPKG.longitude, Literal(longitude, datatype=XSD.decimal)))

        for column, predicate in MEASUREMENT_FIELDS.items():
            value = parse_decimal(row[column])
            if value is not None:
                graph.add((sample, predicate, Literal(value, datatype=XSD.decimal)))


def add_read_counts(graph, sample_ids, asv_ids, counts):
    """Populate the source dataset, selected ASVs and positive count records."""
    dataset = dataset_iri(DATASET_ID)

    counts = counts.tocsr()
    if counts.shape != (len(asv_ids), len(sample_ids)):
        raise ValueError("Count matrix and selected IDs are not aligned")

    # Columns refer to the selected samples, not the original BIOM order.
    samples = [sample_iri(sid) for sid in sample_ids]
    total_reads = 0

    for i, sequence in enumerate(asv_ids):
        asv = asv_iri(sequence)
        graph.add((asv, RDF.type, EMPKG.ASV))
        graph.add((asv, EMPKG.hasSequence, Literal(sequence, datatype=XSD.string)))

        # Visit only the stored entries in this ASV's CSR row.
        for k in range(counts.indptr[i], counts.indptr[i + 1]):
            j = counts.indices[k]
            count = parse_read_count(counts.data[k])
            observation = observation_iri(DATASET_ID, sample_ids[j], sequence)

            graph.add((observation, RDF.type, EMPKG.ReadCountObservation))
            graph.add((observation, EMPKG.hasSample, samples[j]))
            graph.add((observation, EMPKG.hasASV, asv))
            graph.add((observation, EMPKG.sourceDataset, dataset))
            graph.add((observation, EMPKG.readCount,
                       Literal(count, datatype=XSD.positiveInteger)))
            total_reads += count

    return total_reads


def add_taxonomy(graph, table, asv_ids, seen_taxa):
    """Populate source taxonomy for the selected ASVs, retaining raw annotations."""
    dataset = dataset_iri(DATASET_ID)
    reference = reference_iri(REFERENCE_ID)
    unclassified = 0
    gaps = 0
    for sequence in asv_ids:
        metadata = table.metadata(id=sequence, axis="observation")
        if metadata is None or metadata.get("taxonomy") is None:
            raise ValueError(f"Missing taxonomy annotation: {sequence}")
        try:
            parsed = parse_taxonomy(metadata["taxonomy"])
        except ValueError as exc:
            raise ValueError(f"Invalid taxonomy for ASV {sequence}: {exc}") from exc

        asv = asv_iri(sequence)
        assignment = assignment_iri(DATASET_ID, sequence, REFERENCE_ID)
        graph.add((assignment, RDF.type, EMPKG.TaxonomicAssignment))
        graph.add((assignment, EMPKG.assignmentForASV, asv))
        graph.add((assignment, EMPKG.assignmentSourceDataset, dataset))
        graph.add((assignment, EMPKG.usesTaxonomicReference, reference))
        graph.add((assignment, EMPKG.rawTaxonomicLineage,
                   Literal(parsed.raw_json, datatype=XSD.string)))

        if not parsed.path:
            unclassified += 1
        if parsed.discarded:
            gaps += 1
            print(f"Taxonomy gap: {sequence}: {[(RANKS[i], label) for i, label in parsed.discarded]}")

        parent = None
        for i, label in enumerate(parsed.path):
            rank = RANKS[i]
            taxon = taxon_iri(REFERENCE_ID, rank, list(parsed.path[:i + 1]))
            # Shared concepts are written once, even across different blocks.
            if taxon not in seen_taxa:
                graph.add((taxon, RDF.type, EMPKG.Taxon))
                graph.add((taxon, SKOS.prefLabel, Literal(label)))
                graph.add((taxon, EMPKG.taxonRank, Literal(rank, datatype=XSD.string)))
                graph.add((taxon, SKOS.inScheme, reference))
                if parent is not None:
                    graph.add((taxon, SKOS.broader, parent))
                seen_taxa.add(taxon)
            graph.add((assignment, EMPKG.hasAssignedTaxon, taxon))
            parent = taxon

    return unclassified, gaps


def main():
    started = perf_counter()
    table = load_table(str(BIOM_PATH))
    mapping = pd.read_csv(MAPPING_PATH, sep="\t", dtype=str,
                          keep_default_na=False, na_filter=False)
    mapping = mapping.set_index("#SampleID", drop=False)
    if not mapping.index.is_unique:
        raise ValueError("Duplicate sample IDs in mapping file")
    all_samples = list(table.ids(axis="sample"))
    all_asvs = list(table.ids(axis="observation"))

    if len(set(all_samples)) != len(all_samples) or len(set(all_asvs)) != len(all_asvs):
        raise ValueError("Duplicate BIOM identifiers")
    if set(all_samples) != set(mapping.index):
        raise ValueError("BIOM and TSV sample IDs differ")

    if LEVEL in (1, 2):
        sample_ids = ["1627.LMC", "1627.ZCCK1"]
    elif LEVEL == 3:
        sample_ids = mapping.sort_index().drop_duplicates(
            subset=["empo_0", "empo_1", "empo_2", "empo_3"]
        ).index.tolist()
    elif LEVEL == 4:
        sample_ids = all_samples
    else:
        raise ValueError("LEVEL must be 1, 2, 3 or 4")

    # Keep metadata and matrix columns in the same order, by sample ID.
    mapping = mapping.loc[sample_ids]
    sample_index = {sid: i for i, sid in enumerate(all_samples)}
    counts = table.matrix_data.tocsr()[:, [sample_index[s] for s in sample_ids]]
    if LEVEL == 1:
        counts = counts[:1, :]
        asv_ids = all_asvs[:1]
    else:
        # Keep only ASVs observed in the selected samples (no dense matrix).
        rows = counts.getnnz(axis=1) > 0
        counts = counts[rows, :]
        asv_ids = [seq for seq, keep in zip(all_asvs, rows) if keep]

    if LEVEL != 1 and not np.all(np.asarray(counts.sum(axis=0)).ravel() == 5000):
        raise ValueError("Expected 5000 reads per complete sample")

    print(f"Level {LEVEL}: {len(sample_ids)} samples, {len(asv_ids)} ASVs, "
          f"{counts.nnz} observations, {int(counts.sum())} reads")

    # P7.2: populate sample, study and environmental resources.
    graph = Graph()
    graph.bind("empkg", EMPKG)
    graph.bind("res", RES)
    graph.bind("skos", SKOS)
    add_sample_metadata(graph, mapping)

    for cls in (EMPKG.Sample, EMPKG.Study, EMPKG.EMPOCategory,
                EMPKG.SamplingLocationRecord, SKOS.ConceptScheme):
        print(f"{cls.split('#')[-1]}: {len(set(graph.subjects(RDF.type, cls)))}")
    print(f"Metadata triples: {len(graph)}")

    # Common resources are written once, before the ASV batches.
    dataset = dataset_iri(DATASET_ID)
    graph.add((dataset, RDF.type, EMPKG.Dataset))
    graph.add((dataset, RDFS.label, Literal(BIOM_PATH.name)))
    reference = reference_iri(REFERENCE_ID)
    # Documented working reference, not a version explicitly stored in the BIOM.
    graph.add((reference, RDF.type, EMPKG.TaxonomicReference))
    graph.add((reference, SKOS.prefLabel, Literal("Greengenes 13.8")))
    graph.add((reference, EMPKG.referenceName, Literal("Greengenes", datatype=XSD.string)))
    graph.add((reference, EMPKG.referenceVersion, Literal("13.8", datatype=XSD.string)))

    output = ROOT / "data/processed" / f"empkg_level{LEVEL}.nt"
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".nt.tmp")
    seen_taxa = set()
    total_reads = unclassified = gaps = 0
    total_triples = len(graph)
    microbiological_triples = 2  # Dataset statements.
    taxonomy_triples = 4         # Reference statements.
    if BATCH_SIZE <= 0:
        raise ValueError("BATCH_SIZE must be positive")

    # N-Triples can be concatenated directly. Each serialization writes to the
    # open file, not to an in-memory string containing the entire graph.
    with temporary.open("wb") as stream:
        graph.serialize(destination=stream, format="nt", encoding="utf-8")
        graph.close()
        del graph

        for start in range(0, len(asv_ids), BATCH_SIZE):
            end = min(start + BATCH_SIZE, len(asv_ids))
            batch_asvs = asv_ids[start:end]
            batch = Graph()
            total_reads += add_read_counts(
                batch, sample_ids, batch_asvs, counts[start:end, :]
            )
            microbiological_triples += len(batch)
            before = len(batch)
            missing, discarded = add_taxonomy(batch, table, batch_asvs, seen_taxa)
            unclassified += missing
            gaps += discarded
            taxonomy_triples += len(batch) - before
            total_triples += len(batch)
            batch.serialize(destination=stream, format="nt", encoding="utf-8")
            batch.close()
            del batch
            print(f"ASVs processed: {end}/{len(asv_ids)}", flush=True)

    if total_reads != int(counts.sum()):
        raise ValueError("Generated read counts differ from the selected BIOM")
    # Publish only a completed output; a failed run leaves the previous file intact.
    temporary.replace(output)
    print("Dataset: 1")
    print(f"ASV: {len(asv_ids)}")
    print(f"ReadCountObservation: {counts.nnz}")
    print(f"Reads: {total_reads}")
    print(f"Microbiological triples: {microbiological_triples}")
    print("TaxonomicReference: 1")
    print(f"TaxonomicAssignment: {len(asv_ids)}")
    print(f"Taxon: {len(seen_taxa)}")
    print(f"Unclassified ASVs: {unclassified}")
    print(f"Taxonomy gaps: {gaps}")
    print(f"Taxonomy triples: {taxonomy_triples}")
    print(f"Total triples: {total_triples}")
    print(f"Saved: {output}")
    print(f"File size: {output.stat().st_size / 1024**2:.2f} MiB")
    print(f"Elapsed: {perf_counter() - started:.2f} s")


if __name__ == "__main__":
    main()
