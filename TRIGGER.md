# TRIGGER

Activate the organization by typing **exactly one** of these:

    napiszmy world class research paper

…or the workflow phrasing:

    create a workflow: world-class research paper

…or run the slash command:

    /world-class-paper [optional one-sentence domain]

Then give **ONE sentence** with the area/domain when the orchestrator asks.
Everything else (structure, plan, research, draft, validation, production, the
publication package) is run autonomously by the orchestrator per
`WORLDCLASS_RESEARCH_ORG.md` (hardened by `...RESEARCH_ORG_SPEC.md`) and `CLAUDE.md`,
stopping only at the **4 EiC checkpoints** (§W.6): P1 Thesis Lock, P3
Pre-registration, P6 Internal-review, P8 Submit.

## Production mode

- Run on **Opus 4.8 + `/effort ultracode`** (xhigh reasoning + **Dynamic Workflows**).
- The trigger may be a **sentence** (`napiszmy world class research paper`) **or** the
  **workflow** phrasing (`create a workflow: world-class research paper`) — both enter the
  same orchestration.
- The **orchestrator is the main session**, not a subagent. The other **38 roles** are
  subagents in `.claude/agents/` (all `model: opus`).
- Expect: the **first Dynamic Workflow** shows a preview + confirmation prompt; Dynamic
  Workflows **use far more tokens** than a normal session (expected at hundreds of parallel
  subagents).

## Single-agent invocation (legacy / manual)

    claude --agent orchestrator "napiszmy world class research paper"

> Note: in production the orchestrator runs as the main `ultracode` session driving the
> 38 subagents, not as a standalone `--agent` process.

## Scope (honest, §W.9)

Autonomy reaches a **submission-ready package** (manuscript + reproducible code + figures +
cover letter + rebuttal kit + release package). It does **not** include the actual "submit"
click, real external human peer review, or any acceptance guarantee. `peer-reviewer-sim`
prepares you for review; it does not replace it.
