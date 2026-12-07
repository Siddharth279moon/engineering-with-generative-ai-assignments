# Manual evaluation — primary-20261207

Rubric: 1 incorrect/unsupported; 2 broad topic but misstated; 3 broadly correct with a substantial omission; 4 correct with a minor omission; 5 matches in substance and preserves scope.

## Automatic overview

| Pair | Strategy | Valid JSON | Category exact | Claim correct | Explanation (1-5) |
|---|---|---:|---:|---:|---:|
| das-pair1 | direct | true | false | true | 4 |
| das-pair1 | structured | true | false | true | 3 |
| das-pair2 | direct | true | true | true | 3 |
| das-pair2 | structured | true | true | true | 3 |
| das-pair3 | direct | true | true | true | 2 |
| das-pair3 | structured | true | true | true | 2 |

Automatic category correctness is exact string matching against the frozen primary label. Claim and explanation assessment provenance: `ai_assisted_reviewed`. The suggested scores and notes were reviewed and accepted.

## das-pair1 — direct

Automatic validity: `True`; exact category match: `False`

### Frozen reference

```json
{
  "pair_id": "das-pair1",
  "domain": "computer science",
  "paper_a": {
    "title": "Attention is not Explanation",
    "authors": "Sarthak Jain; Byron C. Wallace",
    "year": 2019,
    "doi_or_url": "https://aclanthology.org/N19-1357/"
  },
  "paper_b": {
    "title": "Attention is not not Explanation",
    "authors": "Sarah Wiegreffe; Yuval Pinter",
    "year": 2019,
    "doi_or_url": "https://aclanthology.org/D19-1002/"
  },
  "conflicting_claim": "Whether attention weights in the studied RNN-based NLP models can provide explanations of predictions, and which definition and experimental tests are sufficient to support or reject that use.",
  "conflict_type": "definition_scope_mismatch",
  "evidence_a": "Jain and Wallace, Section 1 (PDF pp. 1–2), report weak and inconsistent correlations with feature-importance measures and show that distinct attention distributions can yield effectively equivalent predictions. Sections 4.1–4.2 (PDF pp. 4–8) provide the correlation and counterfactual experiments. Section 6 (PDF pp. 8–9) states that these findings make standard attention weights unreliable as explanations while noting that plausible adversarial weights may be unlikely under the trained attention module.",
  "evidence_b": "Wiegreffe and Pinter, Section 2.1 (PDF pp. 3–4), argue that per-instance counterfactual weights detached from the trained model are not equally plausible model explanations. Sections 3–4 (PDF pp. 4–7), including Tables 2–4 and Figure 3, add uniform, seed-variance, diagnostic-MLP, and model-consistent adversarial tests. Section 6 (PDF p. 9) concludes that the answer depends on whether explanation means a plausible rationale, a faithful account, or both, while confirming that adversarial distributions exist for some LSTM classification tasks.",
  "explanation": "Paper A tests attention as a faithful feature-importance explanation and finds that standard attention weights often fail correlation and counterfactual criteria. Paper B does not establish that attention is always explanatory; it disputes the exclusivity assumption, the treatment of detached per-instance distributions, and the absence of model-aware baselines. The primary conflict is therefore about the definition and scope of explanation, expressed through different evaluation designs, rather than a simple pair of universally contradictory results."
}
```

### Model response

```json
{
  "conflicting_claim": "Attention mechanisms do not provide meaningful explanations for model predictions.",
  "conflict_type": "methodological_disagreement",
  "explanation": "Paper A argues that attention weights do not correlate with feature importance and can yield equivalent predictions with different distributions, suggesting that attention mechanisms do not provide meaningful explanations. In contrast, Paper B challenges this conclusion, proposing alternative tests to determine when attention can be used as an explanation. The disagreement stems from differing methodological approaches and definitions of what constitutes an explanation for model predictions."
}
```

### Assessment recorded in the CSV

- `conflicting_claim_correct`: true
- `explanation_score`: 4
- `evaluator_notes`: It identifies the main disagreement and notices both the methodological and definitional issues. It misses some details about the individual models, but the category is still a reasonable alternative to the reference label.
- `evaluation_provenance`: ai_assisted_reviewed

## das-pair1 — structured

Automatic validity: `True`; exact category match: `False`

