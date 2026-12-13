# Unreleased

- Added Phase C stage 1 web Command Center: the headless server serves a
  static login page and read-only dashboard at `/` (vanilla HTML/CSS/JS, no
  build step). The page holds no state; login, session, and CSRF reuse the
  Phase B auth, and dashboard data comes only from the authenticated
  snapshot API. Served with a restrictive CSP and no-store caching.
  Approval and job controls are stage 2. — Mission Coordinator, Mission Engine, Event Bus, Goal Engine, Command Center, Agent System, Image Center, Automatic Validation, and Documentation Review

- Added Orion v0.8.7 Mission Coordinator Phase 2 using the existing typed
  `team.implement`, `team.validate`, and `team.documentation_review` application
  boundaries after the Phase 1 `team.approve` operation.
- Added bounded read-only Team coordination inspection and exact lifecycle bindings
  for persisted plan hashes, approvals, runs, validation attempts, documentation
  attempts, statuses, and completion timestamps.
- Added persisted Team implementation started/completed/failed, validation-completed,
  and documentation-review-completed events plus strict final-review
  completed/blocked projection contracts.
- Extended deterministic Mission state through implementation, validation,
  Documentation Review, failed/blocked states, final review, and reviewed completion,
  with strict correlation and legal event-order checks.
- Prevented coordinated implementation and validation from cascading into automatic
  follow-ups: one explicit confirmation still invokes at most one typed mutation,
  reconciles authoritative state once, and stops.
- Extended stale-token, duplicate, uncertain-dispatch, restart, authoritative
  mismatch, failure/blocked, unsupported-state, read-only, and exactly-one-operation
  safety coverage. Final-review completion remains observation-only because AI Team
  exposes no typed final-decision command.

- Added Orion v0.8.6 Mission Coordinator with frozen JSON-safe previews, exact
  canonical advance tokens, deterministic blocked/eligible rules, and preview-only
  `mission next` plus CLI-confirmed `mission advance` commands.
- Added an explicit allowlist supporting only
  `team.approve -> TeamApprovalRequest -> AiTeamApplicationHandler.approve`, with no
  reflection, CLI invocation, approval fabrication, or automatic continuation.
- Added bounded external coordination audit records, per-Mission cross-process locks,
  pre-dispatch reservations, duplicate protection, restart-safe state verification,
  and fail-closed uncertain-dispatch replay handling.
- Added successful `team.plan.approved` observation after the existing plan-hash-bound
  approval transition and deterministic Mission projection to
  `approved / implementation` at 35%; approval failure emits no success event.
- Preserved the one-confirmation/one-operation/reconcile/stop boundary and blocked
  implementation, final review, unsupported stages, retries, workers, providers,
  agents, Git, subprocesses, workspace mutation, server, GUI, REST, and autonomy.

- Added Orion v0.8.5 Mission Engine Phase 1 with immutable schema-versioned Mission,
  identity-link, event-reference, projection, and validation models permanently bound
  to one accepted or consumed Goal Proposal version.
- Added strict external `~/.orion/missions/` JSON persistence with atomic replacement,
  owner-restricted permissions where supported, cross-process locking, duplicate
  protection, bounded records, malformed/future-schema failure, and repository and
  symlink rejection.
- Added deterministic replay of existing Goal Proposal and Team-plan events using
  strict Goal, Proposal, version, subject, and causation correlation; fixed progress
  stops at 30% because no implementation or completion event is currently available.
- Added restart-safe explicit reconciliation, read-only validation and newest-first
  history, structured application results, and thin
  `mission create/show/list/history/validate/reconcile` CLI delegation.
- Kept the Mission boundary observation-only: no automatic progression, subscribers,
  Mission events, capability execution, approval consumption, Team/Command Center
  mutations, agent/job/provider launch, Git, subprocess, or workspace changes.

- Separated stable capability IDs from human-facing CLI next actions. AI Team task,
  approval, implementation, validation, documentation, rollback, and Goal Proposal
  results now suggest only syntax accepted by the existing CLI while preserving
  semantic action metadata. Final Plan rendering also removes duplicated generated
  step markers, and provider routing output labels the requested assignment and
  selected route separately without changing routing behavior.
- Added Orion v0.8.4 Event Bus with frozen, defensively copied, schema-versioned
  `OrionEvent` records, stable lowercase event types, UTC IDs/timestamps, severity,
  correlation, causation, subject IDs, and strict bounded JSON payload validation.
