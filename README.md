# Detecting scientific conflicts with prompting

Course repository: https://github.com/Siddharth279moon/engineering-with-generative-ai-assignments

This repository is for the three assignments in *Engineering with Generative AI* (Winter Semester 2026/27). Assignment 1 lives at the repository root; `assignment2/` and `assignment3/` are reserved for the later work. Assignment 1 compares two fixed abstract-only prompts on three pairs of computer-science papers. The evaluated system is a local Ollama model; no API key or paid service is required.

The three pairs concern attention as explanation (`das-pair1`), emergent abilities and metric choice (`das-pair2`), and sharp minima as an explanation of generalization (`das-pair3`). Full PDFs, page-bounded text extractions, exact abstract transcriptions, and source hashes are retained for later retrieval work. Retrieval and agentic workflows are deliberately outside this assignment.

## Repository layout

- `data/`: paper metadata, source manifest, PDFs, extracted text, and abstracts
- `gold/reference/`: the three frozen reference answers
- `prompts/`: shared schema and the two fixed strategy bodies
- `src/`: source validation, Ollama runner, evaluation, and report tools
- `outputs/runs/`: immutable per-request evidence for real runs (ignored by Git)
- `evaluation/`: six scored responses and a side-by-side review
- `report/`: editable report source
- `output/pdf/`: rendered report PDF
- `tests/`: focused software and integrity checks
- `assignment2/`, `assignment3/`: folders for the later course assignments

## Environment and setup

The project was prepared on Windows with Python 3.13.7 and Ollama 0.40.21. From PowerShell in the repository root:

```powershell
python -m pip install -r requirements.txt
python -m src.acquire
python -m src.source_tools --json
python -m unittest -v
```

The completed run `primary-20261207` used `qwen2.5:3b`. To prepare the model on another machine:

```powershell
ollama pull qwen2.5:3b
ollama list
```

The runner uses Ollama's local `/api/generate` endpoint with `stream=false`, a JSON schema, temperature 0, seed 42, `num_ctx=8192`, and `num_predict=512`. Temperature 0 and a fixed seed reduce variation but do not establish perfect determinism. The implementation follows the official [generate endpoint](https://docs.ollama.com/api/generate) and [model-list endpoint](https://docs.ollama.com/api/tags) documentation.

## Source acquisition

The six official open-access PDFs can be downloaded from ACL Anthology, arXiv, NeurIPS proceedings, and PMLR using the URLs in `data/papers.json`. Download and validate them with:

```powershell
python -m src.acquire
python -m src.source_tools --json
```

The acquisition command keeps existing files unless `--overwrite` is supplied and rejects non-PDF responses. Source PDFs are kept locally but ignored by Git to avoid redistributing third-party papers; the manifest records official URLs and hashes. Source validation verifies the PDF header and page count, extracts every page with a visible boundary marker, and rewrites `data/source_manifest.json`. The abstract files contain transcriptions with limited typography normalization, not summaries.

## Reference answers and prompts

The approved reference answers are in `gold/reference/`. `gold/manifest.json` records their hashes alongside those of the abstracts and prompts. The runner checks these hashes before execution. Reference-answer text is never inserted into model requests.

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

For a new six-request run:

```powershell
python -m src.evaluation create --run-id primary-YYYYMMDD
```

Open the generated review document and enter judgments in the matching CSV. `valid_json` and `conflict_type_correct` are automatic. The remaining fields record claim correctness, an explanation score from 1 to 5, notes, and who assessed them. The completed `primary-20261207` evaluation is already in `evaluation/`.

Validate and summarize completed judgments with:

```powershell
python -m src.evaluation summarize --run-id primary-YYYYMMDD
```

The command fails if a required judgment is missing.

Inspect the saved responses for a genuine mistake or substantive omission. Copy `evaluation/failure_analysis_TEMPLATE.json` to `evaluation/primary-YYYYMMDD-failure.json`, fill all fields, and keep `quoted_passage` as a short exact substring of the raw response. The final-report builder verifies that quotation against the saved evidence.

## Report

The completed report is `report/report.md`, with its two-page PDF in `output/pdf/report.pdf`. To regenerate both from the saved run and evaluation:

```powershell
python -m src.final_report --run-id primary-YYYYMMDD
```

This command checks all six requests, completed scores, provenance, and the failure quotations against saved responses. It rejects a PDF longer than two pages.

Create the final allowlisted submission archive after the report passes inspection:

```powershell
python -m src.create_submission --run-id primary-20261207 --overwrite
```

The ZIP includes a short `README.txt`, a text file with the repository link and tool-use statement, frozen labels, bibliographic metadata, abstracts, fixed prompts, all six parsed outputs and request records, configuration, evaluation with provenance, the final report, tests, and reproducible source code. Markdown documents are packaged as `.txt` files. It excludes paper PDFs, full-paper text extractions, raw server-response bulk, Git metadata, model weights, environments, caches, temporary files, and draft report artifacts.

## Limitations

The dataset is small, purposively selected, and concentrated on methodological or interpretive disagreements. Exact category match does not resolve reasonable category ambiguity. The papers are well known and may have appeared in model training data, so an abstract-only prompt does not prove that the model relied only on the supplied abstracts. Full-text retrieval could provide passage-level evidence in Assignment 2, but it is not implemented here.