### Frozen reference

```json
{
  "pair_id": "das-pair1",
  "domain": "computer science",
  "paper_a": {
    "title": "Attention is not Explanation",
    "authors": "Sarthak Jain; Byron C. Wallace",
    "year": 2019,
    "doi_or_url": "https://aclanthology.org/N19-1357/"
  },
  "paper_b": {
    "title": "Attention is not not Explanation",
    "authors": "Sarah Wiegreffe; Yuval Pinter",
    "year": 2019,
    "doi_or_url": "https://aclanthology.org/D19-1002/"
  },
  "conflicting_claim": "Whether attention weights in the studied RNN-based NLP models can provide explanations of predictions, and which definition and experimental tests are sufficient to support or reject that use.",
  "conflict_type": "definition_scope_mismatch",
  "evidence_a": "Jain and Wallace, Section 1 (PDF pp. 1–2), report weak and inconsistent correlations with feature-importance measures and show that distinct attention distributions can yield effectively equivalent predictions. Sections 4.1–4.2 (PDF pp. 4–8) provide the correlation and counterfactual experiments. Section 6 (PDF pp. 8–9) states that these findings make standard attention weights unreliable as explanations while noting that plausible adversarial weights may be unlikely under the trained attention module.",
  "evidence_b": "Wiegreffe and Pinter, Section 2.1 (PDF pp. 3–4), argue that per-instance counterfactual weights detached from the trained model are not equally plausible model explanations. Sections 3–4 (PDF pp. 4–7), including Tables 2–4 and Figure 3, add uniform, seed-variance, diagnostic-MLP, and model-consistent adversarial tests. Section 6 (PDF p. 9) concludes that the answer depends on whether explanation means a plausible rationale, a faithful account, or both, while confirming that adversarial distributions exist for some LSTM classification tasks.",
  "explanation": "Paper A tests attention as a faithful feature-importance explanation and finds that standard attention weights often fail correlation and counterfactual criteria. Paper B does not establish that attention is always explanatory; it disputes the exclusivity assumption, the treatment of detached per-instance distributions, and the absence of model-aware baselines. The primary conflict is therefore about the definition and scope of explanation, expressed through different evaluation designs, rather than a simple pair of universally contradictory results."
}
```

### Model response

```json
{
  "conflicting_claim": "Attention mechanisms do not provide meaningful explanations for model predictions.",
  "conflict_type": "methodological_disagreement",
  "explanation": "Paper A's findings suggest that attention weights do not correlate with feature importance and can yield equivalent predictions with different distributions, indicating that attention mechanisms do not provide meaningful explanations. In contrast, Paper B proposes alternative tests that suggest attention mechanisms can be used as explanations, even if they do not perform well on simple diagnostic frameworks. This disagreement stems from differing methodological approaches and interpretations of what constitutes a meaningful explanation for model predictions."
}
```

### Assessment recorded in the CSV

- `conflicting_claim_correct`: true
- `explanation_score`: 3
- `evaluator_notes`: It finds the main disagreement, but it treats poor diagnostic performance on adversarial attention distributions as a general problem with attention mechanisms. The category is still a reasonable alternative.
- `evaluation_provenance`: ai_assisted_reviewed

## das-pair2 — direct

Automatic validity: `True`; exact category match: `True`

### Frozen reference

