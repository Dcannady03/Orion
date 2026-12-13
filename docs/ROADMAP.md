# Orion Roadmap

Orion is a local-first personal intelligence operating system built through small,
tested, documented milestones.

## Phase 1 — Foundation ✅

- Core runtime and configuration
- User profile and identity
- Command router and Brain
- Ollama and OpenAI provider architecture
- Logging and automated test foundation

## Phase 2 — Intelligence ✅

- Workspace Manager
- Read-only Code Skill
- Session Memory
- Portable Project Context
- Service Registry
- Plugin System
- File Search
- Persistent Conversation Context
- Structural Knowledge Index

## Phase 3 — Automation 🚧

### Completed releases

- [x] **v0.3.0 — Ignition:** unified Action framework and audit history
- [x] **v0.3.1 — Safeguard:** approval policies and protected execution
- [x] **v0.3.2 — Discovery:** application discovery, aliases, matching, and safe launch
- [x] **v0.3.3 — Companion:** conversational approvals, trust, Developer Mode, and polished CLI
- [x] **v0.3.4 — Morning Star:** modular briefing service and provider-driven startup dashboard

### Planned releases
- [x] **v0.3.5 — Weather:** current conditions, forecasts, location lookup, and briefing provider
- [x] **v0.3.6 — Calendar:** agenda access, availability, next-event queries, and briefing provider
- [x] **v0.6.0 — Email Phase A:** provider-neutral Gmail and Microsoft read-only mail
- [x] **Docker:** container discovery, control, and health checks
- [x] **Git:** repository status and approval-based operations
- [ ] **Home Assistant:** entity discovery and device control
- [x] Approval-based shell execution
- [ ] Routines and multi-step workflows

## v0.4.x — Centers & Pathfinder

- [x] **v0.4.4 — Horizon:** first-class Home Center and interface-neutral dashboard snapshots
- [x] **v0.4.5 — Horizon:** Tasks, Project, Activity, and System cards with fault isolation
- [x] **v0.4.1 — Health check:** unified service dependency, provider, and disk-space status
- [x] **v0.4.0 — Log viewer:** filterable, severity-aware search of runtime logs
- [x] **v0.4.6 — Diagnostics:** environment report for issue reports, built on the health check
- [x] **v0.4.2 — Backup/restore:** config and runtime-data export/import with SHA-256 integrity checks
- [x] **v0.4.3 — Provider switching:** `ai provider use` swaps the live provider immediately (Brain, AI Control, routing), refusing unconfigured providers
- [x] **v0.4.7 — Security audit:** read-only report on permissions, secrets, exposed interfaces, and approval policies

- Dependency and service health graphs (done: record snapshots with `health --record`, view timelines and the dependency tree with `graphs`)
- Root-cause-oriented diagnostic runbooks (done via `runbooks`; `runbooks diagnose` suggests runbooks from live health-check findings)
- Safe, approval-based remediation (done via `remediate`; proposes fixes from live health-check findings, applies only with explicit approval, verifies each fix, records outcomes in `recovery`)
- Retry and end-to-end verification (done via `retry`; explicit bounded retries only, never automatic loops; each retry ends with a separate end-to-end verification step)
- Transparent recovery history and rollback where possible (rollback done via `team rollback` in v0.5.9; history recorded and queryable via `recovery`)

## Phase 4 — Voice

- Wake Word
- Speech Recognition
- Natural Voice
- Continuous Conversation
- Mobile Integration
- Smart Notifications

## Phase 5 — Knowledge Engine

- Learn PDFs, Word documents, Markdown, text, and source code
- Knowledge collections and semantic retrieval
- Citations and source references
- Duplicate detection and version tracking
- Summaries, comparisons, study guides, teaching, and quizzes

## Phase 6 — Orion OS

- AI Command Center GUI
- Web and mobile interfaces
- Multi-agent coordination
- Personalized workspaces
- Plugin marketplace exploration

## Current Release

**v0.8.0: COMPLETE**

0.8.0 releases the accumulated Mission milestones — Goal Engine, Goal
Proposals, Event Bus, Mission Engine Phase 1, and Mission Coordinator
Phases 1, 2, and 3 — as one minor release. The 0.8.2–0.8.7 labels remain
internal milestone names for that work. Conductor's persistent AI Team role
assignments, provider/model and execution-engine validation, routing-policy
planning fallbacks, role metadata in immutable artifacts, and living
user/documentation process remain intact, as do Gatekeeper's approval,
workspace, execution, review, and rollback protections.

