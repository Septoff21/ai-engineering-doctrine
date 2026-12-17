# AI Engineering Doctrine

> **"Whoever wrote the code never marks its own homework."**
>
> A practical engineering playbook and mechanical guardrail kit for building reliable, verifiable systems with autonomous AI agents.

---

## Why This Exists

Most AI-assisted coding workflows fail in predictable ways:
1. **Self-grading bias** — Asking the same agent session that wrote the code *"Did you break anything?"* almost always returns *"Everything looks good!"*
2. **Plausible fabrication** — Agents extrapolate unverified test passes, silent fallbacks, or hallucinated metrics when verification isn't enforced mechanically.
3. **Rule drift & secret leaks** — Fast iteration without pre-commit guards leaks tokens, mutates generated artifacts by hand, or skips tests.

I am not a traditional hand-coder — I am an **AI-native systems practitioner** who treats AI agents as an engineering team governed by **separation of duties, evidence-first checklists, and deterministic gates**.

---

## Core Architecture

```mermaid
flowchart LR
    I["Human Intent & Hard Rules"] --> S["Declarative Spec / Plan"]
    S --> B["Builder Agent<br/>(Writes code & tests)"]
    B --> G["Mechanical Pre-Commit Gate<br/>(Secrets · Tests · Artifact Hash)"]
    G --> A["Independent Grader Session<br/>(Fresh context, reads diff + logs only)"]
    A -->|Evidence verified| P["Production / Merge"]
    A -->|Missing proof| B
```

---

## The Five Non-Negotiable Rules

1. **Builder Never Grades Itself** — Every meaningful diff is reviewed by a *separate* agent session with fresh context that only sees the diff, tests, and raw command output.
2. **Optimized ≠ Validated** — Passing a happy-path run or tuning parameters is not validation. Every claim requires reproducible evidence after the final edit.
3. **Zero Silent Fallbacks** — Never mask missing data, failed assertions, or broken integrations with mock placeholders or relaxed thresholds.
4. **Mechanical Over Verbal** — Never rely on an agent "remembering" rules. Enforce secrets, forbidden files, and fast tests in git hooks (`scripts/precommit_guard.py`).
5. **Immutable Audit Trail** — Decisions, failed experiments, and rule changes are logged chronologically so future sessions never repeat solved mistakes.

---

## Included Tools & Templates

| File | Purpose |
|---|---|
| [`AUDIT_CHECKLIST.md`](AUDIT_CHECKLIST.md) | 20-point evidence-first verification checklist for human-AI code & quant reviews |
| [`scripts/precommit_guard.py`](scripts/precommit_guard.py) | Standalone zero-dependency Python pre-commit gate (secret regexes, forbidden files, test runner) |

### Quick Usage (Pre-Commit Guard)

```bash
python scripts/precommit_guard.py --staged
```

---

## Author

Built by **DM ([Septoff21](https://github.com/Septoff21))** · Interactive Profile: **[septoff21.github.io](https://septoff21.github.io/)**
