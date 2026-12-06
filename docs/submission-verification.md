# External submission verification procedure

This procedure applies to proofs, Lean code, calculations, simulations, empirical comparisons, counterexamples, and negative results. Automation checks an artifact; it does not automatically accept a scientific claim.

## Intake

Every submission identifies a stable project, challenge, benchmark, or claim ID; exact source version; authorship and rights; material AI assistance; conflicts of interest; and an immutable public evidence package where possible. Unreviewed work remains `submitted` and cannot change an official research status.

## Lean and formal-proof gate

Required evidence:

1. exact statement, quantifiers, hypotheses, definitions, conclusion and source location;
2. corresponding Lean declaration and repository commit;
3. pinned `lean-toolchain`, dependency manifest and clean-environment commands;
4. complete build and targeted theorem logs with exit codes;
5. searches for `sorry`, `admit`, `sorryAx`, unsafe bypasses and unapproved axioms;
6. theorem-level transitive `#print axioms` output;
7. semantic comparison showing that no assumption, conclusion, definition or quantifier changed without a new claim ID;
8. relevant boundary tests, counterexamples or alternative models; and
9. a separate result for independent replay or an independent-kernel checker.

A clean build may set `formal_status: checked`. It does not establish semantic equivalence, novelty, continuum validity, physical validity, or independent reproduction.

## Computational and numerical gate

Required evidence:

1. a question and success, failure or falsification rule fixed before final comparison;
2. input versions, generation procedure, rights, exclusions, preprocessing and checksums;
3. code commit, dependency lock or container, exact commands, random seed, relevant hardware settings and machine-readable outputs;
4. units, tolerance, uncertainty model, error propagation, convergence and sensitivity checks;
5. failed runs and post-hoc changes relevant to interpretation;
6. a baseline or competing calculation under the same comparison rule; and
7. an independent rerun before acceptance.

A stored output without executable provenance is not a reproduction. A reference output reused as an input cannot validate itself.

## Empirical and physical-evidence gate

Also distinguish fixed inputs, free parameters, priors, fitted data and held-out data. Record the observable, units, calibration, selection effects, statistical method, multiple-testing treatment, systematic uncertainty, applicability range and measurements that would contradict the claim.

Agreement after fitting is a fit or consistency check, not a parameter-free prediction. Agreement with one dataset does not establish the whole model or uniqueness over alternatives.

## Review roles

- The submitter supplies the complete record.
- Automation checks schemas, hashes, builds, tests and artifact consistency.
- A semantic reviewer checks the statement and assumptions.
- An independent reproducer reruns the package without unrecorded submitter context.
- A domain reviewer evaluates interpretation, novelty and limitations.
- The Research Lead decides whether a reviewed result enters the official program or portal.

One person may hold multiple roles, but the record states this. Repeated runs by the author or the same AI system are not independent review.

## Outcomes

- `accepted`: required scoped gates pass;
- `accepted_partial`: a bounded result passes while broader claims remain open;
- `needs_reproduction`: the package is testable but has no independent rerun;
- `needs_information`: required evidence is missing;
- `disputed`: qualified reviewers disagree and the disagreement is preserved;
- `refuted`: a valid counterexample or decisive failed test defeats the scoped claim;
- `unverifiable`: rights, data, environment or provenance prevent the check; or
- `withdrawn`: the record is withdrawn without erasing public history.

Accepted records link the exact commit, logs, evidence package, reviewer scope and limitations. Negative and refuted results remain part of the research record.

## Publication boundary

Public CI receives no private Vault, Linear, release or deployment credentials. External pull requests do not execute privileged `pull_request_target` code. A reviewed result reaches the portal only through a separate approved public-data change and Research Lead merge.
