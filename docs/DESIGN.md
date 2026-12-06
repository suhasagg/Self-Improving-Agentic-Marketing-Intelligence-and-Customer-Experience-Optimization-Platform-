# System design and architecture decisions

## Scope and trust model
Independent Adobe-inspired reference architecture. The executable domain is a synthetic single-decision campaign. No external activation, real identity graph, model training, unrestricted source rewriting, actual customer prediction, or Adobe agent integration is claimed. Adobe Catalog is a separate optional read-only metadata adapter. No LLM is required. The current search is exhaustive over a fixed 144-policy catalog, not open-ended recursive intelligence improvement.

## Planes and contracts
- Decision plane: typed immutable Policy -> eligibility -> audience, journey, creative, decisioning stages. A deterministic policy chooses at most one contact from a synthetic customer state.
- Experiment plane: train population -> candidate enumeration -> one frozen candidate -> fresh holdout population -> paired evaluation. Separate seeds; both recorded after candidate selection. The public synthetic generator is not a secret real-world holdout.
- Governance plane: pending or rejected -> explicit operator promotion if expected active ID matches -> rollback only of latest promotion. SQLite transactions serialize the active pointer and audit event. A maximum three studies per baseline limits repeated attempts, not a rigorous multiple-testing correction.
- Evidence plane: typed experiment-to-policy graph, bounded breadth-first retrieval and lexical scoring. No embeddings, vector DB or semantic GraphRAG claimed.
- Integration plane: fixed read-only AEP Catalog API, local MCP tools, authenticated HTTP API. No external actions.

## Decision semantics
Customer lifecycle segment is synthetic. Eligibility requires explicit consent, fatigue below cap, intent above threshold, and permitted channel. Personalization switches to a fixed lifecycle mapping. No-contact receives the natural conversion probability. Cost is channel-dependent. Each synthetic person shares the same uniform random draw for baseline and candidate, enabling paired counterfactual comparison under the assumed structural simulator. This is not a causal estimator on observational data.

## Evaluation and statistical limitations
Utility = 12 synthetic units per conversion minus channel cost. Train objective maximizes net/customer subject to <=65% contacts and zero eligibility violations. Gate checks approximate two-sided 95% paired normal interval lower bound > 0, spend <=0.05/customer, <=65% contact rate, zero violations and each lifecycle slice with at least 30 observations and no net/customer degradation beyond 0.10. The interval is descriptive under this synthetic design; repeated studies and public generator invalidate strong confirmatory claims. Use preregistered independent datasets and multiplicity correction for actual research.

## Data model
policies: SHA-256 of canonical JSON (immutable configuration). active: single foreign key. experiments: random ID, baseline/candidate foreign keys, report including policy configurations and seeds, timestamp, status. audit: sequence, action, reference, timestamp, previous digest and digest. No destructive API. SQLite WAL, FULL synchronous, foreign keys, bounded timeout. Schema v0.1 requires a migration process for future versions.

## Complexity and scaling
N synthetic customers, P=144 configurations, 3 lifecycle slices. Search O(P*N), bounded N<=5000 via service; holdout O(N), evidence graph <=100 experiments / <=200 visited nodes. One worker, one study at a time per process, per-baseline transaction cap. Multi-process compute admission is not guaranteed. Distributed Ray/Kafka, Postgres event outbox, tenant-specific encryption keys and workload queue are future engineering, not implemented.

## Reliability
A crash before release transaction leaves no partial promotion. CAS rejects stale baseline; rollback checks latest promotion. Database corruption and resource exhaustion require operator intervention. No automatic retry of failed promotion; fetch current active version. Restore backups and verify audit. Never treat audit hashes as tamper-proof signatures or evidence payload authentication.

## Deployment design
Single instance on a private network, one worker, durable volume. TLS, SSO, rate limiting, gateway, monitored backups, independent security review and disaster-recovery drills are requirements before shared production. Kubernetes example assumes external image registry, secret and storage class. Readiness tests process only, not Adobe connectivity.

## Proposed enterprise roadmap
Real consented event contract and anonymized offline data; time-based holdouts; experiment randomization and power; doubly robust estimators and offline bandit evaluation; semantic graph retrieval with ACLs; managed distributed execution; live AEP sandbox integration; optional reviewed LLM candidate proposals; model/harness co-evolution with independently controlled evaluator; signed artifact registry; live canary under separate approval.
