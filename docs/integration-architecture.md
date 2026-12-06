# Integration architecture

## Sources of truth

- Linear: internal work state, responsibility, priority and schedule, after an authorized connection exists.
- Private Obsidian Markdown: research statements, dependencies, interpretation, literature and failed approaches.
- GitHub: formal proofs, experiments, tests, paper versions, reviewed public data and history.
- GitHub Issues/Discussions: public reports and scientific discussion.
- DOI repositories: immutable publication and release records.

The portal renders only reviewed GitHub content. Visitors do not need Linear or Vault access.

## Trust boundary

```text
private Linear/Vault -> private allowlist + hash approval -> review patch/branch
                    -> public schema and leak checks -> pull request
                    -> human review -> main -> existing GitHub Pages deployment
```

Private export and public build are separate. Public CI consumes only committed public files. A failed connection retains the last approved snapshot and its `updated_at`; it never publishes mock progress.

Each public entity has a permanent ID, source version, update time, provenance, independent status axes, summary, and evidence links. Internal IDs and URLs are excluded. New titles, summaries, entities and attachments require approval. Only a previously approved state-field mapping may refresh automatically.

The MVP is manual and PR-based. Webhooks, bidirectional synchronization, Quartz, Obsidian Publish, and live Linear reads are optional, not dependencies.
