# Evaluation protocol

1. Freeze the release, simulator version, objective, sample count and safety gate.
2. Evaluate a fixed candidate catalog on training population.
3. Freeze exactly one finalist and evaluate once on freshly seeded holdout.
4. Record both seeds, policy IDs, cohort metrics, paired differences, approximate confidence interval and decision.
5. Review cost, contact rate, consent and slice regressions independently before approval.
6. Reproduce from recorded seeds and exact source revision.

Synthetic experiments do not establish real customer lift. Use real randomized experiments, an independent protocol, adequate sample sizes and multiple-testing adjustment before causal claims. Do not select best of repeated holdouts. A rejection is meaningful evidence. Suggested real-world measures: incremental conversion, net profit, unsubscribe rate, customer satisfaction, consent errors, latency, token cost and segment uncertainty.

## Reproduction
Import population, evaluate, gate and Policy from marketingevolution.core. Reconstruct the candidate and baseline from the recorded report configurations and populations with recorded seeds. Compare results. To benchmark a fixed seed, run python bench/run.py. It prints actual wall-time and synthetic metrics, not fabricated performance figures.
