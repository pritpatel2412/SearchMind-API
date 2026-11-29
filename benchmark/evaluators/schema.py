"""
Schema Extraction Evaluator.
Measures JSON validity, field-level accuracy, and hallucination rates.
"""
from typing import Dict, Any, List
import json
try:
    import jsonschema
except ImportError:
    jsonschema = None

def evaluate_extracted_schema(
    extracted_json: Dict[str, Any],
    schema_definition: Dict[str, Any],
    expected_values: Dict[str, Any]
) -> Dict[str, Any]:
    """Evaluates compliance, field recall, missing fields, and type matching."""
    # 1. JSON Schema validation
    is_valid = True
    validation_errors = []
    if jsonschema and schema_definition:
        try:
            validator = jsonschema.Draft7Validator(schema_definition)
            errors = sorted(validator.iter_errors(extracted_json), key=lambda e: e.path)
            if errors:
                is_valid = False
                validation_errors = [f"Path {list(e.path)}: {e.message}" for e in errors]
        except Exception as e:
            is_valid = False
            validation_errors.append(str(e))

    # 2. Field-level precision and recall
    expected_keys = set(expected_values.keys()) if expected_values else set(schema_definition.get("properties", {}).keys())
    actual_keys = set(extracted_json.keys())

    common_keys = expected_keys & actual_keys
    missing_keys = expected_keys - actual_keys
    hallucinated_keys = actual_keys - expected_keys

    exact_matches = 0
    for k in common_keys:
        if expected_values and k in expected_values:
            if extracted_json[k] == expected_values[k]:
                exact_matches += 1

    field_recall = len(common_keys) / len(expected_keys) if expected_keys else 1.0
    field_precision = len(common_keys) / len(actual_keys) if actual_keys else 1.0

    return {
        "is_schema_valid": is_valid,
        "validation_errors": validation_errors,
        "field_recall": round(field_recall, 4),
        "field_precision": round(field_precision, 4),
        "missing_fields_count": len(missing_keys),
        "hallucinated_fields_count": len(hallucinated_keys),
        "exact_matches_count": exact_matches
    }
