"""Pure generation record validation; no persistence or authority grant."""
from fc_writer_fence import IDENTIFIER
from fc_remote_cas import SHA
from fc_generation import compare_generation


def validate_generation_record(record, object_id):
    """Bind a nonnegative generation to one object and exact Git blob."""
    if (type(record) is not dict or set(record) != {
            "schema_version", "object_id", "generation", "blob"}):
        raise ValueError("FCE_INVALID_GENERATION_RECORD")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise ValueError("FCE_INVALID_GENERATION_SCHEMA")
    if (type(object_id) is not str or not IDENTIFIER.fullmatch(object_id)
            or type(record["object_id"]) is not str
            or record["object_id"] != object_id):
        raise ValueError("FCE_INVALID_GENERATION_OBJECT")
    if type(record["generation"]) is not int or record["generation"] < 0:
        raise ValueError("FCE_INVALID_GENERATION")
    if type(record["blob"]) is not str or not SHA.fullmatch(record["blob"]):
        raise ValueError("FCE_INVALID_GENERATION_BLOB")
    return dict(record)


def compare_generation_records(previous, candidate, object_id):
    """Classify verified records, including same-content generation advances.

    Caller must verify both blob identities and pin the previous record to
    the authoritative head. ADVANCE is not permission to publish.
    """
    old = validate_generation_record(previous, object_id)
    new = validate_generation_record(candidate, object_id)
    return compare_generation(old["generation"], new["generation"],
                              old["blob"] == new["blob"])
