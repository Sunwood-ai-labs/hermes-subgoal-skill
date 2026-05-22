# Hermes Subgoal Skill

Codex skill for delegating QA-gated work to Hermes Agent through `/goal`.

Use it when Codex should act as commander and reviewer while Hermes performs the delegated implementation, investigation, report, or verification work.

The workflow requires:

- a concrete mission
- a low-granularity QA inventory
- explicit allowed and forbidden paths/actions
- Hermes-written output artifacts
- Codex review and redelivery when QA items fail

The local wrapper lives at `scripts/hermes-subgoal`.

