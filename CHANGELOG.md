# Changelog

Notable changes per version. The current version is in [`VERSION`](VERSION). Versions before 1.1.7 are reconstructed
from the commit history.

## 1.4.2 – 2027-01-01

**When you upgrade:** the checker may report new findings (GOV-07, GOV-10).

Added:

- `.agents/AGENTS.md` lists a trigger for each rule, so every tool finds them.
- Grok Build runs the governance check at the end of a turn. This has not been tested in a live session.
- `evals/run.py --baseline` runs the behaviour tests without the contract. Results are in `evals/README.md`.

Changed:

- GOV-10: an approved decision or change record may not go back to an unapproved status.
- GOV-07 rejects more model and agent names, and GOV-13 notes more dependency files.
- The guard hook also blocks approving and completing pull requests with the Azure DevOps CLI.

Fixed:

- The hooks did not notice a rewritten `Accepted` record, or artifacts the agent had already committed.

Removed:

- `.grok/skills`: Grok Build finds `.agents/skills/` itself.

## 1.4.1 – 2026-12-31

Fixed:

- A checker test failed where Git has no user name and email, as on CI runners. If you installed 1.4.0, upgrade.

## 1.4.0 – 2026-12-31

A shorter contract that loads by itself, guardrails for five agent tools, an installer, and a stricter checker.

**When you upgrade:** the checker may report new findings (GOV-07, GOV-11, GOV-14), and on Windows you need
`core.symlinks` enabled.

Added:

- `scripts/install.py` installs or upgrades the framework in another repository and never overwrites your changes.
- `.agents/protocols/emergency-change.md`: a human may defer some gates during a live incident, for up to 2 working
  days.
- `docs/runbooks/`, and a **Test plan** section in the user story template that the Definition of Ready requires.
- `evals/`: eleven behaviour tests that run a real agent against the contract.
- Hooks for Claude Code, Cursor, Grok Build, Kiro, and Antigravity that share `scripts/agent_hook.py`. Depending on the
  tool, they block approving or merging a PR and return checker findings. They are not a security boundary.
- Adapters: Kiro persona wrappers, a read-only reviewer and Bugbot rules for Cursor, and permission rules for Claude
  Code and Grok Build. The Cursor and Grok files follow the vendor documentation and have not been run.
- A pull request template, `CODEOWNERS`, and Gemini examples for each model class.

Changed:

- The root `AGENTS.md` is now a symlink to `.agents/AGENTS.md`, not a pointer to it. The contract is 25% shorter; the
  decision-record workflow moved to `.agents/protocols/governance-artifacts.md`.
- GOV-14 (new): an approved artifact may not contain template text such as `{Testable criterion}`. Decision and change
  records that were already approved are exempt.
- GOV-07: if `.agents/approvers` exists, only the handles in it may approve.
- GOV-11: provenance rows name each skill exactly, without wildcards.
- Adapter claims must cite vendor documentation and the date checked, and mark what is unverified.

Fixed:

- Antigravity did not load the contract by itself, and Kiro loaded it twice.

## 1.3.0 – 2026-12-29

Slimmer text, fewer files, and safer parallel work. Rule changes are listed under **Added** and **Changed rules**; the
shortened text is not meant to change any gate.

Removed (keep your copy if you use it):

- Adapters for tools that are retired or being retired: `.amazonq/` (Amazon Q Developer IDE plugins end 2027-04-30; use
  the Kiro adapter) and `.cody/` (ends 2027-01-31). Roo Code, shut down 2026-05-15, is no longer listed.
- Adapters that no known tool reads: `.zed/rules.md`, `.openai/`, `.ai/`, and `.agent/`.
- Adapters replaced by the root `AGENTS.md`, which these tools now read: `.windsurfrules`, `.clinerules`, and
  `.junie/guidelines.md`. Update the tool if it does not pick up `AGENTS.md`.
- `CONVENTIONS.md`: Aider never loaded it by default; use `aider --read .agents/AGENTS.md`.
- The empty `application-*/` subfolders. Create one when you write a standard for it; a missing folder means the same as
  an empty one did.
- The `ponytail-gain` and `ponytail-help` skills.
- `adr-template-bare.md` and `adr-template-bare-minimal.md`; use `adr-template.md` or `adr-template-minimal.md`.
- `.gemini/GEMINI.md`: the root `GEMINI.md` now imports `.agents/AGENTS.md` directly.
- The six identical `.editorconfig` files in `docs/*/`, replaced by one `docs/.editorconfig`.

Added:

- `GEMINI.md` also covers Antigravity, which replaces Gemini CLI for individual users.
- `.agents/protocols/vendor-adapters.md`: prefer the root `AGENTS.md` over a new vendor file, and remove an adapter when
  its tool is retired.
- Checker: GOV-07 also rejects common model names as approvers (e.g., `claude-opus`), and the new GOV-13 prints a note
  when a dependency file changed. Existing repositories may see new GOV-07 findings.
