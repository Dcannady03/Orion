# Orion

Orion is a local-first personal intelligence operating system. It combines AI,
memory, project knowledge, missions, observability, plugins, discovery, and
approval-based actions behind a cohesive command-line companion.

## Current release

**v0.8.0 — Conductor**

Conductor releases the accumulated Mission milestones — Goal Engine, Goal
Proposals, Event Bus, Mission Engine Phase 1, and Mission Coordinator Phases 1,
2, and 3 — as one minor release. The 0.8.2–0.8.7 labels remain internal
milestone names for that work. Conductor's persistent role-based routing for
Architect, Engineering Reviewer, Implementation Engine, Tester, and
Documentation Reviewer remains intact: planning models and execution engines
are independently configurable, validated before use, and reported with their
actual assignment, fallback, usage, cost, and duration metadata.

AI Team assignments live in update-safe external user configuration. Dynamic
planning roles reuse Orion's provider routing policy, implementation remains
fail-closed when its engine is unavailable, and Gatekeeper's immutable approval,
workspace sandbox, Awaiting Review, and rollback boundaries remain unchanged.

The v0.8.2 Goal Engine accepts high-level outcomes, classifies them with
authoritative deterministic rules, resolves read-only workspace and department
context, discovers real registry capabilities, predicts approval boundaries, and
returns an immutable execution preview. It does not call Team, Command Center,
providers, agents, approvals, execution engines, Git, or repository writes. See
[Goal Engine](docs/GOAL_ENGINE.md).

The v0.8.3 Goal Proposals milestone persists exact Goal Plans as versioned,
expiring, SHA-256-protected review records under external Orion user data.
Explicit Y/N/D acceptance is single-use and may dispatch only the first
allowlisted operation. The initial allowlist translates `team.plan` into the
existing `TeamPlanRequest` and stops; Team implementation still requires its
separate immutable approval. See [Goal Proposals](docs/GOAL_PROPOSALS.md).

The v0.8.4 Event Bus adds immutable typed events, synchronous
persist-before-deliver subscribers, external append-only daily JSONL history,
bounded filtering and replay, and a read-only `events` CLI. Initial events cover
Goal Plans, Goal Proposal lifecycle transitions, and successful AI Team plan
creation. Subscribers observe facts only and cannot advance workflows. See
[Event Bus](docs/EVENT_BUS.md).

The v0.8.5 Mission Engine Phase 1 creates one immutable, restart-safe Mission
for an accepted or consumed Goal Proposal and projects strictly correlated
Event Store facts into status, stage, fixed progress, identity links, history,
and a recommended human command. Missions persist under `~/.orion/missions/`; explicit
creation and reconciliation write only Mission state. There is no subscriber,
automatic advancement, approval consumption, agent/job/provider launch, Git,
subprocess, or workspace mutation. See [Mission Engine](docs/MISSION_ENGINE.md).

The v0.8.6 Mission Coordinator Phase 1 adds a human-controlled gearbox above
the Mission projection: `mission next` previews one deterministic operation,
while `mission advance` requires explicit state-token-bound confirmation,
dispatches at most one typed operation, reconciles once, and stops. The initial
allowlist supports only the existing plan-hash-protected `team.approve` handler.
Cross-process locks and external audit reservations block duplicate or uncertain
replay; there is no autonomous continuation. See
[Mission Coordinator](docs/MISSION_COORDINATOR.md).

The v0.8.7 Mission Coordinator Phase 2 extends that same boundary through the
existing typed `team.implement`, `team.validate`, and
`team.documentation_review` application handlers. Strict persisted lifecycle
events drive deterministic implementation, validation, documentation,
blocked/failed, final review, and completion projection. Coordinated stages
disable automatic follow-up cascades, so one confirmation remains one
operation, one reconciliation, and a stop.

Mission Coordinator Phase 3 completes the lifecycle. It adds the reviewed typed
human final-review decision boundary: `mission advance` captures an accept /
changes requested / reject decision (with an optional note, bound into the
advance token) and records one immutable decision on the Team run — accept
completes the Mission at 100%, changes requested or reject blocks it at 95%
with no rework loop. It adds the audited uncertainty-resolution workflow
(`mission resolve`) for a crash-stuck `reserved` audit or a stale lock, and an
append-only per-Mission attempt history (`<mission-id>.attempts.jsonl`) so the
full trail, including the final decision, is auditable after the fact. See
[Mission Coordinator](docs/MISSION_COORDINATOR.md).

## Current development branch

The development branch contains the unreleased Command Center, Image Center,
Automatic Validation, Documentation Review, and application-core stabilization
work. These capabilities are tested development features; they are not part of
the v0.8.0 stable release.

The unreleased Automatic Validation milestone turns the configured Tester into a real
post-implementation stage. Orion deterministically selects relevant local checks,
stores redacted immutable validation history, and still leaves every Keep Changes or
Roll Back decision to the user.

The unreleased Documentation Review milestone activates the configured Documentation
Reviewer after every Tester outcome. It classifies whether documentation is required,
checks applicable guides/help/configuration/changelog coverage, makes one bounded
planning-model review when needed, and stores immutable findings without editing files.

