---
name: llm-calibration-logprobs
description: Reads model uncertainty from token log-probabilities. Covers collecting logprobs and aggregating multi-token labels, confidence tiers and margins for triage, calibration assessment with ECE, Brier scores, and reliability diagrams against human labels, responsible downstream use of confidence, and reproducibility archives. Use when the user asks about classifier confidence by item, logprobs, top-k tokens, calibration, ECE, Brier, reliability diagrams, or routing low-confidence cases to human review. Codebook and validation design go to text-classification.
argument-hint: '[describe your classifier, the label set, and where logprobs come from]'
---

# Reading a Model's Own Uncertainty from Token Log-Probabilities

## Instructions

This skill covers **within-model** confidence: how sure one model is about each decision, read from the token log-probabilities it emits, and whether that confidence is *calibrated* against ground truth. Agreement across several independent models is a different kind of evidence — when a pipeline uses both, report both. Codebook design and human-validation statistics (κ, F1) belong to `text-classification`; cross-reference rather than re-derive them.

### 1. What a Logprob Can and Cannot Tell You

- Use logprobs when you need a per-item, continuous confidence signal. It comes free with the forward pass that produced the label and answers "how sure was the model about *this* classification?", which a hard 0/1 label cannot.
- A logprob is the model's subjective probability under its own distribution, **not a probability of correctness**. A model can assign 0.95 to labels that are right 70% of the time. Treat it as a claim about confidence that calibration (§4) tests.
- Applied social science usually takes the final label at face value and discards the distribution it came from; computational linguists treat token probabilities as the native uncertainty signal. Neither is enough alone — the logprob is informative but must be calibrated against external truth before it carries weight. State the choice in the methods section.
- Compare the logprob with a verbalized confidence score on the same held-out items and use whichever is better calibrated there. Neither wins in general. Large models are well calibrated on multiple-choice questions in the right format (Kadavath et al. 2022), but for chat models tuned with human feedback Tian et al. (2023) found verbalized confidence usually better calibrated than the model's own probabilities, often halving the calibration error. A logprob needs no second prompt and is continuous. A long reasoning trace is not a confidence measure.

### 2. Collecting Logprobs and Aggregating Multi-Token Labels

- **Check compatibility before choosing the model.** Logprob support depends on model, endpoint, and reasoning setting; confirm with current documentation and a small test response before a batch. Astra does not support reasoning effort `none`, so a logprob example from a non-reasoning model may not transfer to it. Keep a validated compatible model for calibration, and mark missing logprobs as unavailable rather than filling them with verbal confidence.
- **Enable logprob return.** OpenAI chat completions take `logprobs=True` and `top_logprobs=K` (K ≤ 20 at time of writing) and return per-token `.token`, `.logprob`, and `.top_logprobs`. vLLM's OpenAI-compatible server exposes the same fields (`logprobs=K`); Ollama returns per-token logprobs too. A typical script sets `api_kwargs["logprobs"] = True` and `api_kwargs["top_logprobs"] = 20`, then stores `resp.choices[0].logprobs.content` alongside the parsed label.
- **Fix decoding.** Set `temperature=0` and a fixed `seed` where the backend accepts them, and record both. Several current hosted models reject sampling parameters and some APIs return no logprobs, so an open-weight model served locally is often the practical choice for this signal. Temperature 0 makes the label deterministic on most backends but does not make hosted-API logprob values bit-identical (§6).
- **Let one token decide the label.** Give each category a short code that is a single token (`A`, `B`, `C`) and have the model return the code inside a rigid schema (JSON with a `"code"` field). Read the log-probability ℓ of every code at that position and renormalize over the label set: `p(c) = exp(ℓ_c) / Σ_k exp(ℓ_k)`. Confirm how the codes tokenize, and set K to the largest value the endpoint allows, because other tokens compete with the codes for those places. If a code is still missing, its probability is at most that of the lowest-ranked token returned. Record that bound instead of dropping the code. On part of the validation set, shuffle which code stands for which category, because models can favor an option's letter or position.
- **If labels must span several tokens, score every label.** Reconstruct the output string, map tokens to character offsets, and sum the log-probabilities of exactly the tokens in the label span, never guessed token indices. The sum is `log P(whole label)`. Compute it for every label in the codebook and renormalize as above. That needs a backend that scores supplied text (vLLM, `transformers`); a chat API returns only the label it generated and a few alternatives.
- **Do not use the mean per-token logprob as a probability.** Its exponent is a geometric mean, which rises with label length because the later tokens of a label are nearly certain once the first is fixed. A label the model gives probability 0.50 scores 0.84 over four tokens and 0.92 over eight. The mean can rank items that received the same label. It cannot be set against a tier, a margin, or a reliability diagram.
- **Store the log-probabilities of all codes**, not only the chosen one (`top_alternatives_json`). The margin (§3) and temperature scaling (§4) need them.

