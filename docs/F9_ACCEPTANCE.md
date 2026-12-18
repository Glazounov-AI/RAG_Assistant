# F9 — Production Release and Acceptance

## Release

- Version: v1.2.0
- Production deployment: 2026-12-17
- Runtime: Python 3.14.4
- Architecture: FastAPI, SQLite, ChromaDB, Docker, Nginx
- Deployment: immutable GHCR image digests
- Semantic mode: QUALITY

## Accepted source revisions

- RAG Assistant: 32007e03ac11f0a458820c020649a509855795ca
- AI IT Service Desk: 727679bb932440660e28f8ed7dc80e9d80461952

## Production images

RAG Assistant:

ghcr.io/glazounov-ai/rag-assistant@sha256:1ef88a36142934ad3bc63b6f37c2ec33b83ec6811392d2507f30d661c823d02b

AI IT Service Desk:

ghcr.io/glazounov-ai/ai-it-service-desk@sha256:8e1264582819846500c69bac9683fd62923abf56c2cd4e48a3a9f7112f4cc703

## F8 regression baseline

- RAG Assistant: 117/117 tests passed.
- AI IT Service Desk: 302/302 tests passed.
- Combined regression: 419/419 tests passed.
- Docker builds and dependency checks: PASS.

## F9 production acceptance

- GHCR release verification: PASS.
- Production configuration verification: PASS.
- Pre-deployment backup: PASS.
- Production deployment: PASS.
- Container health checks: PASS.
- SQLite schema migrations: 4/4 PASS.
- Database integrity checks: 6/6 PASS.
- HTTP acceptance checks: 7/7 PASS.
- Browser functional acceptance: 8/8 PASS.
- Semantic QUALITY mode: PASS.
- Existing production volumes preserved.
- Existing registered tickets preserved.
- Existing authorization mechanisms preserved.

## Functional scenarios

1. Outlook diagnostics.
2. VPN error 809 and escalation.
3. New issue confirmation.
4. Existing issue continuation.
5. Out-of-scope request.
6. Ticket registration.
7. Operator workflow.
8. Existing ticket access.

All eight scenarios passed.

## Semantic verification

- Observed semantic events: 20.
- Successful RAG generation requests: 18.
- Explicit information events without generation: 2.
- No semantic fallback or generation errors in reviewed logs.

## Production data verification

| Entity | Before | After |
|---|---:|---:|
| Sessions | 34 | 39 |
| Messages | 156 | 196 |
| Diagnostic cases | 30 | 35 |
| Ticket drafts | 9 | 11 |
| Registered tickets | 6 | 7 |
| Ticket events | 25 | 29 |
| Ticket requests | 19 | 22 |

Four application-managed SQLite schemas migrated from version 0
to version 1.

ChromaDB and rate-limit database schema versions remained unchanged.

All three existing ChromaDB collection names were preserved.

## Backup and recovery

Production backup directory:

/opt/ai-projects/releases/f9-v1.2.0/backup

- AI IT Service Desk archive: 296960 bytes.
- RAG Assistant archive: 4659200 bytes.
- SHA256 verification: PASS.
- Off-host backup: PASS.
- Isolated extraction and database integrity: PASS.

Production rollback was not required.

## Repository naming

Canonical repositories:

- https://github.com/Glazounov-AI/rag-assistant
- https://github.com/Glazounov-AI/ai-it-service-desk

Repository naming normalization does not change the accepted
production image digests or v1.2.0 release tags.

## Acceptance limitations

- Full row-by-row production data comparison was not performed.
- F9 restore verification covered isolated extraction and integrity.
- Application startup from restored F9 production data was not tested.
- Production rollback was not executed.
- Formal pilot performance and business KPIs remain outside F9.
- Existing known ChromaDB foreign-key anomalies remain documented.

## Deferred knowledge base maintenance

The existing incremental synchronization mechanism is retained.

Knowledge base document updates through an administration interface
are deferred to F10.

The corrected repository link in the portfolio source document
will be used as an F10 synchronization acceptance scenario.

The deployed v1.2.0 image is not modified for this documentation change.

## Next release

F10 / v1.3.0: RAG Assistant Administration.

Planned scope:

- Independent administrator authentication.
- Persistent knowledge base source documents.
- Incremental synchronization without application restart.
- Collection and profile management.
- Document management.
- Background maintenance operations.
- Protected destructive operations.
- Backup and recovery management.
- Administrative audit log.

## Conclusion

F9 production deployment and technical acceptance: PASS.

Release v1.2.0 is accepted for continued production operation.
