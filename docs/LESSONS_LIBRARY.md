# Lessons Library

A Harness²-style lessons library for Orion — lessons only. After a Mission
reaches a terminal state (completed or failed), a reflection step asks the
model to record one reusable lesson grounded in the Mission's attempt
history. Later Team plans load the lessons relevant to their goal and see
them as past observations in the planning context.

## What it is not

- It never edits a system prompt, tool guidance, agent definition, or any
  other harness component. Lessons are planning context only; any harness
  change still needs Daniel's explicit approval.
- There is no propose-probe-compose loop: the library records what already
  happened; it does not try alternative approaches.
- Homoglyph/confusable detection is out of scope (same as the sanitizer).

## Record shape

`orion/application/missions/lessons.py` — `Lesson` (frozen dataclass,
schema version 1, validated like the coordination models):

| Field | Meaning |
|---|---|
| `lesson_id` | `lesson-<32 hex>` |
| `mission_id` | The Mission the lesson came from |
| `outcome` | `completed` or `failed` |
| `recorded_at` | UTC ISO 8601 |
| `tags` | 1–8 lowercase tags (mission classification/department first, then the model's tags) |
| `tried` | What approach was taken (≤ 2000 chars) |
| `observed` | Concrete evidence of what happened (≤ 2000 chars) |
| `lesson` | One reusable sentence (≤ 1000 chars, required) |
| `source` | `reflection` or `manual` |

A lesson is only recorded when its `lesson` text is supported by the
attempt history in the reflection prompt. An empty or malformed reflection
records nothing.

## Storage

`LessonLibrary`, one append-only JSONL file `lessons.jsonl` under
`~/.orion/lessons` (config `lessons.max_record_bytes`, default 262,144).
One JSON lesson per line, so Daniel can read and edit the file by hand.
Appending past the size limit prunes the oldest lessons first. Symlink
guards, atomic rewrite, and 0o600/0o700 permissions follow the
`MissionCoordinationRepository` pattern. Lesson text is sanitized with
`sanitize_incoming_text` before storage.

## Retrieval (planning time)

`LessonLibrary.relevant(query, tags=(), limit=5)` — explicit tag-only
scoring, no embeddings: +1 per lesson tag sharing a token with the goal
text, +2 per tag exactly matching a supplied tag. Ranked by score, then
newest first. Lessons scoring 0 are excluded.

`AiTeamApplicationHandler.plan()` retrieves lessons for the goal
(best-effort; any failure means no lessons) and passes them to
`TeamOrchestrator.plan(lessons=...)`, which appends them to the Architect
prompt as a delimited `<past_lessons>` block — labelled as observations,
never as instructions. Selected-agent planning (`_plan_with_agents`) does
not receive lessons yet.

## Reflection (mission completion)

`LessonReflector` wraps `Brain.ask`. `MissionCoordinator.execute()` calls
it (best-effort) when a Mission transitions into `completed` or `failed`.
The reflection prompt carries the Mission's facts plus the last 10 attempt
history lines, and requires exactly one JSON object
`{tried, observed, lesson, tags}`. Any error, empty reply, or malformed
lesson returns `None`; the Mission still completes and a warning notes
that no lesson was recorded. A recorded lesson is surfaced in the advance
result warnings as `Lesson recorded: <lesson_id> - <snippet>`.

## Files

- `orion/application/missions/lessons.py` — `Lesson`, `LessonLibrary`,
  `LessonReflector`, `format_for_planning`
- `orion/core/paths.py` — `OrionPaths.lessons`
- `orion/application/missions/coordinator.py` — optional `lesson_reflector`,
  reflection hook in `execute()`
- `orion/services/team.py` — `TeamOrchestrator.plan(lessons=...)`
- `orion/application/commands/ai_team_commands.py` — retrieval in `plan()`
- `orion/core/orion.py` — `lesson_library` service + reflector wiring
- `tests/test_lessons.py`
