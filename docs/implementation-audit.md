# Torus-Node integration implementation audit

Audit date: 2026-12-06 (Asia/Seoul). Working branch: `review/public-mvp`.

Status vocabulary: `implemented`, `tested`, `requires_auth`, `requires_approval`, `blocked`, `planned`.

This document records observed state. Proposed names, mock records, and unverified research claims are not treated as existing assets. No secret values are recorded.

## Executive findings

- The public portal is `https://github.com/s6ygleee/torus-node`, a dependency-free static HTML/CSS/JavaScript site.
- GitHub Pages uses legacy branch deployment from `main` at `/(root)`. The live URL is `https://s6ygleee.github.io/torus-node/`, HTTPS is enforced, no custom CNAME is set, and the observed status was `built`.
- The local portal was at `eacaa50` on `main` tracking `origin/main`. Existing changes in `about.html`, `community.html`, `contribute.html`, and `sitemap.xml` predated this work and are preserved.
- Both repositories are public. Use the portal Discussions for public questions.
- Neither repository's `main` branch was protected when queried. Settings changes require approval.
- The official Linear connection is active for the `Torus-Node Research` workspace and the `TOR` team. The connected operator is an active workspace administrator and Codex has the reported `all` access scope. Three finite projects (`P-TOR-1` through `P-TOR-3`), eleven research-area labels, and four evidence-based operational issues (`TOR-5` through `TOR-8`) were created after a duplicate check. No API token was requested or stored.
- The approved local `Torus-Node-Vault` exists as a private Markdown Vault with the proposed directory structure, templates, claim registry, benchmark candidates, research logs, release candidates, and validation scripts. It has no remote repository and no `.obsidian` configuration directory; Obsidian can open the folder directly.
- Recheck repository access in the private operator environment before release.
- Git initially reported dubious ownership because the filesystem owner differs from the current user. Audit commands used one-command `safe.directory` overrides; global Git configuration was not changed.

## Portal inventory

| Item | Observed value | Status |
|---|---|---|
| Repository/default branch | `s6ygleee/torus-node`, `main` | tested |
| Framework | static HTML/CSS/JS with `.nojekyll` | tested |
| Pages | legacy, `main`, `/(root)`, HTTPS enforced | tested |
| Base/canonical URL | `https://s6ygleee.github.io/torus-node/` | tested |
| Custom domain | none | tested |
| Discovery | `sitemap.xml`, `robots.txt`, `feed.xml`, JSON-LD | tested |
| Analytics | Search Console verification exists; no runtime analytics tag found | tested |
| Validator | `python tools/check_site.py` | tested |
| Automation | weekly metadata workflow, Monday 03:17 UTC, direct push with `contents: write` | tested |
| Branch protection | absent | tested |

The MVP adds no competing Pages deployment workflow. The weekly workflow's direct write is a risk to revisit after a PR-based bot flow and branch rules are approved.

## Publications and stable links

- Preprint v2: `https://doi.org/10.20944/preprints202611.0941.v2` (not peer reviewed).
- Lean/reproducibility release v1.1.0: `https://doi.org/10.5281/zenodo.24229820`, tag `v1.1.0`, released 2026-11-14 20:31 UTC.
- Release v1.0.0: `https://doi.org/10.5281/zenodo.23863514`.
- Concept DOI: `https://doi.org/10.5281/zenodo.23863513`.

The portal mentions `10.5281/zenodo.23819696` only as an unregistered-ID correction, not a publication.

## Lean inventory

The public GitHub default branch contains released v1.1.0 material. The separate local `physics/torus-node-lean4-v1.2.0-public-staging` checkout is a release candidate and must not be presented as published.

Observed staging values: package `paper-verifier-torus` 1.2.0; Lean `v4.36.0`; Mathlib revision `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`; default targets `PaperVerifierTorus` and `Solution`. Its README states that the manifest may remain the v1.1.0 baseline until freeze, so strict verification must fail closed before then. It also separates finite encoded statements from source-selection, continuum, and infinite-volume claims. No v1.2.0 release or DOI was observed.

## Integration and permission state

| System | Confirmed | Missing/approval-gated |
|---|---|---|
| Portal GitHub | public, Issues/Projects/Discussions enabled | branch rules, merge/deploy and external messages require approval |
| Lean GitHub | public, Issues/Projects enabled | branch rules and release require approval |
| Organization | no Torus-Node organization observed | create/transfer/rename requires approval |
| Linear | official connection, workspace/team lookup, 3 projects, 11 research labels and 4 operational issues confirmed | custom workflow states, weekly cycle and GitHub App/PR linkage still need verification |
| Obsidian | approved local private Markdown Vault and validation assets confirmed | optional private backup/remote requires a separate approval and access decision |

## Risks and controls

1. Preserve the dirty worktree and review overlaps before touching its four modified files.
2. Preserve all routes, DOI/canonical links, sitemap, `.nojekyll`, and branch-root deployment.
3. Do not add a custom Pages workflow while legacy branch deployment is active.
4. Treat unprotected main branches and the scheduled direct-push workflow as approval-gated release risks.
5. Use default-deny, hash-bound, allowlisted export; reject symlinks, transclusions, private markers and internal links.
6. Keep formal, semantic, independent, empirical and publication status independent.
7. Do not confuse local v1.2.0 staging with public v1.1.0.
8. Do not add or change a repository-wide license without the rights holder's approval.

## Implementation plan

| Phase | State |
|---|---|
| repository/Pages/permission/Lean audit | tested |
| governance, agent and operations rules | implemented |
| public schemas, stable IDs and conservative records | implemented |
| default-deny export, validation and negative tests | implemented |
| project/challenge/knowledge/roadmap portal | implemented |
| structured contribution templates | implemented |
| deterministic educational Torus Lab | implemented |
| Linear connection and initial operations board | implemented |
| local Vault selection, structure and private research records | implemented |
| custom Linear workflow, weekly cycle and GitHub PR linkage | planned |
| branch protection, merge and production deployment | requires_approval |

## Rollback

Record the base commit and run route/link regression before merge. If a merged release fails, revert the MVP merge commit on a review branch and republish the previous `main` through the existing Pages source. Approved snapshots retain source versions and hashes. Git history and third-party caches may retain material already made public; withdrawal cannot promise erasure.
