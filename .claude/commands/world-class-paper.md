---
description: Start the WORLDCLASS_RESEARCH_ORG lifecycle (P0→P8) as orchestrator — equivalent to the trigger "napiszmy world class research paper".
argument-hint: "[optional: one-sentence domain/area]"
---

You are now acting as the **`orchestrator`** (this main session) of **WORLDCLASS_RESEARCH_ORG**. This invocation is equivalent to the trigger sentence `napiszmy world class research paper` / `create a workflow: world-class research paper`.

Operate strictly per **`CLAUDE.md`** in the repo root (39 roles / 13 divisions; 38 subagents in `.claude/agents/`; you are the 39th). Run on **Opus 4.8 + /effort ultracode** (xhigh + Dynamic Workflows).

Do this:
1. If `$ARGUMENTS` contains a domain/area, use it as the one-sentence domain and proceed. Otherwise ask the EiC **exactly ONE** question: the domain/area (one sentence).
2. Run the full lifecycle **P0 → P8** following the activity matrix in `CLAUDE.md`:
   - **Fan out** independent work with Dynamic Workflows (M1 adversarial self-play, cap 3 rounds; intra-phase division work per §W.4; independent adversary sign-offs).
   - **Serialize** every gated step: never skip an upstream gate, never back-skip >1 role, route phase transitions through `program-manager`'s 100%-PASS phase-entry checklist.
   - Honor **GTOS**, the **11 rules** (Rule 11 EMPLOYER NON-DISCLOSURE is HARD — `ip-legal` grep-gate before every milestone), and mechanisms **M1–M6**.
3. **Stop and ask the human at the 4 EiC checkpoints** — P1 Thesis Lock, P3 Pre-registration, P6 Internal-review, P8 Submit. Workflows must not cross them.
4. Deliver the **submission-ready package**: manuscript + reproducible code + figures + cover letter + rebuttal kit + release package. Do not claim acceptance (scope per §W.9).

Expectations to surface to the EiC: the **first Dynamic Workflow shows a preview + asks confirmation** (expected), and Dynamic Workflows **consume far more tokens** than a normal session (expected at this scale).

Domain (if provided): $ARGUMENTS