- Added synchronous persist-before-deliver subscription semantics, stable subscriber
  identities, failure isolation, recursion prevention, deterministic delivery
  snapshots, and bounded observation-only replay.
- Added external append-only UTC daily JSONL storage under `~/.orion/events/` with
  canonical UTF-8 lines, cross-process append locks, `fsync`, permissions, symlink
  guards, partial-final-line recovery, malformed-record warnings, filtering, and
  bounded newest-first history.
- Added `goal.plan.created`, Goal Proposal lifecycle, and `team.plan.created`
  publication at authoritative application transitions. Proposal-to-Team correlation
  and causation propagate without weakening Team approval.
- Added read-only `events status/list/show/correlation/subject/types/subscribers`
  commands, diagnostic logging, structured results, configuration, focused safety
  coverage, and no arbitrary event publishing or automatic reactions.

- Added Orion v0.8.3 Goal Proposals as immutable, versioned, expiring review records
  stored in strict JSON under external `~/.orion/goals/proposals/`.
- Added random proposal IDs, canonical SHA-256 plan hashes, full-registry and
  proposal-scoped capability fingerprints, fixed bounded expiry, and fail-closed
  explicit supersession.
- Added pending, accepted, consumed, failed, rejected, expired, invalid, and
  superseded lifecycle states with expected-state, hash-bound, single-use acceptance
  and no retry or automatic continuation.
- Added an explicit translation allowlist supporting only
  `team.plan -> TeamPlanRequest -> AiTeamApplicationHandler.plan`; no arbitrary
  imports, reflection, callables, CLI dispatch, Command Center job creation, or later
  proposal steps are permitted.
- Added `goal proposal create`, `show`, `list`, `validate`, `accept`, and `reject`
  commands. Acceptance renders and validates the exact proposal before Y/N/D
  confirmation, dispatches at most one operation, and preserves the separate AI Team
  implementation approval.
- Added external path/configuration, atomic persistence, integrity, expiry,
  capability drift, workspace/department, rejection, supersession, typed dispatch,
  CLI, and no-execution safety coverage.
- Added Orion v0.8.2 Goal Engine with immutable JSON-safe requests, context, plans,
  capability steps, explanations, and informational execution previews.
- Added authoritative deterministic classification across Engineering, Marketing,
  Documentation, Research, Automation, Security, Operations, Planning, Release, and
  Personal Productivity goals.
- Added read-only explicit/active/bound/project workspace resolution and existing
  Command Center department ownership without creating or changing either.
- Added semantic discovery of only current Capability Registry definitions, including
  schema, permission, mutation, and approval metadata; missing capabilities fail
  safely instead of producing synthetic steps.
- Added `goal plan`, `goal explain`, `goal preview`, `goal capabilities`,
  `goal classify`, and `goal validate` through a thin CLI adapter and one router
  dispatch branch.
- Kept all Goal Engine output planning-only: it cannot invoke providers, application
  handlers, agents, jobs, approvals, execution engines, Git, repository writes, or
  workspace changes. The future AI planning switch currently defers to deterministic
  validation.

- Extracted AI Team parsing and lifecycle coordination from the core router into a
  thin CLI adapter and a reusable typed application handler returning immutable,
  JSON-safe `ApplicationResult` values.
- Added real stable capabilities for Team list/show, plan, approve, implement,
  validation, documentation review, rollback, and Command Center synchronization;
  intentionally omitted unsupported Team cancel, accept/review, and completion IDs.
- Added semantic task/run state, immutable approval and plan-hash metadata, bounded
  review outcomes, risks, changed files, tests, timestamps, and lifecycle-aware next
  actions without changing persisted Team or Codex schemas.
- Kept Y/N/D approval, agent selection, and rollback confirmation at the CLI boundary;
  preserved single-use approvals, workspace confinement, execution-engine checks,
  read-only validation/documentation controls, and rollback protections.
- Made Command Center planning reuse the Team application request boundary in the
  complete runtime, with a compatibility fallback for isolated service construction
  and one shared non-recursive reconciliation helper.

- Added a provider-neutral internal application layer with immutable JSON-safe
  `ApplicationResult` values and a deterministic capability registry. The initial
  catalog covers the Command Center job family and a representative set of existing
  agent, team, workspace, image, email, calendar, and application operations.
- Moved Command Center request parsing and service coordination into
  `orion/application/commands/`; retained `orion/command_center/cli.py` as a small
  backward-compatible renderer adapter for both `cc` and `command-center`.
- Added a dependency-free CLI result renderer with consistent messages, warnings,
  errors, structured details, and next actions.