```json
{
  "pair_id": "das-pair2",
  "domain": "computer science",
  "paper_a": {
    "title": "Emergent Abilities of Large Language Models",
    "authors": "Jason Wei; Yi Tay; Rishi Bommasani; Colin Raffel; Barret Zoph; Sebastian Borgeaud; Dani Yogatama; Maarten Bosma; Denny Zhou; Donald Metzler; Ed H. Chi; Tatsunori Hashimoto; Oriol Vinyals; Percy Liang; Jeff Dean; William Fedus",
    "year": 2022,
    "doi_or_url": "https://arxiv.org/abs/2206.07682"
  },
  "paper_b": {
    "title": "Are Emergent Abilities of Large Language Models a Mirage?",
    "authors": "Rylan Schaeffer; Brando Miranda; Sanmi Koyejo",
    "year": 2023,
    "doi_or_url": "https://proceedings.neurips.cc/paper_files/paper/2023/hash/adc98a266f45005c403b8311ca7e8bd7-Abstract-Conference.html"
  },
  "conflicting_claim": "Whether abrupt gains in measured task performance reflect abilities emerging with model scale, or can instead arise from evaluation metrics and measurement resolution.",
  "conflict_type": "methodological_disagreement",
  "evidence_a": "Wei et al., Section 2 (PDF pp. 2–3), define an emergent ability as absent in smaller models but present in larger ones and describe near-random performance before a threshold. Section 5.1 (PDF p. 7) acknowledges that exact-match and final-answer metrics can mask incremental progress, but argues that this is incomplete because emergence is also observed on classification tasks; Section 6 (PDF p. 11) treats the reported abilities as outcomes of scaling whose mechanisms remain open.",
  "evidence_b": "Schaeffer et al., Section 2 (PDF pp. 3–4), shows mathematically how nonlinear or discontinuous metrics and limited resolution can turn smooth performance changes into apparent jumps. Sections 3–5 (PDF pp. 4–9) test metric-dependent predictions on arithmetic tasks, BIG-Bench, and induced vision examples. Sections 6 and 8 (PDF pp. 9–10) limit the claim to some previously reported cases and explicitly state that the paper does not show that LLMs cannot display genuine emergent abilities.",
  "explanation": "Paper A identifies emergent abilities from downstream performance curves that show little improvement at smaller scales followed by substantial gains at larger scales, while acknowledging that evaluation metrics can conceal gradual progress. Paper B makes metric choice the central alternative explanation and tests whether continuous or graded metrics remove apparent discontinuities for fixed outputs. This is a methodological disagreement about what the plotted measurements establish, not proof that every possible kind of emergence is impossible."
}
```

### Model response

```json
{
  "conflicting_claim": "The existence of emergent abilities in large language models is debated between the two papers.",
  "conflict_type": "methodological_disagreement",
  "explanation": "Paper A argues that large language models exhibit emergent abilities that are not predictable from smaller models, while Paper B proposes that the emergence of these abilities is due to the choice of evaluation metrics. Paper A considers this a fundamental property of scaling AI models, whereas Paper B suggests that the phenomenon is more about the choice of metrics rather than the inherent scaling of the models themselves."
}
```

### Assessment recorded in the CSV

- `conflicting_claim_correct`: true
- `explanation_score`: 3
- `evaluator_notes`: It identifies the disagreement about scaling and metric choice. However, it makes both papers sound more definite than they are and leaves out important qualifications.
- `evaluation_provenance`: ai_assisted_reviewed

## das-pair2 — structured

Automatic validity: `True`; exact category match: `True`

### Frozen reference

```json
{
  "pair_id": "das-pair2",
  "domain": "computer science",
  "paper_a": {
    "title": "Emergent Abilities of Large Language Models",
    "authors": "Jason Wei; Yi Tay; Rishi Bommasani; Colin Raffel; Barret Zoph; Sebastian Borgeaud; Dani Yogatama; Maarten Bosma; Denny Zhou; Donald Metzler; Ed H. Chi; Tatsunori Hashimoto; Oriol Vinyals; Percy Liang; Jeff Dean; William Fedus",
    "year": 2022,
    "doi_or_url": "https://arxiv.org/abs/2206.07682"
  },
  "paper_b": {
    "title": "Are Emergent Abilities of Large Language Models a Mirage?",
    "authors": "Rylan Schaeffer; Brando Miranda; Sanmi Koyejo",
    "year": 2023,
    "doi_or_url": "https://proceedings.neurips.cc/paper_files/paper/2023/hash/adc98a266f45005c403b8311ca7e8bd7-Abstract-Conference.html"
  },
  "conflicting_claim": "Whether abrupt gains in measured task performance reflect abilities emerging with model scale, or can instead arise from evaluation metrics and measurement resolution.",
  "conflict_type": "methodological_disagreement",
  "evidence_a": "Wei et al., Section 2 (PDF pp. 2–3), define an emergent ability as absent in smaller models but present in larger ones and describe near-random performance before a threshold. Section 5.1 (PDF p. 7) acknowledges that exact-match and final-answer metrics can mask incremental progress, but argues that this is incomplete because emergence is also observed on classification tasks; Section 6 (PDF p. 11) treats the reported abilities as outcomes of scaling whose mechanisms remain open.",
  "evidence_b": "Schaeffer et al., Section 2 (PDF pp. 3–4), shows mathematically how nonlinear or discontinuous metrics and limited resolution can turn smooth performance changes into apparent jumps. Sections 3–5 (PDF pp. 4–9) test metric-dependent predictions on arithmetic tasks, BIG-Bench, and induced vision examples. Sections 6 and 8 (PDF pp. 9–10) limit the claim to some previously reported cases and explicitly state that the paper does not show that LLMs cannot display genuine emergent abilities.",
  "explanation": "Paper A identifies emergent abilities from downstream performance curves that show little improvement at smaller scales followed by substantial gains at larger scales, while acknowledging that evaluation metrics can conceal gradual progress. Paper B makes metric choice the central alternative explanation and tests whether continuous or graded metrics remove apparent discontinuities for fixed outputs. This is a methodological disagreement about what the plotted measurements establish, not proof that every possible kind of emergence is impossible."
}
```

