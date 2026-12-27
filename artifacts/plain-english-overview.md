# mprovenAI — 2-minute overview

You do not need a software engineering background to follow what **mprovenAI** does or why it is built the way it is. This short guide walks through the core idea, how work moves through the system, and how the technical terms in this repository map to everyday language.

---

## 1. What mprovenAI is and why I built it

**mprovenAI** is a dynamic multi-model system that turns basic plans into verified, complex software.

Most AI coding tools hand an entire task to a single model and ask you to trust the output. When something quietly breaks, a requirement gets dropped, or a shortcut slips through, the same model rarely catches its own mistake.

mprovenAI takes a different approach:

- **Dynamic model selection instead of a fixed setup.** Rather than locking into one model or a hardcoded pair, mprovenAI draws from local GPU hardware and cloud pools spanning hundreds of candidate models.
- **Measured routing per task slice.** Empirical evaluation data and RL/ML routing select the best model, role, skills, and tools for each small piece of work.
- **Independent verification with a safety net.** Every slice is checked by an independent model from a different provider, verified by automated safety rules, rolled back automatically if anything regresses, and held for human approval before saving.

---

## 2. How it works in 3 steps

### Step 1: Turn a basic plan into small, verifiable slices
Start by outlining what you want built.

- mprovenAI breaks the goal into small, focused slices and matches each slice to a built-in rulebook.
- That rulebook defines the expected inputs, safety boundaries, and exit criteria before any model runs.

### Step 2: Dynamically route each slice
For every slice, mprovenAI uses live telemetry and RL/ML routing to assemble the right execution setup on the fly.

- It chooses the best model from local GPU hardware or multi-provider cloud pools, along with the right role, skills, and tools for that specific step.
- Every routing choice and outcome is logged so future runs get sharper based on real evidence rather than guesswork.

### Step 3: Independent review, automated guardrails, and automatic rollback
Before any change is kept, it passes through multiple layers of verification.

- A separate model from another provider reviews the drafted work independently to catch blind spots and defects.
- Fast automated safety checks verify formatting, boundaries, and rules; if anything fails or regresses, the system triggers an automatic rollback so the project stays clean.
- Even after every check passes, saving verified changes still requires human approval.

---

## 3. Everyday translation table

Engineering reviewers and developers expect exact terminology. Whenever you run into one of these phrases in this portfolio or the main repository, here is what it means:

| Everyday phrase | Technical term in the repo | What it means |
| --- | --- | --- |
| **Automated safety checks** | Deterministic gates | Fast, predictable rules that verify work before and after a model runs, with zero guesswork. |
| **Independent cross-provider review** | Drafter-Checker-Gate loop | One model drafts a slice, an independent model from another provider reviews it, and a safety gate decides whether it passes. |
| **Automatic undo** | Atomic auto-revert | If a proposed change breaks anything, it rolls back cleanly in one step so nothing is left half-finished. |
| **Built-in rulebooks** | Declarative JSON catalogs | Structured, human-readable files that define allowed skills, models, roles, tools, and safety checks. |
| **Trick-test quality checks** | Paired clean+poisoned canaries | Matched pairs of sound and intentionally flawed test cases that verify reviewers catch real defects instead of rubber-stamping. |
| **Dynamic compute cloud** | Local GPU + multi-provider cloud routing | Combines private local GPU hardware with cataloged cloud model pools so each slice runs where it performs best. |

---

## 4. Where to go next

- **Visual portfolio overview:** Visit the [GitHub Pages overview](https://markprovenzano.github.io/markprovenzano/) for live verification status, the verification pipeline, and featured artifacts.
- **60-second verification walkthrough:** Open [`artifacts/verification-walkthrough.md`](verification-walkthrough.md) to independently confirm the live test results and quality checks in about a minute.
- **Public source repository:** Browse the open-source [`mprovenAI` repository on GitHub](https://github.com/markprovenzano/mprovenAI) (Apache-2.0) to inspect the declarative catalogs, deterministic gates, and release history.

> **What is next:** Right now, the focus is proving rock-solid reliability and routing quality under the hood. Once core reliability milestones are complete, a simple point-and-click interface is planned so anyone can go from a basic plan to verified software without touching a terminal.
