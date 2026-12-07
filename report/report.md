# Detecting Scientific Disagreements from Abstracts: A Comparison of Two Prompting Strategies

## Pair selection

The purposive dataset contains three computer-science disagreements. **Pair 1:** Jain and Wallace, *Attention is not Explanation* (NAACL-HLT 2019), and Wiegreffe and Pinter, *Attention is not not Explanation* (EMNLP-IJCNLP 2019), disagree about which definitions and model-aware tests justify attention as explanation. **Pair 2:** Wei et al., *Emergent Abilities of Large Language Models* (TMLR 2022), and Schaeffer, Miranda, and Koyejo, *Are Emergent Abilities of Large Language Models a Mirage?* (NeurIPS 2023), disagree about whether abrupt measured gains reflect scaling or evaluation choices. **Pair 3:** Keskar et al., *On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima* (ICLR 2017), and Dinh et al., *Sharp Minima Can Generalize For Deep Nets* (ICML 2017), disagree about whether parameter-space sharpness reliably explains generalization. Each disagreement changes how the reported evidence should be interpreted rather than merely using different terminology.

## Experiment and prompts

The evaluated system was qwen2.5:3b (3.1B, Q4_K_M) through Ollama 0.40.21. It received the published abstracts in a fixed A/B order. Both strategies used temperature 0, seed 42, `num_ctx=8192`, `num_predict=512`, non-streamed generation, and the same JSON schema. These settings reduce variation but do not imply perfect determinism.

**Shared instructions:** "Allowed conflict_type values: - contradictory_results - methodological_disagreement - replication_failure - definition_scope_mismatch - effect_size_disagreement - outdated_information Return exactly this JSON object with an explanation of 2–4 sentences: { "conflicting_claim": "...", "conflict_type": "...", "explanation": "..." }"

**Direct prompt:** "Using only the supplied abstracts, identify the main scientific disagreement between Paper A and Paper B. Return only the specified JSON object. Do not introduce unsupported facts. If the abstracts leave an important issue unresolved, state that limitation in the explanation. Paper A: {abstract_a} Paper B: {abstract_b}"

**Structured prompt:** "Using only the supplied abstracts, compare the papers’ research questions, findings, methods, definitions and conditions. Determine whether the disagreement concerns opposing findings, evaluation methods, definitions, scope or another allowed category. Account for differences in conditions rather than automatically treating them as direct contradictions. Return only the specified JSON object, with a concise explanation grounded in both abstracts. Do not introduce unsupported facts. State any important unresolved issue. Paper A: {abstract_a} Paper B: {abstract_b}"

<!-- PAGE_BREAK -->

## Results and observed failure

| Pair | Strategy | Valid JSON | Category exact | Claim correct | Explanation (1-5) |
|---|---|---:|---:|---:|---:|
| das-pair1 | direct | true | false | true | 4 |
| das-pair1 | structured | true | false | true | 3 |
| das-pair2 | direct | true | true | true | 3 |
| das-pair2 | structured | true | true | true | 3 |
| das-pair3 | direct | true | true | true | 2 |
| das-pair3 | structured | true | true | true | 2 |

All six responses identified the disputed proposition under the assessment definition, but this does not mean they explained both papers correctly. The direct strategy produced 3/3 valid objects, 2/3 exact category matches, and a mean AI-assisted explanation score of 3.0; the structured strategy produced 3/3, 2/3, and 2.67. The two attention responses used `methodological_disagreement` instead of the frozen `definition_scope_mismatch`; the assessment treats this as defensible category ambiguity, not automatically as scientific error. With only three purposively selected pairs, these descriptive differences do not establish general superiority for either prompt.

Both sharp-minima responses misattribute Paper B's position. The structured response states, "Paper B argues that flat minimizers are more conducive to good generalization." The direct response similarly says, "Paper B argues that the flatness of minima found by stochastic gradient-based methods is what leads to good generalization." Both responses reverse Paper B's position. Dinh et al. present the flat-minima hypothesis as the claim under examination and argue that common parameter-space flatness measures cannot by themselves explain generalization. The frozen reference points to Section 4.3 (PDF p. 6), where functionally equivalent rectifier networks can generalize equally while having high full-space epsilon-sharpness, and Section 6 (PDF p. 8), which says flatness claims require additional context and a specified parameterization. A possible cause is that the abstract first describes the established flatness hypothesis before stating the paper's criticism, allowing a small model to conflate background with the authors' conclusion.

## Abstract sufficiency and limitations

The abstracts identify each broad disagreement, but full text supplies qualifications needed for evaluation. The attention papers distinguish plausible from faithful explanation and test model-aware alternatives. The emergence critique states in its limitations that it does not rule out all emergent abilities. Dinh et al. also note that their fixed-parameterization construction was not shown for Keskar et al.'s random-subspace sharpness measure. These omissions make abstracts adequate for topic-level conflict detection but insufficient for a fully evidenced explanation.

The dataset is small and purposively selected, and all three pairs emphasize methodology or interpretation, which limits category diversity. Exact category matching can penalize a defensible alternative label. The papers are well known and may have appeared in model training data; restricting prompts to abstracts does not prove that the model relied only on them. Assignment 2 could add passage retrieval to supply full-text evidence, but no retrieval system was implemented here.

Tool and evaluation disclosure: ChatGPT assisted candidate-pair identification and experimental planning; Codex assisted implementation, evidence checking, and report drafting; qwen2.5:3b was the evaluated local model; the student approved the frozen references, while the output scores and notes are AI-assisted user-supplied assessments verified against saved responses, not independently completed human manual evaluation.