### Model response

```json
{
  "conflicting_claim": "The existence of emergent abilities in large language models is questioned.",
  "conflict_type": "methodological_disagreement",
  "explanation": "Paper A and Paper B disagree on the nature of emergent abilities. Paper A attributes emergent abilities to the unpredictable performance improvements of large language models, while Paper B suggests that these abilities are actually artifacts of the choice of evaluation metrics. Paper A considers emergent abilities as fundamental properties of scaling AI models, whereas Paper B proposes that these abilities are not inherent but are instead a result of the choice of metrics used to evaluate the models."
}
```

### Assessment recorded in the CSV

- `conflicting_claim_correct`: true
- `explanation_score`: 3
- `evaluator_notes`: It correctly notices that the result depends on the metric, but it presents emergent abilities too broadly as artifacts. Paper B makes a more limited challenge.
- `evaluation_provenance`: ai_assisted_reviewed

## das-pair3 — direct

Automatic validity: `True`; exact category match: `True`

### Frozen reference

```json
{
  "pair_id": "das-pair3",
  "domain": "computer science",
  "paper_a": {
    "title": "On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima",
    "authors": "Nitish Shirish Keskar; Dheevatsa Mudigere; Jorge Nocedal; Mikhail Smelyanskiy; Ping Tak Peter Tang",
    "year": 2017,
    "doi_or_url": "https://arxiv.org/abs/1609.04836"
  },
  "paper_b": {
    "title": "Sharp Minima Can Generalize For Deep Nets",
    "authors": "Laurent Dinh; Razvan Pascanu; Samy Bengio; Yoshua Bengio",
    "year": 2017,
    "doi_or_url": "https://proceedings.mlr.press/v70/dinh17b.html"
  },
  "conflicting_claim": "Whether parameter-space sharpness is a reliable explanation for the poorer generalization observed in large-batch training, given that the measured sharpness can change under function-preserving parameter transformations.",
  "conflict_type": "methodological_disagreement",
  "evidence_a": "Keskar et al., Section 2.1 (PDF p. 3), attribute the observed large-batch generalization gap to convergence to sharp minimizers. Section 2.2 and Table 2 (PDF pp. 3–4) report lower test accuracy for large-batch training across six networks, and later parametric plots and sharpness measurements support the association. Section 4 (PDF p. 9) describes the causal account as a view supported by numerical evidence and identifies unanswered theoretical questions.",
  "evidence_b": "Dinh et al., Section 4.3 (PDF p. 6), constructs observationally equivalent rectifier-network parameters with the same generalization but high full-space epsilon-sharpness, while noting that the same issue was not shown for Keskar et al.'s random-subspace measure. Section 5 and Figure 5 (PDF pp. 6–7) show that reparameterization can change loss-surface geometry without changing the represented function. Section 6 (PDF p. 8) concludes that flatness claims require a specified parameterization and a definition that handles model symmetries.",
  "explanation": "Paper A presents numerical evidence associating large-batch training, sharper measured minima, and lower test accuracy, and interprets sharpness as the source of the gap. Paper B challenges the adequacy of common sharpness measures by changing measured geometry while preserving the prediction function and its generalization. It does not reproduce or overturn all large-batch experiments; it shows that parameter-space sharpness alone is not a parameterization-invariant explanation."
}
```