- Replaced dotted `tests.*` validation imports with allowlisted path-based unittest
  discovery. This avoids collisions with unrelated installed `tests` packages on
  Linux and strengthens the child runner to reject discovery outside workspace tests.
- Normalized Windows, POSIX, and UNC path checks before validation access, with
  regression coverage for absolute paths and symlink traversal while retaining vault,
  network, Git, nested-process, and read-only workspace protections.
- Stopped tracking repository-local Orion runtime records, IDE state, and the legacy
  personal profile while preserving local copies. Expanded ignore rules and added a
  sanitized `tests/fixtures/` boundary.
- Documented the application core, runtime-data separation, validation finding, and
  remaining work before any REST, GUI, voice, mobile, or always-on server interface.

- Added the Orion v1.0 Command Center application layer with one default personal
  organization, departments, multi-department agent membership, high-level jobs,
  validated lifecycle transitions, progress, approval state, and safe summaries.
- Added immutable Engineering, Marketing, Business, and Automation department
  templates with recommended roles; applying a template never creates agents.
- Reused the production Agent System by ID, including permanent/workspace and
  enabled/disabled state, without copying or deleting agent definitions.
- Added atomic versioned YAML storage and append-only JSONL activity under
  `~/.orion/command-center/`, with schema validation, secret-shaped metadata
  rejection, symlink protection, bounded reads, and no destructive recovery.
- Added a deterministic JSON-safe snapshot for future interfaces with department
  grouping, job classifications, provider/routing and workspace summaries, and
  missing/disabled-reference warnings.
- Added `command-center` and `cc` status, snapshot, department, template, job,
  activity, and read-only doctor commands with interactive and noninteractive
  creation.
- Added a provider- and engine-neutral job lifecycle adapter for existing AI Team and
  future runners. It cannot execute jobs, grant permissions, create approvals, or
  bypass the existing workspace and immutable approval services.
- Added explicit `cc job launch`, including a strictly read-only `--dry-run`, durable
  versioned Command Center-to-Team links, validated workflow/role resolution, and
  provider-catalog-free route previews.
- Added idempotent `cc job sync` and runtime lifecycle hooks for planning,
  architecture, immutable approval, implementation, automatic validation,
  documentation review, Awaiting Review, completion, denial, failure, and rollback.
- Added safe linked-job cancellation rules, human final-completion control,
  workflow-aware list/show/status/snapshot output, lifecycle activity events, and
  read-only integration diagnostics for stale or broken references.
- Fixed task-scoped run synchronization so unrelated legacy or malformed historical
  runs cannot abort a planning-only Command Center job. Matching unresolved run
  references now produce one provider-neutral warning and are superseded safely when
  a valid implementation run appears.
- Added architecture, README, roadmap, User Guide, help, completion, storage,
  lifecycle, snapshot, CLI, doctor, integration, and regression coverage.

- Added the first production reusable Agent System with versioned YAML definitions,
  job/specialty/personality instructions, provider/model/routing preferences,
  capabilities, structured permission policies, timestamps, and enabled state.
- Added permanent agents under `~/.orion/agents/` and isolated workspace agents under
  `<workspace>/.orion/agents/`, with atomic writes, safe promotion/copy/delete,
  name/ID resolution, conflict detection, unknown-field tolerance, legacy migration,
  path traversal protection, and symlink escape rejection.
- Added ten application-owned copyable templates and guided plus noninteractive
  `agent` list/show/templates/create/edit/delete/enable/disable/validate/promote/copy
  commands.
- Extended AI Team with explicit ordered `--agents` selection, interactive selection,
  workspace-local team drafts, sequential structured handoffs, sanitized effective
  definition snapshots, and actual provider/model/fallback recording.
- Reused `ProviderManager`, `AIRoutingService`, `AIProviderFactory`, Team task storage,
  Vault, workspace safety, and approval/execution workflows. Agent permissions grant
  eligibility only and cannot bypass approvals or run tools during planning.
- Added Agent System architecture, schema, storage, command, workflow, routing,
  permissions, safety, troubleshooting, compatibility, CLI, persistence, prompt, and
  manifest coverage.

- Added one provider-neutral Image Center service and registry, independently
  selectable from Orion's text AI provider, with an initial OpenAI GPT Image adapter.
- Added strict image request/result/artifact schemas, bounded content validation,
  sanitized provider failures, SHA-256 integrity, and update-safe storage beneath
  `~/.orion/images/` without persisting keys, raw provider responses, temporary URLs,
  base64 payloads, or unbounded prompts.
