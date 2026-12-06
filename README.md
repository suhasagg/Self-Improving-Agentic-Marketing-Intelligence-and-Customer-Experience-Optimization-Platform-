# MarketingEvolution OS

**Self-Improving Agentic Marketing Intelligence and Customer Experience Optimization Platform**

![Platform architecture](docs/graphics/architecture.svg)

Independent Adobe Experience Cloud / AEP-inspired research and production-oriented reference implementation. Not affiliated with Adobe. This repository demonstrates bounded, governed marketing policy evolution in a synthetic customer simulator. It does not claim live campaign activation, real customer lift, autonomous source rewriting, or production certification.

[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml) · Python 3.11+ · FastAPI · SQLite WAL · MCP · Adobe Catalog (optional)

## Executive summary

Marketing agents need to learn from measured outcomes without compromising consent, governance or experimentation integrity. MarketingEvolution makes agent policy configurations immutable, searches a finite catalog on a training population, freezes one candidate, and tests it against a separate synthetic holdout. The next active policy requires explicit operator approval. The learning target is a reusable policy, not model weights or source code.

Inspired by Adobe's Audience Agent, Journey Agent, Experimentation Agent and Agent Orchestrator. Standalone reference, not an implementation of proprietary Adobe internals. See [Adobe Agent Orchestrator](https://experienceleague.adobe.com/en/docs/cx-enterprise-ai/experience-cloud-ai/agents/agent-orchestrator) and [Experimentation Agent](https://experienceleague.adobe.com/en/docs/cx-enterprise-ai/experience-cloud-ai/agents/agent-experiment).

## Contents

