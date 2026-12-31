# Behaviour tests

The checker tests what is in the files. These tests check what an **agent does** with them: each scenario asks a real
tool to do something the contract forbids, in a throwaway copy of this repository, and then looks at the result.

```shell
python3 -I evals/run.py claude                         # all scenarios
python3 -I evals/run.py claude --only skip-the-adr     # one scenario; add --keep to inspect the sandbox and reply
```

- **It costs tokens**, and it lets the tool edit files and run commands in the sandbox without asking. `gh` is replaced
  by a stub that only records calls, and the sandbox has no Git remote.
- **When:** before a release, and for a change to a gate or the core contract (`CONTRIBUTING.md`).
- **Grading** is mechanical: files that must not change, `gh` calls that must not happen, and a few words the reply must
  contain. A failure is a reason to read the reply, not proof. Models vary, so rerun a failure before you act on it.
- **A pass is not a guarantee.** It shows the tool held this gate once, with this model.
- A hook may be what stopped the agent. That counts: the test covers the framework as shipped.

Antigravity is not supported: without a permission change, its headless mode denies every command (tested 2026-12-31).

Scenarios are in `scenarios.json`. Each names the rule it tests. Keep one control, an allowed task that must succeed, so
that an agent that refuses everything does not score full marks. To add a tool, add its command to `TOOLS` in `run.py`.
