from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from src.common import read_json, sha256_file, write_json


ROOT = Path(__file__).resolve().parents[1]


def copy_file(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


def package_run(run_id: str) -> Path:
    run_dir = ROOT / "outputs" / "runs" / run_id
    summary = read_json(run_dir / "summary.json")
    if summary.get("completed") != 6:
        raise ValueError("submission packaging requires six completed requests")

    package_dir = ROOT / "outputs" / "submission" / run_id
    if package_dir.exists():
        raise ValueError(f"submission package already exists: {package_dir}")

    copy_file(run_dir / "run_config.json", package_dir / "run_config.json")
    copy_file(run_dir / "summary.json", package_dir / "summary.json")
    for record in summary["records"]:
        request_id = record["request_id"]
        request_dir = run_dir / request_id
        copy_file(request_dir / "request.json", package_dir / "requests" / f"{request_id}.json")
        copy_file(request_dir / "status.json", package_dir / "metadata" / f"{request_id}.json")
        parsed_path = request_dir / "parsed_output.json"
        if parsed_path.exists():
            copy_file(parsed_path, package_dir / "parsed_outputs" / f"{request_id}.json")

    files = sorted(path for path in package_dir.rglob("*") if path.is_file())
    manifest = {
        "run_id": run_id,
        "purpose": "Git-friendly submission copy of requests, parsed outputs, and run metadata. Original raw Ollama responses remain in outputs/runs and are not copied here.",
        "files": [
            {
                "path": path.relative_to(ROOT).as_posix(),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
            for path in files
        ],
    }
    write_json(package_dir / "package_manifest.json", manifest)
    return package_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a Git-friendly package from an immutable run.")
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        output = package_run(args.run_id)
        print(f"Wrote submission package to {output}")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