- Added `image`, `image providers`, `image provider use`, `image generate`,
  `image history`, `image show`, and approval-gated `image save` commands.
- Kept generation outside the active workspace; image copies require an explicit
  Action approval, remain path-confined and hash-verified, and never overwrite files.
- Added opt-in Discord image intent routing through the existing restricted bot with
  a separate allowed-user list, cooldowns, prompt/upload limits, concurrency bounds,
  off-event-loop generation, and no local-path disclosure.
- Added Image Center architecture, configuration, command, safety, Discord, provider,
  troubleshooting, User Guide, and Documentation Reviewer coverage.

- Activated the configured Documentation Reviewer as an automatic read-only stage
  after every Automatic Tester outcome and before human review.
- Added deterministic documentation-requirement classification, applicable-document
  inventory, command/help/configuration/changelog coverage, and reusable Markdown
  structure/local-link checks before one bounded planning-model assessment.
- Added `team docs <run-id>`, `team docs last`, and `team docs show <run-id>` without
  rerunning implementation, validation, or consuming another approval.
- Persisted strict, redacted, immutable documentation attempts and bounded logs beside
  each Codex run, with requested/resolved model, fallback, usage, cost, findings, and
  independent Passed, Warnings, Failed, Not Required, Unavailable, Error, or Not Run
  status.
- Extended `team run` with separate Implementation, Automatic Validation,
  Documentation Review, and overall Awaiting Review sections.
- Kept review prompts bounded to sanitized plans, summaries, file metadata, validation
  summaries, command/config changes, project rules, and applicable documentation;
  source bodies, raw diffs, credentials, Vault/OAuth data, environment variables, and
  unrelated workspaces remain excluded.
- Documentation Review never edits or repairs files, invokes Codex/Tester commands,
  alters approvals, performs Git actions, accepts work, or rolls changes back.
- Added Image Center, lifecycle, classification, routing, artifact, command, safety,
  backward-compatibility, and real CLI scenario coverage; 447 tests pass with one
  platform-dependent Windows symlink test skipped.

- Added a real bounded Tester stage after successful AI Team implementation and before
  human review, while keeping implementation success and validation success separate.
- Added deterministic validation planning for Python compile/tests, JSON, YAML, TOML,
  Markdown structure/local links, expected file state, snapshot integrity, and
  protected `.git`/`.codex`/`.agents` metadata.
- Added `team test <run-id>` and `team test last` without rerunning implementation or
  consuming another immutable approval.
- Persisted strict, redacted, immutable validation attempts and bounded logs under each
  external Codex run directory; repeated attempts retain audit history.
- Added Passed, Warnings, Failed, Unavailable, Error, and Not Run review reporting.
- Kept Tester commands read-only toward implementation files, isolated temporary data,
  network-disabled, command/output bounded, and free of Git or nested command access.
- Preserved exact workspace binding, one-use approvals, snapshot/rollback behavior,
  Vault isolation, and the human Keep Changes or Roll Back decision.

# v0.7.0 — Conductor

- Added persistent AI Team assignments for Architect, Engineering Reviewer,
  Implementation Engine, Tester, and Documentation Reviewer.
- Added `team roles` and `team role show`, `set`, and `reset` commands with provider,
  model, engine, capability, availability, fallback, and assignment-source reporting.
- Reused provider discovery, model validation, agent enablement, AI routing profiles,
  execution-engine detection, and external user configuration for role routing.
- Added fail-closed implementation/tester engine validation and clearly reported
  planning-model fallback through Orion's existing routing policy.
- Added immutable role-assignment snapshots and per-artifact actual assignment,
  fallback, token, cost, and duration metadata without persisting credentials.
- Updated AI Team, architecture, configuration, command, and user-guide documentation.
- Expanded the living User Guide with current First Contact, Gmail and Microsoft Mail
  setup, Calendar, Discord, Network Watch, Task Manager, Agent Registry, execution,
  update, safety, troubleshooting, and command-reference guidance.
- Added a five-minute Quick Start, representative real-world workflows, best practices,
  an explicit documentation baseline, and an evergreen Definition of Done.
- Added role-routing, persistence, validation, fallback, security, artifact, command,
  and completion coverage; 362 tests pass.

# v0.6.1 — Gatekeeper

