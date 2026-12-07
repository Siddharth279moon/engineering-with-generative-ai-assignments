from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


ALLOWED_CATEGORIES = [
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
]

OUTPUT_FIELDS = {"conflicting_claim", "conflict_type", "explanation"}


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def validate_model_output(value: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, dict):
        return ["output is not a JSON object"]
    if set(value) != OUTPUT_FIELDS:
        errors.append(f"fields must be exactly {sorted(OUTPUT_FIELDS)}")
    for field in OUTPUT_FIELDS:
        if field in value and (not isinstance(value[field], str) or not value[field].strip()):
            errors.append(f"{field} must be a non-empty string")
    if value.get("conflict_type") not in ALLOWED_CATEGORIES:
        errors.append("conflict_type is not an allowed category")
    return errors

