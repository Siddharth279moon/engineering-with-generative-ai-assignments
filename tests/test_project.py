from __future__ import annotations

import json
import csv
import tempfile
import unittest
import zipfile
from pathlib import Path

from pypdf import PdfReader

from src.common import ALLOWED_CATEGORIES, read_json, validate_model_output
from src.evaluation import validate_manual_rows
from src.experiment import build_requests, parse_response
from src.final_report import validate_failure
from src.report_pdf import build_pdf


ROOT = Path(__file__).resolve().parents[1]


class SourceTests(unittest.TestCase):
    def test_three_pairs_and_six_readable_sources(self) -> None:
        data = read_json(ROOT / "data" / "papers.json")
        self.assertEqual(3, len(data["pairs"]))
        self.assertEqual(6, len(data["papers"]))
        if not all((ROOT / paper["pdf_path"]).exists() for paper in data["papers"]):
            self.skipTest("source PDFs are downloaded separately with python -m src.acquire")
        for paper in data["papers"]:
            path = ROOT / paper["pdf_path"]
            self.assertEqual(b"%PDF-", path.read_bytes()[:5])
            self.assertGreater(len(PdfReader(path).pages), 0)

    def test_draft_gold_fields_and_categories(self) -> None:
        required = {
            "pair_id", "domain", "paper_a", "paper_b", "conflicting_claim",
            "conflict_type", "evidence_a", "evidence_b", "explanation",
        }
        draft_dir = ROOT / "gold" / "drafts"
        label_dir = draft_dir if draft_dir.exists() else ROOT / "gold" / "reference"
        paths = sorted(label_dir.glob("*.json"))
        self.assertEqual(3, len(paths))
        for path in paths:
            value = read_json(path)
            self.assertEqual(required, set(value))
            self.assertIn(value["conflict_type"], ALLOWED_CATEGORIES)

    def test_frozen_gold_hashes(self) -> None:
        manifest = read_json(ROOT / "gold" / "manifest.json")
        self.assertEqual("approved_by_user", manifest["review_status"])
        self.assertEqual(3, len(manifest["gold_labels"]))
        from src.common import sha256_file
        for record in manifest["gold_labels"]:
            self.assertEqual(record["sha256"], sha256_file(ROOT / record["path"]))


class PromptAndOutputTests(unittest.TestCase):
    def test_six_requests_and_identical_inputs_between_strategies(self) -> None:
        requests = build_requests("test-model")
        self.assertEqual(6, len(requests))
        by_pair = {}
        for record in requests:
            by_pair.setdefault(record["pair_id"], []).append(record)
        for records in by_pair.values():
            self.assertEqual(2, len(records))
            self.assertEqual(records[0]["abstract_a_sha256"], records[1]["abstract_a_sha256"])
            self.assertEqual(records[0]["abstract_b_sha256"], records[1]["abstract_b_sha256"])

    def test_gold_explanations_are_absent_from_requests(self) -> None:
        prompts = [record["payload"]["prompt"] for record in build_requests("test-model")]
        draft_dir = ROOT / "gold" / "drafts"
        label_dir = draft_dir if draft_dir.exists() else ROOT / "gold" / "reference"
        for path in label_dir.glob("*.json"):
            gold = read_json(path)
            for prompt in prompts:
                self.assertNotIn(gold["evidence_a"], prompt)
                self.assertNotIn(gold["evidence_b"], prompt)
                self.assertNotIn(gold["explanation"], prompt)

    def test_valid_and_invalid_model_output(self) -> None:
        valid = {
            "conflicting_claim": "The papers disagree about a measurement.",
            "conflict_type": "methodological_disagreement",
            "explanation": "Paper A uses one test. Paper B challenges that test.",
        }
        self.assertEqual([], validate_model_output(valid))
        self.assertTrue(validate_model_output({"conflict_type": "unknown"}))
        parsed, errors = parse_response({"done": True, "done_reason": "stop", "response": json.dumps(valid)})
        self.assertEqual(valid, parsed)
        self.assertEqual([], errors)
        parsed, errors = parse_response({"done": True, "done_reason": "stop", "response": "not json"})
        self.assertIsNone(parsed)
        self.assertTrue(errors)