- Added cached `codex exec --help` capability detection so command construction follows the resolved CLI's supported options instead of a hardcoded version.
- Kept sandbox, configuration isolation, workspace binding, and structured-output flags fail-closed while treating the duplicate Codex approval flag as optional.
- Added sanitized process diagnostics to `run.json` without persisting raw stdout or stderr.
- Categorized rejected CLI arguments and recorded validated unsupported option names without workspace changes.
- Repaired common UTF-8 mojibake before approval, result, and run persistence.
- Restored Codex `workspace-write` access to the exact immutable approved workspace by removing the empty writable-roots override without granting any parent or unrelated directory.
- Added fail-closed approval, execution-context, active-workspace, subprocess, and `--cd` identity checks while preserving network and temporary-directory restrictions.
- Fixed noninteractive Codex 0.144.5 runs being declined by the child approval policy by supplying strict `approval_policy="never"` only after Orion validates its immutable one-use approval; `workspace-write` remains enforced.
- Added strict `sandbox_mode="workspace-write"` compatibility alongside the required CLI sandbox flag and directed Codex to distinguish command-policy declines from actual filesystem write failures.
- Restored native Windows file edits under isolated Codex configuration by explicitly selecting the preferred elevated Windows sandbox and validating the strict config before approval consumption.
- Added interactive Y/N/D approval after `team plan`, with detailed boundary review, immediate bounded execution on explicit approval, and safe empty-input and Ctrl+C cancellation.
- Preserved `team plan --manual`, `team approve`, and `team implement` for noninteractive callers, scripting, and recovery.
- Added Codex CLI compatibility, interactive approval, workspace-bound sandbox, diagnostics, failure-isolation, caching, and encoding coverage; 351 tests pass.

# v0.6.0 — Courier

- Added one provider-neutral `EmailService` with Gmail and Microsoft Graph adapters.
- Added normalized accounts, folders, summaries, full messages, threads, attachment metadata, outbound requests, and connection status models without provider tokens.
- Reused shared Google installed-app OAuth and Microsoft MSAL helpers across Calendar and Email with external owner-only token caches.
- Added read-only connect, disconnect, status, account, inbox, unread, search, read, thread, summarize, and provider-selection commands.
- Added bounded local email question handling, safe HTML-to-text conversion, metadata-only attachments, pagination limits, and sanitized provider failures.
- Added Gmail and Outlook / Microsoft 365 status to Connect Center, Email to Home, and non-destructive multi-provider Email setup to First Contact.
- Removed the legacy direct Gmail send path; write actions now stop pending Phase B immutable, one-use payload approvals.
- Added reusable Windows CLI discovery for Codex, Claude, and Gemini extensionless, `.cmd`, `.exe`, and `.ps1` wrappers.
- Added `%APPDATA%\npm` and bounded `npm prefix -g` fallbacks, safe wrapper probes, exact executable handoff, and execution diagnostics.
- Separated Codex Desktop (`OpenAI.Codex`) from ChatGPT Desktop Store/application detection without treating either as a CLI engine.
- Added OAuth, Gmail, Microsoft Graph, provider-selection, security, Connect, routing, Home, onboarding, Windows resolver, Appx, and bridge-handoff coverage; 334 tests pass.

# v0.5.9 — Canvas

- Added Standard and Git workspace capability modes without requiring or initializing Git.
- Bound immutable Team approvals to workspace capabilities, Codex, active-workspace scope, and implementation intent.
- Passed the router's validated engine and workspace capability through one immutable execution context.
- Added bounded external workspace baselines, actual created/modified/deleted detection, redacted unified diffs, and binary metadata review.
- Added conflict-safe `team rollback` using saved preimages without Git reset, checkout, staging, or commits.
- Allowed active repository subdirectories while retaining Git root, branch, and commit metadata.
- Added confirmed missing-directory creation and capability-aware Git-only command errors.
- Added Standard/Git execution, snapshot, diff, rollback, limits, security, and workspace UX coverage; 292 tests pass.

# v0.5.8 — Prism

- Replaced Ollama-only onboarding with Ollama, OpenAI, Gemini, multiple-provider, and skip choices.
- Reused ConfigManager, ProviderManager, Orion Vault, AI routing profiles, and Execution Engine discovery during setup.
- Added verify-before-commit cloud credentials so failed setup preserves working Vault entries and the active provider.
- Made forced reruns merge existing profile, workspace, provider, credential, and service settings instead of replacing them.
- Added dynamic Ollama model discovery, provider/model selection, routing selection, and execution-engine summaries.
- Replaced the obsolete First Light `setup_orion.py` scaffolder with a compatibility launcher for official First Contact.
- Added onboarding, cancellation, rerun, credential-isolation, external-Vault-path, provider-failure, command-reuse, and execution-summary coverage; 273 tests pass.

