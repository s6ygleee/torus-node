# Submissions

Submit a proof check, Lean development, calculation or data comparison as a pull request that adds one folder:

```
submissions/SUB-YYYY-NNN/
  manifest.json      required
  run.py             for computations: reproduces the result
  result.json        produced by run.py (not committed)
```

Pick the next free number and start the pull-request title with the submission ID, for example `SUB-2026-001: recompute the V1 top-mass bound`. `targets` must list public IDs from the [logic chain](../logic-chain.html) (LC-, PRED-, BR-), the [research map](../control-center.html) (P0-, P1-) or a challenge (TN-C).

## Manifest

Common keys: `id`, `kind` (`lean`, `computation` or `empirical`), `title`, `targets`, `submitter` (GitHub handle), `license`, `ai_assistance` (describe material assistance or write `none`), `claim`, `limitations`.

- `lean`: `{"repository": "https://github.com/OWNER/REPO", "commit": "<40-hex>", "build_targets": ["Module"], "declarations": ["Namespace.theorem"]}`
- `computation`: `{"command": ["python", "run.py"], "timeout_seconds": 600, "output": "result.json", "expected": [{"name": "m_t_bound", "value": 172.89, "tolerance": 0.01}]}`
- `empirical`: the `computation` block plus `"data": {"source": "...", "version": "...", "sha256": "<64-hex>"}`

## What the gate checks

The `Submission gate` workflow runs on every pull request that touches `submissions/`:

1. The manifest is complete and every target ID exists.
2. Lean: the repository is built at the pinned commit; `sorry`, `admit` and new `axiom` declarations fail the check; `#print axioms` for each declaration may use only `propext`, `Classical.choice` and `Quot.sound`.
3. Computation and empirical: the command is rerun in a clean runner and each output must match its declared value within tolerance.

A passing gate means the package builds or reproduces under its own declared rule. It does not establish that the statement matches the manuscript, that the method is sound, or that the result is new.

## After the gate

The maintainer performs or assigns semantic review and an independent rerun, then either requests changes or merges. Merging with a verification-feed entry in `data/public/control-center.json` is the acceptance record; the logic chain and research map are updated in the same pull request.
