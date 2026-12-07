from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from src.common import read_json, write_json


ROOT = Path(__file__).resolve().parents[1]
FIELDS = [
    "pair_id", "strategy", "valid_json", "conflict_type_correct",
    "conflicting_claim_correct", "explanation_score", "evaluator_notes",
    "evaluation_provenance",
]


def text_or_missing(path: Path) -> str:
    if not path.exists():
        return "[No parsed output: inspect raw_response.json and status.json.]"
    return json.dumps(read_json(path), ensure_ascii=False, indent=2)


def create_evaluation(run_id: str) -> tuple[Path, Path]:
    run_dir = ROOT / "outputs" / "runs" / run_id
    summary = read_json(run_dir / "summary.json")
    if summary["completed"] != 6:
        raise ValueError("six completed primary requests are required before evaluation")

    gold = {read_json(path)["pair_id"]: read_json(path) for path in (ROOT / "gold" / "reference").glob("*.json")}
    if len(gold) != 3:
        raise ValueError("three frozen reference labels are required")

    csv_path = ROOT / "evaluation" / f"{run_id}.csv"
    prior_manual = {}
    if csv_path.exists():
        with csv_path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                prior_manual[(row["pair_id"], row["strategy"])] = {
                    field: row.get(field, "")
                    for field in (
                        "conflicting_claim_correct", "explanation_score",
                        "evaluator_notes", "evaluation_provenance",
                    )
                }

    rows = []
    review_parts = [f"# Manual evaluation — {run_id}", "", "Rubric: 1 incorrect/unsupported; 2 broad topic but misstated; 3 broadly correct with a substantial omission; 4 correct with a minor omission; 5 matches in substance and preserves scope.", ""]
    detail_parts = []
    for status in summary["records"]:
        pair_id = status["pair_id"]
        strategy = status["strategy"]
        request_dir = run_dir / status["request_id"]
        parsed_path = request_dir / "parsed_output.json"
        parsed = read_json(parsed_path) if parsed_path.exists() else None
        exact_match = bool(parsed and parsed.get("conflict_type") == gold[pair_id]["conflict_type"])
        manual = prior_manual.get((pair_id, strategy), {})
        rows.append({
            "pair_id": pair_id,
            "strategy": strategy,
            "valid_json": str(bool(status["valid_json"])).lower(),
            "conflict_type_correct": str(exact_match).lower(),
            "conflicting_claim_correct": manual.get("conflicting_claim_correct", ""),
            "explanation_score": manual.get("explanation_score", ""),
            "evaluator_notes": manual.get("evaluator_notes", ""),
            "evaluation_provenance": manual.get("evaluation_provenance", ""),
        })
        detail_parts.extend([
            f"## {pair_id} — {strategy}", "",
            f"Automatic validity: `{status['valid_json']}`; exact category match: `{exact_match}`", "",
            "### Frozen reference", "", "```json", json.dumps(gold[pair_id], ensure_ascii=False, indent=2), "```", "",
            "### Model response", "", "```json", text_or_missing(parsed_path), "```", "",
            "### Assessment recorded in the CSV", "",
            f"- `conflicting_claim_correct`: {rows[-1]['conflicting_claim_correct'] or '[blank]'}",
            f"- `explanation_score`: {rows[-1]['explanation_score'] or '[blank]'}",
            f"- `evaluator_notes`: {rows[-1]['evaluator_notes'] or '[blank]'}",
            f"- `evaluation_provenance`: {rows[-1]['evaluation_provenance'] or '[blank]'}",
            "",
        ])

    review_parts.extend([
        "## Automatic overview",
        "",
        "| Pair | Strategy | Valid JSON | Category exact | Claim correct | Explanation (1-5) |",
        "|---|---|---:|---:|---:|---:|",
    ])
    for row in rows:
        review_parts.append(
            f"| {row['pair_id']} | {row['strategy']} | {row['valid_json']} | "
            f"{row['conflict_type_correct']} | {row['conflicting_claim_correct']} | {row['explanation_score']} |"
        )
    provenances = sorted({row["evaluation_provenance"] for row in rows if row["evaluation_provenance"]})
    provenance_text = ", ".join(provenances) if provenances else "not yet recorded"
    if provenances == ["human"]:
        provenance_note = "These judgments were recorded after manual review of the six responses."
    elif provenances == ["ai_assisted_reviewed"]:
        provenance_note = "The suggested scores and notes were reviewed and accepted."
    elif provenances == ["ai_assisted_user_supplied"]:
        provenance_note = "The AI-assisted values are not independently completed human evaluation."
    else:
        provenance_note = "The rows do not all use the same evaluation provenance."
    review_parts.extend([
        "",
        "Automatic category correctness is exact string matching against the frozen primary label. "
        f"Claim and explanation assessment provenance: `{provenance_text}`. "
        f"{provenance_note}",
        "",
    ])
    review_parts.extend(detail_parts)

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    review_path = ROOT / "evaluation" / f"{run_id}-review.md"
    review_path.write_text("\n".join(review_parts), encoding="utf-8", newline="\n")
    return csv_path, review_path


def summarize_evaluation(run_id: str) -> dict:
    csv_path = ROOT / "evaluation" / f"{run_id}.csv"
    if not csv_path.exists():
        raise ValueError(f"evaluation sheet does not exist: {csv_path}")
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    validate_manual_rows(rows)

    summary = {
        "run_id": run_id,
        "evaluation_provenance": sorted({row["evaluation_provenance"] for row in rows}),
        "rows": rows,
        "by_strategy": {},
    }
    for strategy in ("direct", "structured"):
        selected = [row for row in rows if row["strategy"] == strategy]
        summary["by_strategy"][strategy] = {
            "valid_json": sum(row["valid_json"] == "true" for row in selected),
            "exact_category_matches": sum(row["conflict_type_correct"] == "true" for row in selected),
            "claim_correct": sum(row["conflicting_claim_correct"].lower() == "true" for row in selected),
            "mean_explanation_score": round(sum(int(row["explanation_score"]) for row in selected) / len(selected), 2),
        }
    write_json(ROOT / "evaluation" / f"{run_id}-summary.json", summary)
    return summary


def validate_manual_rows(rows: list[dict]) -> None:
    if len(rows) != 6:
        raise ValueError("evaluation must contain six rows")
    missing = []
    for row in rows:
        if row["conflicting_claim_correct"].lower() not in {"true", "false"}:
            missing.append(f"{row['pair_id']}/{row['strategy']}: conflicting_claim_correct")
        try:
            score = int(row["explanation_score"])
            if score not in range(1, 6):
                raise ValueError
        except ValueError:
            missing.append(f"{row['pair_id']}/{row['strategy']}: explanation_score")
        if row.get("evaluation_provenance") not in {"human", "ai_assisted_user_supplied", "ai_assisted_reviewed"}:
            missing.append(f"{row['pair_id']}/{row['strategy']}: evaluation_provenance")
    if missing:
        raise ValueError("evaluation incomplete: " + "; ".join(missing))


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or summarize the manual evaluation sheet.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    create = subparsers.add_parser("create")
    create.add_argument("--run-id", required=True)
    summarize = subparsers.add_parser("summarize")
    summarize.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        if args.command == "create":
            csv_path, review_path = create_evaluation(args.run_id)
            print(f"Wrote {csv_path} and {review_path}")
        else:
            print(json.dumps(summarize_evaluation(args.run_id), ensure_ascii=False, indent=2))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()