# v0.5.7.1 — Forge

- Fixed `team implement` performing a second execution-engine probe after its successful router preflight.
- Passed the router's validated engine snapshot and exact executable path directly into Codex Bridge.
- Preserved one safe pre-claim probe for direct bridge callers and all immutable approval safeguards.
- Added pass-then-fail probe regression coverage; 256 tests pass.

# v0.5.7 — Forge

- Added immutable SHA-256 approvals bound to exact persisted AI Team plans and active workspaces.
- Added single-use `team approve`, `team implement`, and `team run` execution commands.
- Added bounded local `codex exec` integration with strict workspace-write, network, tool, and Git safeguards.
- Added structured implementation, changed-file, test, risk, remaining-work, and review-note results.
- Persisted approvals, run state, JSONL events, schemas, and results under external `~/.orion/codex/` data.
- Added tamper, replay, workspace escape, protected metadata, subprocess, schema, corruption, CLI, and persistence coverage.
- Added `execution status` discovery for Codex CLI, ChatGPT Desktop, Claude Code, Gemini CLI, and Python.
- Distinguished desktop installation, PATH aliases, runnable CLIs, and Orion implementation-adapter support.
- Changed unavailable-engine failures to show detected capabilities instead of exposing a missing Codex dependency.
- Moved engine preflight before approval claiming so unavailable CLIs do not consume immutable approvals.
- Added one shared platform-aware Codex resolver and changed the bridge to launch the exact discovered executable path.
- Added Windows `.cmd`/`.exe`, non-Windows, discovery-to-launch, rendering, preflight, and approval-preservation coverage; 255 tests pass.

# v0.5.6 — Ledger

- Promoted project-local `.orion/tasks.json` into a strict first-class task store.
- Added proposed, ready, progress, blocked, completed, failed, and cancelled task states with explicit approval validation.
- Added append-only `.orion/task-events.jsonl` progress events for future workflow and streaming consumers.
- Added `task create`, `task list`, `task show`, `task approve`, `task cancel`, `task events`, and `task link-plan` commands.
- Added dependency, cycle, artifact, timestamp, transition, event-identity, and workspace-isolation validation.
- Linked reviewed AI Team plans as task artifacts without starting planning or implementation automatically.
- Added Task Manager persistence, lifecycle, corruption, CLI, and safety coverage; 229 tests pass.

# v0.5.5 — Council

- Added strict YAML-defined agents with provider, model, instructions, tools, limits, permissions, and enabled state.
- Added `agent list`, `agent show`, `agent create`, `agent enable`, `agent disable`, and bounded `agent test` commands.
- Persisted custom and built-in agent definitions outside the application under `~/.orion/agents/` without overwriting user edits.
- Separated AI Team workflow roles from assigned agents while preserving legacy role provider/model choices during first-time migration.
- Kept all declared tools and permissions inert during Phase 1 agent tests and team plans.

- Added bounded Architect and Engineer Review planning through `team plan "<goal>"`.
- Added strict JSON role outputs and structured artifact handoff between roles; unknown fields are rejected.
- Added consolidated final plans that stop at `Awaiting Approval` without modifying code.
- Added `team`, `team roles`, and `team status <task-id>` commands with completion and help.
- Persisted team tasks outside the application under `~/.orion/team/tasks/`.
- Added estimated token usage and configurable per-provider cost reporting.
- Added strict validation for persisted task identity, status, timestamps, messages, usage, and nested artifacts.
- Added bounded orchestration, persistence, schema, CLI, and safety coverage; 219 tests pass.

# v0.5.4.1 — Sentinel

- Moved the live Orion vault into persistent external user data under `~/.orion/`.
- Added automatic Discord bot token and access-setting recovery from application update backups.
- Preserved compatibility with legacy vault locations and explicit absolute configuration paths.
- Ensured recovery fills only missing secrets and never overwrites a current Discord token.
- Ensured existing local Discord settings remain authoritative over backup values.
- Added update-persistence and non-overwrite regression coverage; 195 tests pass.

# v0.5.4 — Sentinel

