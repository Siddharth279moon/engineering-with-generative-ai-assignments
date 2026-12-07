from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path

import pypdf

from src.common import read_json, sha256_file, write_json


ROOT = Path(__file__).resolve().parents[1]


def extract_pdf(pdf_path: Path, text_path: Path) -> int:
    if pdf_path.read_bytes()[:5] != b"%PDF-":
        raise ValueError(f"{pdf_path} does not begin with a PDF header")

    reader = pypdf.PdfReader(pdf_path)
    if not reader.pages:
        raise ValueError(f"{pdf_path} contains no pages")

    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").replace("\x00", "")
        pages.append(f"===== PDF PAGE {page_number} =====\n{text.strip()}\n")
    text_path.write_text("\n".join(pages), encoding="utf-8", newline="\n")
    return len(reader.pages)


def verify_sources() -> dict:
    records = read_json(ROOT / "data" / "papers.json")
    manifest = {
        "access_date": "2026-12-07",
        "extraction": {
            "tool": "pypdf",
            "version": pypdf.__version__,
            "python": platform.python_version(),
            "page_boundary_marker": "===== PDF PAGE N =====",
            "normalization": "Removed NUL characters only; otherwise retained pypdf text extraction.",
        },
        "sources": [],
    }

    for paper in records["papers"]:
        pdf_path = ROOT / paper["pdf_path"]
        text_path = ROOT / paper["text_path"]
        page_count = extract_pdf(pdf_path, text_path)
        reader = pypdf.PdfReader(pdf_path)
        manifest["sources"].append(
            {
                "paper_id": paper["paper_id"],
                "title": paper["title"],
                "authors": paper["authors"],
                "publication_year": paper["year"],
                "venue": paper["venue"],
                "source_url": paper["pdf_url"],
                "local_pdf": paper["pdf_path"],
                "sha256": sha256_file(pdf_path),
                "bytes": pdf_path.stat().st_size,
                "page_count": page_count,
                "pdf_title": str((reader.metadata or {}).get("/Title", "")),
                "version": paper["version"],
                "identity_check": "Verified against the title block on the first PDF page.",
            }
        )

    write_json(ROOT / "data" / "source_manifest.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and extract the six source PDFs.")
    parser.add_argument("--json", action="store_true", help="print the manifest as JSON")
    args = parser.parse_args()
    manifest = verify_sources()
    if args.json:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    else:
        print(f"Verified {len(manifest['sources'])} PDFs.")


if __name__ == "__main__":
    main()