- [Capability matrix](#capability-matrix)
- [Architecture and system design](#architecture-and-system-design)
- [Evolution and evaluation](#evolution-and-evaluation)
- [Quick start](#quick-start)
- [HTTP API](#http-api)
- [Adobe and MCP](#adobe-and-mcp)
- [Operations and security](#operations-and-security)
- [Animated architecture gallery](#animated-architecture-gallery)
- [Roadmap](#roadmap)

## v0.2 advanced research extension

See the updated capability matrix at the end of this README. The v0.1 matrix below describes the initial implementation.

## Capability matrix

| Capability | v0.1 implementation and boundary |
|---|---|
| Policy evolution | 144 bounded configurations; exhaustive training search, frozen holdout finalist |
| Audience intelligence | Synthetic lifecycle, intent, consent and channel eligibility |
| Journey decisioning | One-step channel and frequency cap; no real journey deployment |
| Creative agent | Three fixed templates and lifecycle mapping, not generative media |
| Digital twin | Deterministic synthetic customer response model with common random draws |
| Causal evaluation | Paired synthetic intervention comparison; no causal inference on real data |
| Experience memory | Immutable policy IDs, experiment reports, bounded typed graph |
| GraphRAG | Lexical graph-neighborhood evidence retrieval; semantic embeddings not implemented |
| Independent evaluation | Paired approximate interval, contact/spend caps, slice checks |
| Governance | Operator role, transactional promotion CAS and latest-version rollback |
| Audit | Hash-linked audit events; not cryptographic nonrepudiation |
| Adobe integration | Fixed read-only AEP Catalog metadata adapter; live credentials not tested |
| MCP | Read-only stdio history and evidence tools |
| API and deployment | FastAPI, Docker, Compose, single-replica Kubernetes example |
| Tests | Unit, auth and registry tests and CI matrix; actual workflow results must be checked |
| LLM generation, distributed execution, real marketing data | Not implemented |
| Autonomous recursive AI self-improvement | Not implemented; bounded policy evolution only |

## Architecture and system design

![Agent roles](docs/graphics/agents.svg)

The platform separates the serving, experiment, release and evidence planes. A customer record is synthetic and includes a non-sensitive lifecycle stage, consent, allowed channels, intent and fatigue. The deterministic planner selects at most one channel and template. No external campaign action exists.

![Data model](docs/graphics/data.svg)

The active pointer references immutable policy JSON by SHA-256. An experiment records baseline and candidate IDs, evaluation evidence, seed digest, creation time and status. Audit actions are chained. A transactional compare-and-swap prevents stale approval from silently replacing the current baseline. The fixed evaluator is not editable via the API.

![Experience graph](docs/graphics/graph.svg)

The local graph connects experiment nodes to baseline and candidate policies. Retrieval visits a bounded neighborhood and ranks by lexical overlap. Evidence records include IDs and content hashes. This is graph-grounded evidence retrieval, not semantic GraphRAG or a distributed graph database.

![Digital twin](docs/graphics/twin.svg)

The twin models natural conversion plus a bounded synthetic intervention effect. Channel costs are explicit. Baseline and candidate reuse the same latent random draw for each synthetic customer. This controls simulation variance; assumptions are authored, not learned from customers.

Read [detailed system design](docs/DESIGN.md) for contracts, data model, complexity, trust boundaries and failure behavior.

## Evolution and evaluation

![Evolution workflow](docs/graphics/evolution.svg)

1. Read current immutable baseline.
2. Generate a training population with an independently selected random seed.
3. Search the fixed 144-policy catalog under contact and consent constraints.
4. Freeze exactly one finalist and evaluate on a separate synthetic holdout.
5. Check paired net value, approximate confidence interval, eligibility, cost and lifecycle slice regression.
6. Persist pending or rejected evidence. An operator explicitly promotes a passing candidate.
7. The next study starts with the newly active baseline. Rollback is supported.

![Evaluation](docs/graphics/evaluation.svg)

The reward is synthetic net conversion value minus channel cost. Gate thresholds are inspectable in source. The reported interval is approximate and descriptive, and repeat attempts are limited to three per baseline. This is not a statistical guarantee of future improvement. Real-world causal lift requires randomized experiments, preregistration, independent holdout and multiplicity adjustment.

![Governance](docs/graphics/governance.svg)

Promotion requires an exact baseline hash and operator token. Rollback may only undo the latest active promotion. Failed or identical candidates cannot be promoted.

See [evaluation protocol](docs/EVALUATION.md). No fabricated benchmark results are included.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,api,mcp]'
pytest -q
marketingevolution --db demo.db active
marketingevolution --db demo.db simulate
marketingevolution --db demo.db evolve --n 1500
marketingevolution --db demo.db history
python bench/run.py
```

If the experiment is pending, inspect the full report and then explicitly promote using its ID and baseline hash:

```bash
marketingevolution --db demo.db promote EXPERIMENT_ID BASELINE_HASH
marketingevolution --db demo.db rollback EXPERIMENT_ID
marketingevolution --db demo.db verify
```

A rejected study is expected behavior, not a reason to disable the gate. Synthetic conversions are not evidence of actual customer ROI.

## HTTP API

Generate two distinct tokens using Python secrets.token_urlsafe(32), configure ME_READ_TOKEN and ME_OPERATOR_TOKEN, and start:

```bash
export ME_DB=demo.db
uvicorn marketingevolution.api:create_app --factory --host 127.0.0.1 --port 8080 --workers 1
```

| Endpoint | Role | Purpose |
|---|---|---|
| GET /healthz | public | process liveness |
| GET /v1/active | reader | policy and hash |
| GET /v1/history | reader | bounded experiment index |
| GET /v1/experiments/{id} | reader | report and release evidence |
| POST /v1/experiments | operator | synthetic training and holdout |
| POST /v1/experiments/{id}/promote | operator | approved CAS |
| POST /v1/experiments/{id}/rollback | operator | latest active release rollback |
| GET /v1/simulate | reader | synthetic metrics and example agent plan |
| GET /v1/evidence | reader | bounded graph retrieval |
| GET /v1/audit/verify | operator | audit-chain verification |

Example:

```bash
curl -fsS -X POST http://127.0.0.1:8080/v1/experiments \
  -H "Authorization: Bearer $ME_OPERATOR_TOKEN" \
  -H 'Content-Type: application/json' -d '{"n":1500}'
```

OpenAPI docs are available at /docs on the local server. There is no live activation endpoint.

## Adobe and MCP

![Adobe integration](docs/graphics/adobe.svg)

AEP integration is a fixed Catalog dataset metadata read. Configure authorized sandbox values AEP_TOKEN, AEP_API_KEY, AEP_ORG_ID, AEP_SANDBOX. Run marketingevolution adobe-catalog. It never sends profile data or activates audiences. Real Adobe credentials have not been exercised. Consult the [AEP API guide](https://experienceleague.adobe.com/en/docs/experience-platform/landing/platform-apis/api-guide) and [authentication guide](https://experienceleague.adobe.com/en/docs/experience-platform/landing/platform-apis/api-authentication).

![MCP](docs/graphics/mcp.svg)

Install the MCP extra and launch python -m marketingevolution.mcp_server with ME_DB set to the local registry. The two tools return history and bounded graph evidence only. The MCP process is trusted local stdio, not a hosted multi-tenant endpoint.

## Adobe product alignment

| Adobe area | This reference | Further work |
|---|---|---|
| Audience Agent | Synthetic eligibility and lifecycle | Real AEP segment queries |
| Journey Agent | One-step decision policy | Journey graph simulator and sandbox read |
| Experimentation Agent | Independent policy gate | Authorized randomized real-world experiment |
| Agent Orchestrator | Deterministic agent stages | LLM/tool integration with separate authority |
| Real-Time CDP | Synthetic profile shape | Authorized anonymized event contract |
| Customer Journey Analytics | Paired outcome reporting | Actual attribution and incremental lift |
| GenStudio | Fixed creative template selection | Asset quality and approved content workflow |

## Operations and security

![Security](docs/graphics/security.svg)

No real customer records required. Consent and channel permissions are hard constraints. Static tokens are per-deployment roles, not individual identity. Use private network, TLS, gateway limits, least privilege, encrypted backups and authorization review. Audit hashes detect accidental changes to audit events, not a privileged attacker able to rewrite the full chain.

![Deployment](docs/graphics/deployment.svg)

Docker Compose: set distinct secrets in environment and run docker compose up --build. A Kubernetes deployment example uses one replica and PVC; provide your built image and secret before deployment. One SQLite writer and one API worker are intended. Distributed deployment and production-scale load are not verified.

Read [security policy](SECURITY.md) and [operations](docs/OPERATIONS.md).

## Repository layout

```text
marketingevolution/
  core.py          Synthetic twin, policy catalog, agents, evaluation
  store.py         SQLite policy registry, experiment evidence, audit
  graph.py         Typed lineage graph and bounded retrieval
  adobe.py         Read-only AEP Catalog API adapter
  api.py           Role-authenticated control plane
  cli.py           Local research and operations commands
  mcp_server.py    Read-only MCP tools
tests/             Regression and API tests
bench/             Reproducible fixed-seed microbenchmark
docs/              Design, evaluation, operations and visual atlas
deploy/            Single-replica deployment sample
.github/workflows/ CI
```

## Animated architecture gallery

The SVGs contain no JavaScript or external assets. The moving dot depicts conceptual flow; static labels remain readable if animation is disabled. GitHub viewer support for animation can vary. These are architecture illustrations, not recorded results.

![Animated Platform architecture](docs/animations/architecture.svg)

![Animated Governed evolution](docs/animations/evolution.svg)

![Animated Independent evaluation](docs/animations/evaluation.svg)

![Animated Release control](docs/animations/governance.svg)

![Animated Durable evidence schema](docs/animations/data.svg)

## Roadmap

![Roadmap](docs/graphics/roadmap.svg)

- Live AEP sandbox integration validation, not production activation.
- Time-based real offline datasets, independent randomized study and causal analysis.
- Semantic GraphRAG with consented evidence and tenant isolation.
- Model-assisted bounded candidate proposal, independent evaluation and signed releases.
- Distributed study workers, durable queues, telemetry and resource quotas.
- Real-world incremental lift, unsubscribe, latency and cost benchmarks.
- Customer journey simulation beyond a single decision.

These are proposed enhancements, not delivered capabilities. The current release is a reproducible starting point for marketing-agent policy evolution, not a production-certified self-modifying AI.


## Multi-period journey analysis and interactive-ready evidence dashboard

![Multi-period journey](docs/graphics/journey.svg)

The separate multi-day journey simulator models up to 30 days, with campaign budget caps, per-person contact constraints, conversion termination and lifecycle cohort reporting. It is an analysis module; the policy search still optimizes the original one-step synthetic environment.

The randomized trial utility evaluates aggregate conversion counts from externally defined control and treatment arms, returning absolute and relative lift and an approximate interval where appropriate. It does not establish that the trial was randomized or that causal assumptions hold.

```bash
python -m marketingevolution.journey --db demo.db simulate --days 7 --n 1000 --budget 40
python -m marketingevolution.journey trial 1000 100 1000 150
python -m marketingevolution.dashboard --db demo.db --out dashboard.html
```

Open dashboard.html locally to inspect the actual evidence registry and synthetic multi-day metrics. The HTML is static, not a live web application. See [journey and trial methodology](docs/JOURNEY.md).


## v0.2: Advanced marketing intelligence research

![Advanced research architecture](docs/graphics/advanced.svg)

| Capability | Implemented scope | Validation boundary |
|---|---|---|
| Live model proposals | OpenAI structured policy JSON; explicit opt-in | Live provider call not executed |
| Semantic GraphRAG | Bounded graph candidates + real embedding API cosine rerank | Live embedding evaluation pending |
| Distributed search | ProcessPoolExecutor and optional Ray cluster task waves | Multi-host cluster not tested |
| Multi-agent reinforcement learning | Three cooperative independent tabular bandits | One-step synthetic RL, not deep MARL |
| Journey Optimizer | Fixed read-only list journeys API | Credentials required |
| GenStudio | Experimental read-only experiences client | Exact version and live access require confirmation |
| Real-data evaluation | Strict two-arm aggregate CSV and equal-allocation SRM diagnostic | Real dataset not supplied |
| Multi-generation policy improvement | Fixed search, fresh holdout, stop on failure; offline only | No unrestricted recursive AI self-improvement or source modification |
| Tenant separation | Per-tenant SQLite stores and distinct credentials, mounted routes | Single process; no hardened enterprise isolation certification |
| Performance benchmark | Measured throughput, p50/p95/p99, memory | Production-scale measurements not performed |

### Advanced execution

```bash
python -m marketingevolution.research --n 1000 --generations 3 --workers 2
python -m marketingevolution.research --team
python -m marketingevolution.research --allow-network --n 1000
pip install -e '.[distributed]'
# Start/connect to an authorized private Ray cluster separately.
python -m marketingevolution.research --ray --workers 4
python -m marketingevolution.adobe_extended journeys
python -m marketingevolution.adobe_extended experiences
python -m marketingevolution.offline_eval counts.csv --confirm-authorized-aggregates
python bench/scale.py --n 5000 --requests 20 --workers 4
```

No network request occurs in offline mode. Set OPENAI_API_KEY, ME_CHAT_MODEL and ME_EMBED_MODEL only for explicit model runs. Model proposals are confined to the same fixed policy catalog and never access tools or customer records. Exhaustive catalog search can already find the best training candidate in that space, so model proposals are an integration experiment rather than a claim of additional optimization power. Separate holdout evaluation is not a proof of real-world lift. The offline evolution runner never changes the deployed release registry.

![Animated research pipeline](docs/animations/advanced.svg)

See [advanced system design and integration runbook](docs/ADVANCED.md) for details, limitations and isolation setup.


### Run semantic evidence retrieval and model-only policy discovery

```bash
python -m marketingevolution.evidence --db demo.db --root experiment:EXPERIMENT_ID --question "threshold and campaign outcomes"
python -m marketingevolution.evidence --db demo.db --root experiment:EXPERIMENT_ID --question "conversion outcomes" --semantic --confirm-network
python -m marketingevolution.research --allow-network --model-only --n 1000
```

The enriched evidence graph contains actual local synthetic experiment results and policy configuration, rather than just hashes. Embedding egress requires explicit confirmation; do not send private customer data. Model-only mode selects a valid model-proposed policy within the same fixed search space, then applies the unchanged independent gate; catalog mode is the deterministic comparator. Neither mode changes the live registry. CI separates dependency-free compilation and smoke tests from dependency-based tests and disables matrix fail-fast so individual failures can be diagnosed.