- Added persistent provider/model request, success, failure, and latency telemetry.
- Added `ai stats` and `ai health` reporting.
- Added `ai stats clear` for resetting adaptive-routing history.
- Added health-aware routing that demotes providers only after a minimum sample count.
- Scoped health decisions to the currently configured model and bounded history to 100 outcomes per provider/model pair.
- Added benchmark results to the same provider-neutral performance history.
- Sanitized persisted errors to categories so provider details, prompts, and responses are never stored.
- Stored performance data outside the installation under `~/.orion/cache/`.
- Added adaptive-routing, migration, privacy, and bounded-history coverage; 190 tests pass.

# v0.5.3 — Watchtower

- Added the Network Watch plugin for one-time router and Internet checks.
- Added background outage, packet-loss, and latency monitoring.
- Added local-versus-ISP failure diagnosis and JSON Lines event logs.
- Added `network status`, `network watch`, `network report`, `network stop`, and `network config`.
- Kept monitoring logs in external user data under `~/.orion/logs/network/`.
- Added command completion and automated plugin coverage; 181 tests pass.

# v0.5.2 — Navigator

- Added the AI Routing Engine with Fast, Balanced, Coding, and Research profiles.
- Added transparent per-request provider selection across Ollama, OpenAI, and Gemini.
- Added automatic fallback when a provider times out or fails.
- Added `ai route status`, `ai route on`, `ai route off`, and `ai route explain last`.
- Made Ollama request timeout configurable and set the default local model to `qwen3.5:9b`.
- Added routing decision history for explainability.
- Added automated routing and fallback coverage.

# Changelog

## v0.5.1 — Lifeline

- Replaced Git-pull self-updates with package-based application updates.
- Added external application backups and automatic restoration on failure.
- Added `update rollback`.
- Preserved `~/.orion`, `.git`, and local virtual environments during updates.
- Kept Git operations available for development workspaces only.

## 0.4.7 — Relay: Git & Update Foundation

- Added safe Git status, log, and diff commands.
- Added approval-gated pull and push operations.
- Added update checks and fast-forward-only self-updates.
- Added runtime/config backups and dirty-tree protection.
- Added active-workspace Git rebinding and dedicated installation update context.
- Added Git/update regression coverage; 158 tests pass.

## 0.4.6 — Polaris: OpenAI Connection

- Added the guided `ai connect openai` command with hidden API-key entry and Vault-backed storage.
- Added `ai test openai` to verify authentication through the Models endpoint without generating a model response.
- Added `ai disconnect openai` with safe fallback to Ollama.
- Added simple aliases (`ai configure openai`, `ai enable openai`, and `openai connect`).
- Added CLI completion, help text, and OpenAI connection regression coverage.
- Continued using the OpenAI Responses API for Orion conversations.

# Changelog

## 0.4.3 — Signal: Two-Way Discord Interface

- Added a real Discord bot interface for direct messages and `@Orion` mentions.
- Routed Discord conversations through the same Orion Brain, identity, provider, and project context used by the CLI.
- Added an explicit approved-user allowlist; unauthorized Discord accounts cannot invoke Orion.
- Added `connect add discord bot` and `discord bot status`.
- Added `--discord` startup mode and the `discord.py` runtime dependency.
- Preserved Discord webhooks for approval-gated outbound notifications.
- Added Discord interface regression coverage; 139 tests pass.


## 0.4.2.1 — Connect: Discord Webhook Compatibility

- Added an explicit Orion User-Agent to Discord webhook verification and posting requests.
- Improved errors for revoked, invalid, or rejected Discord webhook URLs.
- Added regression coverage for Discord HTTP request headers.

# Orion v0.4.2 — Connect

- Added the unified Orion Connect Center.
- Added Gmail OAuth connection, inbox, unread count, search, message preview, and approval-gated sending.
- Added secure Discord webhook configuration through Orion Vault and approval-gated posting.
- Added Connect status, health checks, command completion, and a Home briefing card.
- Added Connect service regression coverage.

# Orion Changelog

## 0.4.1 — Polaris Vault

- Added the centralized Orion Vault subsystem.
- Added `vault`, `vault add`, `vault remove`, and `vault health` commands.
- Added secure local storage at `.orion/vault.yaml` with environment-variable precedence.
- Added automatic migration from the legacy `.orion/secrets.yaml` store.
- Added provider verification and compatible-model discovery during onboarding.
- Added safe fallback to Ollama when an active cloud provider credential is removed.
- Added Vault regression coverage; 131 tests pass.

# Changelog

## 0.3.9 — True North

- Preload newly selected Ollama models before returning control to the prompt.
- Automatically rebuild missing or stale workspace knowledge indexes before AI context is assembled.
- Reject copied project metadata whose stored workspace does not match the active workspace.
- Expand `project status` with live files, Python files, classes, functions, tests, TODOs, and index freshness.