Goal Engine establishes deterministic outcome classification and
registry-backed previews without execution. Goal Proposals add immutable
expiring lifecycle models with canonical plan hashes and hash-bound
single-use acceptance. Event Bus adds immutable lifecycle observation and
append-only history without reactions or workflow progression. Mission
Engine Phase 1 adds durable, restart-safe observation of accepted Goal
Proposals without automatic advancement. Mission Coordinator adds explicit
preview, exact-state confirmation, and one allowlisted Team lifecycle
operation before reconciliation and a mandatory stop, a typed human
final-review decision boundary, an audited uncertainty-resolution workflow,
and an append-only per-Mission attempt history.

**Active milestones:** Orion v1.0 Command Center (unreleased), following the
completed-but-unreleased Automatic Validation, Documentation Review, and
Image Center milestones. Command Center establishes persistent organization,
departments, jobs, explicit AI Team launch, durable workflow tracking,
activity, snapshots, CLI, and diagnostics without claiming the deferred GUI
or autonomous scheduler.

## Unreleased — Orion v0.8.4 Event Bus

- [x] Immutable, defensively copied, schema-versioned JSON event models
- [x] Stable event IDs, UTC timestamps, severities, correlation, and causation
- [x] Explicit public event type contracts for Goal, Proposal, and Team planning
- [x] Synchronous persist-before-deliver Event Bus with ordered subscriber snapshots
- [x] Duplicate subscription rejection, failure isolation, and recursion prevention
- [x] External append-only daily JSONL Event Store under `~/.orion/events/`
- [x] Cross-process append locks, `fsync`, permissions, symlink and size guards
- [x] Safe partial-final-line recovery and malformed-record warnings
- [x] Bounded newest-first history with type, correlation, subject, source, severity,
      and time filters
- [x] Observation-only replay preserving original identity without repersistence
- [x] Diagnostic logger and bounded in-memory observer
- [x] Goal Plan, Goal Proposal lifecycle, and successful Team Plan integration
- [x] Read-only `events` CLI and structured Event application handler
- [x] Event failures preserve domain results and surface observability warnings
- [x] No arbitrary publishing, reactions, workers, workflow advancement, or built-in
      Mission reactions
- [x] Bounded Event Store history contract consumed by Mission Engine Phase 1
- [ ] Explicit maintenance command or reviewed retention policy
- [ ] Additional domain events after separate boundary reviews

## Unreleased — Orion v0.8.5 Mission Engine Phase 1

- [x] Immutable strict JSON-safe Mission, link, event-reference, projection, and
      validation models with schema version 1
- [x] Stable Mission identity permanently bound to one Goal Proposal ID and version
- [x] One-Mission-per-Proposal duplicate protection
- [x] External atomic owner-restricted persistence under `~/.orion/missions/`
- [x] Repository-location, symlink, malformed-record, future-schema, and size guards
- [x] Accepted/consumed Proposal integrity validation without capability dispatch
- [x] Deterministic projection of existing Proposal and Team-plan events
- [x] Strict Goal, Proposal, version, Team subject, and causation correlation
- [x] Fixed 5–30% progress mapping with no invented implementation/completion state
- [x] Interface-mapped Team approval/status recommendations without execution
- [x] Bounded newest-first read-only Mission history and stored event references
- [x] Explicit restart-safe reconciliation that writes Mission projection only
- [x] Read-only identity, path, hash, cursor, link, and projection validation
- [x] Thin `mission create/show/list/history/validate/reconcile` CLI and router branch
- [x] Focused safety, persistence, correlation, replay, restart, handler, and CLI tests
- [x] No subscribers, Mission events, automatic progression, retries, workers, GUI,
      REST, voice, agents, jobs, providers, Git, subprocesses, or workspace mutation
- [x] Orion v0.8.6 Mission Coordinator design and reviewed progression contracts

## Unreleased — Orion v0.8.6 Mission Coordinator

- [x] Frozen JSON-safe next-operation, preview, advance-request, result, and audit models
- [x] Deterministic authoritative-state rule supporting only `team.approve`
- [x] Preview-only `mission next` with internal capability and valid CLI separation
- [x] CLI-only Y/N/D confirmation and exact canonical advance-token verification
- [x] Explicit `team.approve -> TeamApprovalRequest -> AiTeamApplicationHandler.approve`
      translator without reflection, dynamic imports, or CLI dispatch
