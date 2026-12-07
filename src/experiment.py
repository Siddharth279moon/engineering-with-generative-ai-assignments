from __future__ import annotations

import argparse
import csv
import importlib.metadata
import json
import platform
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.common import read_json, sha256_bytes, sha256_file, validate_model_output, write_json
from src.ollama_client import OllamaClient, OllamaError
from src.prompts import STRATEGIES, build_prompt, prompt_template_hashes


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 512}
OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "conflicting_claim": {"type": "string"},
        "conflict_type": {
            "type": "string",
            "enum": [
                "contradictory_results",
                "methodological_disagreement",
                "replication_failure",
                "definition_scope_mismatch",
                "effect_size_disagreement",
                "outdated_information",
            ],
        },
        "explanation": {"type": "string"},
    },
    "required": ["conflicting_claim", "conflict_type", "explanation"],
    "additionalProperties": False,
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_pair_inputs() -> list[dict[str, Any]]:
    data = read_json(ROOT / "data" / "papers.json")
    papers = {paper["paper_id"]: paper for paper in data["papers"]}
    result = []
    for pair in data["pairs"]:
        paper_a = papers[pair["paper_a"]]
        paper_b = papers[pair["paper_b"]]
        abstract_a = (ROOT / paper_a["abstract_path"]).read_text(encoding="utf-8").strip()
        abstract_b = (ROOT / paper_b["abstract_path"]).read_text(encoding="utf-8").strip()
        result.append({**pair, "paper_a_record": paper_a, "paper_b_record": paper_b, "abstract_a": abstract_a, "abstract_b": abstract_b})
    return result


def validate_approval_gate(model: str | None = None) -> dict:
    manifest_path = ROOT / "gold" / "manifest.json"
    if not manifest_path.exists():
        raise ValueError("gold/manifest.json is absent: reference-label review has not been approved and frozen")
    manifest = read_json(manifest_path)
    if manifest.get("review_status") != "approved_by_user":
        raise ValueError("gold manifest does not record approved_by_user status")
    for entry in manifest.get("gold_labels", []):
        path = ROOT / entry["path"]
        if sha256_file(path) != entry["sha256"]:
            raise ValueError(f"approved gold label changed after freezing: {path}")
    current_abstract_hashes = {
        path.stem: sha256_file(path)
        for path in sorted((ROOT / "data" / "abstracts").glob("das-pair*.txt"))
    }
    if current_abstract_hashes != manifest.get("abstract_hashes"):
        raise ValueError("abstract inputs changed after the reference labels were frozen")
    if prompt_template_hashes() != manifest.get("prompt_template_hashes"):
        raise ValueError("prompt templates changed after the reference labels were frozen")
    request_format_hash = sha256_bytes(
        json.dumps(
            {"stream": False, "format": OUTPUT_SCHEMA, "options": DEFAULT_OPTIONS},
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    )
    if request_format_hash != manifest.get("request_format_sha256"):
        raise ValueError("output schema or generation options changed after freezing")
    if model is not None and model != manifest.get("selected_model"):
        raise ValueError(f"model must remain fixed at {manifest.get('selected_model')!r}")
    return manifest


def build_requests(model: str) -> list[dict]:
    requests = []
    for pair in load_pair_inputs():
        for strategy in STRATEGIES:
            prompt = build_prompt(strategy, pair["abstract_a"], pair["abstract_b"])
            request_id = f"{pair['pair_id']}--{strategy}"
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "format": OUTPUT_SCHEMA,
                "options": DEFAULT_OPTIONS,
                "keep_alive": "5m",
            }
            requests.append(
                {
                    "request_id": request_id,
                    "pair_id": pair["pair_id"],
                    "strategy": strategy,
                    "payload": payload,
                    "prompt_sha256": sha256_bytes(prompt.encode("utf-8")),
                    "abstract_a_sha256": sha256_bytes(pair["abstract_a"].encode("utf-8")),
                    "abstract_b_sha256": sha256_bytes(pair["abstract_b"].encode("utf-8")),
                }
            )
    return requests


def parse_response(raw_response: dict) -> tuple[Any | None, list[str]]:
    errors: list[str] = []
    if not raw_response.get("done"):
        errors.append("server did not mark the response complete")
    if raw_response.get("done_reason") not in (None, "stop"):
        errors.append(f"generation ended with done_reason={raw_response.get('done_reason')!r}")
    response_text = raw_response.get("response")
    if not isinstance(response_text, str):
        return None, errors + ["server response field is not a string"]
    try:
        parsed = json.loads(response_text)
    except json.JSONDecodeError as exc:
        return None, errors + [f"model response is malformed JSON: {exc}"]
    errors.extend(validate_model_output(parsed))
    return parsed, errors