The unreleased Image Center milestone adds provider-neutral image generation with an
initial OpenAI adapter, update-safe external artifacts, bounded sanitized history,
approval-gated workspace copies, and opt-in restricted Discord image requests.

The unreleased Orion v1.0 Command Center milestone adds one personal organization,
department membership over existing agents, high-level job lifecycle state,
append-only safe activity, a deterministic interface-neutral snapshot, and a cohesive
`command-center` / `cc` CLI. Job creation remains inert, while explicit `cc job
launch` validates and links a job to the existing AI Team workflow. Command Center
tracks planning, immutable approval, implementation, validation, documentation,
review, failure, and cancellation without replacing the services that own those
stages.

The application-core stabilization milestone adds immutable structured results, a
serializable capability registry, and a Command Center application handler shared
through a small CLI renderer. The CLI remains the only completed local interactive
client in this milestone.

### Experimental and planned interfaces

Discord support remains restricted and experimental. A desktop GUI, REST API, voice
interface, mobile client, and always-on server are planned work; none is implemented
by the application-core milestone. See
[Application Core](docs/APPLICATION_CORE.md) for the boundary that future clients
must reuse.

Weather gives Orion live current conditions and forecasts through Open-Meteo, with no
API key required. It also plugs into Morning Star through the provider architecture:

```text
Today's Briefing
--------------------------------------------------
  [WX] Weather: 75°F and clear sky; high 96°F, low 64°F
  [OK] Workspace: Orion is ready
  [OK] AI: ollama:qwen3.6:35b is connected
```

Weather failures are isolated, so a network outage never prevents Orion from starting.

## Quick start

```powershell
python -m pip install -r requirements.txt
python -m orion.main
```

See `docs/USER_GUIDE.md` for the living command guide and `docs/CONFIGURATION.md`
for external user settings, including AI Team role assignments.

## Core abilities