- [x] Existing Team plan SHA-256, approval identity, and application handler preserved
- [x] Exactly one downstream operation, one post-result reconciliation, and stop
- [x] External bounded atomic coordination audit with per-Mission cross-process lock
- [x] Duplicate, stale-lock, restart, and uncertain-dispatch replay protection
- [x] Successful `team.plan.approved` event and deterministic 35% Mission projection
- [x] Blocked unsupported states, including implementation and final review/completion
- [x] Thin `mission next/advance` CLI and unchanged single Mission router delegation
- [x] No subscriber reaction, retries, workers, autonomy, provider/agent/Git/subprocess
      access, workspace mutation, server, GUI, REST, voice, or mobile functionality
- [x] Mission Coordinator Phase 2: reviewed lifecycle observability and typed
      operations for post-approval stages before considering Orion Server

## Unreleased — Orion v0.8.7 Mission Coordinator Phase 2

- [x] Reused typed AI Team `team.implement`, `team.validate`, and
      `team.documentation_review` application boundaries after `team.approve`
- [x] Added bounded read-only Team coordination inspection over authoritative plans,
      approvals, runs, validation attempts, and documentation attempts
- [x] Disabled automatic follow-up cascading for Mission-coordinated implementation
      and validation while preserving existing Team CLI defaults
- [x] Added implementation started/completed/failed, validation completed, and
      documentation-review completed Event Bus contracts and persisted producers
- [x] Added reviewed final-review completed/blocked projection contracts without
      inventing a Team final-decision capability
- [x] Extended deterministic Mission projection through implementation, validation,
      documentation review, blocked/failed states, final review, and completion
- [x] Extended state-bound tokens with approval, run, attempt, status, and completion
      timestamp facts for each post-approval operation
- [x] Preserved per-Mission locks, pre-dispatch audit reservations, duplicate and
      uncertain replay blocking, strict post-mutation reconciliation, and fail-closed
      authoritative mismatch handling
- [x] Preserved one explicit confirmation, at most one typed mutation, one
      reconciliation, and a mandatory stop with no automatic loop or retry
- [x] Added focused transition, stale-token, restart, duplicate, uncertain-dispatch,
      mismatch, failure/blocked, unsupported-state, and read-only safety tests
- [x] Add a reviewed typed human final-review decision boundary and authoritative
      event producer in Phase 3
- [x] Add an explicit audited uncertainty-resolution workflow before any retry

## Unreleased — Orion v0.8.3 Goal Proposals

- [x] Immutable, schema-versioned, expiring Goal Proposal lifecycle models
- [x] External strict JSON persistence under `~/.orion/goals/proposals/`
- [x] Atomic owner-restricted writes, duplicate rejection, bounded listing, and
      malformed-record detection
- [x] Canonical SHA-256 plan hashes over immutable review content
- [x] Full-registry warnings and blocking proposal-scoped capability fingerprints
- [x] Pending, accepted, consumed, failed, rejected, expired, invalid, and superseded
      lifecycle semantics
- [x] Explicit hash-bound, expected-state, single-use acceptance
- [x] Fail-closed accepted state for interrupted or uncertain dispatch
- [x] Explicit `team.plan` to `TeamPlanRequest` translation allowlist
- [x] Direct dispatch through `AiTeamApplicationHandler`, never through CLI syntax
- [x] Downstream Team approval remains separate and authoritative
- [x] Create, show, list, validate, accept, and reject CLI with Y/N/D confirmation
- [x] Explicit supersession preserves both versions and blocks the old proposal
- [x] No automatic continuation, retries, Mission Engine, worker, REST, GUI, or voice
- [x] Cross-process transition locks with fail-closed stale-lock handling
- [ ] Additional typed translations after separate safety reviews
- [x] Mission Engine only after proposal acceptance and recovery are stable (fulfilled by v0.8.5)

## Unreleased — Orion v0.8.2 Goal Engine

- [x] Immutable JSON-safe GoalRequest, GoalContext, GoalPlan, CapabilityStep,
      GoalExplanation, and GoalPreview models
