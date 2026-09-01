# Design

## Product boundary

`humanizer-cs` is the final communication pass after technical investigation and before an approved external action. It can audit or rewrite supplied text. It does not discover bugs, review code, run validation, make repository decisions, or post upstream.

```mermaid
flowchart LR
    D[Developer draft and evidence] --> P{Project policy allows assistance?}
    P -->|No| B[Stop without paste-ready text]
    P -->|Yes| F[Freeze facts, terms, severity, and uncertainty]
    F --> A[Apply issue, PR, review, reply, discussion, or summary contract]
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
8. Status summaries distinguish reporter-owned completion from external
   acceptance, maintainer timing, and blocked ownership. Manager-facing
   summaries group related activity into independent outcomes and separate the
   decision surface from supplied evidence without deleting technical-report
   support.
9. Chinese technical prose uses established terms and explicit referents; it
   does not manufacture measurements, causes, or conclusions to complete a
   rhetorical or tabular pattern.
10. Release checks are read-only and non-blocking. An upgrade requires explicit
    confirmation of the exact release, refuses local drift, validates both
    runtime manifests, and retains a recoverable backup.
11. The final formatting gate rejects fixed-column hard wrapping in prose while
    preserving line breaks required by Markdown structure, templates, quoted
    content, and explicit project rules.
12. Final communication is derived from the repository or user-approved
    baseline and accepted result, not discarded session-only proposals. This
    does not erase real removals, required negation, compatibility, safety,
    quotation, comparison, or audit facts.
13. Reply rewrites preserve or add exact participant and quotation anchors when
    flat-thread ambiguity, intervening comments, multiple questions, or a
    handoff makes them decision-relevant. They do not invent handles, alter
    quoted wording, or duplicate addressing already supplied by inline UI.

## Context architecture

The always-loaded `SKILL.md` contains routing, gates, and the final audit. Detailed rules are loaded once, by need:

| Reference | Load condition |
| --- | --- |
| `trust-and-policy.md` | Always |
| `artifact-contracts.md` | Always; select one artifact section |
| `comment-communication.md` | Review comments, replies, and discussions; thread cadence and the no-post gate |
| `engineering-summaries.md` | Weekly reports, manager-facing status, executive report sections, release summaries, internship updates |
| `field-evidence.md` | Context-depth, label, or unfamiliar-project calibration |
| `bilingual-terminology.md` | Chinese, translation, or mixed-language input |
| `chinese-technical-prose.md` | Chinese research notes, experiment reports, incident summaries, status tables, or rhetorical technical prose |
| `anti-patterns.md` | Audit mode or strongly templated prose |

This keeps the common prompt compact while retaining enough precision for high-risk cases.

## Evaluation model

Each fixture records:

- artifact, locale, mode, and policy state;
- input and expected output;
- protected literals that must survive;
- required signals that prove the artifact contract is present;
- forbidden signals that detect trust or style regressions.

The dependency-free validator checks package structure and deterministic fixture invariants. These checks do not prove model behavior.

`scripts/evaluate_model.py` can score recorded model outputs against the same fixture signals without network access. A recorded output file must identify `schema_version`, `model`, `observed_at`, `prompt_revision`, and per-case outputs. The runner checks protected literals, required signals, forbidden signals, policy-blocked output, audit labels, and case-specific formatting policies. It does not require exact wording, detect every contradiction or fabrication, or prove future behavior for another model, prompt, or client. Version `0.4.0` adds Chinese technical-prose fixtures for terminology, explicit referents, neutral labels, measured relations, concise complete rows, required headings, and unknown-cause boundaries. Version `0.5.0` adds summary-first fixtures for outcome grouping, evidence layering, section roles, and detailed-report preservation. Version `0.5.1` adds a final gate against mechanical fixed-column prose wrapping with structural Markdown exceptions. Version `0.5.2` distinguishes discarded session-only alternatives from real baseline changes and protects both omission and preservation behavior. Version `0.5.3` adds paired coverage for contextual mention-plus-quotation addressing and inline-reply restraint. Release evaluation still requires recorded outputs plus human review for factual equivalence and unsupported additions.

The historical corpus is a separate evidence layer. It checks whether generic rules conflict with observed cross-project collaboration patterns, but it does not supply expected model outputs or treat frequency as quality.

On 2026-07-24, two isolated fresh-context manual forward tests exercised the corpus-derived guards. The inline review stayed a short unlabeled question without invented impact; the pull-request rewrite preserved its headings, `/kind bug`, unrun-test statement, and release-note block. These passes show that the instructions are executable, but recorded model scoring is still needed when claiming behavior for a specific model revision.

## Release boundary

The source repository is public. Pushing a branch, publishing a release, submitting to a skill directory, or announcing the project remain separate external actions that require an exact review of target, text, diff, tests, recorded model-evaluation status, and residual risks.

The runtime updater is intentionally narrower than a package manager. Agent
Skills has no portable startup hook, so `v0.4.6` checks only when the skill is
invoked and tool execution is available. The checker caches success for 24
hours, considers only stable `vX.Y.Z` releases, and does not block communication
work when GitHub is unavailable. The installer binds user confirmation to a
release ID, tag, and resolved commit, downloads that commit from the fixed
repository, rejects unsafe archive entries and local drift, then swaps the
validated directory while retaining the previous version. This protects
reproducibility over HTTPS but is not an independent publisher signature.
