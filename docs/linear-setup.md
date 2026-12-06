# Linear setup guide and import contract

The official connection and live team access were verified on 2026-12-06. The maintainer manages the connected workspace through the official authorization; no API key is stored in a repository.

The existing `Torus-Node Research` workspace and `TOR` team are reused. Duplicate checks run before creation. Never paste an API token into chat or a repository.

## Observed operations board

- `P-TOR-1`: 30-Day Public MVP & Safe Integration
- `P-TOR-2`: Lean v1.1.0 Reproduction Audit
- `P-TOR-3`: Core Claims & Assumptions Audit
- `TOR-5`: active GitHub/Linear/Obsidian baseline reconciliation
- `TOR-6`: default-deny export and portal regression gate
- `TOR-7`: immutable Lean v1.1.0 reproduction
- `TOR-8`: core claim scope and assumption dependency map

The eleven research-area labels in this document are installed. The team still has the default workflow (`Backlog`, `Todo`, `In Progress`, `Done`, `Canceled`, `Duplicate`) and no cycle. Configure the following in the Linear UI before treating the intended workflow as implemented:

- workflow: Triage, Backlog, Ready, In Progress, Review, Verification, Done, Blocked, Canceled
- cycle: one week

GitHub automatic branch and pull-request linkage is not yet evidenced. Verify the official GitHub integration with one review PR before marking it connected. A generated Linear branch name alone is not proof that the GitHub App can read the repository.

Set the Linear issue priority to Urgent for a P0 release or safety blocker, High for P1 research and participation work, and Low for optional P2 improvements. Leave untriaged issues without a priority until reviewed. A merged PR may move an issue to Review. A reviewer checks the acceptance criteria before moving it to Done.

Installed labels: foundations, spacetime-gravity, gauge-matter, geometry, number-theory-spectrum, formal-verification, computation-experiment, literature, publications, infrastructure, community.

Use `templates/linear/issues.csv` as a reviewable import start. Mock rows never become live progress. Public Issues feed Linear through manual triage or one-way ingestion; private comments never synchronize back to GitHub.

## Promote a reviewed roadmap

In the private operator environment, prepare a candidate matching the current public roadmap format. The reviewer reads the exact candidate and records its SHA-256, an offset-aware approval timestamp and their identity in a private JSON manifest with keys `artifact` (value `roadmap.json`), `approved` (true), `sha256`, `approved_at` and `approved_by`. Restrict write access to the approval record to authorized reviewers. Every candidate change requires a new review.

Run `python scripts/export_public_roadmap.py <candidate> <private-manifest> data/public/roadmap.json` in a staging checkout. Use separate paths for both inputs outside the public checkout. If collection fails, keep the existing snapshot and timestamp. Review the resulting public diff before publishing.
