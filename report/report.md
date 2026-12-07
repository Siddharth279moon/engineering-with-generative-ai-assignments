# Detecting Scientific Disagreements from Abstracts: A Comparison of Two Prompting Strategies

## Pair selection

ChatGPT suggested candidate pairs. The published abstracts and relevant sections of the papers were checked before the reference labels were frozen.

**Pair 1:** Jain and Wallace, *Attention is not Explanation* (NAACL-HLT 2019), and Wiegreffe and Pinter, *Attention is not not Explanation* (EMNLP-IJCNLP 2019). They disagree about how attention weights should be tested and what counts as an explanation.

**Pair 2:** Wei et al., *Emergent Abilities of Large Language Models* (TMLR 2022), and Schaeffer, Miranda, and Koyejo, *Are Emergent Abilities of Large Language Models a Mirage?* (NeurIPS 2023). They disagree about whether sudden gains with scale show new abilities or partly reflect the evaluation metric.

**Pair 3:** Keskar et al., *On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima* (ICLR 2017), and Dinh et al., *Sharp Minima Can Generalize For Deep Nets* (ICML 2017). They disagree about whether measured sharpness explains generalization. Dinh et al. show why the answer depends on how sharpness is defined.

## Experiment and prompts

The model was qwen2.5:3b (3.1B, Q4_K_M), run through Ollama 0.40.21. Each prompt received the same published abstracts in the same A/B order. Both strategies used temperature 0, seed 42, `num_ctx=8192`, `num_predict=512`, non-streamed generation, and the same JSON schema. These settings reduce variation, though they do not guarantee identical results on another machine.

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

All six responses found the disputed claim, but some explained the papers incorrectly. The direct prompt gave 3/3 valid JSON answers, 2/3 exact category matches, and a mean explanation score of 3.0. The structured prompt gave 3/3 valid JSON answers, 2/3 exact category matches, and a mean score of 2.67.

Both attention answers used `methodological_disagreement` where the reference label used `definition_scope_mismatch`. The alternative category is reasonable because the papers also differ in their tests. An exact-category miss is therefore different from an incorrect account of the science. Three pairs cannot show which prompt would work better on other papers.

Both sharp-minima answers get Paper B's position wrong. The structured answer says, "Paper B argues that flat minimizers are more conducive to good generalization." The direct answer says, "Paper B argues that the flatness of minima found by stochastic gradient-based methods is what leads to good generalization." These statements reverse Dinh et al.'s conclusion. Dinh et al. question whether common measures of sharpness can explain generalization by themselves. Section 4.3 (PDF p. 6) gives equivalent rectifier networks with equal generalization but high full-space epsilon-sharpness. Section 6 (PDF p. 8) says flatness claims need a specified parameterization and more context. The abstract states the earlier flat-minima hypothesis before criticizing it. That order may have contributed to the model's mistake, but the saved answers do not establish the cause.

## Abstract sufficiency and limitations

The abstracts show the broad disagreements, but leave out details needed to judge the answers. The attention papers distinguish a plausible explanation from a faithful one and use different tests. The emergence critique says it does not rule out every emergent ability. Dinh et al. say their construction was not shown for the random-subspace sharpness measure used by Keskar et al. Abstracts were enough to find the topic of each conflict, but not enough to explain every qualification.

This is a small, selected set of papers. All three disagreements concern methods or interpretation, so it does not test many conflict types. The model may also have encountered these papers during training; an abstract-only prompt cannot rule that out. Assignment 2 can use passages from the full papers to check the evidence more closely.

Tool and evaluation disclosure: ChatGPT helped identify the paper pairs and plan the experiment; Codex assisted with implementation, evidence checks, note wording, and report drafting; qwen2.5:3b was the evaluated local model. The six scores began as AI-assisted suggestions. I checked them and agreed with them.
