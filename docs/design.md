# Design

## Product boundary

`humanizer-cs` is the final communication pass after technical investigation and before an approved external action. It can audit or rewrite supplied text. It does not discover bugs, review code, run validation, make repository decisions, or post upstream.

```mermaid
flowchart LR
    D[Developer draft and evidence] --> P{Project policy allows assistance?}
    P -->|No| B[Stop without paste-ready text]
    P -->|Yes| F[Freeze facts, terms, severity, and uncertainty]
    F --> A[Apply issue, PR, review, reply, or discussion contract]
    A --> T[Audit trust and reviewability]
    T --> O[Return local draft]
    O --> G{External action separately approved?}
    G -->|No| L[Keep local]
    G -->|Yes| U[Publish through the owning workflow]
```

## Invariants

1. Policy-blocked text has no paste-ready alternative.
2. Every factual sentence in a rewrite is traceable to the input or supplied evidence.
3. Protected literals remain byte-for-byte equal unless an explicit verified correction is requested.
4. Evidence strength, normative force, negation, scope, and review severity do not drift.
5. Official templates and project terminology outrank generic style.
6. Style edits cannot claim external authorization or completed validation.
7. The skill does not simulate a named person or introduce fake human imperfections.

## Context architecture

The always-loaded `SKILL.md` contains routing, gates, and the final audit. Detailed rules are loaded once, by need:

| Reference | Load condition |
| --- | --- |
| `trust-and-policy.md` | Always |
| `artifact-contracts.md` | Always; select one artifact section |
| `field-evidence.md` | Context-depth, label, or unfamiliar-project calibration |
| `bilingual-terminology.md` | Chinese, translation, or mixed-language input |
| `anti-patterns.md` | Audit mode or strongly templated prose |

This keeps the common prompt compact while retaining enough precision for high-risk cases.

## Evaluation model

Each fixture records:

- artifact, locale, mode, and policy state;
- input and expected output;
- protected literals that must survive;
- required signals that prove the artifact contract is present;
- forbidden signals that detect trust or style regressions.

The dependency-free validator checks package structure and deterministic fixture invariants. These checks do not prove model behavior. Model-based forward tests remain a release requirement once an isolated evaluation runner is selected.

The historical corpus is a separate evidence layer. It checks whether generic rules conflict with observed cross-project collaboration patterns, but it does not supply expected model outputs or treat frequency as quality.

On 2026-07-24, two isolated fresh-context manual forward tests exercised the new corpus-derived guards. The inline review stayed a short unlabeled question without invented impact; the pull-request rewrite preserved its headings, `/kind bug`, unrun-test statement, and release-note block. These passes show that the instructions are executable, but they do not replace an automated model evaluation runner.

## Release boundary

The source repository is public. Pushing a branch, publishing a release, submitting to a skill directory, or announcing the project remain separate external actions that require an exact review of target, text, diff, tests, and residual risks.