- [x] Authoritative deterministic classification across ten outcome categories
- [x] Read-only explicit, active, bound, and Project Context workspace resolution
- [x] Existing enabled Command Center department resolution without auto-creation
- [x] Dynamic semantic discovery of only registered capability definitions
- [x] Registry-derived input, output, permission, mutation, and approval metadata
- [x] Deterministic stages, explanations, warnings, risks, and stable goal IDs
- [x] `goal plan`, `explain`, `preview`, `capabilities`, `classify`, and `validate`
- [x] ApplicationResult compatibility, thin CLI parsing, and one router dispatch
- [x] No provider, agent, job, approval, execution engine, Git, or workspace mutation
- [x] Future AI suggestion switch with deterministic validation still authoritative
- [x] Persisted, expiring Goal Proposals with explicit user acceptance (fulfilled by v0.8.3)
- [x] Typed proposal-to-application request translation without automatic execution (fulfilled by v0.8.3)

## Unreleased — Orion v1.0 Command Center Foundation

- [x] One default external personal organization with a versioned schema
- [x] Departments reference existing agents and support multi-department membership
- [x] Engineering, Marketing, Business, and Automation are immutable templates only
- [x] High-level jobs use validated statuses, priorities, progress, and approval state
- [x] Job creation remains inert and independent of providers, Codex, and execution
- [x] Append-only activity contains bounded safe summaries and identifiers
- [x] The deterministic JSON snapshot supports future interface consumers
- [x] Provider/routing and workspace status use existing read-only service adapters
- [x] `command-center` / `cc` commands cover status, operations, and JSON output
- [x] Read-only doctor detects malformed storage and invalid references
- [x] A generic lifecycle adapter preserves existing Team approval/workspace boundaries
- [x] Explicit `cc job launch` with a side-effect-free workflow and route dry-run
- [x] Durable, versioned Command Center-to-Team task/run links and idempotent sync
- [x] Workflow stages, active agents, approvals, next actions, failures, and reviews
      are visible in CLI, activity, snapshots, and doctor
- [x] Linked jobs cannot bypass authoritative Team, approval, or execution lifecycles
- [x] Runtime data remains beneath `~/.orion/command-center/`
- [ ] Explicit adoption/linking of independently created Project Tasks or Team runs
- [x] Local application API (Phase A: loopback-only, 23 endpoints, simple
      cursor/limit pagination; see `SERVER.md`)
- [ ] Durable event cursors for the local API
- [ ] Desktop Command Center GUI
- [x] Web Command Center stage 1 (login + read-only dashboard at `/`,
      served by the headless server; see `SERVER.md`)
- [ ] Web Command Center stage 2 (approvals and job/mission controls via
      the preview -> token -> confirm API flow)
- [x] Authenticated remote/mobile controls (Phase B: password + sessions +
      CSRF, Tailscale Serve; see `SERVER.md`) — scheduled automation remains
- [ ] Scheduled automation

## Unreleased — Image Center and Discord Image Generation

- [x] One registered provider-neutral ImageService remains independent from text AI routing
- [x] The first production OpenAI adapter reuses Vault and validates bounded image responses
- [x] Immutable artifacts and sanitized bounded history persist under `~/.orion/images/`
- [x] Generation never writes to a workspace; copies require exact Action approval and never overwrite
- [x] Discord reuses its existing gateway with separate opt-in users, cooldown, upload, and concurrency controls
- [x] Explicit image intents run off the Discord event loop and never expose local paths
- [x] CLI status, providers, generation, history, metadata, and approved save commands are documented
- [x] Documentation Reviewer inventory recognizes Image Center changes and focused documentation

## Unreleased — AI Team Documentation Reviewer

- [x] Documentation Review runs after Passed, Warnings, Failed, Unavailable, or Error validation
- [x] Deterministic classification records documentation requirement reasons and evidence
- [x] Applicable inventory covers command/help/config/changelog/architecture/safety documentation
- [x] The configured model receives only bounded sanitized documentation context and no tools
- [x] Passed, Warnings, Failed, Not Required, Unavailable, Error, and Not Run remain independent
- [x] `team docs <run-id>`, `team docs last`, and `team docs show <run-id>` preserve immutable history
- [x] Reviewer findings never edit, repair, accept, commit, or roll back work
- [x] Existing approval, validation, workspace, snapshot, rollback, and Vault boundaries remain intact

## Unreleased — AI Team Automatic Validation