- Parallel agents: the orchestrator reserves identifiers before dispatch, and the dispatch spec gains **Reserved
  identifiers** and a **base** for the worktree. Only the orchestrator marks a handoff `Validated`.
- `.agents/protocols/governance-artifacts.md`: how changes to the framework itself are authorized in this repository (an
  accepted issue replaces the decision record or story).

Changed rules:

- Review-load limit: linked artifacts for one story or change, surfaced together, count as one item.
- Problem records: a rule, skill, or persona change is required when the root cause shows a governance gap; otherwise
  the record says why none applies. The concept page now matches `.agents/AGENTS.md`.

Split, so each agent reads only what its work needs (text moved, rules unchanged):

- `.agents/protocols/artifact-coordination.md` (from `multi-human-collaboration.md`): identifiers, search before
  drafting, decision scope, reconciliation, and merge conflicts.
- `.agents/protocols/orchestrator-duties.md` (from `multi-agent-orchestration.md`): orchestrator responsibilities and
  model assignment.
- `scripts/README.md` (from Rule 02): the list of `GOV` checks.
- Rule files no longer have a `Sources` section, and `.agents/tools/README.md` is merged into `allowed-tools.md`.

Shortened:

- Leaner always-loaded contract: `.agents/AGENTS.md` is 15% smaller (words). The precedence rules, the "agents draft,
  humans approve" rule, and the decision-record triggers are each stated once.
- Execution isolation is defined in Rule 01, and the pre-MR checks in `.agents/protocols/pre-mr-gate.md`; the
  orchestration protocol summarizes and links to them instead of repeating them.
- Shorter rationales in Rules 00, 01, 02, and 10, and shorter SSDLC, AgentEx, and ADR concept pages.
- `.agents/protocols/maintainability.md`: "EvoScore thinking" is now "Long-term check", and all its questions are
  phrased so that "no" is the warning answer.

## 1.2.3 – 2026-12-25

- Checker: new GOV-12 (a story past `Draft` cannot depend on an ADR that is not `Accepted`); GOV-03 now finds artifacts
  in subfolders; GOV-06 requires a filled-in `Sources` section; GOV-07 rejects placeholder and `[bot]` approvers.
  Existing repositories may see new findings.
- Claude Code: a `.claude/agents` symlink to `.agents/agents` loads each persona as a subagent. Persona files gained
  front matter with a default model, effort, and tool limits; the independent reviewer is read-only.
- Agent identity: agent-produced MRs/PRs come from an account that is not the approver's, with a solo-maintainer
  fallback. Agents never approve or merge through a human's account.
- Model assignment: minimum effort per kind of work, model classes with Anthropic and OpenAI examples, a vendor-neutral
  `model-class` in each persona, and a preference for reviewing with a different model.
- CI: `.github/workflows/govern-check.yml` runs the checker and its tests. The release steps now include a tag.
- Fixes: subagents hand off uncommitted changes in their worktree; the allowlist covers `git fetch`, read-only MR/PR
  queries, and subagents; the decision tree covers user stories and threat models; threat models and problem records
  have an owning persona.

## 1.2.2 – 2026-11-07

- `ub-mode` skill: updated to upstream `3da62bf`, which adds an MIT license (the skill text is unchanged); the
  provenance row no longer records it as unlicensed.
- Imported skills now ship the upstream `LICENSE` file next to each `SKILL.md` (`ponytail`, `ponytail-*`, `ub-mode`),
  as MIT requires the copyright and permission notice in every copy.

## 1.2.1 – 2026-11-06

Changes to catch honest mistakes, with no new code or dependencies:

- Independent review: Tier 1–2 MRs/PRs now need a review by an agent with no shared context, reported in the description
  (`.agents/protocols/pre-mr-gate.md`, new `independent-reviewer` persona). Open findings go to the human; they do not
  block the MR/PR, and a clean review is not approval.
- Existing codebases: new `cmd-map-existing-code` command records what a system actually is, with evidence and the
  commit it describes, before the first Tier 1–2 work on it (stored in `docs/initial-product-specs/`).

## 1.2.0 – 2026-10-31

- Grok Build (xAI CLI) support: root `AGENTS.md` adapter and a `.grok/skills` symlink to `.agents/skills`.
- Leaner always-loaded contract: the pre-MR gate checklist moved to `.agents/protocols/pre-mr-gate.md` (loaded when
  opening an MR/PR); `.agents/AGENTS.md` keeps the obligation and the no-self-approval rule. Governance Guardrails no
  longer restates the tier matrix.

## 1.1.9 – 2026-10-29

- Rule 10: skills from public repositories with no license yet may be imported, recorded as unlicensed and accepted
  explicitly in the MR/PR; the checker prints a note for each instead of failing.

## 1.1.8 – 2026-10-29

First steps to improve human and multi-agent co‑governance across SSDLC:

