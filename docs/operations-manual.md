# MVP operations manual

## Daily

Triage public Issues and Discussions, remove spam, find duplicates, acknowledge reproducible criticism, and update internal work state. Do not copy private discussion into public replies. Record failed attempts and blockers.

## Weekly

The Research Lead selects priorities and reviews public candidates. Run:

```text
python scripts/validate_public_data.py
python -m unittest discover -s tests -v
python tools/check_site.py
```

Review diffs, provenance, timestamps and evidence. The existing Monday workflow handles publication metadata separately.

## Add research

1. Assign an unused stable ID in the private registry.
2. Write the exact statement, dependencies, status axes, limitations and evidence plan.
3. Obtain content-hash approval for public fields and attachments.
4. Export to a review branch; validate schemas and leak rules.
5. Open a PR with approval record, tests and rollback.
6. Merge/publish only after authorized review.

## Contributions

GitHub content is readable without an account. Issues, Discussions and PRs require a GitHub account. A static page must not pretend to submit data. Before adding an external form, document its processor, retention, consent, deletion and spam controls.

Credit is consent- and evidence-based. Authorship decisions remain separate.

## Incident and rollback

Stop export/deployment on schema, leak, link, approval or test failure. Remove the item from current indexes, rotate exposed credentials, and document the incident. Revert the reviewed merge commit to restore the last approved Pages snapshot. Public Git history and caches may retain published data.
