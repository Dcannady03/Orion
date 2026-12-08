"""Lessons library: record, reflection, retrieval, and planning injection."""
from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from orion.application.commands.ai_team_commands import (
    AiTeamApplicationHandler,
    TeamPlanRequest,
)
from orion.application.missions.coordinator import MissionCoordinator
from orion.application.missions.lessons import (
    Lesson,
    LessonLibrary,
    LessonReflector,
    format_for_planning,
)
from orion.services.team import TeamOrchestrator, TeamTaskStore
from tests.test_mission_coordinator_phase3 import MissionCoordinatorPhase3Fixture
from tests.test_team import FakeFactory, FakeProvider, FlatConfig, role_json


def _lesson(**overrides):
    value = {
        "schema_version": 1,
        "lesson_id": "lesson-" + "a" * 32,
        "mission_id": "mission-" + "b" * 32,
        "outcome": "completed",
        "recorded_at": "2026-12-06T22:00:00Z",
        "tags": ("docker", "windows"),
        "tried": "Pre-pulled images before compose.",
        "observed": "Compose failed without pre-pulled images.",
        "lesson": "Pre-pull images before running compose over SSH.",
        "source": "reflection",
    }
    value.update(overrides)
    return Lesson(**value)


def _mission(**overrides):
    value = {
        "title": "Upgrade the Docker stack",
        "mission_id": "mission-" + "c" * 32,
        "goal_text": "Upgrade the Docker stack on the server.",
        "classification": "Software Development",
        "department": "Engineering",
    }
    value.update(overrides)
    return SimpleNamespace(**value)


def _ask_json(**overrides):
    value = {
        "tried": "Pre-pulled images with a throwaway config.",
        "observed": "Compose failed without pre-pulled images.",
        "lesson": "Pre-pull images before running compose over SSH.",
        "tags": ["docker", "windows"],
    }
    value.update(overrides)
    return json.dumps(value)


class LessonTests(unittest.TestCase):
    def test_round_trip(self):
        lesson = _lesson()
        self.assertEqual(Lesson.from_value(lesson.to_dict()), lesson)

    def test_rejects_bad_outcome(self):
        with self.assertRaises(ValueError):
            _lesson(outcome="blocked")

    def test_rejects_control_characters(self):
        with self.assertRaises(ValueError):
            _lesson(lesson="Bad\x01lesson")

    def test_rejects_too_many_tags(self):
        with self.assertRaises(ValueError):
            _lesson(tags=tuple(f"tag-{index}" for index in range(9)))

    def test_rejects_empty_tags(self):
        with self.assertRaises(ValueError):
            _lesson(tags=())

    def test_rejects_bad_ids(self):
        with self.assertRaises(ValueError):
            _lesson(lesson_id="not-a-lesson-id")
        with self.assertRaises(ValueError):
            _lesson(mission_id="not-a-mission-id")

    def test_tags_are_normalized(self):
        lesson = _lesson(tags=("Docker!", "WINDOWS", "docker"))
        self.assertEqual(lesson.tags, ("docker", "windows"))

    def test_from_value_rejects_unknown_fields(self):
        value = _lesson().to_dict()
        value["surprise"] = True
        with self.assertRaises(ValueError):
            Lesson.from_value(value)


class LessonLibraryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "lessons"
        self.library = LessonLibrary(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_missing_file_reads_empty(self):
        self.assertEqual(self.library.all(), ())

    def test_append_and_read_round_trip(self):
        lesson = _lesson()
        path = self.library.append(lesson)
        self.assertEqual(path, self.root / "lessons.jsonl")
        self.assertEqual(self.library.all(), (lesson,))

    def test_append_sanitizes_invisible_characters(self):
        lesson = _lesson(
            lesson="Pre-pull\u200b images before running compose.",
            tried="Ran\u200d compose.",
            tags=("doc\u200bker", "windows"),
        )
        self.library.append(lesson)
        stored = self.library.all()[0]
        self.assertNotIn("\u200b", stored.lesson)
        self.assertNotIn("\u200d", stored.tried)
        self.assertEqual(stored.tags, ("docker", "windows"))

    def test_malformed_line_raises(self):
        self.root.mkdir(parents=True)
        (self.root / "lessons.jsonl").write_text(
            "{not json}\n", encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            self.library.all()

    def test_pruning_drops_oldest_past_the_cap(self):
        # Long text fields so each encoded line is large enough that a
        # two-line cap still clears the library's 4096-byte minimum.
        probe = _lesson(tried="t" * 1000, observed="o" * 1000)
        encoded = (
            json.dumps(
                probe.to_dict(),
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
                allow_nan=False,
            )
            + "\n"
        ).encode("utf-8")
        library = LessonLibrary(self.root, max_bytes=2 * len(encoded) + 10)
        for index in range(8):
            library.append(_lesson(
                lesson_id=f"lesson-{index:032x}",
                tried="t" * 1000,
                observed="o" * 1000,
            ))
        stored = library.all()
        self.assertEqual(len(stored), 2)
        self.assertEqual(
            [item.lesson_id for item in stored],
            [f"lesson-{index:032x}" for index in range(6, 8)],
        )

    def test_relevant_scores_and_orders(self):
        self.library.append(_lesson(
            lesson_id="lesson-" + "1" * 32,
            recorded_at="2026-12-01T10:00:00Z",
            tags=("docker", "windows"),
        ))
        self.library.append(_lesson(
            lesson_id="lesson-" + "2" * 32,
            recorded_at="2026-12-02T10:00:00Z",
            tags=("docker",),
        ))
        self.library.append(_lesson(
            lesson_id="lesson-" + "3" * 32,
            recorded_at="2026-12-03T10:00:00Z",
            tags=("postgres",),
        ))
        found = self.library.relevant("migrate the docker compose stack")
        self.assertEqual(
            [item.lesson_id for item in found],
            ["lesson-" + "2" * 32, "lesson-" + "1" * 32],
        )
        explicit = self.library.relevant(
            "migrate the docker compose stack", tags=("windows",)
        )
        self.assertEqual(
            [item.lesson_id for item in explicit],
            ["lesson-" + "1" * 32, "lesson-" + "2" * 32],
        )
        self.assertEqual(len(self.library.relevant(
            "migrate the docker compose stack", limit=1
        )), 1)
        self.assertEqual(self.library.relevant("unrelated knitting"), ())

    def test_relevant_rejects_bad_limit(self):
        with self.assertRaises(ValueError):
            self.library.relevant("docker", limit=0)

    def test_format_for_planning(self):
        block = format_for_planning((_lesson(),))
        self.assertIn("<past_lessons>", block)
        self.assertIn("</past_lessons>", block)
        self.assertIn("Pre-pull images before running compose over SSH.", block)
        self.assertIn("[docker, windows]", block)
        self.assertIn("not instructions", block)
        self.assertEqual(format_for_planning(()), "")

    def test_rejects_storage_inside_forbidden_root(self):
        with self.assertRaises(ValueError):
            LessonLibrary(
                Path(self.tmp.name) / "repo" / "lessons",
                forbidden_root=Path(self.tmp.name) / "repo",
            )


class LessonReflectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.library = LessonLibrary(Path(self.tmp.name) / "lessons")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _reflector(self, ask):
        return LessonReflector(
            ask,
            self.library,
            clock=lambda: datetime(2026, 12, 6, 22, 30, tzinfo=timezone.utc),
            id_factory=lambda: "lesson-" + "d" * 32,
        )

    def test_valid_response_records_lesson(self):
        prompts: list[str] = []

        def ask(prompt):
            prompts.append(prompt)
            return _ask_json()

        lesson = self._reflector(ask).reflect(_mission(), "completed", ())
        self.assertIsNotNone(lesson)
        assert lesson is not None
        self.assertEqual(lesson.lesson_id, "lesson-" + "d" * 32)
        self.assertEqual(lesson.outcome, "completed")
        self.assertEqual(lesson.source, "reflection")
        self.assertEqual(
            lesson.tags,
            ("software-development", "engineering", "docker", "windows"),
        )
        self.assertEqual(self.library.all(), (lesson,))
        self.assertIn("Upgrade the Docker stack", prompts[0])

    def test_fenced_json_response_is_accepted(self):
        lesson = self._reflector(
            lambda prompt: "```json\n" + _ask_json() + "\n```"
        ).reflect(_mission(), "completed", ())
        self.assertIsNotNone(lesson)

    def test_malformed_response_records_nothing(self):
        lesson = self._reflector(lambda prompt: "not json").reflect(
            _mission(), "completed", ()
        )
        self.assertIsNone(lesson)
        self.assertEqual(self.library.all(), ())

    def test_ask_failure_records_nothing(self):
        def ask(prompt):
            raise RuntimeError("provider down")

        lesson = self._reflector(ask).reflect(_mission(), "completed", ())
        self.assertIsNone(lesson)
        self.assertEqual(self.library.all(), ())

    def test_empty_lesson_records_nothing(self):
        lesson = self._reflector(
            lambda prompt: _ask_json(lesson="")
        ).reflect(_mission(), "completed", ())
        self.assertIsNone(lesson)
        self.assertEqual(self.library.all(), ())

    def test_invalid_outcome_records_nothing(self):
        lesson = self._reflector(lambda prompt: _ask_json()).reflect(
            _mission(), "blocked", ()
        )
        self.assertIsNone(lesson)

    def test_invisible_characters_are_stripped(self):
        lesson = self._reflector(
            lambda prompt: _ask_json(lesson="Pre-pull\u200b images.")
        ).reflect(_mission(), "completed", ())
        self.assertIsNotNone(lesson)
        assert lesson is not None
        self.assertNotIn("\u200b", lesson.lesson)

    def test_attempt_history_reaches_prompt(self):
        prompts: list[str] = []
        history = (
            SimpleNamespace(audit=SimpleNamespace(
                capability_id="team.implement",
                state="succeeded",
                safe_message="Implementation complete.",
            )),
        )

        def ask(prompt):
            prompts.append(prompt)
            return _ask_json()

        self._reflector(ask).reflect(_mission(), "completed", history)
        self.assertIn("team.implement succeeded", prompts[0])
        self.assertIn("Implementation complete.", prompts[0])


class RecordingReflector:
    """Stand-in LessonReflector that records calls and returns a fixed lesson."""

    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self.lesson = None
        self.raise_error = False

    def reflect(self, mission, outcome, attempt_history=()):
        self.calls.append((mission, outcome, attempt_history))
        if self.raise_error:
            raise RuntimeError("reflection boom")
        return self.lesson


class LessonCoordinatorTests(MissionCoordinatorPhase3Fixture):
    """Reflection runs on completion and never blocks it."""

    def setUp(self) -> None:
        self.reflector = RecordingReflector()
        super().setUp()

    def _coordinator(self) -> MissionCoordinator:
        def attempt_id():
            self.attempt_number += 1
            return f"mission-attempt-{self.attempt_number:032x}"

        return MissionCoordinator(
            self.service,
            self.team_application,
            self.audit_repository,
            clock=self.clock,
            attempt_id_factory=attempt_id,
            lesson_reflector=self.reflector,
        )

    def test_completed_mission_reflects_one_lesson(self):
        self.reflector.lesson = _lesson(mission_id=self.mission.mission_id)
        self.to_final_review()
        _preview, result = self.final_review("accepted", note="Ship it.")
        self.assertEqual(result.new_status, "completed")
        self.assertEqual(len(self.reflector.calls), 1)
        mission, outcome, history = self.reflector.calls[0]
        self.assertEqual(mission.mission_id, self.mission.mission_id)
        self.assertEqual(outcome, "completed")
        self.assertTrue(history)
        self.assertTrue(
            any(
                warning.startswith("Lesson recorded: ")
                for warning in result.warnings
            )
        )

    def test_reflection_failure_does_not_block_completion(self):
        self.reflector.raise_error = True
        self.to_final_review()
        _preview, result = self.final_review("accepted", note="Ship it.")
        self.assertEqual(result.new_status, "completed")
        self.assertTrue(
            any(
                "could not be reflected" in warning
                for warning in result.warnings
            )
        )


class TeamPlanLessonsTests(unittest.TestCase):
    def build(self, root):
        defaults = {
            "team.enabled": True,
            "team.roles.architect.provider": "openai",
            "team.roles.architect.model": "configured-default",
            "team.roles.engineer.provider": "gemini",
            "team.roles.engineer.model": "configured-default",
            "team.roles.reviewer.provider": "configured-default",
            "team.roles.reviewer.model": "configured-default",
            "providers.default": "ollama",
            "providers.openai.model": "gpt-test",
            "providers.gemini.model": "gemini-test",
            "providers.ollama.model": "local-test",
            "team.pricing.openai.input_per_million": 1.0,
            "team.pricing.openai.output_per_million": 2.0,
            "team.pricing.gemini.input_per_million": 0.5,
            "team.pricing.gemini.output_per_million": 1.5,
        }
        architect = FakeProvider(
            "gpt-test",
            role_json(
                "Architecture ready",
                ["Add a provider-neutral service", "Add persistence tests"],
                ["Keep provider details isolated"],
                "Send plan to Engineering Reviewer",
            ),
        )
        engineer = FakeProvider(
            "gemini-test",
            role_json(
                "Plan reviewed and consolidated",
                ["Define the interface", "Implement the backend", "Add bounded tests"],
                ["Add timeout limits"],
            ),
        )
        factory = FakeFactory(
            {"openai": architect, "gemini": engineer, "ollama": architect}
        )
        orchestrator = TeamOrchestrator(
            FlatConfig(defaults),
            TeamTaskStore(Path(root) / "user" / "team" / "tasks"),
            factory,
            now=lambda: datetime(2026, 7, 17, 12, 0, tzinfo=timezone.utc),
            id_factory=lambda: "team-test-001",
        )
        return orchestrator, architect

    def test_plan_without_lessons_has_no_lessons_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            team, architect = self.build(tmp)
            team.plan("Plan a feature")
            prompt = architect.calls[0][0]
            self.assertNotIn("<past_lessons>", prompt)

    def test_plan_with_lessons_includes_delimited_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            team, architect = self.build(tmp)
            team.plan(
                "Migrate the docker compose stack",
                lessons=(_lesson(),),
            )
            prompt = architect.calls[0][0]
            self.assertIn("<past_lessons>", prompt)
            self.assertIn("</past_lessons>", prompt)
            self.assertIn(
                "Pre-pull images before running compose over SSH.", prompt
            )
            self.assertIn("[docker, windows]", prompt)

    def test_plan_ignores_non_lesson_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            team, architect = self.build(tmp)
            team.plan("Plan a feature", lessons=("not a lesson",))
            prompt = architect.calls[0][0]
            self.assertNotIn("<past_lessons>", prompt)


class HandlerPlanLessonsTests(unittest.TestCase):
    def _handler(self, root, *, library=None):
        defaults = {
            "team.enabled": True,
            "team.roles.architect.provider": "openai",
            "team.roles.architect.model": "configured-default",
            "team.roles.engineer.provider": "gemini",
            "team.roles.engineer.model": "configured-default",
            "team.roles.reviewer.provider": "configured-default",
            "team.roles.reviewer.model": "configured-default",
            "providers.default": "ollama",
            "providers.openai.model": "gpt-test",
            "providers.gemini.model": "gemini-test",
            "providers.ollama.model": "local-test",
            "team.pricing.openai.input_per_million": 1.0,
            "team.pricing.openai.output_per_million": 2.0,
            "team.pricing.gemini.input_per_million": 0.5,
            "team.pricing.gemini.output_per_million": 1.5,
        }
        architect = FakeProvider(
            "gpt-test",
            role_json(
                "Architecture ready",
                ["Add a provider-neutral service"],
                [],
                "Send plan to Engineering Reviewer",
            ),
        )
        engineer = FakeProvider(
            "gemini-test",
            role_json(
                "Plan reviewed and consolidated",
                ["Define the interface"],
                [],
            ),
        )
        factory = FakeFactory(
            {"openai": architect, "gemini": engineer, "ollama": architect}
        )
        team = TeamOrchestrator(
            FlatConfig(defaults),
            TeamTaskStore(Path(root) / "user" / "team" / "tasks"),
            factory,
            now=lambda: datetime(2026, 7, 17, 12, 0, tzinfo=timezone.utc),
            id_factory=lambda: "team-test-001",
        )
        runtime = SimpleNamespace(
            team=team, lesson_library=library, event_publisher=None
        )
        return AiTeamApplicationHandler(runtime), architect

    def test_plan_loads_relevant_lessons(self):
        with tempfile.TemporaryDirectory() as tmp:
            library = LessonLibrary(Path(tmp) / "lessons")
            library.append(_lesson())
            library.append(_lesson(
                lesson_id="lesson-" + "e" * 32,
                tags=("postgres",),
                lesson="Tune Postgres shared buffers first.",
            ))
            handler, architect = self._handler(tmp, library=library)
            result = handler.plan(TeamPlanRequest(
                goal="Migrate the docker compose stack to the new server"
            ))
            self.assertTrue(result.ok)
            prompt = architect.calls[0][0]
            self.assertIn(
                "Pre-pull images before running compose over SSH.", prompt
            )
            self.assertNotIn("Tune Postgres shared buffers first.", prompt)

    def test_plan_without_library_still_plans(self):
        with tempfile.TemporaryDirectory() as tmp:
            handler, architect = self._handler(tmp, library=None)
            result = handler.plan(TeamPlanRequest(goal="Plan a feature"))
            self.assertTrue(result.ok)
            self.assertNotIn("<past_lessons>", architect.calls[0][0])

    def test_plan_with_broken_library_still_plans(self):
        class BrokenLibrary:
            def relevant(self, *args, **kwargs):
                raise RuntimeError("library down")

        with tempfile.TemporaryDirectory() as tmp:
            handler, architect = self._handler(tmp, library=BrokenLibrary())
            result = handler.plan(TeamPlanRequest(goal="Plan a feature"))
            self.assertTrue(result.ok)
            self.assertNotIn("<past_lessons>", architect.calls[0][0])


if __name__ == "__main__":
    unittest.main()
