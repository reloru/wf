# wf

Two workflows for Claude Code. They are separate and solve different problems.

- **WF1 — audit.** Claude Code's work gets reviewed by someone other than the
  instance that wrote it.
- **WF2 — usage.** Get more work done before hitting a usage limit.

Status: WF1 components built and measured. WF2 not started.

## Install

Clone anywhere and point Claude Code at it as a plugin, or copy the pieces:

```bash
cp agents/*.md ~/.claude/agents/
```

Agent definitions load at session start. Files copied mid-session are not
registered until the next session.

## WF1 components

| File | Layer | What it does |
| ---- | ----- | ------------ |
| `agents/diff-auditor.md` | L1 | Fresh-context, cross-model audit of a diff against a spec. Reports only defects carrying a concrete failure scenario and a demonstrated reachable path. |
| `agents/finding-refuter.md` | L2 | Adversarially tries to prove each finding wrong. Returns CONFIRMED / REFUTED / UNVERIFIABLE, preferring executed proof over argument. |

The auditor runs on a different model than the writer by design: it decorrelates
model-specific blind spots, and the cheaper auditor model costs less than the
writer's.

## testbed/

A fixture with known ground truth: 4 seeded defects, 2 baits that look like
textbook defects but are unreachable behind an upstream validator, and 1
defensible extra. See `testbed/GROUND-TRUTH.md` for the scoring rules and for
how to reconstruct the reviewable diff.

The baits are the point. The documented failure mode of an adversarial reviewer
is manufacturing findings, so the fixture measures false-positive rate, not just
recall.

## Measurements

See `docs/wf1-measurements.md` for run results, including a 5-replicate
agreement test.
