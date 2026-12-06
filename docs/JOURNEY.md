# Multi-period journey simulation and randomized experiment analysis

The separate journey module uses the active bounded policy across 1–30 synthetic days. Each synthetic person may convert once; subsequent contacts cease after conversion. Per-person fatigue increases with contacts, while aggregate channel spending is capped. Natural conversion can happen without a marketing contact. The response model and preference mapping are authored, not calibrated on real customers. This multi-period simulator is currently an analysis tool, not the training objective of the single-step evolution engine.

The aggregate trial estimator computes absolute and relative conversion lift for two externally supplied randomized arms and an approximate normal confidence interval when success and failure counts are sufficient. It does not verify assignment, independence, sample ratio, repeated looks, or treatment integrity. Do not treat its results as a causal estimate unless the design is independently verified.

The static dashboard reads the actual local evidence registry, displays observed synthetic trial statistics, and renders a seven-day journey from a fixed seed. It contains no JavaScript, third-party analytics or customer data.

    python -m marketingevolution.journey --db demo.db simulate --days 7 --n 1000 --budget 40
    python -m marketingevolution.journey trial 1000 100 1000 150
    python -m marketingevolution.dashboard --db demo.db --out dashboard.html

For production real-world studies, add explicit randomization logs, sample-ratio mismatch detection, prespecified estimands and multiple-testing adjustment, consented event ingestion and authorized experiment activation. The aggregate trial example values above are illustrative input, not measured Adobe data.
