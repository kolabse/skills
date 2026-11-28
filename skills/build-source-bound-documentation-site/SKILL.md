---
name: build-source-bound-documentation-site
description: Build a revision-bound static documentation site from tracked Markdown, or configure and verify its automatic publication on documentation changes. Use for an existing Git project that needs a site artifact or an approved GitHub Pages destination.
---

# Build a source-bound documentation site

Identify the consuming Git root, tracked Markdown directory, source branch, intended audience and requested outcome. Use the project's canonical Markdown. For editorial updates to procedures, diagrams or registers use maintain-technical-documentation. This renderer expects trusted project Markdown, including embedded HTML. Review references, page content and permissions before selecting files for a public site.

## Configure the project

Run the helper from the installed skill, pointing `--project` at the consumer checkout. Inspect the plan, then repeat with `--apply` to write the project-local renderer and a dedicated GitHub Actions workflow. Repeat the same arguments with `--check` to verify the installation. Preserve the project's existing application workflows. Resolve reported path conflicts with the project owner before applying changes.

```sh
python scripts/configure_site.py --project /work/project --docs-root handbook --branch main --site-title "Project handbook"
```

By default CI builds a verified archive. For optional automatic publication, obtain the intended public audience, the exact Markdown paths and the dedicated output repository. Add these arguments to the same command (paths are relative to the documentation root):

```sh
python scripts/configure_site.py --project /work/project --docs-root handbook --branch main --site-title "Project handbook" --enable-pages --pages-repo team/handbook-site --public-path index.md --public-path operations/retries.md
```

Use a separate GitHub Pages project repository containing only generated output. Initialize its `main` branch with `.nojekyll` and enable Pages from the branch root. Configure a write deploy key limited to that repository and put its private half in the source repository Actions secret `STAGE_DEPLOY_KEY`. Use the operator's secure secret-management channel. Confirm the destination URL before enabling public delivery. Publishing replaces the previously generated site. Keep credentials, tools and source configuration outside the published files.

## Verify delivery

Commit the generated setup through the consuming project's normal review process. In its authorized CI, inspect the completed build, archive verification and source revision. For publication, confirm the live manifest has the same source SHA and file hashes as the verified artifact.

1. Change visible Markdown under the selected root. Verify that background CI publishes that commit and the new text appears at the same Pages URL.
2. Push an application-only change outside the configured input paths. Check Actions for that exact SHA and confirm that the live manifest still points to the Markdown commit. Confirm existing application CI still runs.
3. Report the source commit, workflow run and artifact or deployment URL. Record what was checked separately for the build and the live site.

The experimental publication workflow targets GitHub Actions and a dedicated GitHub Pages project site. Assess other CI providers, hosting targets, private access and custom domains separately. Verify search, links, anchors, diagrams and command copying with representative content for the intended readers.
