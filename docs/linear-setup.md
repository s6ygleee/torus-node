# Linear setup guide and import contract

Local OAuth registration is confirmed. Verify team access in a session exposing Linear tools before applying this setup.

After an official OAuth/MCP connection, query existing workspace, team, project and workflow IDs before creating anything. Reuse an existing Torus-Node workspace/team. Never paste an API token into chat or a repository.

Suggested names, not observed facts:

- workspace: `Torus-Node Research`
- team key: `TN`
- weekly cycle
- workflow: Triage, Backlog, Ready, In Progress, Review, Verification, Done, Blocked, Canceled

Set the Linear issue priority to Urgent for a P0 release or safety blocker, High for P1 research and participation work, and Low for optional P2 improvements. Leave untriaged issues without a priority until reviewed. A merged PR may move an issue to Review. A reviewer checks the acceptance criteria before moving it to Done.

Labels: foundations, spacetime-gravity, gauge-matter, geometry, number-theory-spectrum, formal-verification, computation-experiment, literature, publications, infrastructure, community.

Use `templates/linear/issues.csv` as a reviewable import start. Mock rows never become live progress. Public Issues feed Linear through manual triage or one-way ingestion; private comments never synchronize back to GitHub.

## Promote a reviewed roadmap

In the private operator environment, prepare a candidate matching the current public roadmap format. The reviewer reads the exact candidate and records its SHA-256, an offset-aware approval timestamp and their identity in a private JSON manifest with keys `artifact` (value `roadmap.json`), `approved` (true), `sha256`, `approved_at` and `approved_by`. Restrict write access to the approval record to authorized reviewers. Every candidate change requires a new review.

Run `python scripts/export_public_roadmap.py <candidate> <private-manifest> data/public/roadmap.json` in a staging checkout. Use separate paths for both inputs outside the public checkout. If collection fails, keep the existing snapshot and timestamp. Review the resulting public diff before publishing.
