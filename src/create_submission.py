from __future__ import annotations

import argparse
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from src.common import read_json, sha256_file, write_json


ROOT = Path(__file__).resolve().parents[1]


def collect_files(run_id: str) -> list[Path]:
    fixed_files = [
        ROOT / ".gitignore",
        ROOT / "README.txt",
        ROOT / "TOOLS_AND_REPOSITORY.txt",
        ROOT / "requirements.txt",
        ROOT / "data" / "papers.json",
        ROOT / "data" / "source_manifest.json",
        ROOT / "data" / "environment.json",
        ROOT / "gold" / "manifest.json",
        ROOT / "evaluation" / f"{run_id}.csv",
        ROOT / "evaluation" / f"{run_id}-review.md",
        ROOT / "evaluation" / f"{run_id}-summary.json",
        ROOT / "evaluation" / f"{run_id}-provenance.json",
        ROOT / "evaluation" / f"{run_id}-failure.json",
        ROOT / "report" / "report.md",
        ROOT / "output" / "pdf" / "report.pdf",
    ]
    pattern_files = []
    for pattern in (
        "data/abstracts/*",
        "gold/reference/*.json",
        "prompts/*.txt",
        "src/*.py",
        "tests/*.py",
        f"outputs/submission/{run_id}/**/*",
    ):
        pattern_files.extend(path for path in ROOT.glob(pattern) if path.is_file())
    files = sorted(set(fixed_files + pattern_files))
    missing = [path for path in files if not path.is_file()]
    if missing:
        raise ValueError("missing required submission files: " + ", ".join(str(path) for path in missing))
    return files


def archive_path(path: Path) -> str:
    relative_path = path.relative_to(ROOT)
    if relative_path.suffix.lower() == ".md":
        relative_path = relative_path.with_suffix(".txt")
    return relative_path.as_posix()


def create_submission(run_id: str, overwrite: bool = False) -> tuple[Path, Path]:
    files = collect_files(run_id)
    archive_paths = [archive_path(path) for path in files]
    if len(archive_paths) != len(set(archive_paths)):
        raise ValueError("two source files have the same path in the submission archive")
    evaluation_provenance = read_json(
        ROOT / "evaluation" / f"{run_id}-provenance.json"
    ).get("assessment_type")
    if evaluation_provenance not in {"human", "ai_assisted_user_supplied", "ai_assisted_reviewed"}:
        raise ValueError("missing or unsupported evaluation provenance")
    output_dir = ROOT / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)
    zip_path = output_dir / f"assignment1-{run_id}.zip"
    manifest_path = output_dir / f"assignment1-{run_id}-manifest.json"
    if (zip_path.exists() or manifest_path.exists()) and not overwrite:
        raise ValueError("submission output already exists; use --overwrite for an explicit rebuild")

    manifest = {
        "assignment": "Assignment 1: Detecting Scientific Conflicts with Prompting",
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "evaluation_provenance": evaluation_provenance,
        "root_in_zip": "assignment1",
        "excluded": [
            ".git metadata",
            "data/pdfs source documents",
            "data/extracted full-paper text (available in the course repository)",
            "outputs/runs raw server responses",
            "Ollama model weights",
            "virtual environments and dependency caches",
            "__pycache__, test caches, and tmp files",
            "draft report artifacts",
        ],
        "files": [
            {
                "path": archive_path(path),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
            for path in files
        ],
    }
    write_json(manifest_path, manifest)
    manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, f"assignment1/{archive_path(path)}")
        archive.writestr("assignment1/SUBMISSION_MANIFEST.json", manifest_bytes)
    return zip_path, manifest_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Create the final Assignment 1 submission ZIP.")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    try:
        zip_path, manifest_path = create_submission(args.run_id, args.overwrite)
        print(json.dumps({"zip": str(zip_path), "manifest": str(manifest_path)}, indent=2))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

