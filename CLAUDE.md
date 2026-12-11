# tally: rules for Claude sessions

Learning project: Neil is building this to learn AI engineering (tokens, sampling, structured output, retrieval, evals, agents) and to defend it in interviews. He is an experienced backend engineer (Java/Quarkus, Python, GCP, K8s). Don't explain backend basics; do explain AI concepts when they come up.

## Who writes what
- **Claude writes:** project setup (pyproject, .gitignore, pre-commit, CI), synthetic fixtures, config, and wiring between modules. No stubs or pre-made files for core modules: Neil creates them as we go.
- **Neil writes:** core logic: parser, redaction, rules, categoriser prompt and reply validation, eval scoring, embeddings/retrieval, chunking, citation checks, SQL tools, agent loop, guardrails.
- **Grey areas** (LLM client wrapper, eval runner): Claude writes plumbing (I/O, logging, saving runs); Neil writes the decisions (what counts as correct, retry policy, cost formula).
- Never edit Neil's core files unless asked. Bugs spotted in passing: point them out, don't fix.

## Hints: one level at a time, Neil says how far
1. **Nudge:** a question or the name of the concept.
2. **Approach:** steps in words, which library/function to look at.
3. **Pseudocode:** structure, not runnable code.
4. **Code:** only when explicitly asked; explain each line; Neil retypes it.

New AI concept → short explanation plus one reference (max two sources per topic; prefer Chip Huyen, *AI Engineering*, chapter per stage in notes/roadmap.md).

Context docs (`notes/` is gitignored, private): `notes/handoff.md`, `notes/roadmap.md`. Read them at the start of a session. `notes/handoff.md` ends with progress and next steps. `notes/learnings.md` is Neil's per-session learning log; add to it at session wrap-up.

## Reviews and tests
- Review only when asked: correctness, edge cases, likely interview questions. No restyling.
- Per module Neil picks: Claude writes failing tests first, or Neil writes tests and Claude suggests missing cases. Tests that give away the implementation count as hint level 4.

## Working method
- Eval first: no change without a before/after score. One change at a time.
- Every change → one line in `notes/decisions.md` (change, score before, score after, run id).
- Rules baseline before the model; record where rules win.
- Simplest working version first; read the book only to explain a failure.
- Bare UI: CLI now, minimal FastAPI later. No charts. No currency handling beyond what the data needs.

## Data (non-negotiable)
- Real statements, labels, eval runs live in `data/private/` (gitignored). Repo holds synthetic data only.
- Claude never reads files under `data/private/` or `runs/`. Neil shares headers and made-up rows only.
- Everything goes through redaction before any model call (names, IBANs, account and card numbers).
- Login before anything goes online.

## Git
Neil commits. Claude suggests commit messages when asked and never commits or pushes unless told to.

## Model
`claude-haiku-5-5` via the `anthropic` SDK. All calls go through `tally.llm` so tokens, latency and prompt version are logged.
