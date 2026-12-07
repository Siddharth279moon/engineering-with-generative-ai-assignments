from __future__ import annotations

import argparse
import urllib.error
import urllib.request
from pathlib import Path

from src.common import read_json


ROOT = Path(__file__).resolve().parents[1]


def download(url: str, destination: Path, overwrite: bool = False) -> str:
    if destination.exists() and not overwrite:
        return "kept existing file"
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "university-assignment-source-acquisition/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            content = response.read()
    except (urllib.error.URLError, TimeoutError) as exc:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(f"failed to download {url}: {exc}") from exc
    if content[:5] != b"%PDF-":
        temporary.unlink(missing_ok=True)
        raise ValueError(f"download from {url} is not a PDF")
    temporary.write_bytes(content)
    temporary.replace(destination)
    return f"downloaded {len(content)} bytes"


def main() -> None:
    parser = argparse.ArgumentParser(description="Download the six official open-access PDFs.")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    papers = read_json(ROOT / "data" / "papers.json")["papers"]
    for paper in papers:
        destination = ROOT / paper["pdf_path"]
        print(f"{paper['paper_id']}: {download(paper['pdf_url'], destination, args.overwrite)}")


if __name__ == "__main__":
    main()