```text
help                         Show Orion's abilities
status                       Show the system dashboard
briefing                     Refresh the current briefing
weather                      Show live conditions and today's forecast
weather tomorrow             Show tomorrow's forecast
weather <location>           Check another location
network status               Check router and Internet connectivity
network watch [seconds]      Monitor outages and latency in the background
network report               Show current network monitoring statistics
network stop                 Stop monitoring and save the final summary
ask <question>               Talk to the configured AI provider
image                        Open provider-neutral Image Center
image status                 Show provider, model, defaults, and external store
image providers              Show image-provider readiness
image provider use <name>    Select the image provider independently of text AI
image generate "<prompt>"    Generate one external image artifact
image history                Show bounded recent image attempts
image show <image-id>        Show safe artifact metadata
image save <id> <path>       Approval-gated workspace copy; never overwrite
task create "<goal>"         Create a proposed project task
task list                    List project-local tasks
task show <task-id>          Show task state and artifacts
task approve <task-id>       Explicitly approve a proposed task
task cancel <task-id>        Cancel a non-terminal task
task events <task-id>        Show append-only task progress
task link-plan <id> <plan>   Link a reviewed AI Team plan artifact
goal plan "<goal>"           Build a deterministic capability plan
goal explain "<goal>"        Explain every planning decision
goal preview "<goal>"        Preview stages and approval boundaries
goal capabilities "<goal>"   Show registry-backed proposed capabilities
goal classify "<goal>"       Classify intent without execution
goal validate "<goal>"       Validate a complete plan read-only
goal proposal create "<goal>" Persist an expiring review proposal
goal proposal show <id>      Inspect proposal content and hash
goal proposal list           List persisted proposal history
goal proposal validate <id>  Validate integrity and current context
goal proposal accept <id>    Confirm and dispatch at most one operation
goal proposal reject <id>    Permanently reject a pending proposal
events status                Show observation-only Event Bus status
events list                  Read bounded newest-first event history
events show <event-id>       Inspect one immutable event
events correlation <id>      Read one correlated activity
events subject <id>          Read events for one subject
events types                 List stable event type contracts
events subscribers           List registered observer names
mission create <proposal-id>  Create a durable Mission from a proposal
mission show <mission-id>     Show Mission status, stage, and links
mission list [--status ...]   List Missions
mission history <mission-id>  Show Mission history
mission validate <mission-id> Validate a Mission read-only
mission reconcile <mission-id> Rebuild Mission state from Event Store facts
mission next <mission-id>     Preview the one safe next operation
mission advance <mission-id>  Confirm and dispatch exactly one operation
mission resolve <mission-id>  Resolve a stuck audit or stale lock
cc status                    Show the personal AI organization
cc snapshot                  Emit the versioned JSON snapshot contract
cc departments               List organization departments
cc department create         Create or apply a department template
cc templates                 Show recommended department roles
cc jobs                      List high-level organization jobs
cc job create                Create a job without executing it
cc job launch <id> --dry-run Preview workflow, roles, routes, and workspace
cc job launch <id>           Explicitly launch through the existing AI Team
cc job sync <id>             Reconcile linked Team and execution state
cc job show <id>             Show stage, link, approval, agent, and next action
cc activity                  Show recent safe organization activity
cc doctor                    Validate Command Center read-only
agent list [--scope ...]     Show permanent or workspace AI agents
agent templates              Show copyable starter profiles
agent create                 Guided custom-agent creation
agent edit <name>            Update a reusable agent
agent delete <name>          Remove an agent after confirmation
agent enable <name>          Enable an agent
agent disable <name>         Disable an agent
agent validate <name>        Validate a stored YAML definition
agent promote <name>         Promote a workspace agent
agent copy <name> <new-name> Copy a reusable profile
agent test <name>            Run one bounded structured-output test
team plan "<goal>"           Plan, then offer explicit Y/N/D approval
team run "<goal>" --agents a,b Run an ordered reusable-agent job
team create "<goal>"         Create a workspace-local team draft
team agents add <agent>      Add one agent to the draft in order
team plan --manual "<goal>"  Plan without an interactive approval prompt
team roles                   Show AI Team role assignments
team role show <role>        Inspect one model or engine assignment
team role set <role> <assignment> Persist a provider:model or engine
team role reset <role>       Restore the role's dynamic default
team status <task-id>        Reopen a persisted AI Team plan
team approve <task-id>       Approve this plan hash for the active workspace
team implement <id> <approval-id> Run one bounded local Codex execution
team run <run-id>            Show implementation, validation, and docs review
team test <run-id>           Rerun validation, then documentation review
team test last               Validate the newest eligible workspace run
team docs <run-id>           Rerun Documentation Review only
team docs last               Review the newest eligible workspace run
team docs show <run-id>      Show the latest documentation findings
team rollback <run-id>       Restore a run when affected files are unchanged
health                        Unified service, provider, and disk status
health --record               Record a health snapshot for graphs
logs                          Search runtime logs
diagnostics                   Build an environment report for issue reports
graphs                        View health timelines and dependency tree
backup export                 Back up configuration and runtime data
backup list                   List backup archives
backup verify <path>          Verify a backup archive
backup import <path>          Restore after explicit approval
recovery                      Show transparent recovery history
audit                         Run a read-only security audit
runbooks                      List diagnostic runbooks
runbooks diagnose             Suggest runbooks from live health findings
retry <operation>             Explicit bounded retry with verification
remediate                     Propose fixes; apply only with approval
docker list                   List containers (alias docker ps)
docker inspect <name>         Show one container in detail
docker start <name>           Approval-gated container start
docker stop <name>            Approval-gated container stop
docker restart <name>         Approval-gated container restart
docker health                 Summarize container health
docker logs <name>            Show recent container logs
docker diagnose <name>        Read-only "why can't I reach it?" diagnosis
shell <command>               Approval-gated shell execution (opt-in)
git status                    Show repository status (Git workspaces)
git log                       Show commit history
git diff                      Show uncommitted changes
git pull                      Pull with explicit confirmation
git push                      Push with explicit confirmation
execution status             Detect usable local execution engines
workspace                    Inspect the active workspace
files                        List workspace files
code tree                    Inspect the source tree
remember <key> <value>       Store session memory
index build                  Build the structural knowledge index
apps scan                    Discover installed applications
apps find <name>             Search the application catalog
app alias <alias> = <name>   Teach Orion an application alias
open <application>           Safely launch an application
settings                     Show Companion settings
trust list                   Show trusted applications
```

Use the Up/Down arrows for command history and Tab for command/application
completion in supported terminals.

## Network Watch plugin

The built-in Network Watch plugin distinguishes local gateway failures from likely
Internet or ISP outages by monitoring the router, Cloudflare, and Google. Run
`network status` for a one-time check or `network watch` to begin background
monitoring. Reports include outages, packet loss, average latency, peak latency, and
a plain-language diagnosis. JSON Lines logs are stored outside the installation at
`~/.orion/logs/network/`.

Use `network config` to review the current targets and timing settings.

## Safety model

All operating-system actions use Orion's Action framework. Policies can allow,
require approval, or deny an action. Approval decisions and execution results are
auditable. “Always allow” trust is narrowly scoped and stored per project workspace.

## Project structure

- `orion/command_center` - organization, jobs, activity, snapshot, storage, and CLI

- `orion/core` — runtime, configuration, profile, and routing
- `orion/application` — structured results, Goal Engine, Event Bus, Mission Engine and Coordinator, observability, capability metadata, and application commands
- `orion/interfaces` — CLI rendering and other interface adapters
- `orion/intelligence` — Brain, identity, intents, and AI providers
- `orion/agents` — strict external agent definitions and registry
- `orion/actions` — action models, policies, execution, and history
- `orion/services` — workspace, discovery, Companion, Morning Star, and Weather services
- `orion/conversation` — persistent conversation context
- `orion/knowledge` — structural workspace index
- `orion/plugins` — plugin contracts and lifecycle
- `tests` — automated regression suite
- `docs` — architecture, constitution, roadmap, changelog, and release notes

## Testing

