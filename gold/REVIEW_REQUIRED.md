# Reference-label review — completed

Status: **Approved by the student and frozen on 7 December 2026.** Before freezing, the student replaced the `das-pair2` conflicting claim and the first sentence of its explanation. The exact approved files and hashes are recorded in `gold/manifest.json`.

The source PDFs and extracted full text are in `data/`. The review below records the interpretations presented before approval. Approval of these labels is separate from later manual evaluation of model outputs.

## das-pair1 — attention and explanation

**Shared question.** Under what definitions and experimental tests can attention weights explain predictions in the studied NLP models?

**Paper A supports.** Standard attention weights in the tested RNN-based NLP settings are unreliable as faithful explanations: correlations with gradient and leave-one-out importance are weak or inconsistent, and different attention distributions can preserve predictions.

**Paper B challenges.** A counterfactual distribution detached from the trained attention mechanism is not automatically an equally plausible model explanation. Model-aware baselines, normal seed variance, diagnostic use of weights, and end-to-end adversarial training change what can be concluded.

**Evidence locations.** A: Section 1 (PDF pp. 1–2), Sections 4.1–4.2 (pp. 4–8), Section 6 (pp. 8–9). B: Section 2.1 (pp. 3–4), Sections 3–4 and Tables 2–4 (pp. 4–7), Section 6 (p. 9).

**Proposed primary category.** `definition_scope_mismatch`, because the central dispute concerns what qualifies as explanation (faithful, plausible, or both) and what scope the tests justify. **Reasonable alternative:** `methodological_disagreement`, since the papers also disagree about valid counterfactual and model-aware tests.

**Nuance to preserve.** Neither paper establishes a universal conclusion for every attention mechanism. Paper B confirms adversarial alternatives for some LSTM classification tasks and warns against treating attention as a single faithful causal account.

## das-pair2 — emergent abilities

**Shared question.** Do abrupt task-performance gains demonstrate abilities emerging with scale, or can metric choice explain the observed jumps?

**Paper A supports.** Some abilities appear only above a scale threshold and cannot be forecast by extrapolating the displayed smaller-model downstream performance. The paper notes that exact-match or final-answer metrics can hide incremental progress but regards this as incomplete.

**Paper B challenges.** Nonlinear or discontinuous metrics, finite resolution, and sparse scale sampling can make gradual changes look abrupt. Graded metrics remove apparent emergence in several examined cases.

**Evidence locations.** A: Section 2 (PDF pp. 2–3), Section 5.1 (p. 7), Section 6 (p. 11). B: Section 2 (pp. 3–4), Sections 3–5 (pp. 4–9), Sections 6 and 8 (pp. 9–10).

**Proposed primary category.** `methodological_disagreement`, because the interpretation changes with evaluation metrics and measurement design. **Reasonable alternative:** `definition_scope_mismatch`, because an “ability” can mean threshold success under a task metric or underlying graded competence.

**Nuance to preserve.** Paper B explicitly does not claim that LLMs can never show genuine emergent abilities. Its evidence addresses some reported discontinuities for particular tasks, metrics, and model families.

## das-pair3 — sharp minima

**Shared question.** Does parameter-space sharpness reliably explain different generalization behavior in trained neural networks?

**Paper A supports.** In six tested networks, large-batch training has lower test accuracy and converges to minima measured as sharper than those found by small-batch training. The authors interpret the numerical association as an explanation for the gap.

**Paper B challenges.** For rectifier networks, function-preserving transformations can produce parameters with the same predictions and generalization but arbitrarily different sharpness. A sharpness measure that depends on parameterization is therefore insufficient on its own.

**Evidence locations.** A: Sections 2.1–2.2 and Table 2 (PDF pp. 3–4), Section 4 (p. 9). B: Section 4.3 (p. 6), Section 5 and Figure 5 (pp. 6–7), Section 6 (p. 8).

**Proposed primary category.** `methodological_disagreement`, because Paper B challenges what the sharpness measurements can identify, rather than repeating the large-batch experiments and obtaining opposite results. **Reasonable alternative:** `definition_scope_mismatch`, since the validity of “sharpness” depends on its definition and parameterization.

**Nuance to preserve.** Paper B does not refute the observed large-batch generalization gap. It also states that its fixed-parameterization construction was not shown for Keskar et al.'s random-subspace sharpness variant.

## Recorded decision

All three labels were approved after the two specified `das-pair2` wording changes. No model-output correctness judgments or explanation scores were included in that approval.

