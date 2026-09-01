# Changelog

## 0.5.3 - 2026-09-01

- Preserve or add supplied and verified `@handle` addressing in flat or multi-party replies when the recipient, handoff, or requested owner would otherwise be unclear.
- Use the smallest exact blockquote needed to anchor delayed or multi-point responses, while avoiding mechanical mentions and quotations in inline replies whose UI already provides context.
- Ground the rule in a read-only audit of all 687 exact corpus source URLs and add paired evaluation coverage for positive addressing and the inline-reply false-positive guard.
- Keep drafting separate from posting: a local mention may be part of the artifact, but the external notification remains behind the applicable action gate.

## 0.5.2 - 2026-08-28

- Distinguish discarded session-only proposals from repository or user-approved baseline changes when rewriting titles, pull requests, comments, and engineering summaries.
- Remove `X-free` framing and other correction-history residue while preserving real removals, required negation, compatibility, safety, quotation, comparison, and audit facts.
- Add paired evaluation coverage for omitting an unsaved implementation draft and retaining a public API migration.
- Make runtime manifest generation stable across LF and CRLF Git checkouts.

## 0.5.1 - 2026-08-25

- Add a final formatting gate that rejects fixed-column hard wrapping in prose, including automatic 80-column wrapping.
- Preserve intentional Markdown structure, templates, quoted content, and explicit repository formatting rules.
- Add deterministic evaluation and scorer coverage for unwrapping prose without flattening headings or lists.

## 0.5.0 - 2026-08-18

- Add a summary-first workflow for weekly reports, manager updates, and executive report sections: identify the reader's decision, group related activity into independent outcomes, and expose result, value or risk, and next action in a short scan.
- Separate manager-facing summaries from supplied evidence while preserving detailed commands, methodology, causal support, and design alternatives in technical-report bodies.
- Add section contracts for progress, learning, questions, and next plans; add Chinese guidance for literal technical use of `合同` and a 15-second readback gate.
- Add deterministic evaluation coverage for outcome grouping, evidence layering, section roles, and detailed-report false-positive protection.

## 0.4.6 - 2026-08-12

- Add an opt-out, once-daily stable Release check that runs when the installed skill is used and reports an available tag and commit without changing files.
- Require explicit confirmation of the exact release ID, tag, and commit before upgrading; reject release drift, unsafe archives, symlink targets, and locally modified runtime files.
- Add runtime version and SHA-256 manifest metadata, staged directory replacement, retained backups, and rollback when installation fails.
- Add offline tests for semantic-version ordering, caching, network failures, confirmation, local drift, archive safety, release drift, successful replacement, and rollback.

## 0.4.5 - 2026-08-12

- Add a dedicated comment-communication reference for incremental issue discussions, review replies, inline findings, and follow-ups.
- Allow one brief, context-specific acknowledgment in a direct reply while requiring the answer, evidence, and usually one focused next question or action to carry the message.
- Add a no-post gate for comments that add no new fact, decision, question, or action, plus guidance for bounded disagreement, failed reproduction, and design discussions.
- Add anti-patterns and six deterministic evaluation cases for canned acknowledgments, report dumps, question lists, unsupported process claims, and coordination replies; sync runtime metadata and local validation.

## 0.4.0 - 2026-08-04

- Add source-derived guidance for formal Chinese technical prose: established terminology, explicit referents, neutral labels, measured relations, concise table rows, and unknown-cause boundaries.
- Add false-positive guards so these rules do not overwrite project-native terms, evidence-bearing contrasts, required templates, later confirmed causes, or naturally concise maintainer conversation.
- Add evaluation fixtures for explicit referents, neutral experiment reporting, concise complete rows, required headings, and unresolved-cause handling. These deterministic fixtures validate signals; recorded model outputs still require separate scoring and human review.

## 0.3.0 - 2026-07-28

- Add source-derived rules from AgentCube, Karmada, and Intern Week Mail for reachability, mock-only questions, prior-art boundaries, flake evidence levels, reviewer-index PR bodies, standalone review comments, and engineering summaries.
- Add `engineering-summary` evaluation coverage for manager-facing status, completion versus acceptance, blockers, locators, and technical terms.
- Add `scripts/evaluate_model.py` plus `make evaluate-model` for offline scoring of recorded model outputs against fixture signals.
- Update runtime references, design documentation, README files, and UI metadata for the new summary artifact.

## 0.2.0 - 2026-07-24

- Add a reproducible pre-2026 field corpus with 687 de-identified derived records from 88 public threads across eight mature open-source projects.
- Add deterministic sampling, raw-text exclusion, cutoff, source-integrity, and aggregate-drift validation.
- Calibrate inline review comments and replies to their local thread context instead of forcing standalone report structure.
- Keep severity labels project-dependent and add regression cases for local review comments and project-native PR protocol.

## 0.1.0 - 2026-07-24

- Add the portable `humanizer-cs` Agent Skill for issues, pull requests, review comments, review replies, and maintainer discussions.
- Add policy, technical-truth, artifact-contract, and final trust-audit gates.
- Add restrained English-Chinese terminology guidance.
- Add seven deterministic evaluation cases for protected literals, evidence boundaries, severity, style, and policy-blocked output.
- Add dependency-free package validation, unit tests, and SHA-pinned GitHub Actions CI.