Every feature follows [Orion's Definition of Done](docs/DEFINITION_OF_DONE.md), which
requires code, focused and full tests, help, the living User Guide, feature-specific
documentation, changelog updates, manual verification, and a final safety audit.

```powershell
python -m unittest discover -s tests -v
```

Run the command above to obtain the exact pass and skip counts for the current
checkout; test totals are intentionally not hard-coded in this document.

Runtime state is kept out of the source tree. See
[Runtime Data Boundaries](docs/RUNTIME_DATA.md) for the separation among application
source, user data, workspace-generated state, and sanitized test fixtures.

## Roadmap

v0.8.0 releases the Mission stack — Goal Engine, Goal Proposals, Event Bus,
Mission Engine Phase 1, and Mission Coordinator Phases 1, 2, and 3 — alongside
the completed Docker integration, approval-based shell execution, Git commands,
and 0.4 observability work (health, logs, diagnostics, graphs, backup,
recovery, retry, runbooks, remediate, audit). The active development work is
the **Orion v1.0 Command Center** with incremental application-core
stabilization: a persistent organization/job control workflow over the existing
Agent System, AI Team, routing, workspace, immutable approval, validation,
documentation, and execution services. Home Assistant and routines/multi-step
workflows remain planned. See `docs/ROADMAP.md` for the complete plan and
`docs/CHANGELOG.md` for the release history.

## v0.3.6.2 — Constellation Polish

- Added `calendar enable <provider>` and `calendar disable <provider>`.
- Added guided `calendar configure google|microsoft`.
- Calendar provider settings now persist to `config/default.yaml`.
- Both Google and Microsoft providers remain registered so they can be enabled without restarting or editing YAML.


## First Contact

A clean installation now begins with a guided, conversational setup instead of a
configuration error. Orion collects the user's identity, location, timezone, default
workspace, AI providers, routing profile, and initial service choices through the same
configuration and provider services used by normal Orion commands.

First Contact supports Ollama/local AI, OpenAI, Google Gemini, multiple-provider
routing, or skipping AI setup. Ollama is probed for installed models. Cloud credentials
are hidden, verified before saving, and stored only in external Orion Vault. Failed or
cancelled provider setup preserves existing credentials and the active provider.

Run the experience manually at any time:

```powershell
python -m orion.main --first-contact
```

When rerun, existing profile, workspace, credentials, provider selection, and service
settings appear as defaults and remain unchanged unless the user explicitly changes
them. Backups use the `.before-first-contact` suffix. The final summary shows the
active model, other connected providers, routing, workspace, services, and execution
engines. ChatGPT Desktop is reported separately because it is not a CLI execution
engine. See `docs/FIRST_CONTACT.md` for the complete flow.

### Change the active Ollama model

Orion can scan the local Ollama server and switch models without restarting:

```text
Orion> change ollama model
```

The numbered picker marks the current model, saves the new selection to `config/default.yaml`, and activates it immediately. `ollama model` is available as a shorter alias.


## AI Control Center

Manage local Ollama models without editing YAML or restarting Orion:

```text
Orion> ai status
Orion> ai models
Orion> switch to qwen3.5:9b
Orion> use the fastest model
Orion> ai profile coding
Orion> ai benchmark
```

AI profiles and model choices persist in `config/default.yaml`. The quick benchmark is opt-in because loading several models can use substantial RAM and VRAM.

## Image Center

Image Center generates validated image artifacts through an image-provider registry
that is independent from Orion's text provider:

```text
Orion> image
Orion> image status
Orion> image providers
Orion> image provider use openai
Orion> image generate "a moonlit observatory above the clouds"
Orion> image history
Orion> image show <image-id>
Orion> image save <image-id> assets/observatory.png
```

The first production adapter uses OpenAI's image API and the existing OpenAI credential
in Orion Vault. Generated artifacts and bounded sanitized history live under
`~/.orion/images/`, outside the application and active workspace. `image save` is a
separate approval-gated Action: it accepts only a workspace-relative destination,
verifies the artifact hash, blocks protected/symlink escapes, and never overwrites.

Discord image requests reuse the existing restricted bot but remain disabled by
default. They require a separate image-user allowlist and enforce cooldown, prompt,
upload, and concurrency limits. See `docs/IMAGE_CENTER.md` for setup and safety details.

## Orion Home

Orion opens to a provider-neutral personal command center. Refresh it at any time:

```text
Orion> home
```

Home cards are contributed independently by Weather, Calendar, Workspace, AI, Applications, and future services.


### Current vs. default AI model

Use `ai use <model>` or `change ollama model` to switch immediately. Orion will ask whether the selection should be saved as the default for future launches. `ai status` shows both the current and default model.

## Reliability and Project Grounding

Orion preloads a newly selected Ollama model before returning to the prompt, reducing first-request failures after a model switch. `project status` reports live workspace metrics, and AI context automatically rebuilds a stale index while treating current workspace facts as authoritative over older conversation history.

```text
project status
ai use qwen3.5:9b
```

## AI Federation (Polaris)

Orion can now use Ollama, OpenAI, or Google Gemini through one provider-neutral Brain.

```text
Orion> ai providers
Orion> ai provider configure openai
Orion> ai provider configure gemini
Orion> ai provider use gemini
Orion> ai provider models gemini
```

API keys are not stored in product or user configuration. Orion uses
`OPENAI_API_KEY` or `GEMINI_API_KEY` when available, or the external
`~/.orion/vault/vault.yaml` when the user explicitly chooses interactive
configuration. Candidate credentials are verified before Orion Vault replaces any
working credential.

## Adaptive AI Routing (Sentinel)

Sentinel learns from real provider and model performance without storing prompts or
responses. Orion keeps a rolling window of the 100 most recent outcomes for each
provider/model pair in `~/.orion/cache/ai-routing-stats.json`. After a configurable
minimum sample count, unhealthy models are moved behind healthier fallbacks while
the selected routing profile continues to determine task suitability. Persisted
errors are reduced to safe categories rather than full provider messages.

```text
ai stats
ai stats clear
ai health
ai route status
ai route explain last
```

## Task Manager Phase 1

Orion stores first-class project work in `.orion/tasks.json` and appends structured
progress records to `.orion/task-events.jsonl`. Tasks carry explicit status and
approval state, optional role and agent assignments, dependencies, linked artifacts,
and timezone-aware timestamps.

```text
task create "Add Discord image generation"
task list
task show <task-id>
task approve <task-id>
task cancel <task-id>
task events <task-id>
task link-plan <task-id> <team-task-id>
```

Approval moves a proposed task to `Ready` but starts nothing. AI Team plans can be
linked only as reviewed artifacts, and Task Manager itself has no automatic runner or
state transitions. Codex Bridge is a separate, explicit AI Team approval path and does
not silently execute linked project tasks. The event stream remains the foundation for
future workflow and streaming-progress consumers. See `docs/TASK_MANAGER.md` for the
strict schemas and lifecycle.

## Orion v1.0 Command Center Foundation

Command Center persists one personal organization under
`~/.orion/command-center/`. Departments reference existing permanent or workspace
agent IDs, jobs model high-level goals with validated lifecycle transitions, and
append-only activity stores only bounded summaries and identifiers.

```text
cc status
cc templates
cc department create --template Engineering
cc department add-agent Engineering planner
cc job create --title "Build plugin marketplace" --goal "Design a secure marketplace" --department Engineering --priority high
cc jobs
cc snapshot
cc doctor
```

`cc snapshot` is the versioned, plain-JSON contract intended for future desktop,
Discord, voice, and mobile clients. It groups agents by department, classifies active,
queued, approval, review, and completed jobs, and adds safe provider/workspace health
plus missing-reference warnings. It omits full goals and absolute workspace paths from
job summaries.

Creating a job does not plan, call a provider, run Codex, execute a shell, change a
workspace, or grant an agent permission. The generic job-update adapter lets existing
AI Team and future execution services report lifecycle state while preserving Orion's
approval gate. See `docs/ORION_V1_COMMAND_CENTER.md` for the architecture, schemas,
storage, security contract, CLI, migration policy, and v1.0 roadmap.

The headless server (`python -m orion.main --server`) serves a web Command
Center at `/`: a login page and a read-only dashboard (jobs awaiting
approval/review, active and queued jobs, recent activity) rendered from the
authenticated snapshot API. It binds loopback only; remote access goes
through Tailscale Serve with password + session + CSRF auth. See
`docs/SERVER.md` for setup, the API, and the security model.

## Reusable Agent System

Orion separates workflow roles from reusable agents. Permanent versioned YAML profiles
live under `~/.orion/agents/`; workspace-only profiles live under
`<workspace>/.orion/agents/`. Each can define a job, specialty, personality,
instructions, provider/model preferences, routing profile, capabilities, and
conservative permission policies.

```text
agent list
agent templates
agent create --from-template planner
agent create --from-template website-designer --scope workspace
agent show website-designer
team run "Build a product landing page" --agents planner,website-designer,marketing-specialist,reviewer
```

Agent order and sanitized effective snapshots are stored in each team task. Resolution
uses job overrides, agent preferences, Orion routing, then the configured provider;
the actual provider/model is recorded. Capabilities grant eligibility to request an
action, never approval. Selected-agent calls are bounded planning calls with no tools
or mutations. See `docs/AGENT_REGISTRY.md` for schema, commands, workflows, safety,
storage, and troubleshooting.

## AI Team Phase 1

Orion can coordinate specialized roles without starting an open-ended agent loop.
The Architect creates a strict JSON plan, the Engineering Reviewer returns consolidated
implementation steps, and Orion persists the task under `~/.orion/team/tasks/` before
stopping for approval.
Both role output and persisted task files use strict schemas: missing, malformed, or
unknown fields are rejected instead of being silently accepted.

```text
team
team roles
team role show architect
team role set architect openai:gpt-5
team role reset architect
team plan "Add OpenAI image generation"
team plan --manual "Plan without prompting"
team status <task-id>
```

The persistent role registry distinguishes planning models (Architect), validation
roles (Engineering Reviewer, Tester, and Documentation Reviewer), and execution engines
(Implementation Engine). Planning roles accept `ollama:model`, `openai:model`, or
`gemini:model`; the implementation and tester defaults are `codex`. Dynamic planning
defaults follow Orion's active provider and existing routing policy, with any actual
fallback reported in the task artifact. Unavailable implementation engines fail closed.
Assignments are stored in external user configuration, never Vault or project files.

The planning phase makes exactly two AI calls and cannot implement code or execute
tools. In Orion's interactive console, the completed plan then offers `Y`, `N`, or
`D`etails. Only explicit `Y` or `Yes` creates the immutable approval and immediately
starts the bounded Codex Bridge run. `N`, empty input, and Ctrl+C leave the workspace
unchanged. `team plan --manual` and noninteractive router callers retain the separate
approval commands. Token usage is shown as an estimate. Cost is shown when rates are
configured under `team.pricing`; local Ollama defaults to zero cost. See
`docs/AI_TEAM.md` for role configuration and the persisted task schema.

After a successful implementation, the configured Tester runs a separate automatic,
bounded validation stage. Python changes receive compile validation and targeted tests
when they can be identified; broad or unmatched Python changes use full discovery.
Changed JSON, YAML, TOML, and Markdown files receive relevant deterministic checks.
Orion also verifies expected created/deleted files, exact snapshot state, and protected
workspace metadata. Validation never edits implementation files, commits, accepts, or
rolls back a run.

After validation—whether Passed, Warnings, Failed, Unavailable, or Error—the configured
Documentation Reviewer runs as a separate planning-model role. Orion supplies only a
bounded sanitized plan, implementation/file summaries, validation summary, known
command/configuration changes, project rules, and applicable documentation. The stage
reports Passed, Warnings, Failed, Not Required, Unavailable, or Error and always leaves
the final decision to human review. It cannot edit documentation or source, run tools,
consume approvals, access Vault/OAuth data, or perform Git actions.

## Codex Bridge Phase 1

Codex Bridge turns one persisted AI Team plan into one bounded local implementation
run. Interactive `team plan` can create and consume the approval after an explicit
`Y`; the manual commands remain available for scripting and recovery. Both paths use
the same approval and execution services. `team approve` creates an immutable external
approval containing the plan snapshot, SHA-256 hash, and exact active workspace.
`team implement` reloads and re-hashes the plan before invoking `codex exec`; changed
plans, changed workspaces, missing approvals, and approval replay are rejected before
the process starts.

```text
team approve <team-task-id>
team implement <team-task-id> <approval-id>
team run <run-id>
team test <run-id>
team test last
team docs <run-id>
team docs last
team docs show <run-id>
team rollback <run-id>
```

The active folder may be a Standard workspace with no Git repository or a Git workspace,
including a repository subdirectory. Git adds repository, branch, and commit metadata;
it never expands Codex beyond the active folder. Orion sets Codex's noninteractive
approval policy only after validating its own immutable one-use approval and supplies
both the `--sandbox workspace-write` flag and strict
`sandbox_mode="workspace-write"` compatibility config. On native Windows, the isolated
child also explicitly selects Codex's preferred `windows.sandbox="elevated"` mode;
Orion does not reload the user's broader Codex configuration. Network access, web search,
extra writable roots, MCP, apps, plugins, hooks, and sub-agents remain unavailable.

Before Codex starts, Orion captures a bounded external baseline. Afterward it verifies
the structured file list against actual created, modified, and deleted files, writes a
redacted unified text diff plus binary metadata, invokes the configured Tester and
Documentation Reviewer, and stops at `Awaiting Review` with independent implementation,
validation, and documentation statuses. A validation or documentation failure is
evidence for human review, not permission to repair or roll back automatically.
`team test` creates another immutable validation attempt followed by Documentation
Review; `team docs` reruns only Documentation Review. Neither reruns implementation or
consumes approval.
`team rollback` restores saved preimages only when affected files have not changed
again. No Team command initializes Git, creates a branch, commits, resets, pushes,
merges, tags, or opens a pull request. See `docs/CODEX_BRIDGE.md` for the complete
security and persistence contract.

## Mission Coordinator

Mission Coordinator is a human-controlled gearbox above the Mission projection,
not a workflow engine. One explicit confirmation can call at most one existing
Team lifecycle operation, and the Coordinator always stops after the downstream
result and one Mission reconciliation:

```text
Mission -> Preview -> Confirm -> One Operation -> Reconcile -> Stop
```

```text
mission create <proposal-id>
mission show <mission-id>
mission next <mission-id>
mission advance <mission-id>
mission resolve <mission-id>
```

`mission next` reconciles, validates, and previews one deterministic operation
without executing it. `mission advance` repeats that preview, shows the target,
mutation, and downstream-approval details, then asks for explicit confirmation
bound to the exact state token. The allowlist covers `team.approve`,
`team.implement`, `team.validate`, `team.documentation_review`, and
`team.final_review`; coordinated stages disable their automatic follow-ups, so
one confirmation remains one operation, one reconciliation, and a stop.
Cross-process locks and external audit reservations block duplicate or uncertain
replay.

When the previewed operation is `team.final_review`, `mission advance` asks for
the human decision first — accept, request changes, or reject — then confirms
with the decision shown. The decision and optional note are bound into the
advance token, so an accept-token and a reject-token are different tokens and
the decision cannot be swapped after preview. Accept completes the Mission at
100%; changes requested or reject blocks it at 95% with no rework loop. One
immutable decision is recorded on the Team run; a second decision is refused.

When a crash leaves a coordination audit stuck at `reserved`/`uncertain`, or a
stale advance lock behind, `mission resolve` inspects what the downstream
actually did (from a fresh reconcile plus Team inspection) and asks the
operator to state the finding: downstream ran (the audit is completed as
succeeded and the operation is never re-dispatched), downstream did not run
(the audit is cleared so the operation can be attempted again), or cannot
determine (resolution is refused and the block stands). A stale lock clears
only after confirming no live holder, and every resolution is recorded in the
recovery history under the `mission-resolve` kind. Every attempt transition
and resolution is also appended to a per-Mission attempt history
(`<mission-id>.attempts.jsonl`), audit-only; the blocking logic reads only the
single latest audit record. See `docs/MISSION_COORDINATOR.md` and
`docs/MISSION_ENGINE.md` for the full lifecycle, token, and projection
contracts.

## Execution Engine Discovery

`execution status` separates runnable CLI engines from Codex Desktop and ChatGPT
Desktop. Orion detects Codex, Claude, and Gemini command-line tools, both OpenAI
desktop applications, and its current Python runtime. A CLI must pass a bounded
`--version` probe before it is Ready; a path that exists but cannot launch is reported
as Installed but not executable.

On Windows, one reusable resolver checks extensionless, `.cmd`, `.exe`, and `.ps1`
forms, preferring a working `.cmd` or `.exe` wrapper. If PATH is incomplete, it also
checks `%APPDATA%\npm` and the bounded result of `npm prefix -g`. Orion safely invokes
npm `.cmd` wrappers through the Windows command interpreter with fixed arguments and
uses the exact validated path for Codex Bridge—there is no second bridge lookup.

Codex Desktop and ChatGPT Desktop are detected independently. `OpenAI.Codex` is never
reported as ChatGPT, desktop apps remain informational, and ChatGPT Desktop displays
`CLI Support: No`. Claude and Gemini discovery prepares future adapters, but Codex
Bridge Phase 1 still supports only a Ready Codex CLI. See
`docs/EXECUTION_ENGINES.md` for status and diagnostic details.

## Observability, Docker, and Shell

Orion's observability commands inspect its own health, logs, and history in one
place, and fix problems only with explicit approval:

```text
health
logs --severity error
diagnostics
graphs
backup export
recovery
audit
runbooks diagnose
retry provider ollama
remediate
```

`health` reports disk space, AI provider configuration and the active provider,
registered services, loaded configuration, the active workspace, and the Event
Store, each OK, WARNING, ERROR, or UNKNOWN. `health --record` saves snapshots
that `graphs` renders as ASCII timelines and a live dependency tree. `logs`
searches runtime logs by severity, type, text, and time range. `diagnostics`
builds a secret-free environment report safe to paste into an issue report.
`backup` exports and imports configuration and runtime data as SHA-256-verified
ZIP archives (Vault and tokens are never exported); `backup import` verifies
first, writes a pre-import safety backup, and restores only after an explicit
`Approve? [y/N]`. `recovery` lists every recovery Orion has performed, newest
first, including failures. `audit` runs a read-only security audit over Vault
and token storage, secrets in configuration and recent events, credential
sources, endpoints, plugins, and approval policies. `runbooks` lists
root-cause-oriented diagnostic procedures, and `runbooks diagnose` suggests the
ones matching live health-check findings. `retry` makes an explicit, bounded
retry of a failing operation and then verifies the result end to end — retries
are never automatic. `remediate` proposes fixes from live health-check findings
and applies them only with explicit approval, verifying each fix and recording
outcomes in `recovery`. See `docs/USER_GUIDE.md` and the per-feature pages
(`docs/HEALTH_CHECK.md`, `docs/LOG_VIEWER.md`, `docs/DIAGNOSTICS.md`,
`docs/BACKUP_RESTORE.md`, `docs/SECURITY_AUDIT.md`, `docs/RETRY.md`,
`docs/REMEDIATION.md`).

`docker` talks to the Docker daemon on this machine through the `docker` CLI,
with no new dependencies. Discovery and logs are read-only; control asks for
approval first:

```text
docker list
docker inspect web
docker start web
docker stop web
docker restart web
docker health
docker logs web
docker diagnose web
```

`docker list` (alias `docker ps`) shows every container, running or stopped.
`docker inspect` shows one container in detail. `docker start`, `stop`, and
`restart` show the container's current state first, then ask `Approve? [y/N]`,
re-resolve before acting, re-inspect afterwards to verify the new state, and
record every applied action in the recovery history — there is no `--yes`
bypass. `docker health` summarizes container health across every container.
`docker logs` shows recent log lines (default 50, `--tail N` up to 500).
`docker diagnose` answers "why can't I reach this container?" in one read-only
pass — running state and last exit code, a probe of each published host port,
and a scan of the last 100 log lines — and reports one verdict: not running,
no published ports, port unreachable, HTTP error, or all clear. The
`container-unreachable` runbook covers the same ground as a procedure, and
`remediate` proposes starting a stopped container that publishes a host port.
When the `docker` command is missing or the daemon is unreachable, every docker
command fails closed with a clear "Docker is not available" message. See
[Docker integration](docs/DOCKER.md) for the full reference.

`shell` runs one shell command at a time (PowerShell on Windows, `sh` on
POSIX) and reports its exit code, duration, and captured output. It is off by
default and gated twice: `shell.arbitrary_commands` must be `true` in
`~/.orion/config.yaml` (add `shell:` / `arbitrary_commands: true` and restart
Orion), and every command asks `Approve? [y/N]` after showing the exact
command, working directory, and timeout. There is no `--yes` bypass. Every
execution — and every refusal — is recorded in the recovery history
(`recovery --kind shell`). See [Shell execution](docs/SHELL.md) for the full
reference.

## Orion Vault

Polaris stores cloud-provider credentials outside normal configuration through a centralized Vault.

```text
vault
vault add gemini
vault add openai
vault health
vault remove gemini
```

The local vault is stored at `~/.orion/vault/vault.yaml`, excluded from Git, and written with owner-only permissions where supported. Environment variables (`GEMINI_API_KEY` and `OPENAI_API_KEY`) still take precedence. Existing legacy credentials and application-update backups are migrated without overwriting current values. Native Windows Credential Manager, macOS Keychain, and Linux Secret Service backends are planned behind the same Vault interface.

## Orion Connect

Orion Connect unifies communication services behind one center.

```text
connect
connect health
email status
email providers
email connect gmail
email connect microsoft
email disconnect gmail
email disconnect microsoft
email accounts
email inbox [gmail|microsoft]
email unread [gmail|microsoft]
email search "<query>" [gmail|microsoft]
email read <provider:message-id>
email thread <provider:message-id>
email summarize [gmail|microsoft]
connect add discord
discord send <message>
```

Gmail uses Google OAuth with `gmail.readonly`. Outlook and Microsoft 365 use Microsoft
Graph with `Mail.Read`, `User.Read`, and `offline_access`. Mail token caches are stored
outside the application under `~/.orion/tokens/` with owner-only permissions where the
platform supports them. They are separate from Calendar tokens so incremental Mail
consent and disconnect cannot damage a working Calendar connection.

Courier is intentionally read-only. It never downloads attachments or renders raw HTML.
`email send`, reply, forward, archive, trash, mark-state, provider-saved draft, and
attachment-download operations remain disabled until Phase B can bind a one-use,
persisted approval to the exact provider, account, recipients, subject, complete body,
attachments, and action. Installing the Outlook desktop application does not authorize
Orion to access Microsoft mail.

## Two-Way Discord Interface

Orion can run a Discord bot beside the CLI so approved users can talk to the same Orion Brain from Discord.

```text
connect add discord bot
discord bot status
```

Create a bot in the Discord Developer Portal, enable **Message Content Intent**, invite it to your server, then provide the bot token and your numeric Discord user ID. Start the interface with:

```powershell
python -m orion.main --discord
```

Orion replies to direct messages and server messages that mention `@Orion`. Messages from users not listed in `connect.discord_bot.allowed_user_ids` are refused. The existing Discord webhook remains available for approval-gated outbound notifications.

## Restricted two-way Discord interface

Configure the bot with:

```text
connect add discord bot
```

Orion asks for a bot token, approved user IDs, allowed channel IDs, and optional required human role IDs. Direct messages are limited to approved users. Server replies require an approved user, an allowed channel, an `@Orion` mention, and—when configured—one of the required roles.

After configuration, the Discord interface starts automatically with Orion. It can be toggled with:

```text
connect enable discord bot
connect disable discord bot
discord bot status
```

Discord channel permissions should still restrict the Orion bot role to only the intended channel. Orion's internal allowlists provide a second security layer.

## Shared Orion request routing

CLI and Discord requests now use the same Orion request router. Live weather and calendar questions are answered by Orion services first; general questions fall back to the active AI provider.

If the optional Discord package is missing, Orion offers to install it with the active Python interpreter instead of terminating with a traceback.

## Connect OpenAI

Orion can connect to the OpenAI API while keeping the API key outside normal configuration and source control.

```text
ai connect openai
ai test openai
ai provider models openai
ai provider use openai
ai disconnect openai
```

`ai connect openai` prompts for the key with hidden input, stores it in Orion Vault, verifies the connection, discovers models, and optionally makes OpenAI active. `ai test openai` verifies authentication without generating an AI response.


## Safe Package Updates

Stable Orion installations update without Git:

```text
update check
update
update rollback
```

Orion downloads a pinned GitHub package, backs up the current application, replaces application files, and leaves `~/.orion` untouched. Git commands remain available in development workspaces.

Git workspaces also expose `git status`, `git log`, `git diff`, `git pull`, and
`git push`. Pull is fast-forward-only and requires a clean tree; push refuses a
detached HEAD. Pull and push require explicit confirmation. Standard workspaces
do not need Git.
