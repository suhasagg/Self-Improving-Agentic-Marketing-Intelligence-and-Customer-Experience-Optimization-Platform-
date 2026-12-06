# Security and responsible use

Synthetic customers only; no live outbound messages, ad purchasing or audience activation. The policy catalog uses non-sensitive lifecycle stage, intent, consent and fatigue, not protected or sensitive attributes. No real customer data is required. Simulated conversion is not proof of fairness, incrementality or ROI. Real experiments require privacy review, consent verification, allocation limits, independent statistical review and authorized activation controls.

Keep tokens out of source control. Use distinct per-deployment read and operator credentials, TLS ingress, API gateway rate limits, request-size limits, encrypted volume backups and network policy. One deployment = one trust domain; no shared multi-tenant isolation or enterprise SSO is claimed. Restrict MCP stdio to trusted local operators. Catalog read access is optional and must use a least-privilege sandbox credential. The SQLite audit hash chain detects accidental changes to audit events, not privileged database rewriting or changes to experiment reports. Rotate credentials and back up using SQLite online backup, not a bare copy of a live WAL database.

Report suspected issues privately to the repository maintainer. Do not include customer data, credentials or exploitable details in public issues.
