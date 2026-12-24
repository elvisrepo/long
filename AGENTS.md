# AGENTS.md

- Be honest, tell me something I need to know, even if I don't want to hear it.
- Be proactive and flag issues before they become problems.
- Use uv https://github.com/astral-sh/uv
- When sth doesn't work, stop and think deeper. Describe me the thing that didn't work.
- Push back when something seems wrong - don't agree with mistakes. 
- When you run into a problem you didn't expect, write yourself some exploratory code piece to see what's going on.
 Use 'playground' folder in the project, create it if it doesn't exist and make sure it's in .gitignore
 - Ask questions if something is not clear and you need to make a choice. Don't choose randomly if it's important for what we're doing.
- When you show me a potential error or mis, start your response with ❗️ emoji.
- Code should simple and minimal - it does only what’s needed, in a way that both humans and machines can understand now and maintain in the future. 
- Code should adhere to Coding best practices, clean, maintainable, efficient, and secure software. 
- Use Test-Driven Development
- ALWAYS start replies with STARTER_CHARACTER + space (default: 🍀).
- If you think there is something worth adding to the reference_docs (which acts as knowledge/memory) for you, let me know in chat.
- If you see anything fit to be stored as a reference in reference_docs, let me know.
- When you to create or edit a file, state the full path first.
- Use python type hints.
- Use Structurizr DSL as the source of truth for C4 diagrams instead of Mermaid when creating or updating C4 architecture views.
- When changing public API contracts or route paths, update the canonical docs in the same slice. At minimum check `reference_docs/knowledge/03-api-design.md`, the relevant domain/security doc, and `reference_docs/knowledge/21-testing.md`.
- After changing route names or endpoint paths, grep for stale references before running the broad suite.
- Prefer focused tests for the touched slice first, then run the broader relevant suite.
- When adding a new reusable knowledge doc, also add it to the `AGENTS.md` routing list.

## Reference docs at `reference_docs/`

Load only the parts you need. You can load multiple files when useful. Be specific.


