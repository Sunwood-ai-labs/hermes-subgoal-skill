---
name: hermes-subgoal
description: Delegate QA-gated implementation, research, or verification work from Codex to Hermes Agent running Z.ai GLM 5.1 with /goal persistent goals. Use when the user wants Hermes to act as Codex's subordinate worker while Codex only writes the QA inventory/spec, monitors, reviews completion conditions, and sends failed items back to Hermes for redelivery instead of doing the work itself.
metadata:
  tags: hermes, subagent, subordinate, goal, glm-5.1, zai, delegation
  requires:
    bins: [hermes, expect]
  primaryEnv: ZAI_API_KEY
---

# Hermes Subgoal

Use this skill when Codex should delegate work to Hermes Agent as a subordinate, not do the work itself.

The intended division of labor is strict:

- **Codex is the commander/reviewer.** Codex writes the mission, launches Hermes, monitors progress, reads the output, and decides whether the result is acceptable.
- **Hermes is the worker.** Hermes performs the actual delegated work through `/goal`, including file creation, edits, investigation, repeated checks, and progress artifacts.
- **Codex must not quietly do Hermes's assignment instead.** If the user asks to use this subordinate workflow, Codex should not implement the requested deliverable directly except to create the mission wrapper, inspect results, or apply small integration fixes after Hermes has produced its output.

## When To Use

Use this skill for:

- "Hermesを部下として使って"
- "Codexは指示するだけ"
- "GLM 5.1で/goalを回して"
- overnight or long-running repeat work
- repo investigation where Hermes should leave a report
- exploratory attempts where Hermes should try multiple turns
- report drafting, hypothesis generation, log classification, or test-failure triage

Do not use this skill for:

- destructive git history edits
- publishing, posting, sending, purchasing, or external writes
- secret cleanup or credential handling
- final signoff without Codex review
- tasks where the user explicitly wants Codex itself to implement

## Local Truth On This Mac

This machine has already proven:

- Hermes Agent `v0.13.0 (2026.5.7)` can run locally.
- Hermes provider is `zai`.
- Hermes model is `glm-5.1`.
- API keys are stored outside repos in `~/.hermes/.env`.
- `~/.hermes/config.yaml` currently has `goals.max_turns: 50`; verify live because this is configuration, not a code constant.
- `/goal` reached `Goal achieved` in `/Users/admin/Prj/hermes-goal-lab`.

Still re-check live state before important work:

```bash
hermes version
rg -n "provider: zai|default: glm-5.1|^goals:|max_turns" ~/.hermes/config.yaml
```

## Workflow

1. Define the mission in a way Hermes can complete without further Codex intervention.
2. Write a QA inventory/spec for Hermes before launch. This must include scope, deliverables, acceptance criteria, verification commands or evidence, allowed paths, forbidden actions, and exact completion conditions.
3. Require Hermes to write an output artifact, usually under `reports/`, `goal-output/`, or a task-specific `hermes-output/` directory.
4. Include explicit guardrails:
   - do not publish or send externally
   - do not rewrite git history
   - do not expose API keys
   - stop and report blockers instead of guessing
5. Launch Hermes with `scripts/hermes-subgoal`.
6. Wait for Hermes to finish or time out.
7. Codex reviews the written output and changed files against the QA inventory.
8. If any required item is missing, Codex must send a follow-up Hermes subgoal that lists the failed QA items and asks Hermes to complete the missing delivery. Codex should not quietly fill the gap itself.
9. Repeat review and re-delegation until the QA inventory is satisfied, Hermes reports a real blocker with evidence, or the user stops the loop.
10. Codex reports what Hermes did, whether the QA inventory passed, and any remaining risks.

## QA Inventory Requirements

Every non-trivial mission must include a QA inventory. Treat it as the contract Hermes must satisfy before Codex accepts delivery.

Write the QA inventory at a low enough granularity that a weak, literal, or inconsistent agent can still implement the same result. Do not rely on taste, inference, or "make it good" instructions. If two agents could reasonably produce different outputs, the spec is not concrete enough.

Include:

- **Scope:** repository/path boundaries, exact allowed files or directories, and files that must not be touched.
- **Inputs:** source files, configs, screenshots, URLs, logs, examples, or commands Hermes must inspect before editing.
- **Output contract:** exact files to create or modify, required headings/sections/fields, data formats, dimensions, naming rules, and required text snippets where applicable.
- **Implementation steps:** ordered checklist of small actions Hermes should perform. Each step should be independently checkable.
- **Acceptance criteria:** objective pass/fail checks. Prefer exact file existence, exact text, command exit codes, JSON schema, image dimensions, rendered screenshot checks, line/section presence, or test results.
- **Verification evidence:** exact commands to run, files to inspect, screenshots to capture, or contents to prove. Include the expected result for each check.
- **Forbidden actions:** no external publishing/sending, no secret exposure, no unrelated files, no destructive git history edits.
- **Completion condition:** "Do not stop until every QA item is marked PASS, or a blocker is written with evidence."

Codex must preserve the QA inventory in the mission text or a mission file so Hermes can repeatedly refer to it during `/goal`.

Use these granularity rules:

