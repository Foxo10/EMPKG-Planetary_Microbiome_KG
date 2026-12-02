"""EMPKG-lite — incremental RDF pipeline (P7.4: samples, environment, ASVs, read counts and taxonomy)."""
from pathlib import Path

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
    graph.add((dataset, RDF.type, EMPKG.Dataset))
    graph.add((dataset, RDFS.label, Literal(BIOM_PATH.name)))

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


def add_taxonomy(graph, table, asv_ids):
    """Populate source taxonomy for the selected ASVs, retaining raw annotations."""
    dataset = dataset_iri(DATASET_ID)
    reference = reference_iri(REFERENCE_ID)
    # Greengenes 13.8 is the documented working reference (P1/P2), not
    # a version explicitly declared by this BIOM file.
    graph.add((reference, RDF.type, EMPKG.TaxonomicReference))
    graph.add((reference, SKOS.prefLabel, Literal("Greengenes 13.8")))
    graph.add((reference, EMPKG.referenceName, Literal("Greengenes", datatype=XSD.string)))
    graph.add((reference, EMPKG.referenceVersion, Literal("13.8", datatype=XSD.string)))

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
            graph.add((taxon, RDF.type, EMPKG.Taxon))
            graph.add((taxon, SKOS.prefLabel, Literal(label)))
            graph.add((taxon, EMPKG.taxonRank, Literal(rank, datatype=XSD.string)))
            graph.add((taxon, SKOS.inScheme, reference))
            if parent is not None:
                graph.add((taxon, SKOS.broader, parent))
            graph.add((assignment, EMPKG.hasAssignedTaxon, taxon))
            parent = taxon

    return unclassified, gaps


def main():
    table = load_table(str(BIOM_PATH))
    mapping = pd.read_csv(MAPPING_PATH, sep="\t", dtype=str,
                          keep_default_na=False, na_filter=False)
    mapping = mapping.set_index("#SampleID", drop=False)
    if not mapping.index.is_unique:
        raise ValueError("Duplicate sample IDs in mapping file")
    all_samples = list(table.ids(axis="sample"))
    all_asvs = list(table.ids(axis="observation"))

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

    # P7.3: populate microbiological data in the same graph.
    before = len(graph)
    total_reads = add_read_counts(graph, sample_ids, asv_ids, counts)
    for cls in (EMPKG.Dataset, EMPKG.ASV, EMPKG.ReadCountObservation):
        print(f"{cls.split('#')[-1]}: {sum(1 for _ in graph.subjects(RDF.type, cls))}")
    print(f"Reads: {total_reads}")
    print(f"Microbiological triples: {len(graph) - before}")

    # P7.4: populate source taxonomy for the selected ASVs.
    before = len(graph)
    unclassified, gaps = add_taxonomy(graph, table, asv_ids)
    for cls in (EMPKG.TaxonomicReference, EMPKG.TaxonomicAssignment, EMPKG.Taxon):
        print(f"{cls.split('#')[-1]}: {sum(1 for _ in graph.subjects(RDF.type, cls))}")
    print(f"Unclassified ASVs: {unclassified}")
    print(f"Taxonomy gaps: {gaps}")
    print(f"Taxonomy triples: {len(graph) - before}")
    print(f"Total triples: {len(graph)}")

    # Temporary output for small tests; final serialization comes in P7.5.
    output = ROOT / "data/processed" / f"empkg_level{LEVEL}.ttl"
    output.parent.mkdir(parents=True, exist_ok=True)
    graph.serialize(destination=str(output), format="turtle")
    print(f"Saved: {output}")


if __name__ == "__main__":
    main()