### Model response

```json
{
  "conflicting_claim": "The flatness of minima of the loss function found by stochastic gradient based methods results in good generalization.",
  "conflict_type": "methodological_disagreement",
  "explanation": "Paper A suggests that the generalization gap in the large-batch regime is due to large-batch methods converging to sharp minima, which lead to poorer generalization. In contrast, Paper B argues that the flatness of minima found by stochastic gradient-based methods is what leads to good generalization, and it presents evidence that even sharper minima can be achieved by reparametrizing the function. This disagreement centers around the role of minima flatness in determining generalization performance."
}
```

### Assessment recorded in the CSV

- `conflicting_claim_correct`: true
- `explanation_score`: 2
- `evaluator_notes`: It identifies the flatness claim being disputed, but it wrongly says that Dinh et al. support this claim. This reverses Paper B's actual conclusion.
- `evaluation_provenance`: ai_assisted_reviewed

## das-pair3 — structured

Automatic validity: `True`; exact category match: `True`

### Frozen reference

```json
{
  "pair_id": "das-pair3",
  "domain": "computer science",
  "paper_a": {
    "title": "On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima",
    "authors": "Nitish Shirish Keskar; Dheevatsa Mudigere; Jorge Nocedal; Mikhail Smelyanskiy; Ping Tak Peter Tang",
    "year": 2017,
    "doi_or_url": "https://arxiv.org/abs/1609.04836"
  },
  "paper_b": {
    "title": "Sharp Minima Can Generalize For Deep Nets",
    "authors": "Laurent Dinh; Razvan Pascanu; Samy Bengio; Yoshua Bengio",
    "year": 2017,
    "doi_or_url": "https://proceedings.mlr.press/v70/dinh17b.html"
  },
  "conflicting_claim": "Whether parameter-space sharpness is a reliable explanation for the poorer generalization observed in large-batch training, given that the measured sharpness can change under function-preserving parameter transformations.",
  "conflict_type": "methodological_disagreement",
  "evidence_a": "Keskar et al., Section 2.1 (PDF p. 3), attribute the observed large-batch generalization gap to convergence to sharp minimizers. Section 2.2 and Table 2 (PDF pp. 3–4) report lower test accuracy for large-batch training across six networks, and later parametric plots and sharpness measurements support the association. Section 4 (PDF p. 9) describes the causal account as a view supported by numerical evidence and identifies unanswered theoretical questions.",
  "evidence_b": "Dinh et al., Section 4.3 (PDF p. 6), constructs observationally equivalent rectifier-network parameters with the same generalization but high full-space epsilon-sharpness, while noting that the same issue was not shown for Keskar et al.'s random-subspace measure. Section 5 and Figure 5 (PDF pp. 6–7) show that reparameterization can change loss-surface geometry without changing the represented function. Section 6 (PDF p. 8) concludes that flatness claims require a specified parameterization and a definition that handles model symmetries.",
  "explanation": "Paper A presents numerical evidence associating large-batch training, sharper measured minima, and lower test accuracy, and interprets sharpness as the source of the gap. Paper B challenges the adequacy of common sharpness measures by changing measured geometry while preserving the prediction function and its generalization. It does not reproduce or overturn all large-batch experiments; it shows that parameter-space sharpness alone is not a parameterization-invariant explanation."
}
```

### Model response

```json
{
  "conflicting_claim": "The cause for the generalization drop in the large-batch regime is attributed to large-batch methods converging to sharp minimizers, while small-batch methods converge to flat minimizers.",
  "conflict_type": "methodological_disagreement",
  "explanation": "Paper A suggests that large-batch methods lead to sharp minimizers, which negatively impact generalization, whereas Paper B argues that flat minimizers are more conducive to good generalization. This disagreement stems from different interpretations of the geometry of parameter space and the impact of different optimization methods on the nature of the minima found by these methods."
}
```

### Assessment recorded in the CSV

- `conflicting_claim_correct`: true
- `explanation_score`: 2
- `evaluator_notes`: It finds the broad causal claim, but it misrepresents Dinh et al. It also treats some compatible statements as opposing conclusions.
- `evaluation_provenance`: ai_assisted_reviewed
