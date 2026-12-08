# readme-loop

**Agree through the README. Implement freely. Demonstrate correctness through behavioral testing.**

readme-loop is a coding-agent skill for building and extending software from an
agreed user-facing contract. Its objective is minimum total engineering cost and
time to an appropriate, demonstrable level of correctness—not minimum coder
spending or maximum verification volume.

Readme-loop uses one agent, one continuing context, and one authorized
invocation to deliver the entire agreed scope. It is independent of spec-loop
and does not use its kit format or runner. Version 0.3.0 is a development
version, not a production-ready release.

## Install and start

Clone this repository and install for your chosen host:

```sh
git clone https://github.com/Version2beta/readme-loop.git
cd readme-loop
bash scripts/install.sh --pi       # or --claude or --codex
```

| Host | Installed directory | Invocation |
| --- | --- | --- |
| Pi | `~/.pi/agent/skills/readme-loop` | `/skill:readme-loop` |
| Claude Code | `~/.claude/skills/readme-loop` | `/readme-loop` |
| Codex | `~/.agents/skills/readme-loop` | `$readme-loop` |

The installer needs Bash and copies files only. It refuses existing destinations,
including symlinks; it does not install dependencies, change host settings, start
models or overwrite installed user work. To retry after a refusal or partial
copy, resolve any copy error, inspect the existing path, and move it to a
backup outside the skills directory before rerunning the installer. If it is a
symlink, move only the link. Installing from a clone gives that clone's revision,
not an assurance that GitHub contains unpublished local changes. If you already
use a symlink to a source checkout, updating that checkout updates the skill files
without reinstalling. In an active Pi session, use `/reload` to refresh skill
discovery.

Start a fresh agent session **in the project being built**, then ask:

```text
/skill:readme-loop Build the software promised by my README. Resolve only
consequential gaps, then implement and evaluate the full agreed scope.
Use internal milestones without stopping for approval after each one.
```

Use the invocation for your host. These are agent requests, not shell commands.
An existing approved README/scope does not need ritual reapproval. Discovery or
README approval alone still does not supply execution permissions; obtain any
missing authority once, not again at each internal milestone.

### Host controls and limits

No invocation argument, setting, or owner authorization within readme-loop can
permit delegation or secondary model calls. The skill is instructions, not a
runtime permission boundary. If a host exposes delegation or model tools,
readme-loop itself cannot disable them at invocation time.

Where available, use host controls before invoking the skill:

- **Pi:** Start with `pi --no-extensions --no-mcp --tools read,bash,edit,write` to
  exclude extension and MCP tools and limit the built-in tools. Invoke the
  installed skill in that session.
- **Claude Code:** Use `claude --tools "Bash,Edit,Glob,Grep,Read,Write,Skill"
  --strict-mcp-config` without adding MCP servers. The built-in tool allowlist
  omits the agent tool; review any remaining host integrations separately.
- **Codex:** Use `codex --disable multi_agent --disable multi_agent_v2` on
  versions that expose those flags. This disables the built-in multi-agent
  features, not configured integrations.

These controls narrow tool availability. They do not prevent Bash, a shell
command, or an integration from launching another agent or contacting a model
provider. Use only trusted deterministic commands and disable other model-capable
integrations as applicable. Readme-loop does not install a policy extension or
sandbox. Contract-required review does not authorize another agent or model call
from this run.

## The normal workflow

1. **Agree.** Discover root/module READMEs, resolve consequential ambiguity and
   establish the entire requested scope. Keep implementation freedom explicit.
   Separate existing behavior from desired promises and explicit future deferrals.
   Do not substitute a smaller checkpoint for a whole-product request. Before
   coding, check that every required acceptance step can run in its intended
   environment. Ask in one message for missing consequential permissions or
   resources, and raise newly discovered blockers promptly.
2. **Design tests.** The same agent derives meaningful tests from the approved
   README and incorporated contracts, preferably before implementing the
   affected behavior. Use project-native unit, behavioral, integration, and
   end-to-end tests where appropriate. Verify actual effects, including
   consequential failures and effects that must not happen.
3. **Implement.** Complete the agreed scope in the same context using ordinary
   coding tools and focused checks. The agent makes routine engineering
   decisions. Internal milestones do not trigger approval or partial delivery.
4. **Evaluate and correct.** Run the required tests on the candidate and inspect
   actual results. Correct defects and rerun affected checks in the same session.
   Preserve accepted requirements and regression coverage. If a test is wrong,
   explain the correction against the agreed contract; do not weaken it to pass.
   A serious unresolved defect blocks acceptance.
5. **Deliver.** Report what ran, what it demonstrated, what remains unverified,
   and spending and time where available.

The same agent owns the run through verification and correction. Do not switch
contexts or hand work to another agent. Host-managed compaction and interruption
recovery may preserve and resume the same run. Interrupt the owner only for a
consequential authority, safety, feasibility, or resource blocker. Report unmet
scope as partial or blocked, not complete.