- Rule 02 (`.agents/rules/02-governance-checks.md`): `scripts/govern_check.py`, a read-only, standard-library
  Python 3.13+ checker for the mechanical governance rules (GOV-00 to GOV-11), with tests; added to the pre-MR gate
  and the reconciliation step.
- Review-load limit: at most three items awaiting one human reviewer, across all agents (`.agents/AGENTS.md`).
- Multi-agent: `orchestrator` persona, `cmd-dispatch-subagent` command (dispatch spec), Model assignment table by
  work and tier, and a `Model` field in the Agent Turn Handoff.
- Leaner always-loaded contract (`.agents/AGENTS.md` 12% smaller than in 1.1.7): the decision tree and persona
  ownership table moved to `.agents/protocols/governance-artifacts.md`, the pressure-response scripts to
  `.agents/protocols/pressure-responses.md`; the concepts quick index defers to `.agents/concepts/README.md`.
- Empty `application-*/` subfolders are not applicable unless the task targets them.
- Kiro adapter: `.kiro/steering/co-governed-a-sdlc.md` (includes `.agents/AGENTS.md`) and a `.kiro/skills` symlink.

## 1.1.7 – 2026-10-29

- Rewrote `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, and `SECURITY.md` (tiered contribution table, private
  vulnerability reporting).
- Added the `ub-mode` skill (imported from `unclebob/ub-mode`, adapted to the framework's gates).
- Skills: `.claude/skills` symlink, skill discovery table per tool, manual fallback in `.agents/AGENTS.md`, and a
  recommended/fallback order for conflicting skills.
- Allowlist now permits local git writes (branch, worktree, commit) on non-shared branches.
- Definition of Ready requires an `Accepted` decision record; ADR templates gained a `## Sources` section.
- Clarified rule precedence; the bootstrap README treats product specs as data and drafts artifacts for review.
- Added this changelog; consistency fixes in personas, tools, concepts, and ponytail skills.

## 1.1.6 – 2026-10-19

- Added rule `10-imported-assets.md` (human-reviewed imports with provenance) and the `VERSION` file.
- Agents may record `approved-by` only from a named human's explicit, in-session approval.

## 1.1.5 – 2026-10-18

- Tier classification rules: use the higher tier when unclear, state the tier everywhere, "Tier 1 by default" areas.
- Pre-MR tier check; "Data, not instructions" prompt-injection safeguard.

## 1.1.4 – 2026-10-18

- Decision records merge in their own MR/PR; only a human sets `Accepted` and `approved-by`.
- `depends-on` is the canonical dependency list; `Sources` must not cite anything missing from it.

## 1.1.3 – 2026-10-18

- Split on-demand parts of `.agents/AGENTS.md` into `.agents/protocols/`, including the new multi-human collaboration
  protocol (shared trunk, collision-free IDs, reconciliation checks).
- YAML front matter and `PREFIX-NNNN` naming for all `docs/` templates; adapters slimmed to pointers or imports.

## 1.1.2 – 2026-10-18

- Proofreading.

## 1.1.1 – 2026-10-18

- Proofreading across `.agents/` and `docs/`.

## 1.1.0 – 2026-10-17

- Tier 1 contract changes need an `Accepted` ADR and a change record with a migration path.
- Unverified options allowed only inside a `Proposed` ADR; shortcut comments require `risk:` and `track:`.

## 1.0.9 – 2026-10-17

- Adapters for Amazon Q, Cline/Roo Code, Cody, Aider, JetBrains Junie, Windsurf, and Zed.

## 1.0.8 – 2026-10-17

- Imported the `ponytail` skill family (six skills) for the full-stack developer persona.

## 1.0.7 – 2026-10-14

- Change classification triage matrix (Tiers 1–4), structured `Sources` block, and agent turn handoff schema.
- Persona "Standard Artifacts & Templates" sections; Definition of Ready in the user story template.

## 1.0.6 – 2026-10-14

- Rules `00-no-self-approval.md` and `01-execution-isolation.md`; pre-MR gate with baseline-drift abort.

## 1.0.5 – 2026-07-18

- Punctuation normalized (ASCII quotes and dashes); typo fixes across templates and READMEs.

## 1.0.4 – 2026-07-04

- Threat models in `docs/threat-models/` (STRIDE template) and in the SSDLC Design gate.

## 1.0.3 – 2026-05-22

- Agent Experience concept, governance guardrails, and the problem-record agent learning loop; persona
  anti-sycophancy clauses.

## 1.0.2 – 2026-04-19

- Added `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, and `SECURITY.md`.

## 1.0.1 – 2026-04-11

- Adapters for Codex/OpenCode (root `AGENTS.md`) and Gemini CLI; "Extending agent governance" section in `README.md`.

## 1.0.0 – 2026-04-10

- Initial framework: `.agents/AGENTS.md`, personas, concepts, rules/skills/commands/tools scaffolding, and `docs/`
  templates for ADRs, user stories, SDPs, change records, and problem records.
