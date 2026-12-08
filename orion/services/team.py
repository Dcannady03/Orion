"""Small, bounded multi-role planning for Orion AI Team Phase 1."""
from __future__ import annotations

import json
import math
import os
import re
import stat
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from time import perf_counter
from typing import Any, Callable
from uuid import uuid4

from orion.agents.models import AgentRunSnapshot, normalize_agent_id
from orion.agents.prompt import AgentPromptBuilder, ORION_AGENT_OUTPUT_CONTRACT
from orion.services.team_roles import (
    ResolvedTeamRole,
    TeamRoleRegistry,
    TeamRoleSnapshot,
    role_snapshots,
)


TEAM_STATUS_PLANNING = "planning"
TEAM_STATUS_AWAITING_APPROVAL = "awaiting_approval"
TEAM_STATUS_FAILED = "failed"
TEAM_STATUSES = frozenset({
    TEAM_STATUS_PLANNING,
    TEAM_STATUS_AWAITING_APPROVAL,
    TEAM_STATUS_FAILED,
})
TASK_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{2,80}")


def _exact_mapping(value: Any, fields: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    keys = set(value)
    missing = sorted(fields - keys)
    unknown = sorted(keys - fields)
    if missing:
        raise ValueError(f"{label} is missing required fields: {missing}")
    if unknown:
        raise ValueError(f"{label} contains unsupported fields: {unknown}")
    return value


def _required_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string.")
    return value.strip()


def _optional_string(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string.")
    return value


def _timestamp(value: Any, label: str) -> tuple[str, datetime]:
    text = _required_string(value, label)
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} must be an ISO-8601 timestamp.") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{label} must include a timezone offset.")
    return text, parsed


def _string_list(value: Any, label: str, *, allow_empty: bool = True) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(f"{label} must be a JSON array of strings.")
    items = [item.strip() for item in value if item.strip()]
    if not allow_empty and not items:
        raise ValueError(f"{label} cannot be empty.")
    return items


class TeamPlanningError(RuntimeError):
    """Raised when a bounded planning run cannot produce structured output."""

    def __init__(self, message: str, *, task_id: str = "") -> None:
        super().__init__(message)
        self.task_id = task_id


@dataclass(frozen=True)
class RoleOutput:
    summary: str
    recommendations: tuple[str, ...]
    risks: tuple[str, ...]
    next_action: str

    @classmethod
    def from_value(cls, value: Any) -> "RoleOutput":
        value = _exact_mapping(
            value,
            {"summary", "recommendations", "risks", "next_action"},
            "Role output",
        )
        summary = _required_string(value["summary"], "Role output summary")
        next_action = _required_string(value["next_action"], "Role output next_action")
        recommendations = cls._string_tuple(value["recommendations"], "recommendations")
        risks = cls._string_tuple(value["risks"], "risks", allow_empty=True)
        return cls(summary, recommendations, risks, next_action)

    @staticmethod
    def _string_tuple(value: Any, name: str, *, allow_empty: bool = False) -> tuple[str, ...]:
        if not isinstance(value, list):
            raise ValueError(f"Role output {name} must be a JSON array.")
        if any(not isinstance(item, str) for item in value):
            raise ValueError(f"Role output {name} must contain strings only.")
        items = tuple(item.strip() for item in value if item.strip())
        if not items and not allow_empty:
            raise ValueError(f"Role output {name} cannot be empty.")
        return items

    def to_dict(self) -> dict[str, Any]:
        return {
            "summary": self.summary,
            "recommendations": list(self.recommendations),
            "risks": list(self.risks),
            "next_action": self.next_action,
        }