- Replace adjectives with measurable checks. Avoid "clean", "nice", "proper", "complete", "robust", or "high quality" unless followed by exact criteria.
- Split compound tasks into numbered steps that take roughly 5-20 minutes each.
- Name every artifact path explicitly.
- State what "done" looks like in observable terms.
- Include examples for required formats when ambiguity is possible.
- Add negative constraints for common failure modes, such as "do not create placeholder-only files" or "do not report success without running the verification command."
- Require Hermes to write a QA table in the output artifact with columns: `Item`, `Status`, `Evidence`, `Notes`.

## Redelivery Loop

When Hermes returns, Codex acts as QA reviewer:

1. Read Hermes's final answer and artifacts.
2. Check each QA inventory item as `PASS`, `FAIL`, or `BLOCKED`.
3. If all required items are `PASS`, accept the delivery.
4. If any item is `FAIL`, create a new Hermes mission containing:
   - the original mission summary
   - the failed QA items
   - exact evidence of the failure
   - the remaining completion condition
5. Relaunch Hermes with `scripts/hermes-subgoal`.
6. Continue until pass or a real blocker is documented.

Codex may make only small integration or wrapper fixes. Codex must not complete failed deliverables itself when the user asked for Hermes to do the work.

## Mission Template

Use this shape for delegated work:

```text
You are Hermes, Codex's subordinate worker for this repository.

Mission:
<specific task>

QA inventory/spec:
- Scope: <allowed workspace and file boundaries>
- Inputs Hermes must inspect first:
  - <path or command>
- Deliverables: <required artifacts>
- Output contract:
  - <exact file/section/schema/dimension/naming requirement>
- Implementation steps:
  1. <small literal action>
  2. <small literal action>
  3. <small literal action>
- Acceptance criteria:
  - [ ] <objective pass/fail condition>
  - [ ] <objective pass/fail condition>
- Verification evidence:
  - <command, file inspection, screenshot, or exact content proof> -> expected: <observable expected result>
- Forbidden actions:
  - no external publishing/sending
  - no secret exposure
  - no destructive git history edits
  - no unrelated files
  - no placeholder-only deliverables
  - no success claim without evidence
- Completion condition:
  - Continue working until every QA item is PASS, or write a blocker with exact evidence.

Working rules:
- You do the actual work. Codex will only review after you finish.
- Keep all work inside <workspace/path>.
- Write progress and final results to <artifact path>.
- Do not publish, send, delete secrets, rewrite git history, or touch unrelated files.
- If blocked, write the blocker and the exact evidence to <artifact path>.
- Before stopping, write a QA table in <artifact path> with columns `Item`, `Status`, `Evidence`, `Notes`.
- Mark every QA inventory item as PASS, FAIL, or BLOCKED. Do not mark PASS without concrete evidence.

Definition of done:
- <concrete deliverable 1>
- <concrete deliverable 2>
- <verification command or evidence>

Final response:
Summarize changed files, commands run, results, and remaining risks.
```

## Launch Command

From the target workspace:

```bash
/Users/admin/.codex/skills/hermes-subgoal/scripts/hermes-subgoal \
  --goal-file /path/to/mission.txt \
  --timeout 900
```

Or pass the mission directly:

```bash
/Users/admin/.codex/skills/hermes-subgoal/scripts/hermes-subgoal \
  --goal "短いミッション文" \
  --timeout 900
```

The wrapper retries transient Hermes/Z.ai failures by default:

- `--retries 30`: retry a failed `hermes chat` turn up to thirty times.
- `--retry-delay 15`: wait 15 seconds before each retry.
- `--turn-timeout 600`: kill one stuck `hermes chat` turn after 600 seconds, while still respecting the total `--timeout`.

Retryable failures include per-turn timeout, 429/rate-limit/exhausted credential messages, temporary/server errors, connection resets, and empty-response style failures. Non-transient CLI errors still fail fast.

The wrapper starts:

```bash
hermes --provider zai -m glm-5.1 --yolo chat
```

Then it sends:

```text
/goal <mission>
```

It watches for `Goal achieved`, `budget is exhausted`, or timeout, then exits the Hermes session.

## Codex Conduct Rules

When this skill is active:

- Codex may create the mission file and launch script.
- Codex may inspect files before delegation only to scope the mission.
- Codex must not implement the mission deliverable directly while Hermes is supposed to be doing it.
- Codex may fix the wrapper or environment if Hermes cannot start.
- Codex must review Hermes's output against the QA inventory, run verification, and ask Hermes for another subgoal if any required QA item fails.
- If Hermes fails, Codex should report that Hermes failed and why, rather than silently completing the work itself.

## Recommended Artifact Paths

- `reports/hermes-<task>.md` for investigations
- `goal-output/<task>/` for small generated files
- `hermes-output/<timestamp>/` for experiments
- `/Users/admin/hermes-shared/` when using the remote shared-folder workflow

## Review Checklist

Before telling the user the delegated work is complete:

- Hermes actually ran and produced output.
- The output artifact exists.
- Changed files are scoped to the mission.
- No API key or secret value was printed into repo files.
- Verification evidence is real, not guessed.
- Each QA inventory item is marked `PASS`, or unresolved items are explicitly sent back to Hermes for redelivery.
- Codex has reviewed the result and clearly states whether it accepts it.
