# Torus-Node integrated execution roadmap

Baseline date: 2026-12-06, Asia/Seoul.

The existing portal, preprint links, Lean repository, release tags, DOI records and public URLs are compatibility contracts. Infrastructure completion is never treated as scientific verification.

## Phase 0 — Baseline and preservation

State: `tested`.

- Audit repositories, permissions, GitHub Pages, releases and integrations.
- Preserve pre-existing local edits.
- Record all published URLs and immutable identifiers.
- Establish rollback and no-transfer rules.

Gate: no migration, rename or deployment may break a protected reference.

## Phase 1 — Safe public MVP

State: `tested locally`.

- Public project, challenge, roadmap, evidence and graph contracts.
- Default-deny, hash-bound private-note export.
- Negative leak and approval tests.
- Project, challenge, knowledge, roadmap and educational Lab pages.
- Pull-request template, challenge intake and read-only CI.

Gate: public data, security tests and static-site regression must pass.

## Phase 2 — Review and release preparation

State: `in progress`.

- Review the complete diff against pre-existing user changes.
- Perform browser, mobile, keyboard and reduced-motion checks.
- Verify external URLs without changing production.
- Split changes into small reviewable commits and prepare a draft PR.

Gate: no merge or Pages publication without Research Lead approval.

## Phase 3 — GitHub governance

State: `requires_approval`.

- Protect `main` in portal and Lean repositories.
- Require pull requests, public safety CI and appropriate reviews.
- Disable force-push and branch deletion.
- Add CODEOWNERS after real reviewers consent.
- Configure a GitHub Project for cross-repository public work.

Gate: repository settings are changed only after the exact rules are approved.

## Phase 4 — Organization decision

State: `planned`.

- Approve an Organization name, owners and succession policy.
- Create teams with least privilege.
- Put new research and derived repositories in the Organization.
- Keep the current Pages repository and URL in place initially.
- Consider Lean transfer only after DOI, release, Actions and redirect audit.

Gate: the portal is not transferred without a tested Pages URL strategy.

## Phase 5 — Linear integration

State: `requires_auth`.

- Connect through official authorization.
- Query existing workspace, team, workflow and project IDs.
- Reuse existing objects; avoid duplicates.
- Use Linear for priority, responsibility, schedule and private review state.
- Export only approved public summaries and mapped status fields.

Gate: no token in chat or repository; no bidirectional private-comment sync.

## Phase 6 — Private Obsidian knowledge system

State: `implemented` for local research notes. Private remote backup remains optional.

- Use the approved local Vault outside the Pages repository.
- Initialize stable research IDs and note templates.
- Record claims, assumptions, dependencies, literature, failures and reviews.
- Export only hash-approved allowlisted notes through the private exporter.

Gate: the whole Vault, backlinks, transclusions and private attachments never enter public CI.

## Phase 7 — External research operation

State: `planned`.

- Researchers select stable public challenge IDs.
- Work arrives through GitHub Issues, forks and PRs.
- Maintainers triage internally in Linear and update Obsidian knowledge.
- Results are classified as proof, counterexample, reproduction, partial result, failure, obstruction or pending review.
- Accepted public records retain evidence and contributor consent.

Gate: AI output or PR merge alone cannot resolve a scientific challenge.

## Phase 8 — Claim registry, Lean and benchmark

State: `planned after MVP review`.

- Freeze the audited manuscript claim scope.
- Map every scoped claim to assumptions, equations, Lean declarations and evidence.
- Record formal, semantic, novelty, independent and empirical status separately.
- Specify 10 calibration and 20 open benchmark candidates; do not call them solved.
- Reproduce immutable Lean releases before expanding formal claims.

Gate: semantic mismatch, unapproved axiom, `sorry`, or unreproduced output blocks verified status.

## Phase 9 — Approved public release

State: `requires_approval`.

- Run full regression and publication-link checks.
- Publish only approved claims, data, contributors and artifacts.
- Create a new version/DOI only for a real frozen release.
- Preserve every earlier tag, DOI and cited artifact.
- Publish an implementation and scientific-limitations report.
