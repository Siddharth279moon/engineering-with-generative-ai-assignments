# Detecting scientific conflicts with prompting

This repository implements Assignment 1 for *Engineering with Generative AI* (Winter Semester 2026/27). It compares two fixed abstract-only prompts on three pairs of computer-science papers. The evaluated system is a local Ollama model; no API key or paid service is required.

The three pairs concern attention as explanation (`das-pair1`), emergent abilities and metric choice (`das-pair2`), and sharp minima as an explanation of generalization (`das-pair3`). Full PDFs, page-bounded text extractions, exact abstract transcriptions, and source hashes are retained for later retrieval work. Retrieval and agentic workflows are deliberately outside this assignment.

## Repository layout

- `data/`: paper metadata, source manifest, PDFs, extracted text, and abstracts
- `gold/drafts/`: evidence-backed reference-answer drafts
- `gold/REVIEW_REQUIRED.md`: concise review gate for the student
- `prompts/`: shared schema and the two fixed strategy bodies
- `src/`: source validation, Ollama runner, evaluation, and report tools
- `outputs/runs/`: immutable per-request evidence for real runs (ignored by Git)
- `evaluation/`: the six-row human evaluation sheet and side-by-side review
- `report/`: editable report source
- `output/pdf/`: rendered report PDF
- `tests/`: focused software and integrity checks

## Environment and setup

The project was prepared on Windows with Python 3.13.7 and Ollama 0.40.21. From PowerShell in the repository root:

```powershell
python -m pip install -r requirements.txt
python -m src.source_tools --json
python -m unittest -v
```

Ollama had no installed model at setup, so the recorded default is `qwen2.5:3b`:

```powershell
ollama pull qwen2.5:3b
ollama list
```

The runner uses Ollama's local `/api/generate` endpoint with `stream=false`, a JSON schema, temperature 0, seed 42, `num_ctx=8192`, and `num_predict=512`. Temperature 0 and a fixed seed reduce variation but do not establish perfect determinism. The implementation follows the official [generate endpoint](https://docs.ollama.com/api/generate) and [model-list endpoint](https://docs.ollama.com/api/tags) documentation.

## Source acquisition

The six official open-access PDFs were downloaded from ACL Anthology, arXiv, NeurIPS proceedings, and PMLR using the URLs in `data/papers.json`. Re-run extraction and integrity recording with:

```powershell
python -m src.acquire
python -m src.source_tools --json
```

The acquisition command keeps existing files unless `--overwrite` is supplied and rejects non-PDF responses. Source PDFs are retained locally but ignored by Git to avoid redistributing third-party papers; the manifest records official URLs and hashes. Source validation verifies the PDF header and page count, extracts every page with a visible boundary marker, and rewrites `data/source_manifest.json`. The abstract README documents the limited typography normalization. Do not replace an abstract with a summary.

## Reference-label review and prompt freeze

Read `gold/REVIEW_REQUIRED.md` and the three JSON files in `gold/drafts/`. They are AI-assisted drafts, not student-approved labels. After the student approves them, freeze exact copies and record their hashes:

```powershell
python -m src.freeze_gold --approval-note "Approved by the student on YYYY-MM-DD"
```

Do not run that command before actual approval. It creates `gold/reference/` and `gold/manifest.json`. The real runner refuses to start without this gate and verifies that frozen label hashes have not changed. Gold-label text is never inserted into model requests.

The prompts can be inspected without calling a model:

```powershell
python -m src.experiment dry-run --model qwen2.5:3b
```

The dry run is only a request-construction check and is not experimental evidence.

## Run the six fixed requests

Start Ollama, then assign a new run identifier. A run directory is never overwritten; rerunning the same identifier resumes only incomplete work.

```powershell
python -m src.experiment run --run-id primary-YYYYMMDD --model qwen2.5:3b
```

Each request directory preserves the exact request, raw server response, parsed output when available, timestamps, duration, retry count, token counts, and validation status. Only transport failures receive bounded retries. Malformed JSON, invalid categories, and truncated generations remain recorded failures and are not repaired by another model call.

Raw run evidence remains under the ignored `outputs/runs/` directory. Create a smaller Git-friendly copy containing all six requests, parsed outputs, validation records, run configuration, and summary with:

```powershell
python -m src.package_run --run-id primary-YYYYMMDD
```

The package is written to `outputs/submission/`. Raw server responses remain available locally and are deliberately not duplicated into the Git package.

## Manual evaluation

After all six calls complete:

```powershell
python -m src.evaluation create --run-id primary-YYYYMMDD
```

Open the generated `evaluation/primary-YYYYMMDD-review.md` and record the assessment in the matching CSV. `valid_json` and `conflict_type_correct` are automatic. Fill `conflicting_claim_correct`, `explanation_score`, `evaluator_notes`, and `evaluation_provenance`. Supported provenance values are `human` and `ai_assisted_user_supplied`; the latter must not be described as independently completed human manual evaluation. Scores use the assignment's 1-5 rubric. A defensible alternative category can be discussed in notes while the exact-match column remains unchanged.

Validate and summarize completed judgments with:

```powershell
python -m src.evaluation summarize --run-id primary-YYYYMMDD
```

The command fails if any manual judgment is missing. Do not describe proposed notes or machine-generated scores as manual evaluation.

Inspect the saved responses for a genuine mistake or substantive omission. Copy `evaluation/failure_analysis_TEMPLATE.json` to `evaluation/primary-YYYYMMDD-failure.json`, fill all fields, and keep `quoted_passage` as a short exact substring of the raw response. The final-report builder verifies that quotation against the saved evidence.

## Report

`report/report_draft.md` is deliberately marked as pending until manual judgments are complete. It may contain completed automatic checks and a verified failure analysis while manual cells remain visibly pending. Render the current draft with:

```powershell
python -m src.report_pdf
```

The renderer writes `output/pdf/report_draft.pdf` and rejects a document longer than two pages. After completing the CSV and verified failure file, generate the editable final source, results table, and PDF directly from saved evidence:

```powershell
python -m src.final_report --run-id primary-YYYYMMDD
```

This command refuses incomplete manual scores, fewer than six completed calls, or a failure quote that is absent from the saved model response. It writes `report/report.md` and `output/pdf/report.pdf`, and rejects a PDF longer than two pages. Inspect both rendered pages before treating the report as final.

Create the final allowlisted submission archive after the report passes inspection:

```powershell
python -m src.create_submission --run-id primary-YYYYMMDD
```

The ZIP includes frozen labels, bibliographic metadata, abstracts and extracted text, fixed prompts, all six parsed outputs and request records, configuration, evaluation with provenance, the final report, tests, and reproducible source code. It excludes paper PDFs, raw server-response bulk, Git metadata, model weights, environments, caches, temporary files, and draft report artifacts.

## Limitations

The dataset is small, purposively selected, and concentrated on methodological or interpretive disagreements. Exact category match does not resolve reasonable category ambiguity. The papers are well known and may have appeared in model training data, so an abstract-only prompt does not prove that the model relied only on the supplied abstracts. Full-text retrieval could provide passage-level evidence in Assignment 2, but it is not implemented here.

