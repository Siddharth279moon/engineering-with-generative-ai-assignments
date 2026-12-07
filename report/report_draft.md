# Detecting Scientific Disagreements from Abstracts: A Comparison of Two Prompting Strategies

**Draft status (7 December 2026): the reference labels are approved and all six model calls are complete. Manual claim judgments and explanation scores are pending, so this document is not submission-ready.**

## Pair selection

The purposive dataset contains three known disagreements in computer science: Jain and Wallace (2019) versus Wiegreffe and Pinter (2019) on when attention weights explain predictions; Wei et al. (2022) versus Schaeffer et al. (2023) on whether apparent emergent abilities reflect scaling or evaluation metrics; and Keskar et al. (2017) versus Dinh et al. (2017) on whether parameter-space sharpness explains generalization. The papers address shared questions but disagree about definitions, measurements, or the conclusions those measurements support. Full texts were used to draft reference answers; the tested model will receive abstracts only.

Brief references: Jain and Wallace (NAACL-HLT 2019); Wiegreffe and Pinter (EMNLP-IJCNLP 2019); Wei et al. (TMLR 2022); Schaeffer et al. (NeurIPS 2023); Keskar et al. (ICLR 2017); and Dinh et al. (ICML 2017).

## Experiment

The evaluated model was `qwen2.5:3b` (3.1B parameters, Q4_K_M) through Ollama 0.40.21. Both strategies used temperature 0, seed 42, an 8192-token context, a 512-token output limit, non-streamed generation, and the same JSON schema. The direct prompt asks for the main disagreement. The structured prompt additionally asks the model to compare questions, findings, methods, definitions, and conditions before selecting an allowed category. Both instruct the model to use only the supplied abstracts, avoid unsupported facts, state unresolved issues, and return only `conflicting_claim`, `conflict_type`, and a two-to-four-sentence `explanation`.

**Shared instructions:** "Allowed `conflict_type` values: `contradictory_results`, `methodological_disagreement`, `replication_failure`, `definition_scope_mismatch`, `effect_size_disagreement`, and `outdated_information`. Return exactly this JSON object with an explanation of 2-4 sentences: {"conflicting_claim": "...", "conflict_type": "...", "explanation": "..."}."

**Direct prompt:** "Using only the supplied abstracts, identify the main scientific disagreement between Paper A and Paper B. Return only the specified JSON object. Do not introduce unsupported facts. If the abstracts leave an important issue unresolved, state that limitation in the explanation. Paper A: `{abstract_a}` Paper B: `{abstract_b}`"

**Structured prompt:** "Using only the supplied abstracts, compare the papers' research questions, findings, methods, definitions and conditions. Determine whether the disagreement concerns opposing findings, evaluation methods, definitions, scope or another allowed category. Account for differences in conditions rather than automatically treating them as direct contradictions. Return only the specified JSON object, with a concise explanation grounded in both abstracts. Do not introduce unsupported facts. State any important unresolved issue. Paper A: `{abstract_a}` Paper B: `{abstract_b}`"

## Results

| Pair | Strategy | Valid JSON | Category exact | Claim correct | Explanation (1-5) |
|---|---|---:|---:|---:|---:|
| das-pair1 | direct | true | false | pending | pending |
| das-pair1 | structured | true | false | pending | pending |
| das-pair2 | direct | true | true | pending | pending |
| das-pair2 | structured | true | true | pending | pending |
| das-pair3 | direct | true | true | pending | pending |
| das-pair3 | structured | true | true | pending | pending |

All six outputs were valid JSON; four matched the frozen primary category exactly. A substantive error occurs in the structured response for `das-pair3`: “Paper B argues that flat minimizers are more conducive to good generalization.” This reverses Dinh et al.'s position. Their Section 4.3 construction shows that functionally equivalent rectifier networks can generalize equally while having high full-space epsilon-sharpness, and Section 6 argues that common flatness measures need further context and a specified parameterization. A possible cause is that the abstract introduces the established flat-minima hypothesis before stating the paper's criticism, which may have led the model to mistake background for the authors' conclusion.

## Interpretation and limitations

The abstracts state each broad disagreement but omit important qualifications. Full-text evidence is needed to distinguish, for example, the kinds of explanation tested for attention, the metric-based scope limitation in the emergence critique, and Dinh et al.'s qualification about random-subspace sharpness. The dataset is small and purposively selected, and all three pairs emphasize interpretation or methodology, so category diversity is limited. Exact category matching must remain separate from defensible alternatives and manual judgments. These well-known papers may have appeared in model training data; restricting the prompt to abstracts does not prove that the model relied only on them. A later retrieval experiment could supply passage-level evidence, but retrieval is outside this assignment.

AI-tools statement: ChatGPT helped identify the candidate pairs and plan the experiment; Codex assisted with implementation and drafting; `qwen2.5:3b` was the evaluated local model; I reviewed the reference labels, while my manual evaluation of the six outputs remains pending.

