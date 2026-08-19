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

## Independence ladder

Which auditor you reach for, weakest separation to strongest:

| Tier | Auditor | Decorrelates |
| ---- | ------- | ------------ |
| 1 | Same model, fresh context | self-justification — it never sees the reasoning that produced the diff |
| 2 | Different Anthropic model (`model:` frontmatter) | model-specific blind spots, and costs less than the writer |
| 3 | **Different vendor** (Codex via `prompts/audit.md`) | training lineage. A bug no Claude model finds is invisible to tiers 1–2 |
| 4 | Non-LLM (tests, lint, typecheck in a Stop hook) | anything persuadable |

Tiers 1–2 are Claude-lineage, so measurements taken with them cannot detect a
defect that every Claude model misses. That is the specific gap tier 3 closes.

Tier 3 also runs on a separate usage quota, which makes audit the natural thing
to offload when Claude usage is the binding constraint.

## Running an audit anywhere

`prompts/audit.md` is the vendor-neutral prompt — no frontmatter, no tool names.
`agents/diff-auditor.md` is the Claude Code wrapper around the same text; keep
them in sync or cross-vendor comparison stops being a comparison.

```bash
bin/run-audit.sh codex  /tmp/wf1-testbed /tmp/wf1-testbed/SPEC.md "git diff HEAD" 3
bin/run-audit.sh claude /tmp/wf1-testbed /tmp/wf1-testbed/SPEC.md "git diff HEAD" 3
bin/score-audit.py out/*.md
```

Verify the two invocation lines marked `CHECK` in `run-audit.sh` before first
use. A wrong flag produces an empty audit that scores as 0 recall, which reads
like a model failure but is a harness failure.

## Scoring

`bin/score-audit.py` scores any auditor's output against the fixture's ground
truth and prints an agreement matrix across runs. Exit status is non-zero if any
run reported a bait.

It is a keyword heuristic, not a semantic judge, so it prints the matched
heading for every hit — treat a surprising score as a scorer bug until you have
read the evidence lines. It has been checked against the 5-replicate run in
`docs/wf1-measurements.md` and reproduces that matrix exactly.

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
