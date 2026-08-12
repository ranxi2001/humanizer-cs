# Contributing

Contributions should improve developer trust or reduce reviewer effort without flattening project-specific voice.

## Before changing behavior

1. Identify the affected artifact, locale, policy state, and failure mode.
2. Explain whether the change protects trust, reviewability, or style.
3. Check current primary guidance when the change depends on a repository policy or terminology standard.
4. Add a focused fixture to `evals/cases.json`.
5. Run `make manifest` when any file under `skills/humanizer-cs/` changes.
6. Run `make check`.

Changes to P0 trust rules need a counterexample showing why the previous rule was insufficient and a false-positive guard showing where the new rule must not apply.

Do not add broad word bans, detector scores, intentional errors, personality injection, or undocumented network dependencies. Keep project-specific terminology in the target project unless the rule generalizes across software-engineering communities.

Corpus changes must keep the pre-2026 cutoff, deterministic selection, exact public source URLs, explicit selection gaps, and raw-text exclusion. Do not commit comment bodies, titles, usernames, avatars, email addresses, or inferred contributor profiles. Treat aggregate frequency as descriptive evidence, not a quality score.

## AI assistance

AI assistance is allowed in this repository. Disclose material use in the pull request, review the complete change, run the relevant evaluation, and be prepared to explain every claim and instruction. Do not submit generated review replies that you have not independently assessed.

## Pull requests

Describe:

- the developer-communication failure;
- the artifact and language boundary;
- the changed invariant or reference;
- evaluation cases added;
- validation run and remaining model-behavior limits.

By contributing, you agree that your contribution is licensed under the repository's MIT License.
