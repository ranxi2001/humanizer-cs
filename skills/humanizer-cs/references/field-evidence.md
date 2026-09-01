# Field evidence

Load this reference when deciding how much context to repeat, whether to add a review label, or how strongly to normalize an unfamiliar project's artifact shape.

## Evidence boundary

The historical corpus v1 contains 687 de-identified derived records from 88 public threads in eight mature projects. It samples closed issues, merged pull requests, and closed unmerged pull requests from 2019, 2021, 2023, and 2025. It stores source URLs and lexical features, not bodies or usernames; the URLs remain traceable to public authors.

Treat the corpus as a false-positive guard, not a voice template:

- accepted work is not automatically good prose;
- common wording is not automatically correct;
- rare wording is not automatically artificial;
- GitHub-only behavior does not represent Gerrit, mailing lists, Trac, or chat;
- project rules and the supplied evidence still outrank corpus patterns.

## Calibrated rules

### Preserve native structure

Keep project templates, checklists, release-note blocks, issue-closing syntax, and slash commands. Do not replace them with a generic structure merely because the generic version is shorter.

### Match context depth to the artifact

Issue and pull-request bodies should carry enough anchors to be inspected without reconstructing the author's environment. Prefer supplied commands, paths, symbols, issue links, observed output, and explicit validation boundaries.

Inline comments already point to a diff location. For a local naming, syntax, documentation, or test request, one sentence or a focused question can be complete. Add trigger and consequence when the risk is not visible locally; never invent them to fill a review template.

Review replies are incremental. State only the new decision, code change, evidence, or unresolved disagreement. Repeat a symbol, SHA, or command when it disambiguates the update, not to make the reply look standalone.

### Preserve contextual addressing

A 2026-09-01 read-only audit revisited all 687 exact source URLs in corpus v1 and classified GitHub-rendered `user-mention` links and blockquotes without storing bodies or usernames. Among 306 comments and bodies authored by repository members or collaborators, 61 contained an account mention and 24 contained a blockquote. The pattern concentrated in flat issue and pull-request comments: 54 of 214 contained an account mention, 22 used a blockquote, and six used both. By contrast, none of the 22 maintainer-authored inline review replies added an account mention, and two used a blockquote.

The observed messages use these devices for concrete routing: a [Go issue reply](https://github.com/golang/go/issues/76228#issuecomment-3518183258) addresses the reporter before requesting a separate reproduction, a [CPython issue reply](https://github.com/python/cpython/issues/107565#issuecomment-1694382170) quotes the pending question and hands the remaining decision to another participant, and a [Rust pull-request reply](https://github.com/rust-lang/rust/pull/58057#issuecomment-462736828) answers two quoted questions while directing one to a project team and another contributor. A multi-point [Arrow issue reply](https://github.com/apache/arrow/issues/48123#issuecomment-3540406326) uses focused quotations without a mention because the selected questions already identify the response.

This supports a contextual rule, not a quota: preserve or add exact addressing when flat-thread ambiguity, a delayed response, multiple questions, or a handoff makes it useful. Inline placement and an immediately preceding one-point message are strong false-positive guards against mechanical mentions and quotations.

Engineering summaries are status indexes. Use locators, exact states, blockers,
and next owners; do not turn each row into a full task report.

### Calibrate intent without imposing syntax

Use severity labels when the target project uses them or when a reader could otherwise mistake a blocker for a preference. Do not add `blocking:`, `nit:`, or `suggestion:` mechanically.

Preserve legitimate questions and uncertainty. A direct question is more trustworthy than a fabricated finding when reachability or impact is not established.

Preserve prior-art relationships. If another issue, PR, or discussion partially
overlaps the current work, name the relationship and next useful action instead
of rewriting it as either duplicate or unrelated.

Courtesy is compatible with directness, but it is not a required wrapper. In a direct reply, retain or add at most one natural acknowledgment when it recognizes the preceding contribution; remove it when it delays the technical update. A new finding can start with the behavior or question.

## Traceability

The methodology, aggregate counts, manual-audit links, limitations, source index, and rebuilding command live in the public repository's `docs/corpus-v1.md` and `research/corpus-v1/` directories.