## [0.3.8.1] - 2026-07-15

### Changed
- Ollama model switches now ask whether the selected model should become Orion's startup default.
- Session-only model changes no longer overwrite `config/default.yaml`.
- `ai status` now shows current, default, and session-override model state.

## 0.3.7 — AI Control Center

- Added provider-neutral AI Control Center service.
- Added rich Ollama model metadata and capability labels.
- Added natural-language model switching and recommendations.
- Added persistent AI profiles and safe opt-in model benchmarking.
- Full regression suite: 115 tests passing.


## 0.3.6.5 — Constellation: Model Selector

- Added an interactive Ollama model scanner and numbered selector.
- Model changes persist and take effect immediately without restart.
- Added aliases, help/completion support, and regression coverage.
## [0.3.6.4] - 2026-07-15

### Fixed
- Reused fresh weather results for five minutes instead of immediately calling Open-Meteo again.
- Added cached-report fallback when a temporary weather refresh returns an HTTP 503 or other service error.
- Added regression coverage for duplicate requests and temporary weather outages.

# Changelog

## [0.3.6.2] - Constellation Polish

- Added CLI commands to enable and disable calendar providers.
- Added guided configuration for Google credential paths and Microsoft client IDs.
- Persisted provider changes through `ConfigManager.set()` and `ConfigManager.save()`.
- Kept disabled built-in providers registered for runtime activation.
- Added Calendar provider-management completion entries and regression tests.

## [0.3.6.3] - 2026-07-15

### Added
- Guided "First Contact" onboarding for clean installations.
- Safe forced rerun through `python -m orion.main --first-contact`.
- Atomic config/profile generation and automatic pre-onboarding backups.
- Five onboarding regression tests; full suite now contains 106 passing tests.

## [0.3.8] - 2026-07-15
### Added
- Orion Home startup command center and `home` refresh command.
- Expanded AI Control Center capability and model-detail panel.

### Fixed
- Prevented stale knowledge-index summaries from a different workspace from entering AI context.

## 0.4.0 — Polaris

- Added Orion's provider-federation foundation.
- Added functional OpenAI Responses API provider.
- Added functional Google Gemini generateContent provider.
- Added provider discovery, configuration, activation, and model-list commands.
- Added a separate local secret store with environment-variable precedence.
- Preserved Ollama as the default provider and retained all existing model controls.
- Added provider federation regression tests.

## [0.4.3.1] - 2026-07-15

### Added
- Restricted the two-way Discord interface to explicitly allowed channel IDs.
- Added optional Discord role requirements for server messages.
- Added `connect enable discord bot` and `connect disable discord bot` commands.
- Enabled automatic Discord gateway startup when the interface is configured and enabled.
- Expanded Discord bot status with user, channel, role, enabled, and running state.

## v0.4.3.2 — Signal: Shared Brain Routing
- Routed Discord and CLI requests through shared Orion services before AI fallback.
- Added graceful optional dependency installation for `discord.py`.

## 0.4.3.6 - Signal Access Fix
- Fixed Discord channel-wide access so approved channel members can converse without being configured as owners.
- Kept DMs and sensitive computer/account actions owner-only.
- Separated owner IDs from general channel access policy.
- Switched mention detection to Discord's native mention handling.
- Added detailed gateway diagnostics and ignore reasons.
- Normalized `@Orion ask ...` requests before shared service routing.
- Added regression coverage for channel members, owner boundaries, and sensitive requests.

## 0.4.5 — Horizon

- Expanded Home Center with Tasks, Active Project, Recent Activity, and System Diagnostics cards.
- Reused project context, action history, service registry, plugin manager, and knowledge index as canonical data sources.
- Isolated individual Home card failures so a damaged project file cannot prevent Orion startup.
- Added Home Center coverage; 152 automated tests pass.

## 0.4.4 — Horizon

- Added the first-class Home Center service and reusable snapshot contract.
- Decoupled Home rendering from core service internals for future GUI and mobile interfaces.
- Added Home Center tests; full suite passes 150 tests.

## v0.5.0 — Foundation

- Separated mutable user data from the Git installation.
- Added centralized `OrionPaths` path management.
- Moved configuration, profile, Vault, OAuth tokens, and update backups under `~/.orion`.
- Added automatic migration from the previous local configuration and repository profile locations.
- Updated self-update backups to preserve the external user-data directory without dirtying Git.