The operational instructions are in [SKILL.md](SKILL.md). This is an agent-guided
workflow, not a README watcher or background orchestration service.

### Acceptance without extra gates

Automated behavioral tests are the default acceptance mechanism. The implementing
agent designs and implements the tests, runs them, evaluates the results, corrects
defects, and delivers. Reproducible results do not require independently authored
tests, a separate acceptance owner, a reviewer session, or an explicit PASS
message. Independent review is optional and proportionate to risk, unless the
approved project contract explicitly requires it. The owner may arrange it
outside the run. If required review is missing, report acceptance as blocked;
do not hand off implementation. Optional review does not gate delivery.

A separate `SPEC.md`, supplied stubs, task manifest, copied runner, and elaborate
evidence packets are **not entry requirements**. Use existing project commands
and records. Module READMEs, precise supporting schemas and additional
qualification are useful only where they remove material uncertainty.

For difficult behavior, use a small deterministic oracle where it provides
useful evidence. Do not build a separate reference implementation.

## Minimum engineering and user experience standard

Make the user's work easier, safer, and more certain. The front end meets user
needs; the back end enforces business rules and protects data integrity. This
applies to graphical interfaces, commands, libraries, and APIs without
requiring separate layers. Both domains—and readme-loop itself—must be simple,
secure, and demonstrably correct. Review implementation clarity and trust
boundaries as well as testing visible behavior.

Agree on who needs to do what and under which conditions. Make ordinary tasks
findable and accessible, protect user work and control, and show what actually
happened. Treat failure and refusal as user journeys. For example, keep a draft
after an interrupted save, distinguish an unconfirmed save from a completed
one, and give the user a clear next step.

Use these questions to spot coverage gaps in consequential user tasks and
at the code, trust, and maintenance boundaries that support them:

1. **User journey:** Can the intended user find, complete, and recover the task
   without unnecessary help? Use observation of representative users when
   needed to establish usability.
2. **Interface behavior:** Do controls and feedback help the user before,
   during, and after the action, including during failure and recovery?
3. **Authoritative outcome:** Do the actual effects match the contract and what
   the interface reports, including what must not change?
4. **Implementation quality:** Is the implementation appropriately simple,
   secure, and demonstrably correct? Inspect the code for clarity and ownership,
   and test relevant boundaries, invariants, and failure behavior.
5. **Developer experience:** Can another developer find the contract, safely
   make and review a focused change, and reproduce the checks without the
   original conversation? Keep essential decisions and evidence in the project
   for people and agents alike. Agent success does not demonstrate human
   maintainability.

