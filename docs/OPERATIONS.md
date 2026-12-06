# Operations

## Local
    python -m venv .venv
    source .venv/bin/activate
    pip install -e '.[dev,api,mcp]'
    pytest -q
    marketingevolution --db demo.db active
    marketingevolution --db demo.db evolve --n 1500

A rejected study is a normal result. Do not edit the database to bypass the gate. At most three studies per active policy. Use a new database for a separately documented experiment, not to claim significance after repeated trials.

## API
Set ME_READ_TOKEN and ME_OPERATOR_TOKEN to distinct secrets (generate each with python -c 'import secrets;print(secrets.token_urlsafe(32))'). Run uvicorn marketingevolution.api:create_app --factory --workers 1. Use Authorization: Bearer token. Do not expose public plaintext HTTP. Limit body size, per-client requests and concurrent connections at the reverse proxy.

## Adobe
Set AEP_TOKEN, AEP_API_KEY, AEP_ORG_ID, AEP_SANDBOX from authorized Adobe Developer Console sandbox credentials, then marketingevolution adobe-catalog. This retrieves up to ten dataset names/IDs only. No profiles, campaign modification or journey activation. AEP license and permissions required. No successful live call has been claimed.

## MCP
Set ME_DB to the authorized local database and launch python -m marketingevolution.mcp_server from the installed environment. Tools: experiment_history and evidence. No promotion or marketing mutation tool.

## Restore / monitoring
Use SQLite online backup and test restoring into an isolated directory. Verify audit chain, compare release evidence, review active ID. Monitor HTTP error rates, request duration, experiment runtime, disk space, rejected promotions and audit verification through external telemetry. No metrics collector shipped in v0.1.
