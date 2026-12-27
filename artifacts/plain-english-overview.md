# mprovenAI in plain English — 2-minute guide

If you have never written a line of code or opened a terminal, this guide is for you. It explains what **mprovenAI** does, why it is built this way, and how to read the rest of this portfolio without getting lost in engineering jargon.

---

## 1. What mprovenAI is (and why it exists)

**mprovenAI** is an AI assistant system designed so everyday, non-technical people can build and verify software safely — without having to read code or trust a single AI blindly.

Today, most AI coding tools work like a student who writes an essay and then grades their own homework. They can sound confident even when something quietly broke, a requirement was missed, or an unsafe shortcut slipped in.

mprovenAI exists to replace guesswork with visible proof:

- **No single AI is trusted on its own.** Every proposed change is inspected by a separate, independent AI before it is accepted.
- **Safety rules run automatically.** Deterministic checks verify formatting, boundaries, and privacy rules on every step.
- **You stay in control.** If anything breaks, the system rolls it back automatically, and saving changes still requires human approval.

---

## 2. How it works in 3 simple steps

### Step 1: Describe the goal in plain English
You explain what you want accomplished in everyday language.

- Instead of improvising from scratch, mprovenAI looks up the matching built-in rulebook.
- That rulebook defines the exact inputs, safety boundaries, and definition of "done" before any AI starts working.

### Step 2: Two-AI cross-check
One AI drafts the work, and a separate AI from a different provider checks it for mistakes.

- Because the checker is independent from the drafter, errors and blind spots are caught early instead of being rubber-stamped.
- Both the draft and the review are recorded so every decision can be inspected later.

### Step 3: Automated safety checks + automatic undo
Before anything is kept, fast automated guardrails verify every change against strict rules.

- If a check fails or a regression appears, the system triggers an automatic undo so your project stays clean and unchanged.
- Even when every automated check passes, saving verified changes still requires human approval.

---

## 3. Everyday translation table

Technical reviewers, fellowship committees, and developers look for exact engineering terms. Whenever you see one of those terms in this portfolio or in the main repository, here is what it means in everyday language:

| Plain English | Technical term used in the repo | What it means for you |
| --- | --- | --- |
| **Automated safety checks** | Deterministic gates | Fast, predictable rules that verify work before and after an AI runs, with zero guesswork. |
| **Two-AI cross-check** | Drafter-Checker-Gate loop | One AI proposes a change, a separate independent AI inspects it, and a safety gate decides whether it passes. |
| **Automatic undo** | Atomic auto-revert | If a proposed change breaks anything, it is rolled back cleanly in one step so nothing is left half-finished. |
| **Built-in rulebooks** | Declarative JSON catalogs | Structured, human-readable rule files that define which skills, models, and safety checks are allowed. |
| **Trick-test quality checks** | Paired clean+poisoned canaries | Matched pairs of good and intentionally flawed test cases that prove the checker catches real mistakes instead of blindly saying "yes." |
| **Your own computer + free cloud AI** | Local GPU + multi-provider cloud routing | Runs private work on your own computer's graphics card alongside cataloged cloud AI providers when needed. |

---

## 4. Where to go next

Ready to explore further? Choose the starting point that matches what you want to see:

- **Visual portfolio overview:** Visit the [GitHub Pages overview](https://markprovenzano.github.io/markprovenzano/) for a clean summary of live verification status, how the system works, and featured guides.
- **60-second verification walkthrough:** Open [`artifacts/verification-walkthrough.md`](verification-walkthrough.md) to see how reviewers independently confirm the live test results and quality checks in about a minute.
- **Public source repository:** Explore the open-source [`mprovenAI` repository on GitHub](https://github.com/markprovenzano/mprovenAI) (Apache-2.0 licensed) to inspect the built-in rulebooks, automated safety checks, and release history.

> **What is coming next:** Right now, mprovenAI is focused on proving rock-solid reliability under the hood. A simple point-and-click interface is planned once core reliability milestones finish, so anyone will be able to use it without ever opening a terminal.
