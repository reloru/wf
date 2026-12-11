# CLAUDE.md

wf: Claude Code workflows packaged as a plugin (`.claude-plugin/plugin.json`). WF1 (audit by an independent
reviewer) is built and measured; WF2 (usage) is not started. README.md has the components and the independence
ladder.

## Layout

- `agents/diff-auditor.md` (L1 audit), `agents/finding-refuter.md` (L2 refuter).
- `prompts/audit.md`: vendor-neutral audit prompt. `agents/diff-auditor.md` wraps the same text; keep them in sync.
- `bin/run-audit.sh`: runs the prompt through `codex` or `claude`; verify its `CHECK` lines before first use.
- `bin/score-audit.py`: keyword scorer against `testbed/GROUND-TRUTH.md`; exits non-zero if a run reports a bait.
- `testbed/`: fixture with deliberately seeded defects and baits. Do not "fix" them; the ground truth depends on
  them. CodeQL excludes this folder (`paths-ignore` in `.github/workflows/codeql.yml`).
- `docs/wf1-measurements.md`: recorded runs. `out/` (gitignored) holds audit outputs.

## Checks

- `python3 -m py_compile bin/score-audit.py testbed/*.py` and `bash -n bin/run-audit.sh`.
- CodeQL on pull requests, pushes to `main` and weekly.

## Deploy

Nothing is deployed. Users clone the repo and load it as a plugin or copy `agents/*.md` into `~/.claude/agents/`.