def environment_record() -> dict:
    try:
        ollama_version = subprocess.run(
            ["ollama", "--version"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        ollama_version = "unavailable"
    record = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "ollama": ollama_version,
        "pypdf": importlib.metadata.version("pypdf"),
    }
    inspected_path = ROOT / "data" / "environment.json"
    if inspected_path.exists():
        record["hardware_selection_context"] = read_json(inspected_path)
    return record


def find_model(tags: dict, model: str) -> dict:
    for record in tags.get("models", []):
        if record.get("name") == model or record.get("model") == model:
            return record
    raise ValueError(f"model {model!r} is not installed; run: ollama pull {model}")


def prepare_run(run_dir: Path, model: str, client: OllamaClient) -> tuple[list[dict], dict]:
    approval = validate_approval_gate(model)
    tags = client.tags()
    model_record = find_model(tags, model)
    if model_record.get("digest") != approval.get("selected_model_digest"):
        raise ValueError("installed model digest differs from the frozen selection")
    if model_record.get("details", {}).get("quantization_level") != approval.get("selected_model_quantization"):
        raise ValueError("installed model quantization differs from the frozen selection")
    show = client.show(model)
    requests = build_requests(model)
    config = {
        "run_id": run_dir.name,
        "created_at": utc_now(),
        "status": "running",
        "model": model,
        "model_identity": model_record,
        "model_show": {
            "details": show.get("details", {}),
            "capabilities": show.get("capabilities", []),
            "parameters": show.get("parameters", ""),
        },
        "generation_options": DEFAULT_OPTIONS,
        "stream": False,
        "format": OUTPUT_SCHEMA,
        "template_hashes": prompt_template_hashes(),
        "gold_manifest_sha256": sha256_file(ROOT / "gold" / "manifest.json"),
        "approved_gold_label_hashes": approval["gold_labels"],
        "environment": environment_record(),
        "expected_request_count": 6,
    }
    run_dir.mkdir(parents=True, exist_ok=False)
    write_json(run_dir / "run_config.json", config)
    return requests, config


def run_experiment(run_id: str, model: str, base_url: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", run_id):
        raise ValueError("run-id must contain only letters, digits, dots, underscores, or hyphens")
    validate_approval_gate(model)
    run_dir = ROOT / "outputs" / "runs" / run_id
    client = OllamaClient(base_url)
    if run_dir.exists():
        config = read_json(run_dir / "run_config.json")
        if config["model"] != model:
            raise ValueError("cannot resume a run with a different model")
        current_model = find_model(client.tags(), model)
        if current_model.get("digest") != config["model_identity"].get("digest"):
            raise ValueError("cannot resume because the installed model digest changed")
        requests = build_requests(model)
    else:
        requests, config = prepare_run(run_dir, model, client)

    summary_records = []
    for request_record in requests:
        request_dir = run_dir / request_record["request_id"]
        status_path = request_dir / "status.json"
        if status_path.exists() and read_json(status_path).get("completed"):
            summary_records.append(read_json(status_path))
            continue

        request_dir.mkdir(parents=True, exist_ok=True)
        write_json(request_dir / "request.json", request_record)
        started = time.perf_counter()
        started_at = utc_now()
        try:
            raw_response, retry_count = client.generate(request_record["payload"])
            duration = time.perf_counter() - started
            write_json(request_dir / "raw_response.json", raw_response)
            parsed, errors = parse_response(raw_response)
            if parsed is not None:
                write_json(request_dir / "parsed_output.json", parsed)
            status = {
                "request_id": request_record["request_id"],
                "pair_id": request_record["pair_id"],
                "strategy": request_record["strategy"],
                "started_at": started_at,
                "finished_at": utc_now(),
                "duration_seconds": round(duration, 3),
                "transport_retries": retry_count,
                "completed": True,
                "valid_json": not errors,
                "validation_errors": errors,
                "done_reason": raw_response.get("done_reason"),
                "prompt_eval_count": raw_response.get("prompt_eval_count"),
                "eval_count": raw_response.get("eval_count"),
            }
        except OllamaError as exc:
            status = {
                "request_id": request_record["request_id"],
                "pair_id": request_record["pair_id"],
                "strategy": request_record["strategy"],
                "started_at": started_at,
                "finished_at": utc_now(),
                "duration_seconds": round(time.perf_counter() - started, 3),
                "completed": False,
                "valid_json": False,
                "validation_errors": [str(exc)],
            }
        write_json(status_path, status)
        summary_records.append(status)

    summary = {
        "run_id": run_id,
        "model": model,
        "finished_at": utc_now(),
        "expected": 6,
        "completed": sum(record["completed"] for record in summary_records),
        "valid_json": sum(record["valid_json"] for record in summary_records),
        "records": summary_records,
    }
    write_json(run_dir / "summary.json", summary)
    config["status"] = "complete" if summary["completed"] == 6 else "incomplete"
    config["finished_at"] = summary["finished_at"]
    write_json(run_dir / "run_config.json", config)
    return run_dir


def dry_run(model: str, output_path: Path) -> None:
    requests = build_requests(model)
    value = {
        "notice": "Request-construction check only; no model was called.",
        "model": model,
        "template_hashes": prompt_template_hashes(),
        "requests": requests,
    }
    write_json(output_path, value)
    print(f"Wrote {len(requests)} unexecuted requests to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the fixed abstract-only Ollama experiment.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    dry_parser = subparsers.add_parser("dry-run")
    dry_parser.add_argument("--model", default="qwen2.5:3b")
    dry_parser.add_argument("--output", type=Path, default=ROOT / "outputs" / "dry_run_requests.json")
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--run-id", required=True)
    run_parser.add_argument("--model", default="qwen2.5:3b")
    run_parser.add_argument("--base-url", default="http://127.0.0.1:11434")
    args = parser.parse_args()
    try:
        if args.command == "dry-run":
            dry_run(args.model, args.output)
        else:
            run_dir = run_experiment(args.run_id, args.model, args.base_url)
            print(f"Run evidence saved in {run_dir}")
    except (ValueError, OllamaError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()

