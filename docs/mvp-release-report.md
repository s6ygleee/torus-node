# MVP Release Candidate Report

Status: local release candidate; not deployed

Updated: 2026-12-06 (Asia/Seoul)

## Scope completed locally

- Added public project, challenge, knowledge, roadmap, and lab routes without replacing the existing static site.
- Added schema-validated public JSON catalogs and a default-deny Obsidian export prototype.
- Added governance, verification, Linear, Obsidian, operations, and 30-day execution documents.
- Added one browser-only educational Torus Geometry Lab. It is not presented as physical evidence.
- Added one theory-introduction concept image in the current navy, cyan, and gold design system. Its caption states that it is not a derivation.
- Added GitHub Issue/PR templates and a read-only public CI workflow.
- Added regression protection for published preprint repository, DOI, Zenodo, and Lean release references.

## Verification evidence

The following commands were executed locally on 2026-12-06 during the initial local review:

    python scripts/validate_public_data.py
    PUBLIC DATA CHECK PASSED: 3 projects, 3 challenges, 5 graph nodes

    python -m unittest discover -s tests -v
    Ran 18 tests: 17 passed, 1 skipped (local filesystem link creation unavailable)

    node tests/challenge-links.cjs
    1 test passed across all three challenge cards

    python tools/check_site.py
    SITE CHECK PASSED: 17 HTML pages, 435 local references

    python scripts/render_public_catalog.py --check
    exit 0 (four HTML catalogs agree with public JSON)

    node tests/torus-lab.cjs
    1 test passed for projection and redraw

    node --check assets/js/portal.js
    exit 0

    node --check assets/js/torus-lab.js
    exit 0

    git diff --check
    exit 0 (line-ending warnings only)

A local headless Chrome run at a 390 CSS-pixel viewport exercised the TN-C002 filter, participation link, navigation expansion and Lab radius input. The accessible readout changed and the canvas pixels changed. The knowledge relation map matched all four public edges. Following its assumption link after filtering to the theorem revealed the target record. All three pages fit the viewport. The local test uses a temporary profile and loopback server. Hosted CI execution is pending.

The browser-script test exercises card rendering with a local DOM fixture. It checks challenge IDs, Issue Form destinations and local template files. A live GitHub submission through maintainer triage still requires an approved public trial. Re-run the filesystem link test on a link-capable runner and retain its result before release.

### Upstream publication records checked on 2026-12-06

The GitHub release API returned published records for [v1.0.0](https://github.com/s6ygleee/torus-node-lean4/releases/tag/v1.0.0) (2026-11-01 17:18:10 UTC) and [v1.1.0](https://github.com/s6ygleee/torus-node-lean4/releases/tag/v1.1.0) (2026-11-14 20:31:00 UTC). Both records reported draft=false.

The publisher identifies [preprint v1](https://www.preprints.org/manuscript/202611.0941/v1) as posted on 10 November and [preprint v2](https://www.preprints.org/manuscript/202611.0941/v2) as posted on 16 November 2026. The publisher labels both versions as non-peer-reviewed preprints. The DOI resolver could not be checked through the web reader. Keep both versioned DOI links.

## Compatibility gate

The following are release-blocking invariants:

- The current GitHub Pages URL remains readable.
- The website and Lean Git repository URLs remain usable.
- Published preprint DOI links and existing Lean v1.0.0/v1.1.0 release links remain present.
- No repository transfer, rename, default-branch change, Pages source change, or production deployment occurs without explicit human approval and a rollback plan.

See docs/link-preservation-policy.md and tests/test_published_links.py.

## Not completed or not authorized

- Production deployment or merge: requires_approval
- GitHub Organization creation or repository transfer: requires_approval
- Branch ruleset changes: requires_approval
- Linear OAuth registration: tested locally. Team lookup and issue creation await a session with the Linear tools available.
- Local private Obsidian Vault: implemented. Remote hosting is optional and requires approval.
- External review requests, releases, DOI publication, or messages: requires_approval
- Independent scientific verification of Torus-Node claims: planned; no such result is implied by this portal work

## Release decision

Local MVP infrastructure is suitable for review after the strengthened checks pass. It is not yet an approved public release.