### 3. Confidence Tiers, Margins, and Triage

- Map the chosen label's normalized probability `p` (§2) onto action tiers. A starting scheme:
  - `p ≥ 0.90` → auto-accept
  - `0.65 ≤ p < 0.90` → accept, flag for spot-check
  - `p < 0.65` → human review
- These cut points are house planning defaults, not values from a cited study, and mean nothing until calibration is checked (§4). If the model is overconfident, a 0.90 cut admits too many errors. Re-derive the cuts from your own reliability diagram at the bin where empirical accuracy crosses the tolerated error rate.
- Use the margin on the same normalized probabilities as a second signal. A small gap to the runner-up (e.g., `p_top − p_second < 0.10`) marks a coin-toss between two specific labels and shows which codebook boundary is ambiguous. A small margin together with a high `p` cannot happen when the probabilities are normalized, so if you see one, check the aggregation.
- Route low-confidence items to humans; the tiers allocate scarce review time to genuine coin-tosses rather than a random sample. This is the within-model counterpart of disagreement-based flagging in `text-classification`.
- Plan for roughly 10-20% of items in the low tier (house default). A much larger share usually means overlapping labels or an under-specified prompt — return to the codebook before spending review hours.

### 4. Calibration Assessment

A model is calibrated if, among items labeled with confidence `p`, a fraction `p` are correct. Tiers are trustworthy only after this is measured against held-out ground truth.

- **Ground truth must be human-adjudicated labels** (or another external standard), not the model's modal answer or other model runs. Checking logprobs against model output measures self-consistency, not correctness; within-model confidence and cross-model agreement can both look reassuring while the labels are jointly wrong, because model errors are correlated.
- **Reliability diagram.** Bin by predicted confidence (e.g., 10 equal-width bins) and plot mean confidence against empirical accuracy. Below the diagonal is overconfidence, above is underconfidence. Modern deep networks, including large transformers, tend toward overconfidence (Guo et al. 2017).
- **Expected Calibration Error.** `ECE = Σ_b (n_b / N) · |acc(b) − conf(b)|` (Guo et al. 2017). Report it with the bin count, since it is binning-sensitive, and always with the diagram — different curves can share an ECE.
- **Brier score.** `BS = (1/N) Σ_i Σ_c (p_ic − y_ic)²`, summed over all labels, with `y_ic` = 1 for the true label (Brier 1950). It is a proper scoring rule that captures calibration and resolution together. Report it alongside ECE. With only the chosen label's confidence, `(1/N) Σ (p_i − y_i)²`, where `y_i` = 1 when that label is right, can compare confidence measures for one set of labels. It cannot rank classifiers with three or more labels: an even guess over ten labels scores 0.09, better than a calibrated classifier that is right half the time (0.25). Say which form you report.
- **Calibration is not accuracy.** Triage depends on calibration: if the 0.90 bin is 70% accurate, the auto-accept tier leaks errors regardless of overall F1.
- **Temperature scaling** fixes calibration without changing the chosen label: fit one scalar `T` on a calibration split and use `p(c) ∝ exp(ℓ_c / T)`, renormalized over all labels. It often corrects most of the ECE (Guo et al. 2017). It needs a log-probability for every label; where some are missing, fit a logistic (Platt) or isotonic map from confidence to accuracy instead. Report ECE and Brier before and after, and never fit on the evaluation data.

