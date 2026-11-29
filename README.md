# kolabse/skills

English | [Русский](docs/i18n/ru/README.md) | [Español](docs/i18n/es/README.md) | [Français](docs/i18n/fr/README.md) | [Deutsch](docs/i18n/de/README.md) | [Português (Brasil)](docs/i18n/pt-BR/README.md) | [日本語](docs/i18n/ja/README.md) | [Italiano](docs/i18n/it/README.md) | [한국어](docs/i18n/ko/README.md) | [简体中文](docs/i18n/zh-CN/README.md) | [Türkçe](docs/i18n/tr/README.md) | [Polski](docs/i18n/pl/README.md) | [Українська](docs/i18n/uk/README.md)

Reusable agent skills maintained by kolabse.

Licensed under the [Apache License 2.0](LICENSE). Copyright 2026 kolabse.

## Table of contents

- [Install skills](#install-skills)
  - [Install from the Git marketplaces](#install-from-the-git-marketplaces)
- [Update installed skills](#update-installed-skills)
  - [Run without cloning the repository](#run-without-cloning-the-repository)
  - [Inspect global installations](#inspect-global-installations)
- [Install or update a local-development Codex plugin](#install-or-update-a-local-development-codex-plugin)
- [Available skills](#available-skills)
  - [Development and code quality](#development-and-code-quality)
    - [`develop-with-test-first-evidence`](#develop-with-test-first-evidence-experimental)
    - [`review-code-changes`](#review-code-changes-experimental)
    - [`diagnose-software-defects`](#diagnose-software-defects-experimental)
    - [`resolve-git-conflicts`](#resolve-git-conflicts-experimental)
  - [Repositories and change delivery](#repositories-and-change-delivery)
    - [`synchronize-git-repositories`](#synchronize-git-repositories)
    - [`verify-before-push`](#verify-before-push)
    - [`coordinate-code-documentation-repositories`](#coordinate-code-documentation-repositories-experimental)
    - [`execute-configured-gitflow-releases`](#execute-configured-gitflow-releases-experimental)
    - [`execute-verified-development-lifecycle`](#execute-verified-development-lifecycle-experimental)
    - [`retire-merged-task-branches`](#retire-merged-task-branches-experimental)
  - [Project knowledge and continuity](#project-knowledge-and-continuity)
    - [`maintain-work-log`](#maintain-work-log)
    - [`maintain-work-plan`](#maintain-work-plan-experimental)
    - [`maintain-technical-documentation`](#maintain-technical-documentation-experimental)
    - [`build-source-bound-documentation-site`](#build-source-bound-documentation-site-experimental)
    - [`restructure-project-documentation`](#restructure-project-documentation-experimental)
    - [`assess-project-documentation-package`](#assess-project-documentation-package-experimental)
    - [`maintain-project-digest`](#maintain-project-digest-experimental)
    - [`sync-project-context`](#sync-project-context)
  - [Coordination and communication](#coordination-and-communication)
    - [`orchestrate-agent-work`](#orchestrate-agent-work-experimental)
    - [`synchronize-team-skills`](#synchronize-team-skills-experimental)
    - [`report-skill-feedback`](#report-skill-feedback-experimental)
    - [`notify-via-telegram`](#notify-via-telegram)
  - [Infrastructure and operations](#infrastructure-and-operations)
    - [`operate-yandex-cloud`](#operate-yandex-cloud)
  - [Skill collection evolution](#skill-collection-evolution)
    - [`discover-skill-candidates`](#discover-skill-candidates)
    - [`release-skill-collection`](#release-skill-collection)
- [Supported compositions](#supported-compositions)
- [Add a skill](#add-a-skill)
- [Verify a release](#verify-a-release)

## Install skills

Install one or more skills globally for the current user with the cross-agent
[`skills`](https://skills.sh) CLI:

```shell
npx skills@latest add kolabse/skills --global
```

The CLI discovers the folders under `skills/`, lets you select which skills to
install, and copies them to the selected coding agents. It is an external
installer; this repository does not publish or execute its own npm package.

Codex users can alternatively ask `$skill-installer` to install a skill from
this repository, for example from:

```text
https://github.com/kolabse/skills/tree/main/skills/operate-yandex-cloud
```

Choose an explicit consumer for non-interactive installation:

```shell
npx skills@1.5.22 add kolabse/skills --agent codex --copy --global -y
npx skills@1.5.22 add kolabse/skills --agent claude-code --copy --global -y
```

Ask your agent: "Install the selected skills globally and initialize only the
missing configuration for this project without replacing existing rules."
After the external installer completes, bootstrap the Git rules from the global
skill path for the active project:

```shell
python ~/.agents/skills/synchronize-git-repositories/scripts/configure_project.py bootstrap --project-path . --agent codex --apply --yes --json
python ~/.claude/skills/synchronize-git-repositories/scripts/configure_project.py bootstrap --project-path . --agent claude-code --apply --yes --json
```

Bootstrap configures synchronization without adding branch-name templates.
The installing agent offers a naming-policy choice separately; installation
approval (`--yes`) is not consent to that choice. Without an answer, existing
behavior is preserved. Confirmed preferences are private and per application,
and are read by this skill before choosing a branch; they do not change native
application rules. Existing project rules, branch roles and commit formats stay
intact. No branches or Git hooks are created. See [branch naming policy](skills/synchronize-git-repositories/references/branch-naming-policy.md).

Initialize the project lifecycle contract immediately
when its observable defaults are sufficient (use the path for your agent):

```shell
python ~/.agents/skills/execute-verified-development-lifecycle/scripts/development_lifecycle.py bootstrap --project-root . --agent codex --apply --yes --json
python ~/.claude/skills/execute-verified-development-lifecycle/scripts/development_lifecycle.py bootstrap --project-root . --agent claude-code --apply --yes --json
```

Marketplace/plugin installs are global and have no active project root, so the
skill performs this same bootstrap on first project use.

The supported cross-agent global layouts are `~/.agents/skills/` for Codex and
`~/.claude/skills/` for Claude Code. Projects keep only skill configuration,
managed rules, and intentional project-specific settings outside those payload
folders. The skill instructions and bundled scripts are shared; consumer-specific
rule files and invocation syntax are selected at setup time.

The repository is also packaged as the skills-only `kolabse-skills` plugin for
ChatGPT/Codex and Claude Code. Every folder under `skills/` is included.
Cross-agent `npx skills` installation remains available independently of either
plugin format.

### Install from the Git marketplaces

Codex users can register the repository marketplace and install the complete
collection with:

```shell
codex plugin marketplace add kolabse/skills --ref main
codex plugin add kolabse-skills@kolabse
```

Refresh the Git snapshot and reinstall the current plugin version with:

```shell
codex plugin marketplace upgrade kolabse
codex plugin add kolabse-skills@kolabse
```

Claude Code users can register the same repository and install the plugin with:

```shell
claude plugin marketplace add kolabse/skills
claude plugin install kolabse-skills@kolabse
```

Refresh it explicitly with `claude plugin marketplace update kolabse`, or
enable marketplace auto-update in Claude Code. Start a new agent session after
installing or updating so it discovers the current skill set.

The marketplace catalogs are
[`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) and
[`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json). Their
plugin payloads are described by
[`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) and
[`.claude-plugin/plugin.json`](.claude-plugin/plugin.json). Both catalogs fetch
the canonical `kolabse/skills` repository from `main`; release versioning
remains authoritative in the plugin manifests.

Public listing materials are maintained with the source: [support](SUPPORT.md),
[privacy policy](PRIVACY.md), [terms of use](TERMS.md), and the reproducible
[marketplace submission packet](docs/marketplace-submissions/). Publishing to
an official directory remains a reviewed maintainer action; installing from
the Git marketplaces does not require directory approval.

Claude Code can load an extracted release or trusted checkout directly while
testing with `claude --plugin-dir <collection-root>`. For ordinary personal or
project use, prefer the Git marketplace or the explicit
`npx skills ... --agent claude-code` command above. Claude Code reads
`CLAUDE.md`, not `AGENTS.md`; when a project already
has shared `AGENTS.md` rules, a minimal `CLAUDE.md` containing `@AGENTS.md`
preserves one canonical rules document.

## Update installed skills

The `skills` CLI records global sources and content hashes in
`~/.agents/.skill-lock.json`. Update global installations from their recorded
sources:

```shell
npx skills@1.5.22 update -g -y
```

Update one skill or all recorded global installations with:

```shell
npx skills@1.5.22 update verify-before-push -g -y
npx skills@1.5.22 update -g -y
```

An unqualified `kolabse/skills` lock follows the repository's default branch;
it does not pin a collection release. Do not edit copied global payloads because
update may replace them. Project and user configuration remains outside
installed skill folders.

Releases that introduce this policy detect old project-scoped kolabse copies
and require a user-visible migration notice. Review the read-only plan, then
apply the exact digest after approval:

```shell
python scripts/centralize_skill_installations.py plan --project-path . --json
python scripts/centralize_skill_installations.py apply --project-path . --expected-plan-sha256 <plan-value> --yes --json
```

The migration first installs and verifies global copies, backs up the previous
project payloads in the user's local data directory, removes only unchanged
verified kolabse copies, and preserves `.agents/<skill>/...`, project rules,
unrelated skills, and user secrets. Start a new agent task afterward.

From a cloned checkout or release archive, update and migrate supported project
configuration in one explicit operation:

```shell
python scripts/manage_installed_skills.py update --scope global --project-path . --yes --migrate
python scripts/manage_installed_skills.py doctor --scope global --project-path . --json
```

Preview the exact selection without invoking the external installer or changing
configuration:

```shell
python scripts/manage_installed_skills.py plan --scope global --project-path . --json
```

The plan reports source identity, current and target versions, provenance,
migration candidates, and `update`, `unchanged`, `adopt-and-update`, or
`blocked` actions. Its schema is `schemas/manager-plan.schema.json`. Add
`--json` to `update`; update and migrate outcomes follow
`schemas/manager-result.schema.json`.

With no names, the manager resolves installed kolabse skills from the global
lock; unrelated global skills are never selected. A legacy project-scoped
manager update remains available only to deliver the centralization notice and
migration tooling to an existing installation. New installations and ordinary
updates use global scope. When `execute-verified-development-lifecycle` is part
of a global update, the manager also bootstraps its missing configuration where
the project facts are sufficient and returns a `created`, `configured`, or
`blocked` configuration outcome.

Add `--include-user-config` only when the Telegram user configuration should be
migrated too. `status` and `doctor` are read-only. `migrate` changes only
configuration files that already exist; it does not configure unused skills.
Each installed skill carries `collection-metadata.json`, so `status` reports its
collection version even though the external lock format has no version field.
It also reports `provenance_status`: `verified` requires both collection
metadata and a canonical GitHub or content-verified local lock source;
`legacy-unverified` identifies a pre-metadata installation; `mismatch` is never
updated. A checkout may be renamed because local identity comes from its plugin
manifest, catalog, and skill contents rather than the directory name.

Adopt a pre-v1.2 metadata-free installation only after reviewing its reported
source:

```shell
python scripts/manage_installed_skills.py status --scope global --project-path . --json
python scripts/manage_installed_skills.py update --scope global --project-path . --yes --adopt-legacy
```

The adoption flag does not bless arbitrary files: the source must already
normalize to `kolabse/skills` or pass local checkout validation, and the normal
post-update diagnosis must verify the installed metadata.
The external CLI does not update `sourceType: local` development locks in
place. The manager treats that CLI no-op as a failure; re-add those skills from
their local source with the original `--skill` and `--agent` selections.

### Run without cloning the repository

Download `scripts/bootstrap_update.py` from a trusted release or this
repository, then let it resolve the latest stable release, verify the release
ZIP against `SHA256SUMS` and GitHub build provenance, and run the manager from
an isolated temporary extraction:

```shell
python bootstrap_update.py doctor --json
python bootstrap_update.py plan --json
python bootstrap_update.py update --yes --migrate --json
```

Use `--release v1.15.0` to pin a version. The bootstrap requires `gh` for
attestation verification and removes its temporary directory on completion.
For an offline cache, provide both `--offline-archive` and
`--offline-checksums`. Provenance verification remains required when `gh` can
reach GitHub. `--allow-unattested-offline` is an explicit degraded mode: it
verifies only the cached checksum and should be used only for artifacts moved
through an independently trusted channel. Roll back by selecting an older
release and using the existing rollback procedure; configuration migrations
remain forward-only.

### Inspect global installations

The supported global state is deliberately bounded to the shared
`~/.agents/.skill-lock.json` v3 lock. Installed payloads live in
`~/.agents/skills` for Codex and `~/.claude/skills` for Claude Code. The manager
does not scan other user directories. Codex remains the default; pass
`--agent claude-code` for the Claude payload layout:

```shell
python scripts/manage_installed_skills.py status --scope global --json
python scripts/manage_installed_skills.py doctor --scope global --json
python scripts/manage_installed_skills.py plan verify-before-push --scope global --json
python scripts/manage_installed_skills.py update verify-before-push --scope global --yes --json
python scripts/manage_installed_skills.py status --scope global --agent claude-code --json
```

Use `--global-root` for read-only inspection of a test or explicitly relocated
compatible layout. Relocated roots cannot be updated because the external CLI
cannot target them. Unknown lock formats are reported without mutation.

To roll back skill files, first back up project/user configuration, then
reinstall the required release tag with the same skills and agent targets used
for the original installation, for example:

```shell
npx skills@1.5.22 add kolabse/skills@v1.1.0 --skill verify-before-push --agent codex --copy --global -y
```

Configuration migrations are forward-only unless a release explicitly
documents a downgrade. Restoring older skill files does not downgrade config;
restore the matching configuration backup when the older release cannot read
the newer format.

## Install or update a local-development Codex plugin

For local plugin development, create/update the default personal
marketplace entry, copy the plugin to the local plugin directory, add a Codex
cachebuster, and activate it:

```shell
python scripts/install_personal_plugin.py --activate
```

The installer preserves other personal marketplace entries and does not edit
the repository manifest. It is an alternative development path, not the normal
Git marketplace installation. Run it again after updating the checkout, then
start a new Codex task so the updated skills are loaded. Use `--json` to record
the installed version, plugin path, marketplace path, and marketplace name.

## Available skills

Stable skills and experimental additions are identified in `skill-catalog.json`.
Their project-facing configuration paths, safety boundaries, and documented
command interfaces follow the compatibility policy in
[CONTRIBUTING.md](CONTRIBUTING.md).

Each catalog entry now declares its configuration scope, read-only JSON status
command, capabilities, prerequisites, and optional integrations. Stateful
skills also declare an idempotent configure command; versioned JSON/YAML
configurations publish a JSON Schema and migration command next to the skill.

The catalog is grouped by its primary user-facing purpose, in the priority order
shown below. Each skill has exactly one primary category. Orthogonal tags
describe its lifecycle phase, scope, behavior, and integrations; maturity status
remains independent. The authoritative machine-readable assignments and
controlled vocabulary live in [`skill-catalog.json`](skill-catalog.json),
validated against
[`schemas/skill-catalog.schema.json`](schemas/skill-catalog.schema.json).

The controlled tag axes are:

- lifecycle phase: `prepare`, `investigate`, `implement`, `verify`, `publish`,
  `operate`, `document`, and `handoff`;
- scope: `project`, `repository`, `multi-repository`, `workstation`,
  `external-service`, and `skill-collection`;
- behavior: `read-only-planning`, `mutation`, `evidence-producing`,
  `orchestration`, and `notification`;
- integration: `git`, `github`, `telegram`, `google-drive`, and `yandex-cloud`.

### Development and code quality

#### `develop-with-test-first-evidence` (experimental)

Implement behavior through evidence-backed red-green-refactor cycles.

**What it does:**

- records a focused test failing for the intended behavioral reason before
  implementation;
- binds focused and broader green results to the final change state;
- validates durable evidence with its bundled schema and helper.

**What it does not do:**

- manufacture a red result by breaking unrelated behavior;
- call after-the-fact tests test-first development;
- hide pre-existing, environmental, or final-state failures.

**How to invoke it:**

```text
$develop-with-test-first-evidence Implement this behavior with a recorded red-green-refactor cycle.
```

#### `review-code-changes` (experimental)

Review a defined change for actionable correctness, security, reliability, and
compatibility defects.

**What it does:**

- resolves an exact baseline and changed state;
- reports evidence-backed findings with impact, trigger, priority, and tight
  locations;
- makes uncertainty and meaningful test gaps explicit.

**What it does not do:**

- report style preferences or unsupported speculation as defects;
- implement findings, publish comments, or approve a review without separate
  authorization;
- substitute a general code explanation for a scoped review.

**How to invoke it:**

```text
$review-code-changes Review this branch against its declared baseline and report actionable findings.
```

#### `diagnose-software-defects` (experimental)

Investigate failures and regressions to produce a supported causal explanation
or ranked hypotheses.

**What it does:**

- bounds and safely reproduces the symptom where possible;
- tests competing hypotheses with relevant evidence;
- reports root cause, contributing conditions, blast radius, confidence, and
  a fix-verification plan.

**What it does not do:**

- infer causation from correlation;
- mutate production or discard failing evidence;
- implement a speculative fix when only diagnosis was requested.

**How to invoke it:**

```text
$diagnose-software-defects Diagnose this regression and distinguish evidence from hypotheses.
```

#### `resolve-git-conflicts` (experimental)

Resolve authorized merge, rebase, or cherry-pick conflicts semantically while
preserving unrelated work.

**What it does:**

- inspects the active operation, base, both sides, and each unmerged path;
- reconciles only conflicts whose intended combined behavior is understood;
- validates resolved paths and makes the remaining Git operation step explicit.

**What it does not do:**

- treat ordinary repository divergence as a file-conflict task;
- automatically stash, reset, abort, continue, force-push, or stage unrelated
  paths;
- guess through ambiguous generated, binary, schema, or product decisions.

**How to invoke it:**

```text
$resolve-git-conflicts Resolve the active merge conflicts path by path and validate the result.
```


### Repositories and change delivery

#### `synchronize-git-repositories`

Establish current remote state without overwriting local work.

**What it does:**

- discovers only task-relevant repositories and fetches their tracked remotes;
- fast-forwards clean behind-only branches;
- reports dirty, ahead, diverged, detached, untracked, and in-progress states;
- publishes an authorized feature branch from verified current `main` before
  the first edit when project policy requires it.

**What it does not do:**

- automatically stash, reset, rebase, merge, clean, switch, or force-push;
- hide divergence or treat a successful fetch as proof that the local branch
  was updated;
- scan or update unrelated repositories.

**How to invoke it:**

```text
$synchronize-git-repositories Configure this project's repository synchronization policy.
```

#### `verify-before-push`

Bind project-declared checks to the exact Git state being pushed.

**What it does:**

- configures a repository-owned verification policy outside the installed
  skill folder;
- runs declared checks and records evidence for exact commits, worktrees,
  upstream state, and verification configuration;
- fails closed when protected evidence is missing, failed, malformed, or stale.

**What it does not do:**

- block unrelated repositories that are not covered by the policy;
- parse arbitrary shell commands or install an IDE- or agent-specific hook;
- treat a successful check from an older Git state as current evidence.

**How to invoke it:**

```text
$verify-before-push Configure this project's verification policy and checks.
```

#### `coordinate-code-documentation-repositories` (experimental)

Coordinate one auditable project change when implementation and canonical
documentation live in separate Git repositories.

**What it does:**

- resolves project-declared implementation and documentation repository roles;
- creates a read-only plan bound to both starting commits and the authoritative
  documentation sources;
- requires documentation evidence for configured topics such as requirements,
  behavior, validation, operational impact, and limitations;
- verifies both published commit identities, validation evidence, and
  cross-repository traceability before reporting joint completion.

**What it does not do:**

- infer repository roles from directory or repository names;
- replace canonical documentation with a daily digest;
- edit, commit, push, merge, or repair dirty and divergent repositories by
  itself;
- claim semantic agreement merely because expected documentation files exist.

**How to invoke it:**

```text
$coordinate-code-documentation-repositories Implement this change across the declared code and canonical documentation repositories and verify both published outcomes.
```

#### `execute-configured-gitflow-releases` (experimental)

Execute standard and hotfix release routes from a project-declared GitFlow
contract.

**What it does:**

- resolves development, production, hotfix namespace, remote, gates, and
  default-route policy from versioned project configuration;
- freezes a read-only plan bound to the source commit and remote branch
  identities;
- applies the same declared common gates to standard and hotfix routes;
- verifies reviewed production publication, deployment evidence, and mandatory
  hotfix reintegration into the development line.

**What it does not do:**

- infer conventional branch names or use hotfix as a default route;
- support trunk-based delivery or this collection's specialized release chain;
- push directly to protected production, bypass gates, rewrite history, or
  silently repair divergence;
- treat a production hotfix as fully complete before reintegration is verified.

**How to invoke it:**

```text
$execute-configured-gitflow-releases Run the standard release route declared by this project and verify the resulting production identity.
$execute-configured-gitflow-releases Run an explicit hotfix release and verify its reintegration into the declared development line.
```

#### `execute-verified-development-lifecycle` (experimental)

Plan and verify a project-declared path from feature preparation through
reviewed development integration, delivery observation, documentation, and
proved cleanup.

**What it does:**

- freezes a digest-bound plan before editing and advances ordered checkpoints
  using retained evidence;
- creates a conservative project configuration on managed update or first use
  when repository roots, tracked upstreams, checks, and documentation are
  observable, and reports every default it applied;
- verifies feature-before-edit, test-first, changed-scope preflight, review,
  exact-state push, pipeline, documentation, development integration,
  delegated production, delivery, smoke, notification, and cleanup gates;
- rewinds to a declared checkpoint after failure and invalidates stale
  downstream evidence.

**What it does not do:**

- guess provider-specific adapters, repository roles, delivery policy, or
  authorization when project evidence is ambiguous;
- push, open or merge reviews, deploy, notify, edit documentation, or delete
  resources itself;
- execute production delivery, which remains delegated to the approved release
  workflow such as `$execute-configured-gitflow-releases`.

Install and configure its required skills first: `$synchronize-git-repositories`,
`$develop-with-test-first-evidence`, `$verify-before-push`, and
`$review-code-changes`. A missing project-owned version-1 lifecycle contract is
bootstrapped from observable project facts before the first plan; review and
refine its reported defaults when the project declares more specific policy.
Install optional skills only when the project
enables their corresponding checkpoints: `$orchestrate-agent-work`,
`$diagnose-software-defects`, `$resolve-git-conflicts`,
`$coordinate-code-documentation-repositories`, `$maintain-work-log`,
`$maintain-project-digest`, `$notify-via-telegram`, and
`$execute-configured-gitflow-releases`.

**How to invoke it:**

```text
$execute-verified-development-lifecycle Plan and verify this change through the project's configured development lifecycle.
```


#### `retire-merged-task-branches` (experimental)

Plan and explicitly apply cleanup of merged task branches and linked worktrees using fresh GitHub or GitLab review evidence.

Checks source repository identity and exact branch heads, preserves dirty or active worktrees and protected refs, and requires consent bound to the exact plan before deletion. Lifecycle evidence verification and collection release cleanup remain separate workflows.

Install `$synchronize-git-repositories` first. No persistent configuration is needed; run the read-only status command before the first plan.

```shell
python <skill-root>/scripts/retire_branches.py status --json
```


### Project knowledge and continuity

#### `maintain-work-log`

Maintain the canonical dated project journal at `docs/reports/work-log.md`.

**What it does:**

- records material changes, operations, diagnostics, decisions, verification,
  blockers, and rollback results;
- preserves the project's existing journal format;
- reconstructs missing history from available Git and project-task evidence.

**What it does not do:**

- activate for ordinary work unless project policy or the user requires it;
- write secrets, application logs, time tracking, or personal notes;
- claim events that cannot be supported by available evidence.

**How to invoke it:**

```text
$maintain-work-log Configure this project to maintain its dated work log.
```

#### `maintain-work-plan` (experimental)

Maintain an ordered, persistent project plan with stable IDs, optional desired dates and dependencies.

- On first use, resolve existing plan/log paths, project code, timezone and calendar policy; preserve existing Markdown.
- Pair with `maintain-work-log`: verify completion and save the dated journal entry before removing finished work from the active plan.
- Optionally synchronize dated items with an authorized calendar using `[PROJECT CODE] Task title`; detect conflicts and duplicates and preserve manual edits.
- The read-only helper validates normalized input and previews changes; it includes no calendar client and does not prove completion.

Install through the collection's existing installation commands. Invoke with:

```text
$maintain-work-plan Configure this project to maintain its ordered work plan alongside its work log.
```

#### `maintain-technical-documentation` (experimental)

Install from the collection. Start with the reader index and the changed contract. Update the procedure, diagram and register together. Check command blocks byte for byte and review claims against their evidence.

#### `build-source-bound-documentation-site` (experimental)

Install this skill from the collection. Build a static site from the project's Markdown and package it as a CI artifact. Preview the configuration before applying it. Enable GitHub Pages explicitly when the site is ready to publish.

#### `restructure-project-documentation` (experimental)

Move a canonical Markdown guide and rename a heading. Update the documents and scripts that reference them, then test the old page and section bookmarks on the built site.

#### `assess-project-documentation-package` (experimental)

Assess whether the incoming operations team can deploy, monitor and recover the service using the handover documents. Cite evidence for each task and identify gaps that block the handover.

#### `maintain-project-digest` (experimental)

Maintain a daily, user-facing digest of completed project changes in the
project documentation.

**What it does:**

- groups completed changes under today's date as new capabilities,
  improvements, fixes, security, documentation, or important behavior changes;
- writes short nontechnical outcomes and omits empty categories;
- keeps newest dates first and leaves every earlier date unchanged;
- uses a content-bound plan, cooperative lock, atomic replacement, and
  duplicate detection so several developers can safely contribute in one day.

**What it does not do:**

- choose or create a documentation location when the project does not identify
  one unambiguously;
- record plans, failed experiments, internal implementation activity, or
  unsupported user benefits;
- replace the technical work log, version release notes, or a conventional
  changelog;
- rewrite historical digest periods during an ordinary same-day update.

**How to invoke it:**

```text
$maintain-project-digest Add today's completed user-visible changes to the project digest.
```

#### `sync-project-context`

Synchronize private, sanitized project and per-chat continuation state between
computers. The skill is stable after two independent real-device Google Drive
runs passed its deterministic promotion gate.

**What it does:**

- stores immutable checkpoints in an approved synchronized folder or connected
  Google Drive, with machine-local configuration outside the repository;
- defaults unqualified synchronization requests to connected Google Drive,
  while preserving an existing backend and requiring explicit opt-in before
  using a local synchronized folder;
- discovers a verified existing Google Drive mapping by repository fingerprint
  on a new computer before it creates any remote folder, and blocks on
  incomplete listings, untrusted visibility, or duplicate matches;
- keeps one opaque stream per project task: a detailed baseline followed by
  short deltas, exact visible titles, decisions, verification, open questions,
  next steps, and Git fingerprints;
- saves, restores, or bidirectionally plans all recent and pinned project tasks,
  while skipping unchanged/active tasks and surfacing conflicts explicitly;
- validates downloaded snapshots, reads uploads back, prevents cross-project
  restore, and rejects high-confidence secret patterns;
- records a separate environment manifest for declared rules, skills, plugins,
  and safe scalar settings that Git does not already provide.

**What it does not do:**

- copy source files, diffs, raw transcripts, hidden reasoning, credentials,
  OAuth tokens, or skill/plugin installations;
- duplicate rules or dependencies already carried by Git;
- silently overwrite Git-owned destination rules: apply may only create a
  missing untracked `AGENTS.md` or `CLAUDE.md` selected for the active agent
  after an explicit plan;
- include branch names or file paths in metadata-only mode; visible task titles
  remain intentionally included.

Codex Desktop supports the documented batch task discovery, creation, rename,
and Google Drive connector workflows. Claude Code can use the portable
checkpoint, local-folder storage, and environment-reconciliation core, but its
session store is not inspected and Codex-only batch task operations fail closed
as unsupported.

**How to invoke it:**

Configure each computer once:

```text
$sync-project-context Configure this clone in metadata-only mode. Use connected Google Drive by default unless I explicitly request another approved channel.
```

Then use task-level or batch commands, for example:

```text
$sync-project-context Save the current task state.
$sync-project-context Restore all project tasks on this computer.
$sync-project-context Synchronize all project tasks bidirectionally and show conflicts before applying changes.
```

In Claude Code, replace the `$` prefix in these examples with `/`.


### Coordination and communication

#### `orchestrate-agent-work` (experimental)

Coordinate explicitly authorized subagents while retaining responsibility for
the integrated result.

**What it does:**

- divides parallel work into bounded, non-overlapping assignments;
- monitors and reconciles agent results against shared constraints;
- verifies the combined result before reporting completion.

**What it does not do:**

- delegate unless the user or project instructions authorize subagents;
- transfer approval authority, secrets, destructive cleanup, or unapproved
  external mutations to another agent;
- treat independently completed subtasks as proof that integration succeeded.

**How to invoke it:**

```text
$orchestrate-agent-work Delegate these independent subtasks to agents and verify the integrated result.
```

#### `synchronize-team-skills` (experimental)

Keep each team member's global agent skills aligned with one reviewed manifest
in the project documentation while project settings remain local.

**What it does:**

- creates or reads `team-agent-skills.md` in an approved documentation root;
- compares declared Codex and Claude Code skills with verified global copies;
- reports missing, outdated, newer, unverified, legacy-project-override, and
  preserved-extra states without changing the environment;
- builds a manifest-digest-bound installation plan for one pinned collection
  version;
- installs only the reviewed set after approval, then verifies observable state.

**What it does not do:**

- turn one workstation's accidental state into team policy automatically;
- store secrets, user configuration, machine paths, or plugin authentication;
- remove extra skills, downgrade newer copies, or silently remove legacy
  project copies;
- claim a running agent task has reloaded newly installed skills.

**How to invoke it:**

```text
$synchronize-team-skills Check this project's installed skills against the reviewed team manifest.
$synchronize-team-skills Align my project skills with the team documentation after showing the plan.
$synchronize-team-skills Add maintain-project-digest to the reviewed team skill set.
```

#### `report-skill-feedback` (experimental)

Prepare a small de-identified report about one observed skill use and submit it
to the collection maintainers only after a separate approval.

**What it does:**

- explains the proposed data categories and requests report-specific collection
  consent;
- records bounded trigger, workflow, outcome, retry, safety, and manual-action
  evidence without scanning the project;
- rejects common secrets, URLs, email addresses, paths, code fences, and
  oversized input;
- writes a sealed local preview outside the project by default;
- requests fresh submission consent and, when approved, creates an attributable
  issue only in `kolabse/skills`.

**What it does not do:**

- collect telemetry automatically or reuse consent from another task;
- include source code, full prompts, chats, logs, names, repository paths, or
  customer data;
- claim that a GitHub issue is anonymous;
- submit a draft that changed after the user reviewed it.

**How to invoke it:**

```text
$report-skill-feedback Prepare an anonymized preview about why this skill did not trigger; do not submit it yet.
$report-skill-feedback Submit the exact report I just reviewed to the collection maintainers.
```

#### `notify-via-telegram`

Send lifecycle updates for long-running agent tasks through Telegram.

**What it does:**

- reports starts, milestones, intermediate results, problems, blockers, and
  completion;
- interactively validates the bot and helps discover a destination chat;
- provides a masked, paste-friendly first-use form for Codex Desktop on Windows;
- stores credentials in the user configuration directory and sends a test
  notification during setup;
- supports a separate chat or forum topic per project, with an explicit choice
  between global-plus-project delivery and project-only delivery;
- exports secret-free project routing values for reconciliation through
  `sync-project-context`;
- runs with the Python 3 standard library on Windows, macOS, and Linux.

**What it does not do:**

- place the bot token in the conversation, shell history, or repository;
- copy the global bot token or Telegram authentication state between computers;
- send notifications when the user asks to keep progress in the current task;
- act as a general Telegram bot-development framework.

**How to invoke it:**

```text
$notify-via-telegram Configure Telegram notifications for long tasks.
$notify-via-telegram Configure this project to notify its team chat only, instead of the global destination.
```


### Infrastructure and operations

#### `operate-yandex-cloud`

Operate explicitly configured, project-scoped Yandex Cloud infrastructure.

**What it does:**

- stores shared Cloud/Folder IDs in project configuration and the workstation
  `yc` profile in ignored local configuration;
- detects required toolsets, checks minimum versions, and runs a read-only
  context preflight;
- supports scoped CLI, SSH, Terraform, Ansible, Helm, Kubernetes, deployment,
  database, storage, DNS, monitoring, backup, and incident workflows;
- provides JSON output and cross-platform Python helpers.

**What it does not do:**

- infer Yandex Cloud from generic SSH, Kubernetes, Terraform, or deployment
  requests without provider context;
- store credentials in shared project configuration;
- apply a mutation before target, context, and authorization are established.

**How to invoke it:**

```text
$operate-yandex-cloud Configure this project for Yandex Cloud operations.
```


### Skill collection evolution

#### `discover-skill-candidates`

Find reusable skill ideas in bounded project and contextual evidence without
creating a skill.

**What it does:**

- inventories bounded project-relative `AGENTS.md` files with Git and
  line-level provenance;
- optionally inventories project documentation, selected files, bounded Git
  history, structure metadata, and user-confirmed summaries from available
  chats or `sync-project-context` handoffs;
- ranks candidates as recommended, investigate, or rejected and compares them
  with existing catalogs;
- proactively offers every eligible candidate for safe contribution to
  `kolabse/skills`, local creation, or deferral;
- exports a selected idea as a sanitized, digest-bound contribution package
  that maintainers can validate independently.

**What it does not do:**

- modify project rules or scaffold, publish, or install a skill;
- enumerate chats, ingest raw transcripts, or broadly scan source code;
- export raw rules, local paths, secrets, URLs, or email addresses;
- promote policy-only, volatile, sensitive, or one-off conventions as reusable
  workflows without review.

**How to invoke it:**

```text
$discover-skill-candidates Analyze this project's local rules and prepare an evidence-backed backlog of reusable skill ideas without creating anything.
```

#### `release-skill-collection`

Plan, verify, audit, and clean up deterministic skill-collection releases.

**What it does:**

- checks versions, changelog readiness, repository state, tests, security,
  deterministic archives, and checksums;
- validates commit-bound holdout, consumer, platform, review, and local-check
  evidence;
- audits immutable GitHub assets, manifests, checksums, and attestations;
- proves whether temporary branches are merged, identical-tree, or
  patch-equivalent before cleanup;
- applies an explicitly confirmed cleanup only from an unchanged safe plan and
  a digest-valid audit of the published release.

**What it does not do:**

- infer permission to commit, tag, push, dispatch workflows, or publish assets;
- move an existing tag or replace published assets;
- delete branches from names alone, a stale plan, or an unaudited release.

**How to invoke it:**

```text
$release-skill-collection Plan and verify release vX.Y.Z of this skill collection, but do not publish it yet.
```

## Supported compositions

The catalog defines three reusable ordered workflows:

- `protected-push`: synchronize repositories, then produce current
  verification evidence; work logging and Telegram notification are optional.
- `yandex-cloud-operation`: synchronize repositories, then run the scoped cloud
  operation; verification, work logging, and Telegram notification are
  optional when project policy enables them.
- `skill-collection-release`: synchronize the repository, plan and locally
  verify the collection release, then bind pre-push evidence; work logging and
  Telegram notification are optional.
Required steps fail closed. Optional logging and notification report their own
failure without changing the observed result of the primary operation. Resolve
an exact plan with `scripts/compose_skills.py`; pass `--evidence` with a
digest-bound document matching `schemas/composition-evidence.schema.json` to
verify step order, required results, and non-blocking optional failures. The
verified result follows `schemas/composition-result.schema.json`.

## Add a skill

Follow [CONTRIBUTING.md](CONTRIBUTING.md) and start from
[`templates/skill-template.md`](templates/skill-template.md). Every skill must
have a matching `skill-catalog.json` entry that records its owner, platforms,
status, license, and provenance. Keep project-specific configuration outside
the installed skill folder so updates cannot overwrite it.

Do not add a repository-level installer for an individual skill. When the
collection needs managed installation and updates across ChatGPT and Codex,
package the collection as an OpenAI plugin in addition to this cross-agent
layout.

Run the collection checks locally with:

```shell
python scripts/validate_skills.py
python scripts/validate_localizations.py
python -m unittest discover -s tests -v
npx skills@1.5.22 add . --list
python scripts/smoke_install.py
```

Prepare a blind trigger suite for an agent or model selector with:

```shell
python scripts/trigger_evals.py prepare --output .trigger-evals/suite.json
```

The suite contains only skill names, public descriptions, opaque case IDs, and
prompts. It omits expected labels and author reasons. A selector returns strict
JSON listing every selected skill for each case; score the observations with:

```shell
python scripts/trigger_evals.py score \
  --predictions .trigger-evals/predictions.json \
  --json-output .trigger-evals/report.json \
  --markdown-output .trigger-evals/report.md
```

Use `run` with a command after `--` to invoke a selector that reads the suite
from standard input and writes predictions to standard output. Keep provider
credentials outside command arguments. The ignored `.trigger-evals/` directory
keeps generated suites, predictions, and reports out of commits by default.
Large development suites are sent in digest-bound batches of 64 cases by
default so long strict-JSON responses do not truncate opaque case IDs. Adjust
the limit with `--batch-size` without exposing expected labels to the selector.

Before a release, run the separately versioned and digest-locked holdout without
using it to tune descriptions during development:

```shell
python scripts/trigger_evals.py prepare \
  --corpus release-holdout \
  --output .trigger-evals/release-holdout.json
```

Compare a candidate report with a report produced for the same holdout version:

```shell
python scripts/trigger_evals.py compare \
  --candidate .trigger-evals/candidate-report.json \
  --markdown-output .trigger-evals/comparison.md
```

Comparison fails closed when assertion digests differ or overall accuracy,
precision, recall, or a per-skill metric drops beyond the configured limits.
By default it uses the published baseline named by `skill-catalog.json`; pass
`--baseline` only when intentionally comparing with another compatible report.

For model selectors that are not deterministic, collect an odd number of at
least three blind prediction runs and score their majority decision:

```shell
python scripts/trigger_evals.py aggregate \
  --corpus release-holdout \
  --predictions run-1.json run-2.json run-3.json \
  --predictions-output .trigger-evals/aggregate.json \
  --json-output .trigger-evals/candidate-report.json
```

## Verify a release

Versioned releases include deterministic ZIP and TAR.GZ archives,
`release-manifest.json`, and `SHA256SUMS`. Download all four assets into one
directory and verify them with:

```shell
python scripts/build_release.py --verify <download-directory>/SHA256SUMS
```

GitHub also exposes a SHA-256 `digest` for every uploaded release asset.
Release workflows additionally publish GitHub artifact attestations. Verify a
downloaded artifact against this repository with:

```shell
gh attestation verify <artifact> --repo kolabse/skills
```