- [x] Successful implementation automatically enters a separate Tester stage
- [x] Deterministic checks cover Python, JSON, YAML, TOML, Markdown, and file integrity
- [x] Targeted Python discovery avoids full-suite execution when focused tests suffice
- [x] Tester commands use isolated temporary state, no network, bounded output, and no Git
- [x] `team test <run-id>` and `team test last` preserve immutable attempt history
- [x] Validation Passed, Warnings, Failed, Unavailable, Error, and Not Run are distinct
- [x] Human Keep Changes or Roll Back remains the only final decision
- [x] Existing approval, workspace, snapshot, rollback, Vault, and run-artifact boundaries remain intact

## v0.7.0 — Conductor Role-Based AI Team Routing ✅

- [x] Five persistent assignments cover Architect, Engineering Reviewer,
      Implementation Engine, Tester, and Documentation Reviewer
- [x] `team roles` and role show/set/reset commands report assignment, availability,
      capability, fallback, and source
- [x] Planning assignments validate configured providers, available models, and enabled agents
- [x] Dynamic planning roles reuse Fast, Balanced, Coding, and Research routing fallbacks
- [x] Implementation and Tester validate the installed Orion execution adapter and fail closed
- [x] Requested and actual assignments, fallback, tokens, cost, and duration persist in artifacts
- [x] Role assignments remain in external user configuration and never include Vault secrets
- [x] Existing task documents and approval hashes remain backward compatible
- [x] The living User Guide covers setup, commands, real workflows, best practices, and safety
- [x] An evergreen Definition of Done requires synchronized code, tests, help, docs, and verification
- [x] The complete regression suite passes with 362 tests

## v0.6.1 — Gatekeeper Interactive Approval and Codex Compatibility ✅

- [x] Interactive `team plan` offers explicit Y/N/D approval without copied IDs
- [x] Manual planning, approval, and implementation commands remain available
- [x] Approvals remain immutable, single-use, plan-hash-bound, and workspace-bound
- [x] Codex CLI options are detected from a cached bounded help probe
- [x] Unsupported optional flags are omitted without weakening required protections
- [x] The exact approved Standard or Git workspace receives `workspace-write`
- [x] Native Windows execution explicitly uses the elevated Codex sandbox
- [x] Network, user configuration, extra writable roots, Git actions, and raw output remain unavailable
- [x] Structured implementation and test artifacts stop at Awaiting Review
- [x] The complete regression suite passes with 351 tests

## v0.6.0 — Courier Email and Windows Discovery ✅

- [x] Gmail uses Google OAuth with `gmail.readonly` only
- [x] Outlook / Microsoft 365 uses MSAL and Graph with `Mail.Read`
- [x] Calendar client configuration is reused without silently expanding Calendar tokens
- [x] Mail token caches are external, owner-only, and independently disconnectable
- [x] Connect Center and explicit status show provider, account, capability, unread count, health, and last check
- [x] Inbox, unread, search, read, thread, and local summaries share normalized models
- [x] Result counts and AI-facing context are bounded centrally
- [x] Raw HTML is not rendered; attachments are metadata-only and never downloaded
- [x] Home uses cached status and performs no mailbox network call during startup
- [x] First Contact supports Gmail, Microsoft, both, skip, rerun, and failure preservation
- [x] Legacy direct send is disabled until persisted one-use outbound approvals exist
- [x] One resolver covers Codex, Claude, and Gemini extensionless/`.cmd`/`.exe`/`.ps1` forms
- [x] `%APPDATA%\npm` and bounded `npm prefix -g` fallbacks recover npm-installed CLIs
- [x] Version probes and bridge execution safely support Windows wrappers without `shell=True`
- [x] Codex Desktop and ChatGPT Desktop are detected and reported independently
- [x] Status reports executable path, discovery source, PATH visibility, probe result, and safe diagnostics
- [x] The complete regression suite passes with 334 tests

## v0.5.9 — Standard and Git Workspace Execution ✅

- [x] Ordinary directories support Team approval, implementation, review, and rollback
- [x] Git repositories and active subdirectories are detected through one capability model
- [x] Approvals bind plan, workspace capability, engine, scope, and operation
- [x] The router passes one validated immutable execution context to Codex Bridge
- [x] Bounded baselines independently report created, modified, and deleted files
- [x] Text changes receive redacted unified diffs; binary changes receive metadata only
- [x] Snapshot limits and incomplete baselines fail before Codex or approval consumption
- [x] Rollback restores preimages only when no affected file changed again
- [x] Missing workspaces can be created after confirmation without automatic `git init`
- [x] Git-only commands reject Standard mode without blocking Team execution
- [x] The complete regression suite passes with 292 tests

## v0.5.8 — Provider-Neutral First Contact ✅