### 5. Using Uncertainty in the Pipeline

- **Route, don't discard.** Dropping unsure items biases the remaining sample toward what the model finds easy, which is rarely random with respect to the construct.
- **Do not repair a regression with confidence.** Weighting by confidence changes the population being estimated and leaves systematic labeling error in place. Soft labels and imputation draws from the model's own probabilities carry the same error, because those probabilities describe the model and not the truth. Use confidence to decide which items humans read. For a regression or prevalence estimate, hand-code a probability sample with recorded inclusion probabilities (oversampling the low tier is fine) and apply a design-based correction (Egami et al. 2023), as `text-classification` §7 describes.
- **Report the share of the corpus in each tier.** It is a corpus-level quality signal and sizes the review budget.

### 6. Caveats

- **Hosted-API logprobs are unstable.** Providers may restrict or change logprob support without notice, and values drift across snapshots and even identical calls; batching, kernel non-determinism, and silent updates perturb them at temperature 0. Pin the exact model version, record the run date, and re-measure calibration after any model update. Open-weight models served locally (vLLM, Ollama — e.g., Llama 3.1 8B or Qwen 2.5 3B) give stable, inspectable logprobs.
- **Closed-set tasks only, mostly.** Logprob confidence is interpretable for a fixed label set. For open-ended generation, per-token logprobs measure local fluency, not global correctness.

### 7. Reproducibility and Reporting

- **Collection recipe:** exact model version or snapshot, decoding settings (`temperature`, `seed`, `top_logprobs` K), the output schema used to locate labels, and the aggregation function with its rationale. Archive the raw per-token logprobs and top-K alternatives, not only the derived scalar.
- **Calibration:** reliability diagram, ECE with bin count, and Brier score on a held-out human-labeled set; direction and size of miscalibration; whether temperature scaling was applied.
- **Triage:** thresholds and how they were derived from the diagram, per-tier shares, and the human-review rate.
- **Ground-truth source** for calibration, stated explicitly.
- For the broader methods checklist (model disclosure, archived prompts, DA-RT/JARS), use `methods-reporting`; for codebook and human-validation metrics, `text-classification`.

## Quality Checks

- [ ] Logprobs enabled (`logprobs=True`, `top_logprobs=K`); `temperature=0` and a fixed `seed` recorded where the backend accepts them
- [ ] Label probability normalized over the whole label set, from single-token codes or the summed log-probability of every label; mean per-token logprob not used as a probability
- [ ] Log-probabilities of all codes stored and margin to the runner-up computed on the normalized values
- [ ] Logprob confidence not reported as probability of correctness without calibration against external ground truth
- [ ] Reliability diagram against **human-adjudicated** labels; ECE (with bin count) and Brier reported (Guo et al. 2017; Brier 1950)
- [ ] Direction of miscalibration stated; temperature scaling, if used, fit on a separate split
- [ ] Triage thresholds derived from the reliability diagram, with house defaults re-justified on this corpus
- [ ] Low-confidence items routed to review, not discarded; per-tier shares and review rate reported
- [ ] Confidence not used as a regression weight; downstream estimates corrected with a probability sample of human-coded items
- [ ] Verbalized confidence compared with the logprob on the same held-out items; reasoning text not used as a confidence measure
- [ ] Model snapshot pinned, run date recorded, calibration re-measured after model updates
- [ ] Collection recipe and raw per-token logprobs archived; token-probability vs. face-value convention stated in the methods section
