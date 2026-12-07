from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from src.common import read_json, sha256_bytes, sha256_file, write_json
from src.experiment import DEFAULT_OPTIONS, OUTPUT_SCHEMA
from src.prompts import prompt_template_hashes


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FIELDS = {
    "pair_id", "domain", "paper_a", "paper_b", "conflicting_claim",
    "conflict_type", "evidence_a", "evidence_b", "explanation",
}


def freeze(approval_note: str) -> None:
    draft_paths = sorted((ROOT / "gold" / "drafts").glob("das-pair*.json"))
    if len(draft_paths) != 3:
        raise ValueError("expected exactly three draft labels")
    destination = ROOT / "gold" / "reference"
    destination.mkdir(parents=True, exist_ok=True)
    labels = []
    for draft_path in draft_paths:
        value = read_json(draft_path)
        if set(value) != REQUIRED_FIELDS:
            raise ValueError(f"unexpected fields in {draft_path}")
        output_path = destination / draft_path.name
        shutil.copyfile(draft_path, output_path)
        labels.append({"pair_id": value["pair_id"], "path": output_path.relative_to(ROOT).as_posix(), "sha256": sha256_file(output_path)})

    abstract_hashes = {
        path.stem: sha256_file(path) for path in sorted((ROOT / "data" / "abstracts").glob("das-pair*.txt"))
    }
    environment = read_json(ROOT / "data" / "environment.json")
    installed_model = environment.get("installed_after_selection", {})
    manifest = {
        "review_status": "approved_by_user",
        "approved_at": datetime.now(timezone.utc).isoformat(),
        "approval_note": approval_note,
        "gold_labels": labels,
        "abstract_hashes": abstract_hashes,
        "prompt_template_hashes": prompt_template_hashes(),
        "request_format_sha256": sha256_bytes(json.dumps({"stream": False, "format": OUTPUT_SCHEMA, "options": DEFAULT_OPTIONS}, sort_keys=True, separators=(",", ":")).encode("utf-8")),
        "generation_options": DEFAULT_OPTIONS,
        "selected_model": "qwen2.5:3b",
        "selected_model_digest": installed_model.get("digest"),
        "selected_model_quantization": installed_model.get("quantization_level"),
        "model_selection_reason": "Selected because no local model was installed.",
    }
    write_json(ROOT / "gold" / "manifest.json", manifest)
    print("Frozen three approved reference labels.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Freeze user-approved reference labels.")
    parser.add_argument("--approval-note", required=True, help="factual note identifying the user's approval")
    args = parser.parse_args()
    freeze(args.approval_note)


if __name__ == "__main__":
    main()