- [x] First Contact offers Ollama, OpenAI, Gemini, multiple providers, and skip
- [x] Cloud credentials are verified in memory before external Vault persistence
- [x] Failed and cancelled setup preserves working credentials and the active provider
- [x] Ollama reachability and installed models are discovered dynamically
- [x] Multiple-provider setup reuses Fast, Balanced, Coding, and Research routing
- [x] Forced reruns merge profile, workspace, services, provider, and routing settings
- [x] Completion reports providers, models, routing, services, and execution engines
- [x] ChatGPT Desktop is identified as a desktop app rather than a CLI execution engine
- [x] The obsolete First Light setup script delegates to the supported onboarding path
- [x] The complete regression suite passes with 273 tests

## v0.5.7.1 — Execution Engine Handoff ✅

- [x] `team implement` resolves its implementation engine exactly once
- [x] The validated engine and executable path are handed directly to Codex Bridge
- [x] Direct bridge callers must supply a validated immutable engine snapshot
- [x] Pass-then-fail duplicate-probe behavior is covered by regression tests
- [x] Immutable approvals, workspace binding, and single-use claims remain unchanged

## v0.5.7 — Codex Bridge Phase 1 ✅

- [x] Explicit approval binds an immutable AI Team plan SHA-256 and workspace
- [x] Each approval is external, immutable, explicit by ID, and single-use
- [x] Local `codex exec` is confined to the active Git workspace root
- [x] Network, web search, extra roots, MCP, apps, hooks, plugins, and sub-agents are disabled
- [x] Git metadata and all branch, commit, push, merge, tag, and PR actions remain blocked
- [x] Strict implementation and test results persist under `~/.orion/codex/`
- [x] Successful execution stops at `Awaiting Review`
- [x] CLI exposes `team approve`, `team implement`, and `team run`
- [x] `execution status` distinguishes desktop apps, runnable CLIs, and Python readiness
- [x] One shared resolver launches the exact Codex executable reported by discovery
- [x] Missing engines are explained before an immutable approval is consumed

## v0.5.6 — Task Manager Phase 1 ✅

- [x] Strict first-class tasks under workspace-local `.orion/tasks.json`
- [x] Explicit proposed, ready, terminal, and future workflow states
- [x] Approval and cancellation remain direct user decisions
- [x] Dependencies reject missing references, duplicates, self-reference, and cycles
- [x] AI Team plans link as artifacts without automatic execution
- [x] Append-only task events support later workflow and streaming consumers
- [x] CLI exposes create, list, show, approve, cancel, events, and link-plan commands
- [x] Workspace rebinding keeps project task stores isolated

## Next — Review Gate and Workflow Engine Phase 1

- [ ] Start only from an explicitly approved Task Manager task
- [ ] Link the project task, approved AI Team plan, and Codex run identities
- [ ] Move through bounded Architect → Engineer → Awaiting Review stages
- [ ] Record bridge transitions in the existing task event stream
- [ ] Add a read-only Reviewer that consumes the persisted run and workspace diff
- [ ] Require another explicit decision before any repair pass
- [ ] Keep commits, pushes, merges, tags, and pull requests disabled

## v0.5.5 — Agent Registry Phase 1 ✅

- [x] Strict YAML definitions under external user data at `~/.orion/agents/`
- [x] Provider, model, instructions, declared tools, limits, and permissions
- [x] List, show, guided create, enable, disable, and bounded test commands
- [x] Built-in Agent files are seeded once without overwriting user changes
- [x] AI Team roles resolve to assigned configurable agents
- [x] Phase 1 grants no tools and performs no file, shell, or Git actions
- [ ] Phase 2: explicitly approved read-only tool dispatch

## v0.5.5 — AI Team Phase 1 ✅

- [x] Architect role produces a structured implementation plan
- [x] Engineer role reviews the Architect artifact and consolidates the final plan
- [x] Team tasks persist outside the application under `~/.orion/team/tasks/`
- [x] CLI exposes `team`, `team roles`, `team plan`, and `team status`
- [x] Token estimates and configurable cost estimates are displayed
- [x] Planning stops at `Awaiting Approval` with no implementation or PR actions
- [x] Phase 2: approval-bound `team implement <task-id> <approval-id>` with structured artifacts
- [ ] Phase 3: read-only reviewer and explicit repair approval

## v0.3.6.1 — Constellation ✅

- Multi-provider calendar support
