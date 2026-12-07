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
            "The six scores began as AI-assisted suggestions. I checked them and agreed with them."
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

ChatGPT suggested candidate pairs. The published abstracts and relevant sections of the papers were checked before the reference labels were frozen.

**Pair 1:** Jain and Wallace, *Attention is not Explanation* (NAACL-HLT 2019), and Wiegreffe and Pinter, *Attention is not not Explanation* (EMNLP-IJCNLP 2019). They disagree about how attention weights should be tested and what counts as an explanation.

**Pair 2:** Wei et al., *Emergent Abilities of Large Language Models* (TMLR 2022), and Schaeffer, Miranda, and Koyejo, *Are Emergent Abilities of Large Language Models a Mirage?* (NeurIPS 2023). They disagree about whether sudden gains with scale show new abilities or partly reflect the evaluation metric.

**Pair 3:** Keskar et al., *On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima* (ICLR 2017), and Dinh et al., *Sharp Minima Can Generalize For Deep Nets* (ICML 2017). They disagree about whether measured sharpness explains generalization. Dinh et al. show why the answer depends on how sharpness is defined.

## Experiment and prompts

The model was {model_description}, run through {ollama_description}. Each prompt received the same published abstracts in the same A/B order. Both strategies used temperature 0, seed 42, `num_ctx=8192`, `num_predict=512`, non-streamed generation, and the same JSON schema. These settings reduce variation, though they do not guarantee identical results on another machine.

**Shared instructions:** "{shared}"

**Direct prompt:** "{direct_prompt}"

**Structured prompt:** "{structured_prompt}"

<!-- PAGE_BREAK -->

## Results and observed failure

{table}

All six responses found the disputed claim, but some explained the papers incorrectly. The direct prompt gave {direct['valid_json']}/3 valid JSON answers, {direct['exact_category_matches']}/3 exact category matches, and a mean explanation score of {direct['mean_explanation_score']}. The structured prompt gave {structured['valid_json']}/3 valid JSON answers, {structured['exact_category_matches']}/3 exact category matches, and a mean score of {structured['mean_explanation_score']}.

Both attention answers used `methodological_disagreement` where the reference label used `definition_scope_mismatch`. The alternative category is reasonable because the papers also differ in their tests. An exact-category miss is therefore different from an incorrect account of the science. Three pairs cannot show which prompt would work better on other papers.

Both sharp-minima answers get Paper B's position wrong. The structured answer says, "{failure['quoted_passage']}" The direct answer says, "{failure['related_quoted_passage']}." These statements reverse Dinh et al.'s conclusion. Dinh et al. question whether common measures of sharpness can explain generalization by themselves. Section 4.3 (PDF p. 6) gives equivalent rectifier networks with equal generalization but high full-space epsilon-sharpness. Section 6 (PDF p. 8) says flatness claims need a specified parameterization and more context. The abstract states the earlier flat-minima hypothesis before criticizing it. That order may have contributed to the model's mistake, but the saved answers do not establish the cause.

## Abstract sufficiency and limitations

The abstracts show the broad disagreements, but leave out details needed to judge the answers. The attention papers distinguish a plausible explanation from a faithful one and use different tests. The emergence critique says it does not rule out every emergent ability. Dinh et al. say their construction was not shown for the random-subspace sharpness measure used by Keskar et al. Abstracts were enough to find the topic of each conflict, but not enough to explain every qualification.

This is a small, selected set of papers. All three disagreements concern methods or interpretation, so it does not test many conflict types. The model may also have encountered these papers during training; an abstract-only prompt cannot rule that out. Assignment 2 can use passages from the full papers to check the evidence more closely.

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

