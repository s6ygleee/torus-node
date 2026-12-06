# Private Obsidian Vault setup

State: `implemented` for the approved local Vault.

In Obsidian, choose Open folder as vault and select the existing local research folder. Start with `00_Dashboard/Home.md`. The Vault uses Markdown and relative links. Any remote backup requires a separate choice of storage and access.

The proposed structure and templates are in `templates/obsidian/`. Stable research IDs use `AX-*`, `DEF-*`, `LEM-*`, `THM-*`, `CONJ-*`, `OPEN-*`, `PRED-*`, `EXP-*`, `REF-*`, and `FAIL-*`. Project/challenge IDs use `TN-P###` and `TN-C###` and are never recycled.

Only a private approval manifest may authorize export. `scripts/export_public_notes.py` checks exact hashes, rejects symlinks and private markers/links, and copies only approved files. Run it privately; public CI must never mount the Vault.

Prepare a Markdown body in the private release-candidate folder, without YAML or TOML front matter. Review those exact bytes. In each private JSON manifest entry set `source_id` to the originating note ID, `source` to the reviewed candidate path relative to the Vault, `allowed_fields` to `["body"]`, and `allowed_attachments` to `[]`. Older manifests without field-level approval require a fresh review.


## Withdrawing a note

Remove the approval from the private manifest and export to a fresh destination path outside the Vault. Each successful export creates a complete snapshot, including an empty directory when all approvals have been withdrawn. A write failure leaves the requested new snapshot unpublished. Review the difference against the last public snapshot, including deletions. In the review branch, remove the withdrawn page and its index, search and graph references before running the site checks. Overlaying a new snapshot on old files can retain withdrawn material. Already published copies can persist in Git history and caches.