@dataclass(frozen=True)
class RoleArtifactMetadata:
    requested_assignment: str
    actual_assignment: str
    fallback_reason: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float | None
    duration_seconds: float

    @classmethod
    def from_value(cls, value: Any) -> "RoleArtifactMetadata":
        value = _exact_mapping(
            value,
            {
                "requested_assignment", "actual_assignment", "fallback_reason",
                "input_tokens", "output_tokens", "estimated_cost_usd",
                "duration_seconds",
            },
            "Team artifact role metadata",
        )
        input_tokens = RoleUsage._token_count(
            value["input_tokens"], "Team artifact input_tokens"
        )
        output_tokens = RoleUsage._token_count(
            value["output_tokens"], "Team artifact output_tokens"
        )
        cost = value["estimated_cost_usd"]
        if cost is not None:
            if isinstance(cost, bool) or not isinstance(cost, (int, float)):
                raise ValueError("Team artifact estimated cost must be a number or null.")
            cost = float(cost)
            if cost < 0 or not math.isfinite(cost):
                raise ValueError("Team artifact estimated cost must be finite and non-negative.")
        duration = value["duration_seconds"]
        if isinstance(duration, bool) or not isinstance(duration, (int, float)):
            raise ValueError("Team artifact execution duration must be a number.")
        duration = float(duration)
        if duration < 0 or not math.isfinite(duration):
            raise ValueError("Team artifact execution duration must be finite and non-negative.")
        fallback_reason = value["fallback_reason"]
        if not isinstance(fallback_reason, str) or len(fallback_reason) > 500:
            raise ValueError("Team artifact fallback reason must be a bounded string.")
        return cls(
            requested_assignment=_required_string(
                value["requested_assignment"], "Team artifact requested assignment"
            ),
            actual_assignment=_required_string(
                value["actual_assignment"], "Team artifact actual assignment"
            ),
            fallback_reason=fallback_reason,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_usd=cost,
            duration_seconds=duration,
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TeamArtifact:
    role: str
    kind: str
    output: RoleOutput
    created_at: str
    role_metadata: RoleArtifactMetadata | None = None

    @classmethod
    def from_value(cls, value: Any) -> "TeamArtifact":
        fields = set(value) if isinstance(value, dict) else set()
        legacy_fields = {"role", "kind", "output", "created_at"}
        current_fields = legacy_fields | {"role_metadata"}
        if fields == legacy_fields:
            value = _exact_mapping(value, legacy_fields, "Team artifact")
            metadata = None
        else:
            value = _exact_mapping(value, current_fields, "Team artifact")
            metadata = RoleArtifactMetadata.from_value(value["role_metadata"])
        created_at, _ = _timestamp(value["created_at"], "Team artifact created_at")
        return cls(
            role=_required_string(value["role"], "Team artifact role"),
            kind=_required_string(value["kind"], "Team artifact kind"),
            output=RoleOutput.from_value(value["output"]),
            created_at=created_at,
            role_metadata=metadata,
        )

    def to_dict(self) -> dict[str, Any]:
        value = {
            "role": self.role,
            "kind": self.kind,
            "output": self.output.to_dict(),
            "created_at": self.created_at,
        }
        if self.role_metadata is not None:
            value["role_metadata"] = self.role_metadata.to_dict()
        return value


@dataclass(frozen=True)
class TeamMessage:
    sender: str
    recipient: str
    content: str
    created_at: str

    @classmethod
    def from_value(cls, value: Any) -> "TeamMessage":
        value = _exact_mapping(
            value, {"sender", "recipient", "content", "created_at"}, "Team message"
        )
        created_at, _ = _timestamp(value["created_at"], "Team message created_at")
        return cls(
            sender=_required_string(value["sender"], "Team message sender"),
            recipient=_required_string(value["recipient"], "Team message recipient"),
            content=_required_string(value["content"], "Team message content"),
            created_at=created_at,
        )


@dataclass(frozen=True)
class RoleUsage:
    role: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float | None
    estimated_tokens: bool = True

    @classmethod
    def from_value(cls, value: Any) -> "RoleUsage":
        value = _exact_mapping(
            value,
            {
                "role", "provider", "model", "input_tokens", "output_tokens",
                "estimated_cost_usd", "estimated_tokens",
            },
            "Team usage",
        )
        input_tokens = cls._token_count(value["input_tokens"], "Team usage input_tokens")
        output_tokens = cls._token_count(value["output_tokens"], "Team usage output_tokens")
        cost = value["estimated_cost_usd"]
        if cost is not None:
            if isinstance(cost, bool) or not isinstance(cost, (int, float)):
                raise ValueError("Team usage estimated_cost_usd must be a number or null.")
            cost = float(cost)
            if cost < 0 or not math.isfinite(cost):
                raise ValueError("Team usage estimated_cost_usd must be finite and non-negative.")
        if not isinstance(value["estimated_tokens"], bool):
            raise ValueError("Team usage estimated_tokens must be a boolean.")
        return cls(
            role=_required_string(value["role"], "Team usage role"),
            provider=_required_string(value["provider"], "Team usage provider"),
            model=_required_string(value["model"], "Team usage model"),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_usd=cost,
            estimated_tokens=value["estimated_tokens"],
        )

    @staticmethod
    def _token_count(value: Any, label: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{label} must be a non-negative integer.")
        return value

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass
class TeamTask:
    task_id: str
    goal: str
    status: str
    artifacts: list[TeamArtifact] = field(default_factory=list)
    messages: list[TeamMessage] = field(default_factory=list)
    usage: list[RoleUsage] = field(default_factory=list)
    role_assignments: list[TeamRoleSnapshot] = field(default_factory=list)
    selected_agents: list[str] = field(default_factory=list)
    agent_snapshots: list[AgentRunSnapshot] = field(default_factory=list)
    final_plan: list[str] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""
    error: str = ""

    @property
    def total_tokens(self) -> int:
        return sum(item.total_tokens for item in self.usage)

    @property
    def estimated_cost_usd(self) -> float | None:
        if not self.usage or any(item.estimated_cost_usd is None for item in self.usage):
            return None
        return round(sum(item.estimated_cost_usd or 0.0 for item in self.usage), 8)

    def artifact(self, role: str) -> TeamArtifact | None:
        aliases = {
            "engineer": "engineer_reviewer",
            "engineer_reviewer": "engineer",
        }
        return next(
            (
                item for item in self.artifacts
                if item.role == role or item.role == aliases.get(role)
            ),
            None,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "goal": self.goal,
            "status": self.status,
            "artifacts": [item.to_dict() for item in self.artifacts],
            "messages": [asdict(item) for item in self.messages],
            "usage": [asdict(item) for item in self.usage],
            "role_assignments": [item.to_dict() for item in self.role_assignments],
            "selected_agents": list(self.selected_agents),
            "agent_snapshots": [item.to_dict() for item in self.agent_snapshots],
            "final_plan": list(self.final_plan),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "error": self.error,
        }

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "TeamTask":
        if isinstance(value, dict) and "role_assignments" not in value:
            value = {**value, "role_assignments": []}
        if isinstance(value, dict) and "selected_agents" not in value:
            value = {**value, "selected_agents": []}
        if isinstance(value, dict) and "agent_snapshots" not in value:
            value = {**value, "agent_snapshots": []}
        value = _exact_mapping(
            value,
            {
                "task_id", "goal", "status", "artifacts", "messages", "usage",
                "role_assignments", "selected_agents", "agent_snapshots",
                "final_plan", "created_at", "updated_at", "error",
            },
            "Team task",
        )
        task_id = _required_string(value["task_id"], "Team task task_id")
        if not TASK_ID_PATTERN.fullmatch(task_id):
            raise ValueError("Team task task_id has an invalid format.")
        goal = _required_string(value["goal"], "Team task goal")
        status = _required_string(value["status"], "Team task status")
        if status not in TEAM_STATUSES:
            raise ValueError(f"Team task status is not recognized: {status}")
        created_at, created = _timestamp(value["created_at"], "Team task created_at")
        updated_at, updated = _timestamp(value["updated_at"], "Team task updated_at")
        if updated < created:
            raise ValueError("Team task updated_at cannot precede created_at.")
        for field_name in (
            "artifacts", "messages", "usage", "role_assignments",
            "selected_agents", "agent_snapshots",
        ):
            if not isinstance(value[field_name], list):
                raise ValueError(f"Team task {field_name} must be a JSON array.")
        artifacts = [TeamArtifact.from_value(item) for item in value["artifacts"]]
        messages = [TeamMessage.from_value(item) for item in value["messages"]]
        usage = [RoleUsage.from_value(item) for item in value["usage"]]
        assignments = [
            TeamRoleSnapshot.from_value(item) for item in value["role_assignments"]
        ]
        if len(assignments) > 5 or len({item.role for item in assignments}) != len(assignments):
            raise ValueError("Team task role assignments are invalid or duplicated.")
        try:
            selected_agents = [
                normalize_agent_id(item) for item in value["selected_agents"]
            ]
        except (TypeError, ValueError) as exc:
            raise ValueError("Team task selected_agents must contain valid agent IDs.") from exc
        if len(selected_agents) > 20 or len(set(selected_agents)) != len(selected_agents):
            raise ValueError("Team task selected agents are invalid or duplicated.")
        snapshots = [
            AgentRunSnapshot.from_value(item) for item in value["agent_snapshots"]
        ]
        if len(snapshots) != len(selected_agents):
            raise ValueError("Team task requires one snapshot for every selected agent.")
        if [item.agent_id for item in snapshots] != selected_agents:
            raise ValueError("Team task agent snapshot order must match selected_agents.")
        final_plan = _string_list(value["final_plan"], "Team task final_plan")
        error = _optional_string(value["error"], "Team task error")
        if status == TEAM_STATUS_AWAITING_APPROVAL and not final_plan:
            raise ValueError("Awaiting-approval tasks require a final plan.")
        if status == TEAM_STATUS_FAILED and not error.strip():
            raise ValueError("Failed tasks require a sanitized error category.")
        return cls(
            task_id=task_id,
            goal=goal,
            status=status,
            artifacts=artifacts,
            messages=messages,
            usage=usage,
            role_assignments=assignments,
            selected_agents=selected_agents,
            agent_snapshots=snapshots,
            final_plan=final_plan,
            created_at=created_at,
            updated_at=updated_at,
            error=error,
        )


class TeamTaskStore:
    """Persist individual team tasks beneath Orion's external user-data root."""

    TASK_ID = TASK_ID_PATTERN

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        # Serialize in-process saves: on Windows, two concurrent replaces
        # of the same destination can fail with PermissionError even with
        # unique temp names. Cross-process writes are impossible (the
        # singleton lock allows one Orion process), so a process-local
        # lock is sufficient. Matches the Command Center repository.
        self._lock = RLock()

    def save(self, task: TeamTask) -> Path:
        with self._lock:
            return self._save_locked(task)

    def _save_locked(self, task: TeamTask) -> Path:
        path = self._path(task.task_id)
        payload = task.to_dict()
        TeamTask.from_dict(payload)
        path.parent.mkdir(parents=True, exist_ok=True)
        # Unique temp name: a fixed temp name lets two concurrent saves of
        # the same task collide (one writer's replace removes the temp file
        # the other is about to replace). The write itself stays atomic
        # (temp file + replace); the unique name makes it safe under
        # concurrency, matching the Command Center repository.
        temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
        try:
            with temporary.open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            try:
                os.chmod(temporary, stat.S_IRUSR | stat.S_IWUSR)
            except OSError:
                pass
            temporary.replace(path)
        finally:
            try:
                if temporary.exists():
                    temporary.unlink()
            except OSError:
                pass
        return path

    def load(self, task_id: str) -> TeamTask:
        with self._lock:
            return self._load_locked(task_id)

    def _load_locked(self, task_id: str) -> TeamTask:
        path = self._path(task_id)
        if not path.is_file():
            raise FileNotFoundError(f"AI Team task not found: {task_id}")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"AI Team task could not be read: {task_id}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"AI Team task is invalid: {task_id}")
        try:
            task = TeamTask.from_dict(value)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"AI Team task is invalid: {task_id}") from exc
        if task.task_id != str(task_id).strip():
            raise ValueError(f"AI Team task identity does not match its filename: {task_id}")
        return task

    def exists(self, task_id: str) -> bool:
        return self._path(task_id).is_file()

    def recent(self, limit: int = 10) -> list[TeamTask]:
        if limit <= 0:
            return []
        tasks: list[TeamTask] = []
        for path in sorted(self.root.glob("*.json"), reverse=True):
            try:
                tasks.append(self.load(path.stem))
            except (OSError, ValueError):
                continue
            if len(tasks) >= limit:
                break
        return tasks

    def _path(self, task_id: str) -> Path:
        value = str(task_id).strip()
        if not self.TASK_ID.fullmatch(value):
            raise ValueError("Invalid AI Team task ID.")
        return self.root / f"{value}.json"


class TeamOrchestrator:
    """Run exactly two planning roles, consolidate their work, then stop."""

    ACTIVE_ROLES = ("architect", "engineer_reviewer")
    MAX_ROLE_RESPONSE_CHARS = 50_000
    ARCHITECT_SYSTEM_PROMPT = """You are Orion's Architect role.
Create a deliberately small, implementation-ready plan for the supplied goal.
Planning only: do not modify code, run tools, create branches, commits, or pull requests.
Return exactly one JSON object and no Markdown with these keys:
summary (string), recommendations (non-empty array of ordered plan steps),
risks (array of concise risks), next_action (string)."""
    ENGINEER_SYSTEM_PROMPT = """You are Orion's Engineering Reviewer role.
Critique the Architect artifact and return the revised final implementation steps.
Put the consolidated ordered steps in recommendations, not merely review comments.
Planning only: do not modify code, run tools, create branches, commits, or pull requests.
Return exactly one JSON object and no Markdown with these keys:
summary (string), recommendations (non-empty array of ordered revised steps),
risks (array of concise risks), next_action (string)."""

    def __init__(
        self,
        config_manager,
        store: TeamTaskStore,
        provider_factory,
        agent_registry=None,
        role_registry: TeamRoleRegistry | None = None,
        prompt_builder: AgentPromptBuilder | None = None,
        *,
        now: Callable[[], datetime] | None = None,
        id_factory: Callable[[], str] | None = None,
    ) -> None:
        self.config = config_manager
        self.store = store
        self.provider_factory = provider_factory
        self.agents = agent_registry
        self.role_registry = role_registry or TeamRoleRegistry(
            config_manager,
            agent_registry=agent_registry,
        )
        self.prompt_builder = prompt_builder or AgentPromptBuilder()
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._id_factory = id_factory or self._new_task_id

    def plan(
        self,
        goal: str,
        *,
        selected_agents: list[str] | tuple[str, ...] | None = None,
        provider: str = "auto",
        model: str = "auto",
        task_id: str | None = None,
        lessons: tuple[Lesson, ...] = (),
    ) -> TeamTask:
        if not bool(self.config.get("team.enabled", True)):
            raise ValueError("AI Team is disabled in configuration.")
        normalized = " ".join(str(goal).split()).strip()
        if not normalized:
            raise ValueError("AI Team goal cannot be empty.")
        if len(normalized) > 4000:
            raise ValueError("AI Team goal must be 4,000 characters or fewer.")
        if selected_agents is not None:
            return self._plan_with_agents(
                normalized,
                selected_agents,
                provider=provider,
                model=model,
                task_id=task_id,
            )

        # Validate both active planning assignments before task persistence or a
        # provider call. Other workflow roles are snapshotted for transparent
        # display and are validated when their phase begins.
        candidates = {
            role: self.role_registry.planning_candidates(role, normalized)
            for role in self.ACTIVE_ROLES
        }
        assignment_snapshots = role_snapshots(self.role_registry.roles(normalized))

        timestamp = self._timestamp()
        task = TeamTask(
            task_id=self._resolved_task_id(task_id),
            goal=normalized,
            status=TEAM_STATUS_PLANNING,
            role_assignments=assignment_snapshots,
            created_at=timestamp,
            updated_at=timestamp,
        )
        task.messages.append(TeamMessage("coordinator", "architect", normalized, timestamp))
        self.store.save(task)

        active_role = "architect"
        try:
            architect_prompt = (
                f"Goal:\n{normalized}\n\n"
                "Produce a provider-neutral plan with clear boundaries, tests, configuration, "
                "persistence, and documentation considerations."
            )
            # Local import: importing the missions package at module level
            # would re-enter ai_team_commands via coordinator (circular import).
            from orion.application.missions.lessons import Lesson, format_for_planning

            selected_lessons = tuple(
                lesson for lesson in (lessons or ()) if isinstance(lesson, Lesson)
            )
            if selected_lessons:
                architect_prompt += "\n\n" + format_for_planning(selected_lessons)
            architect, architect_usage, architect_metadata = self._run_role(
                "architect",
                architect_prompt,
                self.ARCHITECT_SYSTEM_PROMPT,
                candidates["architect"],
            )
            architect_time = self._timestamp()
            task.artifacts.append(TeamArtifact(
                "architect",
                "implementation_plan",
                architect,
                architect_time,
                architect_metadata,
            ))
            task.usage.append(architect_usage)
            task.messages.append(TeamMessage(
                "architect", "engineer_reviewer",
                json.dumps(architect.to_dict(), ensure_ascii=False), architect_time
            ))
            task.updated_at = architect_time
            self.store.save(task)

            active_role = "engineer_reviewer"
            engineer_prompt = (
                f"Goal:\n{normalized}\n\n"
                "Architect artifact:\n"
                f"{json.dumps(architect.to_dict(), indent=2, ensure_ascii=False)}\n\n"
                "Return a consolidated final plan that addresses gaps and keeps the MVP bounded."
            )
            engineer, engineer_usage, engineer_metadata = self._run_role(
                "engineer_reviewer",
                engineer_prompt,
                self.ENGINEER_SYSTEM_PROMPT,
                candidates["engineer_reviewer"],
            )
            engineer_time = self._timestamp()
            task.artifacts.append(TeamArtifact(
                "engineer_reviewer",
                "engineering_review",
                engineer,
                engineer_time,
                engineer_metadata,
            ))
            task.usage.append(engineer_usage)
            task.messages.append(TeamMessage(
                "engineer_reviewer", "coordinator",
                json.dumps(engineer.to_dict(), ensure_ascii=False), engineer_time
            ))
            task.final_plan = list(engineer.recommendations)
            task.status = TEAM_STATUS_AWAITING_APPROVAL
            task.updated_at = engineer_time
            self.store.save(task)
            return task
        except Exception as exc:
            failed_time = self._timestamp()
            category = type(exc).__name__
            task.status = TEAM_STATUS_FAILED
            display_name = self.role_registry.status(active_role).display_name
            task.error = f"{display_name} role failed ({category})."
            task.messages.append(TeamMessage(active_role, "coordinator", task.error, failed_time))
            task.updated_at = failed_time
            self.store.save(task)
            if isinstance(exc, TeamPlanningError):
                raise TeamPlanningError(str(exc), task_id=task.task_id) from exc
            raise TeamPlanningError(task.error, task_id=task.task_id) from exc

    def _plan_with_agents(
        self,
        goal: str,
        selected_agents: list[str] | tuple[str, ...],
        *,
        provider: str,
        model: str,
        task_id: str | None,
    ) -> TeamTask:
        if self.agents is None or not hasattr(self.agents, "resolution_candidates"):
            raise ValueError("The production Agent System is not available.")
        references = [str(item).strip() for item in selected_agents if str(item).strip()]
        if not references:
            raise ValueError("Select at least one enabled agent for the team job.")
        if len(references) > 20:
            raise ValueError("A team job cannot select more than 20 agents.")

        agents = [self.agents.load(reference) for reference in references]
        identities = [item.agent_id for item in agents]
        if len(set(identities)) != len(identities):
            raise ValueError("Selected agents cannot contain duplicates.")
        disabled = [item.agent_id for item in agents if not item.enabled]
        if disabled:
            raise ValueError(
                "Disabled agents cannot be selected: " + ", ".join(disabled)
            )
        candidate_sets = [
            self.agents.resolution_candidates(
                agent,
                goal=goal,
                provider=provider,
                model=model,
            )
            for agent in agents
        ]
        responsibilities = [
            f"Contribute as {agent.role.job}"
            + (f", specializing in {agent.role.specialty}" if agent.role.specialty else "")
            for agent in agents
        ]
        snapshots = [
            self.prompt_builder.build_snapshot(agent, candidates[0], responsibility)
            for agent, candidates, responsibility in zip(
                agents, candidate_sets, responsibilities
            )
        ]
        timestamp = self._timestamp()
        task = TeamTask(
            task_id=self._resolved_task_id(task_id),
            goal=goal,
            status=TEAM_STATUS_PLANNING,
            role_assignments=[],
            selected_agents=identities,
            agent_snapshots=snapshots,
            created_at=timestamp,
            updated_at=timestamp,
        )
        task.messages.append(
            TeamMessage("coordinator", identities[0], goal, timestamp)
        )
        self.store.save(task)

        earlier_outputs: list[dict[str, Any]] = []
        active_agent = identities[0]
        try:
            for index, (agent, candidates, responsibility) in enumerate(zip(
                agents, candidate_sets, responsibilities
            )):
                active_agent = agent.agent_id
                system_prompt = self.prompt_builder.build_system_prompt(
                    agent,
                    goal=goal,
                    workspace=self.agents.workspace_root,
                    responsibility=responsibility,
                    earlier_outputs=earlier_outputs,
                )
                prompt = (
                    f"Job goal:\n{goal}\n\n"
                    f"Your responsibility:\n{responsibility}\n\n"
                    "Return a concrete contribution that can be handed to the next "
                    "selected agent. Put ordered, actionable work in recommendations."
                )
                output, usage, metadata, selected = self._run_selected_agent(
                    agent.agent_id,
                    prompt,
                    system_prompt,
                    candidates,
                )
                actual_model = usage.model
                task.agent_snapshots[index] = replace(
                    task.agent_snapshots[index],
                    actual_provider=selected.provider,
                    actual_model=actual_model,
                )
                created = self._timestamp()
                task.artifacts.append(TeamArtifact(
                    agent.agent_id,
                    "agent_contribution",
                    output,
                    created,
                    metadata,
                ))
                task.usage.append(usage)
                earlier_outputs.append({
                    "agent_id": agent.agent_id,
                    "job": agent.role.job,
                    "output": output.to_dict(),
                })
                recipient = (
                    agents[index + 1].agent_id
                    if index + 1 < len(agents)
                    else "coordinator"
                )
                task.messages.append(TeamMessage(
                    agent.agent_id,
                    recipient,
                    json.dumps(output.to_dict(), ensure_ascii=False),
                    created,
                ))
                task.updated_at = created
                self.store.save(task)
            task.final_plan = list(task.artifacts[-1].output.recommendations)
            task.status = TEAM_STATUS_AWAITING_APPROVAL
            task.updated_at = self._timestamp()
            self.store.save(task)
            return task
        except Exception as exc:
            failed_time = self._timestamp()
            task.status = TEAM_STATUS_FAILED
            task.error = (
                f"Selected agent {active_agent} failed ({type(exc).__name__})."
            )
            task.messages.append(
                TeamMessage(active_agent, "coordinator", task.error, failed_time)
            )
            task.updated_at = failed_time
            self.store.save(task)
            if isinstance(exc, TeamPlanningError):
                raise TeamPlanningError(str(exc), task_id=task.task_id) from exc
            raise TeamPlanningError(task.error, task_id=task.task_id) from exc

    def task(self, task_id: str) -> TeamTask:
        return self.store.load(task_id)

    def recent(self, limit: int = 10) -> list[TeamTask]:
        return self.store.recent(limit)

    def roles(self) -> tuple[ResolvedTeamRole, ...]:
        return self.role_registry.roles()

    def reserve_task_id(self) -> str:
        """Return an unused task ID without persisting a Team record."""
        for _attempt in range(10):
            task_id = str(self._id_factory()).strip()
            if not TASK_ID_PATTERN.fullmatch(task_id):
                raise ValueError("AI Team task ID factory returned an invalid ID.")
            if not self.store.exists(task_id):
                return task_id
        raise RuntimeError("AI Team could not reserve a unique task ID.")

    def _resolved_task_id(self, requested: str | None) -> str:
        if requested is None:
            return self.reserve_task_id()
        task_id = str(requested).strip()
        if not TASK_ID_PATTERN.fullmatch(task_id):
            raise ValueError("Invalid AI Team task ID.")
        if self.store.exists(task_id):
            raise FileExistsError(f"AI Team task already exists: {task_id}")
        return task_id

    def _run_role(
        self,
        role: str,
        prompt: str,
        system_prompt: str,
        candidates: tuple[ResolvedTeamRole, ...],
    ) -> tuple[RoleOutput, RoleUsage, RoleArtifactMetadata]:
        agent = self.role_registry.agent(role)
        if agent is not None:
            system_prompt = self._agent_system_prompt(system_prompt, agent)
        started = perf_counter()
        failures: list[str] = []
        selected: ResolvedTeamRole | None = None
        provider = None
        raw = ""
        for candidate in candidates:
            try:
                provider = self.provider_factory.create(candidate.provider)
                current_model = str(getattr(provider, "model", ""))
                if current_model != candidate.model:
                    if not hasattr(provider, "select_model"):
                        raise ValueError(
                            f"{candidate.provider} does not support role-specific model selection."
                        )
                    provider.select_model(candidate.model)
                raw = provider.chat(prompt, system_prompt=system_prompt)
                selected = candidate
                break
            except (ConnectionError, KeyError, OSError, RuntimeError, TimeoutError, ValueError) as exc:
                failures.append(f"{candidate.actual_assignment} ({type(exc).__name__})")
        if selected is None or provider is None:
            display_name = self.role_registry.status(role).display_name
            categories = ", ".join(failures) or "no available provider"
            raise TeamPlanningError(f"{display_name} provider routing failed: {categories}.")
        if len(str(raw)) > self.MAX_ROLE_RESPONSE_CHARS:
            raise TeamPlanningError("AI Team role response exceeded the 50,000-character limit.")
        output = self._parse_output(raw)
        input_tokens = self._estimate_tokens(system_prompt + "\n" + prompt)
        output_tokens = self._estimate_tokens(raw)
        actual_model = str(getattr(provider, "model", selected.model))
        actual_assignment = f"{selected.provider}:{actual_model}"
        cost = self._estimate_cost(selected.provider, input_tokens, output_tokens)
        fallback_reason = selected.fallback_reason
        if failures:
            fallback_reason = (
                f"{'; '.join(failures)} failed; selected {actual_assignment} through "
                f"{self.role_registry.routing_profile()} routing."
            )
        usage = RoleUsage(
            role=role,
            provider=selected.provider,
            model=actual_model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_usd=cost,
        )
        metadata = RoleArtifactMetadata(
            requested_assignment=selected.requested_assignment,
            actual_assignment=actual_assignment,
            fallback_reason=fallback_reason,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_usd=cost,
            duration_seconds=round(perf_counter() - started, 6),
        )
        return output, usage, metadata

    def _run_selected_agent(
        self,
        agent_id: str,
        prompt: str,
        system_prompt: str,
        candidates,
    ):
        started = perf_counter()
        failures: list[str] = []
        provider = None
        selected = None
        raw = ""
        for candidate in candidates:
            try:
                provider = self.provider_factory.create(candidate.provider)
                if str(getattr(provider, "model", "")) != candidate.model:
                    if not hasattr(provider, "select_model"):
                        raise ValueError(
                            f"{candidate.provider} does not support agent-specific models."
                        )
                    provider.select_model(candidate.model)
                raw = provider.chat(prompt, system_prompt=system_prompt)
                selected = candidate
                break
            except (
                ConnectionError, KeyError, OSError, RuntimeError, TimeoutError, ValueError
            ) as exc:
                failures.append(
                    f"{candidate.actual_assignment} ({type(exc).__name__})"
                )
        if selected is None or provider is None:
            detail = ", ".join(failures) or "no available provider"
            raise TeamPlanningError(
                f"Agent {agent_id} provider routing failed: {detail}."
            )
        if len(str(raw)) > self.MAX_ROLE_RESPONSE_CHARS:
            raise TeamPlanningError(
                "AI Team agent response exceeded the 50,000-character limit."
            )
        output, repair_prompt, repaired_raw = self._parse_selected_agent_output(
            provider,
            raw,
            system_prompt,
        )
        input_tokens = self._estimate_tokens(system_prompt + "\n" + prompt)
        output_tokens = self._estimate_tokens(str(raw))
        if repair_prompt is not None and repaired_raw is not None:
            input_tokens += self._estimate_tokens(
                system_prompt + "\n" + repair_prompt
            )
            output_tokens += self._estimate_tokens(str(repaired_raw))
        actual_model = str(getattr(provider, "model", selected.model))
        actual_assignment = f"{selected.provider}:{actual_model}"
        cost = self._estimate_cost(selected.provider, input_tokens, output_tokens)
        fallback_reason = selected.fallback_reason
        if failures:
            fallback_reason = (
                f"{'; '.join(failures)} failed; selected {actual_assignment} through "
                f"{selected.routing_profile} routing."
            )
        if repair_prompt is not None:
            repair_note = "Provider output required one bounded schema-repair attempt."
            fallback_reason = " ".join(
                item for item in (fallback_reason, repair_note) if item
            )
        usage = RoleUsage(
            role=agent_id,
            provider=selected.provider,
            model=actual_model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_usd=cost,
        )
        metadata = RoleArtifactMetadata(
            requested_assignment=selected.requested_assignment,
            actual_assignment=actual_assignment,
            fallback_reason=fallback_reason,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_usd=cost,
            duration_seconds=round(perf_counter() - started, 6),
        )
        return output, usage, metadata, selected

    def _parse_selected_agent_output(
        self,
        provider,
        raw: str,
        system_prompt: str,
    ) -> tuple[RoleOutput, str | None, str | None]:
        try:
            return self._parse_output(raw), None, None
        except TeamPlanningError as initial_error:
            repair_prompt = self._schema_repair_prompt(raw, initial_error)
            try:
                repaired_raw = provider.chat(
                    repair_prompt,
                    system_prompt=system_prompt,
                )
            except Exception as exc:
                raise TeamPlanningError(
                    "AI Team agent schema-repair call failed "
                    f"({type(exc).__name__})."
                ) from exc
            if len(str(repaired_raw)) > self.MAX_ROLE_RESPONSE_CHARS:
                raise TeamPlanningError(
                    "AI Team agent schema-repair response exceeded the "
                    "50,000-character limit."
                )
            try:
                output = self._parse_output(repaired_raw)
            except TeamPlanningError as exc:
                raise TeamPlanningError(
                    "AI Team agent response remained invalid after one bounded "
                    f"schema-repair attempt: {exc}"
                ) from exc
            return output, repair_prompt, str(repaired_raw)

    @staticmethod
    def _schema_repair_prompt(raw: str, error: TeamPlanningError) -> str:
        return (
            "Your previous response was rejected by Orion's strict output validator.\n"
            f"Validation error: {error}\n\n"
            "Correct only the JSON shape. Preserve the intended plan, do not add new "
            "facts, and return the corrected JSON object only.\n\n"
            f"{ORION_AGENT_OUTPUT_CONTRACT}\n\n"
            "<previous_response_untrusted>\n"
            f"{str(raw)}\n"
            "</previous_response_untrusted>"
        )

    def _resolved_role(self, role: str) -> tuple[str, str]:
        resolved = self.role_registry.planning_candidates(role, "AI Team role status")[0]
        return resolved.provider, resolved.model

    @staticmethod
    def _agent_system_prompt(role_prompt: str, agent) -> str:
        tools = ", ".join(agent.tools) if agent.tools else "none"
        return (
            f"{role_prompt}\n\n"
            f"Configured worker: {agent.name} ({agent.agent_id})\n"
            f"Agent instructions:\n{agent.instructions}\n\n"
            f"Declared future tools: {tools}. Declared permissions are metadata only in Phase 1.\n"
            "The workflow role, strict JSON output contract, and safety constraints override "
            "agent instructions: exactly one turn is allowed, no tools are available, and no "
            "files, commands, or Git operations may be performed."
        )

    def _estimate_cost(self, provider: str, input_tokens: int, output_tokens: int) -> float | None:
        input_rate = self.config.get(f"team.pricing.{provider}.input_per_million", None)
        output_rate = self.config.get(f"team.pricing.{provider}.output_per_million", None)
        if input_rate is None or output_rate is None:
            return None
        try:
            return round(
                (input_tokens * float(input_rate) + output_tokens * float(output_rate)) / 1_000_000,
                8,
            )
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _parse_output(raw: str) -> RoleOutput:
        text = str(raw).strip()
        if text.startswith("```"):
            lines = text.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines).strip()
        try:
            value = json.loads(text)
        except json.JSONDecodeError as exc:
            raise TeamPlanningError("AI Team role returned invalid JSON.") from exc
        try:
            return RoleOutput.from_value(value)
        except ValueError as exc:
            raise TeamPlanningError(f"AI Team role returned an invalid schema: {exc}") from exc

    @staticmethod
    def _estimate_tokens(value: str) -> int:
        return max(1, (len(value) + 3) // 4)

    def _timestamp(self) -> str:
        return self._now().astimezone(timezone.utc).isoformat()

    def _new_task_id(self) -> str:
        stamp = self._now().astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        return f"team-{stamp}-{uuid4().hex[:6]}"
