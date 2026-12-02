"""Deterministic resource IRIs for the initial EMPKG-lite model (P1).

Identity scopes are explicit. This module does not clean metadata, load a BIOM,
create triples or reconcile biological concepts. Keep the key format stable.
"""

import hashlib
import json
from urllib.parse import quote

from rdflib import Namespace, URIRef

BASE_IRI = "https://example.org/empkg/"
EMPKG = Namespace(BASE_IRI + "ontology#")
RES = Namespace(BASE_IRI + "resource/")
EMP_SCOPE = "emp-release1"
ASV_CONTEXT = "16s-v4-deblur-90bp"
DATASET_ID = "emp-release1-deblur-90bp-subset2k-rare5000"
METADATA_ID = "emp-release1-subset2k"
EMPO_SCHEME_ID = "empo-emp-release1"
# Supported by source documentation and QIIME defaults; see P1 notebook.
REFERENCE_ID = "greengenes-13.8"
RANKS = ("kingdom", "phylum", "class", "order", "family", "genus", "species")


def _segment(value: str) -> str:
    """Encode a nonempty identifier without changing its case or content."""
    if not isinstance(value, str) or not value.strip() or value in {".", ".."}:
        raise ValueError(f"Invalid IRI segment: {value!r}")
    return quote(value, safe="")


def stable_hash(*parts) -> str:
    """SHA-256 of an ordered JSON array, UTF-8 encoded."""
    payload = json.dumps(parts, ensure_ascii=False, separators=(",", ":"),
                         allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def sample_iri(sample_id: str) -> URIRef:
    return RES[f"sample/{EMP_SCOPE}/{_segment(sample_id)}"]


def study_iri(study_id: str) -> URIRef:
    return RES[f"study/{EMP_SCOPE}/{_segment(study_id)}"]


def _validate_sequence(sequence: str) -> None:
    if len(sequence) != 90 or not set(sequence) <= set("ACGT"):
        raise ValueError("Expected a 90 bp A/C/G/T sequence for this dataset")


def asv_iri(sequence: str) -> URIRef:
    _validate_sequence(sequence)
    return RES[f"asv/{ASV_CONTEXT}/{sequence}"]


def dataset_iri(dataset_id: str) -> URIRef:
    return RES[f"dataset/{_segment(dataset_id)}"]


def observation_iri(dataset_id: str, sample_id: str, sequence: str) -> URIRef:
    _segment(dataset_id)
    _segment(sample_id)
    _validate_sequence(sequence)
    key = stable_hash(dataset_id, EMP_SCOPE, sample_id, ASV_CONTEXT, sequence)
    return RES[f"observation/{key}"]


def empo_scheme_iri(scheme_id: str = EMPO_SCHEME_ID) -> URIRef:
    return RES[f"empo/scheme/{_segment(scheme_id)}"]


def empo_iri(scheme_id: str, path: list[str]) -> URIRef:
    _segment(scheme_id)
    if not 1 <= len(path) <= 4 or any(not isinstance(p, str) or not p.strip() for p in path):
        raise ValueError("Expected a nonempty EMPO path of 1–4 labels")
    return RES[f"empo/{stable_hash(scheme_id, path)}"]


def location_iri(metadata_id: str, sample_id: str) -> URIRef:
    # The current metadata identifier already includes the EMP release scope.
    return RES[f"location/{_segment(metadata_id)}/{_segment(sample_id)}"]


def reference_iri(reference_id: str) -> URIRef:
    # reference_id is a registered name/version identifier, not a free label.
    return RES[f"reference/{_segment(reference_id)}"]


def assignment_iri(dataset_id: str, sequence: str, reference_id: str) -> URIRef:
    _segment(dataset_id)
    _segment(reference_id)
    _validate_sequence(sequence)
    key = stable_hash(dataset_id, ASV_CONTEXT, sequence, reference_id)
    return RES[f"assignment/{key}"]


def taxon_iri(reference_id: str, rank: str, lineage_path: list[str]) -> URIRef:
    """Identify a local taxonomic concept by a contiguous known lineage.

    P2 will extract and validate the prefix from the raw taxonomy. This function
    expects only already interpreted, nonempty labels, not raw k__/p__ strings.
    """
    _segment(reference_id)
    if rank not in RANKS or len(lineage_path) != RANKS.index(rank) + 1:
        raise ValueError("Rank and lineage length do not match")
    if any(not isinstance(p, str) or not p.strip() or p.strip().casefold() == "unclassified"
           for p in lineage_path):
        raise ValueError("Expected a contiguous known lineage")
    return RES[f"taxon/{stable_hash(reference_id, rank, lineage_path)}"]