class EvaluationAndReportTests(unittest.TestCase):
    def test_missing_manual_scores_are_rejected(self) -> None:
        rows = [
            {"pair_id": f"p{i // 2}", "strategy": "direct" if i % 2 == 0 else "structured", "conflicting_claim_correct": "", "explanation_score": ""}
            for i in range(6)
        ]
        with self.assertRaisesRegex(ValueError, "evaluation incomplete"):
            validate_manual_rows(rows)

    def test_draft_pdf_respects_page_limit(self) -> None:
        draft_path = ROOT / "report" / "report_draft.md"
        if not draft_path.exists():
            self.skipTest("draft report is excluded from the submission archive")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "draft.pdf"
            pages = build_pdf(draft_path, output)
            self.assertLessEqual(pages, 2)

    def test_primary_submission_and_provenance_label(self) -> None:
        package = ROOT / "outputs" / "submission" / "primary-20261207"
        summary = read_json(package / "summary.json")
        self.assertEqual(6, summary["completed"])
        self.assertEqual(6, summary["valid_json"])
        self.assertEqual(6, len(list((package / "parsed_outputs").glob("*.json"))))
        with (ROOT / "evaluation" / "primary-20261207.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(6, len(rows))
        self.assertTrue(all(row["conflicting_claim_correct"] == "true" for row in rows))
        self.assertEqual(["4", "3", "3", "3", "2", "2"], [row["explanation_score"] for row in rows])
        self.assertTrue(all(row["evaluation_provenance"] == "ai_assisted_reviewed" for row in rows))

    def test_failure_quotes_match_both_saved_responses(self) -> None:
        raw_dir = ROOT / "outputs" / "runs" / "primary-20261207"
        if not raw_dir.exists():
            self.skipTest("raw server responses are retained locally outside Git")
        failure = read_json(ROOT / "evaluation" / "primary-20261207-failure.json")
        validate_failure("primary-20261207", failure)

    def test_final_report_is_two_pages_with_provenance(self) -> None:
        pdf_path = ROOT / "output" / "pdf" / "report.pdf"
        self.assertEqual(2, len(PdfReader(pdf_path).pages))
        report_source = ROOT / "report" / "report.md"
        if not report_source.exists():
            report_source = ROOT / "report" / "report.txt"
        source = report_source.read_text(encoding="utf-8")
        self.assertIn("six scores began as AI-assisted suggestions", source)
        self.assertIn("I checked them and agreed with them", source)
        self.assertIn("note wording", source)
        self.assertIn("Both sharp-minima answers get Paper B's position wrong", source)
        self.assertNotIn("generally better", source)

    def test_submission_zip_contents_and_exclusions(self) -> None:
        zip_path = ROOT / "submission" / "assignment1-primary-20261207.zip"
        if not zip_path.exists():
            self.skipTest("the submission archive is not nested inside itself")
        with zipfile.ZipFile(zip_path) as archive:
            names = set(archive.namelist())
        required = {
            "assignment1/data/papers.json",
            "assignment1/README.txt",
            "assignment1/TOOLS_AND_REPOSITORY.txt",
            "assignment1/gold/manifest.json",
            "assignment1/prompts/direct.txt",
            "assignment1/prompts/structured.txt",
            "assignment1/evaluation/primary-20261207.csv",
            "assignment1/evaluation/primary-20261207-provenance.json",
            "assignment1/report/report.txt",
            "assignment1/evaluation/primary-20261207-review.txt",
            "assignment1/output/pdf/report.pdf",
            "assignment1/outputs/submission/primary-20261207/summary.json",
            "assignment1/SUBMISSION_MANIFEST.json",
        }
        self.assertTrue(required <= names)
        self.assertFalse(any(name.lower().endswith(".md") for name in names))
        self.assertEqual(6, len([name for name in names if "/parsed_outputs/" in name]))
        forbidden = ("/.git/", "/data/pdfs/", "/outputs/runs/", "__pycache__", "/tmp/", ".venv")
        self.assertFalse(any(any(token in name for token in forbidden) for name in names))


if __name__ == "__main__":
    unittest.main()