These questions guide testing and evidence; they are not separate gates. Report
material gaps rather than treating one kind of evidence as proof of another. See
[the skill's testing guidance](SKILL.md#2-establish-behavioral-acceptance).

## Incremental development

The README is a living contract. Use the same workflow to add, change, clarify
or retire requirements in an existing project. Compare the previously accepted
contract, the current README and the implementation to identify what actually
changes, what stays the same and what was never fulfilled.

Reuse decisions, implementation and acceptance checks where they still apply.
Derive tests for new or changed behavior, preferably before implementing it.
Preserve unchanged obligations and regression coverage. Removing a promise is not
by itself permission to remove working functionality, break compatibility or
delete data.

Complete the entire agreed increment in one invocation. In the delivery report,
distinguish newly verified behavior from earlier evidence, outstanding
requirements and regressions. See
[the skill instructions](SKILL.md#incremental-development).

## Single-pass checks

Prefer native commands. The optional helper requires Python 3.9+, Bash and a
POSIX system; it introduces no third-party packages:

```sh
python3 /path/to/readme-loop/scripts/check.py \
  --cwd /path/to/project --timeout 300 -- \
  'go test -race ./...' \
  'go vet ./...'
```

Each quoted argument is one trusted deterministic shell command. Do not pass
commands that launch agents or call models. Commands run in order, at
most once each; a failure stops later checks. `--timeout` is a positive finite
per-command limit in seconds, not a global deadline or spending control. Exit
0 means all supplied commands exited 0; timeout is 124, invalid invocation is 2,
and interruption exits 128 plus the signal number. Other command failures retain
their exit status (signal deaths use 128 plus the signal number). These codes can
overlap: a command that itself exits 124 also returns 124. The `FAIL`, `TIMEOUT`
and `INTERRUPTED` diagnostic labels distinguish those outcomes. Progress
diagnostics identify checks by their position in the supplied command list
without echoing command text; command output still passes through unchanged.
A `PASS check` diagnostic means only that the command exited zero; read the
native test results to see what ran and what passed.

The helper does not call models, format, commit, discard, create logs or decide
which tests establish acceptance. Commands inherit process permissions and may
write files or use the network; this is **not a sandbox**. On timeout/interruption
it terminates the command's process group, but descendants that escape that
group are not contained. Cleanup runs before diagnostics so a closed diagnostic
stream does not skip it. Cleanup keeps the group leader unreaped through the
last signal to avoid reusing its process-group identity. On macOS, `ps` is used to
confirm the kernel's zombie-only-group `EPERM` case; a live or uninspectable group
still reports cleanup failure without losing the timeout or interruption exit
status. Check for partial effects before retrying after a timeout or
interruption. If cleanup fails, also check for remaining processes. Even
successful cleanup is not a rollback. On normal command exit, background
services are not stopped automatically; commands must own their cleanup. Run only authorized checks in an appropriate workspace. Verify
collection and source state separately; a no-tests exit 0 is not qualified
behavioral acceptance. Do not put secrets in command arguments or test output.

## Authority, safety and useful evidence

README approval is not permission for commits, discards, installation, remote
changes, production access, or spending. Honor existing explicit permissions,
preserve user work, and stop affected work when additional authority is needed.
Before paid work, establish the executing agent's model and billing route,
spending controls, and stop conditions. Reuse applicable answers,
including owner-confirmed external caps; do not ask for a duplicate cap.
Do not bypass host permissions.

Acceptance must cover meaningful effects without fixing incidental architecture.
Path protection is not process isolation. Security-sensitive or destructive
software needs verification and isolation appropriate to its consequences;
lightweight does not mean an unresolved safety defect can be accepted.

Record preparation, implementation, evaluation and correction cost/time
where available. Distinguish active work, idle waits and operator effort.
Unavailable values are unknown, not zero. Separate reported spending from
estimates and reservations. No claim of economic superiority follows from a
cheap coder run or a no-op benchmark.

## Local development and validation

Start with this README for the public contract and [`SKILL.md`](SKILL.md) for
agent instructions. The current workflow has only two executable tools:
[`scripts/install.sh`](scripts/install.sh) installs a local copy, and
[`scripts/check.py`](scripts/check.py) optionally runs trusted project checks.
Their matching `tests/test_*.py` files exercise the public commands. Run the
focused suites from the repository root:

```sh
python3 tests/test_install.py
python3 tests/test_check.py
```

They use disposable directories and scripted commands, not models. The check
helper has no application-stage benchmark yet. Packaging and local command tests
do not establish live host behavior, application correctness or lifecycle savings.
CI is configured to run the packaging and helper checks on Linux and macOS,
including a Python 3.9 job on Linux.

### Historical runner

The source repository retains `scripts/loop.sh`, its fixtures, and historical
records under `references/`. The old runner can launch model processes and is
not part of readme-loop. Neither the installed copy nor the CI skill archive
includes it or its fixtures. A symlink to the full source checkout still exposes
those source files; do not invoke the old runner as part of readme-loop.

For maintainers of the historical code, these separate source-checkout tests
use scripted responses, not models:

```sh
python3 tests/test_kit_format.py
python3 tests/test_runner_config.py
bash scripts/test_loop.sh
bash tests/run.sh
```

They require Git, jq, Python 3 and timeout/gtimeout; the toy suite also requires
Go and Perl. Mutation preparation uses a guarded literal byte replacement rather
than Bash 3.2's slow multibyte pattern replacement. All real/mutated cases retain
their assertions, each case has a 45-second outer deadline, and outer timeouts do
not qualify a mutation as caught. CI separates fixture and toy steps, reports
case progress, and caps the legacy job at 15 minutes.
`references/development-review.md` records earlier
maintenance and limited benchmarks, not validation of the current workflow or a
comparative result.

## Decisions and status

| Decision | Rationale | Status |
| --- | --- | --- |
| Develop readme-loop independently from spec-loop and SIE. | Keep its scope and costs accountable to this workflow. | Approved |
| README-first; automated behavioral tests by default; implementation freedom. | The approved contract defines success; the implementing agent owns testing and delivery. Independent review gates acceptance only when explicitly required by that contract. | Approved |
| Lightweight default; references, kits and stronger verification justified by risk/reuse rather than universally required. | Optimize total engineering effort and time to value. | Approved |
| Native checks, single-pass acceptance, same-session correction. | Remove routine repetition without treating incomplete evidence as success. | Approved |
| One agent and one continuing context through one authorized invocation and complete agreed deliverable. | Keep responsibility and accumulated context in the run; no delegation or internal approval gates. | Approved |

The skill documents the workflow for both new builds and incremental changes.
Automated checks exercise packaging, installation and the optional single-pass
helper without calling models. End-to-end acceptance in a live agent session,
including on an existing project, still awaits empirical validation. No
controlled framework comparison or measured end-to-end speedup is claimed.
Existing installed copies are not automatically updated.

## Background

[Readme Driven Development](https://tom.preston-werner.com/2010/08/23/readme-driven-development.html)
provides the starting idea: explain what the user should get before building it.
Readme-loop adds reproducible behavioral acceptance and bounded execution,
not a requirement to implement the product twice.
