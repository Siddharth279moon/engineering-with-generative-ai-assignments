from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.common import read_json
from src.evaluation import summarize_evaluation
from src.report_pdf import build_pdf


ROOT = Path(__file__).resolve().parents[1]
FAILURE_FIELDS = {
    "pair_id", "strategy", "quoted_passage", "related_strategy",
    "related_quoted_passage", "analysis", "reference_contrast", "possible_cause",
}


def compact_prompt(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def validate_failure(run_id: str, failure: dict) -> None:
    if set(failure) != FAILURE_FIELDS:
        raise ValueError(f"failure analysis fields must be exactly {sorted(FAILURE_FIELDS)}")
    request_id = f"{failure['pair_id']}--{failure['strategy']}"
    raw_path = ROOT / "outputs" / "runs" / run_id / request_id / "raw_response.json"
    if not raw_path.exists():
        raise ValueError(f"no raw response exists for {request_id}")
    raw_text = read_json(raw_path).get("response", "")
    quote = failure["quoted_passage"].strip()
    if not quote or quote not in raw_text:
        raise ValueError("quoted_passage must be an exact substring of the saved model response")
    if len(quote.split()) > 40:
        raise ValueError("keep the failure quote to at most 40 words")
    related_request_id = f"{failure['pair_id']}--{failure['related_strategy']}"
    related_raw_path = ROOT / "outputs" / "runs" / run_id / related_request_id / "raw_response.json"
    if not related_raw_path.exists():
        raise ValueError(f"no raw response exists for {related_request_id}")
    related_raw_text = read_json(related_raw_path).get("response", "")
    related_quote = failure["related_quoted_passage"].strip()
    if not related_quote or related_quote not in related_raw_text:
        raise ValueError("related_quoted_passage must be an exact substring of the saved model response")
    if len(related_quote.split()) > 40:
        raise ValueError("keep the related failure quote to at most 40 words")
    for field in ("analysis", "reference_contrast", "possible_cause"):
        if not isinstance(failure[field], str) or not failure[field].strip():
            raise ValueError(f"{field} must be completed")


def render_results_rows(rows: list[dict]) -> str:
    output = ["| Pair | Strategy | Valid JSON | Category exact | Claim correct | Explanation (1-5) |", "|---|---|---:|---:|---:|---:|"]
    for row in rows:
        output.append(
            f"| {row['pair_id']} | {row['strategy']} | {row['valid_json']} | "
            f"{row['conflict_type_correct']} | {row['conflicting_claim_correct']} | {row['explanation_score']} |"
        )
    return "\n".join(output)


def build_final_report(run_id: str) -> tuple[Path, Path, int]:
    evaluation = summarize_evaluation(run_id)
    if len(evaluation["evaluation_provenance"]) != 1:
        raise ValueError("all evaluation rows must use the same provenance")
    assessment_type = evaluation["evaluation_provenance"][0]
    provenance_path = ROOT / "evaluation" / f"{run_id}-provenance.json"
    if not provenance_path.exists():
        raise ValueError(f"missing evaluation provenance record: {provenance_path}")
    provenance = read_json(provenance_path)
    if provenance.get("assessment_type") != assessment_type:
        raise ValueError("evaluation provenance record does not match the CSV")
    if assessment_type == "human":
        disclosure = (
            "ChatGPT helped identify the paper pairs and plan the experiment; Codex assisted with "
            "implementation, evidence checks, note wording, and report drafting; "
            f"{read_json(ROOT / 'outputs' / 'runs' / run_id / 'run_config.json')['model']} was the evaluated local model; "
            "the six responses were evaluated manually."
        )
    elif assessment_type == "ai_assisted_reviewed":
        disclosure = (
            "ChatGPT helped identify the paper pairs and plan the experiment; Codex assisted with "
            "implementation, evidence checks, note wording, and report drafting; "
            f"{read_json(ROOT / 'outputs' / 'runs' / run_id / 'run_config.json')['model']} was the evaluated local model. "
            "The scores began as AI-assisted suggestions and were reviewed and accepted."
        )
    elif assessment_type == "ai_assisted_user_supplied":
        disclosure = (
            "ChatGPT assisted candidate-pair identification and experimental planning; Codex assisted "
            "implementation, evidence checking, and report drafting; "
            f"{read_json(ROOT / 'outputs' / 'runs' / run_id / 'run_config.json')['model']} was the evaluated local model; "
            "the frozen references were approved, while the output scores and notes are AI-assisted "
            "user-supplied assessments verified against saved responses, not independently completed human manual evaluation."
        )
    else:
        raise ValueError(f"unsupported evaluation provenance: {assessment_type}")
    run_dir = ROOT / "outputs" / "runs" / run_id
    run_summary = read_json(run_dir / "summary.json")
    run_config = read_json(run_dir / "run_config.json")
    if run_summary["completed"] != 6:
        raise ValueError("the final report requires all six completed requests")

    failure_path = ROOT / "evaluation" / f"{run_id}-failure.json"
    if not failure_path.exists():
        raise ValueError(f"missing verified failure analysis: {failure_path}")
    failure = read_json(failure_path)
    validate_failure(run_id, failure)

    direct = evaluation["by_strategy"]["direct"]
    structured = evaluation["by_strategy"]["structured"]
    model_details = run_config["model_identity"].get("details", {})
    model_description = (
        f"{run_config['model']} ({model_details.get('parameter_size', 'size unreported')}, "
        f"{model_details.get('quantization_level', 'quantization unreported')})"
    )
    ollama_record = run_config["environment"]["ollama"]
    ollama_description = ollama_record.replace("ollama version is ", "Ollama ")
    shared = compact_prompt(ROOT / "prompts" / "shared.txt")
    direct_prompt = compact_prompt(ROOT / "prompts" / "direct.txt")
    structured_prompt = compact_prompt(ROOT / "prompts" / "structured.txt")
    table = render_results_rows(evaluation["rows"])

    source = f"""# Detecting Scientific Disagreements from Abstracts: A Comparison of Two Prompting Strategies

## Pair selection

Candidate pairs came from ChatGPT suggestions. Their disagreements were checked against the published abstracts and relevant full-text sections before the reference answers were frozen. **Pair 1:** Jain and Wallace, *Attention is not Explanation* (NAACL-HLT 2019), and Wiegreffe and Pinter, *Attention is not not Explanation* (EMNLP-IJCNLP 2019), disagree about which definitions and model-aware tests justify attention as explanation. **Pair 2:** Wei et al., *Emergent Abilities of Large Language Models* (TMLR 2022), and Schaeffer, Miranda, and Koyejo, *Are Emergent Abilities of Large Language Models a Mirage?* (NeurIPS 2023), disagree about whether abrupt measured gains reflect scaling or evaluation choices. **Pair 3:** Keskar et al., *On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima* (ICLR 2017), and Dinh et al., *Sharp Minima Can Generalize For Deep Nets* (ICML 2017), disagree about whether parameter-space sharpness reliably explains generalization. Each pair concerns a substantive interpretation of the reported evidence.

## Experiment and prompts

The evaluated system was {model_description} through {ollama_description}. It received the published abstracts in a fixed A/B order. Both strategies used temperature 0, seed 42, `num_ctx=8192`, `num_predict=512`, non-streamed generation, and the same JSON schema. These settings reduce variation but do not imply perfect determinism.

**Shared instructions:** "{shared}"

**Direct prompt:** "{direct_prompt}"

**Structured prompt:** "{structured_prompt}"

<!-- PAGE_BREAK -->

## Results and observed failure

{table}

All six responses identified the disputed proposition under the assessment definition, but this does not mean they explained both papers correctly. The direct strategy produced {direct['valid_json']}/3 valid objects, {direct['exact_category_matches']}/3 exact category matches, and a mean explanation score of {direct['mean_explanation_score']}; the structured strategy produced {structured['valid_json']}/3, {structured['exact_category_matches']}/3, and {structured['mean_explanation_score']}. The two attention responses used `methodological_disagreement` instead of the frozen `definition_scope_mismatch`; the assessment treats this as defensible category ambiguity, not automatically as scientific error. With only three purposively selected pairs, these descriptive differences do not establish general superiority for either prompt.

Both sharp-minima responses misattribute Paper B's position. The structured response states, "{failure['quoted_passage']}" The direct response similarly says, "{failure['related_quoted_passage']}." {failure['analysis']} {failure['reference_contrast']} {failure['possible_cause']}

## Abstract sufficiency and limitations

The abstracts identify each broad disagreement, but full text supplies qualifications needed for evaluation. The attention papers distinguish plausible from faithful explanation and test model-aware alternatives. The emergence critique states in its limitations that it does not rule out all emergent abilities. Dinh et al. also note that their fixed-parameterization construction was not shown for Keskar et al.'s random-subspace sharpness measure. These omissions make abstracts adequate for topic-level conflict detection but insufficient for a fully evidenced explanation.

The dataset is small and purposively selected, and all three pairs emphasize methodology or interpretation, which limits category diversity. Exact category matching can penalize a defensible alternative label. The papers are well known and may have appeared in model training data; restricting prompts to abstracts does not prove that the model relied only on them. Assignment 2 could add passage retrieval to supply full-text evidence, but no retrieval system was implemented here.

Tool and evaluation disclosure: {disclosure}
"""

    source_path = ROOT / "report" / "report.md"
    source_path.write_text(source, encoding="utf-8", newline="\n")
    pdf_path = ROOT / "output" / "pdf" / "report.pdf"
    page_count = build_pdf(source_path, pdf_path)
    return source_path, pdf_path, page_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the final report from saved run evidence and provenance-labelled evaluations.")
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        source, pdf, pages = build_final_report(args.run_id)
        print(json.dumps({"source": str(source), "pdf": str(pdf), "pages": pages}, indent=2))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()