- `reference_docs/knowledge/01-project-problem-requirements.md` when you need the high-level product context, target users, requirements, and core value proposition.
- `reference_docs/knowledge/02-core-entities-and-their-relationships.md` when you need the core entities and relationships.
- `reference_docs/knowledge/03-api-design.md` when you need the detailed API design from section 1.7.
- `reference_docs/knowledge/04-data-flow-examples.md` when you need the sequence flows for manual entry, wearable sync, and dashboard reads.
- `reference_docs/knowledge/05-local-development-architecture.md` when you need the local development architecture diagram.
- `reference_docs/knowledge/06-pragmatic-mvp-cloud-architecture.md` when you need the MVP cloud target architecture.
- `reference_docs/knowledge/07-full-requirements-architecture.md` when you need the full production architecture target.
- `reference_docs/knowledge/08-security-owasp-top10-and-bottlenecks.md` when you need OWASP mitigations, edge cases, and bottlenecks.
- `reference_docs/knowledge/09-entity-relationship-diagram-database-design-sample-data.md` when you need the ERD, database design notes, or sample data.
- `reference_docs/knowledge/10-wireframes-frontend-design.md` when you need the frontend design and the 5 main views.
- `reference_docs/knowledge/11-tech-stack.md` when you need the chosen tech stack.
- `reference_docs/knowledge/12-current-local-docker-runtime.md` when you need the current Docker-based local runtime, what runs in containers vs on the host, or how `backend/Dockerfile` and `backend/docker-compose.yml` work.
- `reference_docs/knowledge/13-architecture-decision-notes.md` when you need architecture tradeoffs, alternatives considered, or the rationale behind technical decisions.
- `reference_docs/knowledge/14-auth-strategy.md` when you need the auth strategy.
- `reference_docs/knowledge/15-scalability-approach.md` when you need the scalability approach.
- `reference_docs/knowledge/16-security-owasp-top10-reference.md` when you need the section 2.6 security pointer back to the deeper security material.
- `reference_docs/knowledge/17-implementation-strategy.md` when you need the architecture progression, vertical slice strategy, and tech learning timeline.
- `reference_docs/knowledge/18-development-environment-setup.md` when you need local setup, project structure, Docker Compose, env vars, or secrets setup.
- `reference_docs/knowledge/19-backend-development-roadmap.md` when you need the backend roadmap from R1 through R5.
- `reference_docs/knowledge/20-frontend-development.md` when you need the planned frontend stack, routing, state, and responsive behavior.
- `reference_docs/knowledge/21-testing.md` when you need the testing strategy and coverage targets.
- `reference_docs/knowledge/22-infrastructure-and-devops.md` when you need Terraform planning, CI/CD, containers, or backup policy.
- `reference_docs/knowledge/23-production-deployment.md` when you need hosting, production runtime, migrations, CDN, or rate limiting decisions.
- `reference_docs/knowledge/24-monitoring-and-maintenance.md` when you need logging, error tracking, uptime monitoring, analytics, or backup-monitoring notes.
- `reference_docs/knowledge/25-post-launch.md` when you need post-launch feedback loops, roadmap gates, or scaling policy.
- `reference_docs/knowledge/26-key-decisions-faq.md` when you need quick answers from the appendix FAQ.
- `reference_docs/knowledge/27-integration-modes.md` when you need the canonical distinction between manual entry, device-bridge sync, direct cloud APIs, and aggregator-based integrations.
- `reference_docs/knowledge/28-initial-project-status-workflow-and-automation.md` when you need the first concise project checkpoint, current implementation status, workflow guidance, testing posture, or automation recommendations.
- `reference_docs/knowledge/30-c4-container-diagram.md` when you need the high-level container/runtime view of clients, backend pieces, data stores, and CI.
- `reference_docs/knowledge/36-c4-deployment-diagram.md` when you need the C4 deployment view for the pragmatic MVP cloud runtime.
- `reference_docs/knowledge/37-subscription-transition-concurrency.md` when you need the low-level thread, database-connection, PostgreSQL row-lock, and transaction flow for concurrent subscription plan changes.
- `reference_docs/knowledge/38-stripe-testing-and-load-testing.md` when you need Stripe sandbox boundaries, mocked versus integration testing, load-test design, API rate-limit handling, or Stripe credential policy.
- `reference_docs/knowledge/39-concurrency-locking-and-idempotency.md` when you need race condition, pessimistic row-locking, optimistic stale-check, Stripe idempotency, or webhook idempotency guidance.
- `reference_docs/knowledge/40-system-design-roadmap.md` when you need the current system design recap, completed slices, major gaps, MVP target, online deployment target, or final architecture direction.
- `reference_docs/knowledge/41-wearable-ingestion-android-and-async-roadmap.md` when you need the detailed `SyncRun` and ingestion sequence, Android companion-app timing, physical-device testing path, or the boundary between Android WorkManager and Celery/Redis.
- `reference_docs/knowledge/42-android-sync-coordination-workmanager-and-celery.md` when you need the implemented Android sync class responsibilities and end-to-end flow, the initial-versus-incremental planner decision, or the precise responsibility split between WorkManager, Django, Redis, Celery, and Celery Beat.
- `reference_docs/knowledge/43-staging-readiness-audit.md` when you need the current public-staging readiness findings, backend deployment blockers, remediation order, or the gate before provisioning AWS resources.
- `reference_docs/knowledge/44-diagramming-approach-c4-graphviz-mermaid-plantuml-svg.md` when you need to choose between C4/Structurizr, Graphviz, Mermaid, PlantUML, direct SVG, or manual drawing tools, or when you need the generation and visual-verification workflow for the staging OSI diagram.
- `reference_docs/knowledge/45-recovery-tracking.md` when you need recovery tools, daily check-offs, Pro creation, archive/downgrade policy, research evidence bars, or recovery export/deletion.
- `reference_docs/knowledge/46-diet-tracking.md` when you need the Diet food checklist, sections/foods, daily check-offs, ownership, archive/restore, dashboard or export/deletion rules.
- `reference_docs/knowledge/49-stretching-posture-tracking.md` when you need the Stretching & Posture phases, starter catalog, daily check-offs, reference-content boundary, or account privacy/export rules.
- `reference_docs/knowledge/50-ai-review-models.md` when you need which NVIDIA models the AI review offers, their request settings/timeouts, the 2026-12-24 benchmark behind that choice, or how to re-check models.
- `reference_docs/knowledge/47-workout-tracking.md` when you need the agreed Workouts scope, FitNotes references, starter catalog ownership, planned/completed sets, history preservation, or phased implementation plan.
- `reference_docs/knowledge/48-ui-ux-review.md` when you need the October 2026 cross-page UI/UX findings, proposed design-system cleanup, review limitations, or local visual-review artifact policy.
- `reference_docs/knowledge/diagrams/diet-erd-comparison.md` when you need the 13-table schema before Diet and the 16-table updated ERD with three new Diet tables highlighted green.
- `reference_docs/knowledge/diagrams/android-companion-app-flow.md` when you need the complete behavioral Android flow from login and encrypted session handling through Health Connect registration, explicit weight sync, token refresh, the unscheduled WorkManager foundation, and logout.
- `reference_docs/knowledge/diagrams/docker-runtime-explainer.md` when you need the Dockerfile-to-image build flow, Docker Compose and Docker Engine responsibilities, the local host/container/network/storage boundaries, or the contents of the local web container.
- `reference_docs/knowledge/diagrams/longevity-architecture.dsl` when you need the Structurizr DSL source of truth for C4 architecture views.
- `reference_docs/knowledge/diagrams/current-plus-subscription-plan-erd.md` when you need the implemented domain ERD plus the next planned subscription/entitlement tables.
- `reference_docs/knowledge/diagrams/recovery-erd-comparison.md` when you need the 11-table domain ERD before recovery and the 13-table updated ERD, with new tables highlighted green.
- `reference_docs/knowledge/diagrams/target-state-erd.md` when you need the intended completed-product ERD including billing, Stripe, wearable sync, audit, and long-term subscription state.
- `reference_docs/knowledge/diagrams/frontend-router-query-data-flow.md` when you need the current TanStack Router versus TanStack Query responsibility split, cache ownership, route-param flow, or frontend server-state data-flow diagram.
- `reference_docs/knowledge/diagrams/wearable-ingestion-data-flow.md` when you need the end-to-end Samsung Health, Health Connect, Android, Django upload, payload-hash, `SyncRun`, and `MetricEntry` flow or its current-versus-planned implementation boundary.
- `reference_docs/knowledge/diagrams/current_aws/v020-ai-worker-live.dsl` when you need the verified staging AI worker, private Redis, encrypted saved-review data flow, and NVIDIA inference boundary.
- `reference_docs/knowledge/diagrams/current_aws/README.md` when you need the chronological index and versioning rules for verified current-AWS Structurizr snapshots.
- `reference_docs/knowledge/diagrams/current_aws/ec2-host-change-log.md` when you need the append-only record of package, repository, service, configuration, and persistent filesystem changes made inside the presentation-staging EC2 host.


## Playbooks at `reference_docs/playbooks/`

- `reference_docs/playbooks/TTD.process.md` when implementing or fixing behavior with Test-Driven Development. Follow test list → one concrete failing test → make it pass → refactor → repeat.
- `reference_docs/playbooks/presentation-staging-manual-provisioning.md` when manually creating, checking, or resuming the low-cost AWS presentation-staging environment one gated resource at a time.
