# Advanced research design (v0.2)

## Model integration and semantic evidence
Optional OpenAI requests use a fixed HTTPS API origin, bounded response sizes, no redirects and no tool calls. Policy responses use a strict JSON schema, validated by the Policy constructor. Only aggregate synthetic training metrics are provided. Embedding retrieval ranks at most 50 typed graph-neighborhood records. It is not global ANN or community-summary GraphRAG. Live credentials and retrieval quality require verification. Semantic retrieval is exposed as a Python function, not an HTTP route.

## Distributed execution
The local process pool executes the fixed catalog with 1–8 workers. Optional Ray connects to an explicitly authorized cluster; tasks are submitted in bounded waves. Ray cluster authentication, TLS, quotas, network isolation and scheduling are operator responsibilities. No remote cluster was exercised. This is parallel policy evaluation, not independent distributed LLM agents.

## Learning and research boundaries
The team module implements cooperative independent tabular bandits over channel, creative and threshold. Shared reward is synthetic conversion value less channel cost. It is a one-step RL formulation and does not implement deep multi-agent PPO or temporal credit assignment. The multi-generation study selects one candidate on training data, evaluates once on fresh holdout, advances only the local offline baseline if the fixed gate passes, stops at first failure and never deploys. It does not optimize its own evaluator, source code, permissions or model weights, and is not evidence of recursive intelligence gains.

## Adobe API integrations
- Journey list: https://experienceleague.adobe.com/en/docs/journey-optimizer/using/connect-systems/first-api-call
- GenStudio Experience API: https://developer.adobe.com/genstudio-api/
- Authentication: https://developer.adobe.com/genstudio-api/getting-started/

Set AEP_TOKEN/AEP_API_KEY/AEP_ORG_ID/AEP_SANDBOX for Journey Optimizer. Use a dedicated development sandbox. GenStudio uses separate GENSTUDIO_TOKEN/GENSTUDIO_API_KEY/GENSTUDIO_ORG_ID. Experimental route and header must be checked against the current OpenAPI and account entitlement before use. No live credentials supplied, no production writes, no asset redirects. Never publish API output containing proprietary content.

## External evaluation
CSV schema is exactly arm,n,conversions with one row each for control and treatment. The CLI requires explicit authorization confirmation. It measures aggregate conversion rates and approximate intervals, plus an equal-allocation sample-ratio mismatch diagnostic. It cannot verify randomized assignment or data provenance. Real customer-level data ingestion is deliberately absent. Use an independent privacy and statistical review.

## Tenant separation
Set ME_TENANT_ROOT to a private writable directory and ME_TENANTS_JSON to a secret JSON object mapping tenant slugs to distinct reader/operator tokens. Start uvicorn marketingevolution.tenants:create_tenant_app --factory --workers 1. Routes are /tenants/{slug}/v1/active etc. Per-tenant application binds the database at startup and checks its own tokens. No caller supplies a database path. Limit to 20 tenants; use distinct OS/container identities and managed databases for stronger isolation. Shared process, static tokens, no per-user SSO, encryption or audited multi-tenant infrastructure certification.

## Benchmark protocol
bench/scale.py measures actual local CPU evaluation latency and Python allocation peak using tracemalloc (which affects latency), not external end-to-end service metrics. Record source revision, hardware, dependencies, warmup, repetitions and workload. Production-scale testing requires load generator, deployment resources and independent measurements; no invented results.
