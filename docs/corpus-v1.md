# Historical communication corpus v1

Observed at: 2026-07-24T08:30:30Z

## Purpose

This corpus tests whether `humanizer-cs` guidance matches communication that actually occurred in mature open-source projects before 2026. It is descriptive evidence, not a collection of text to imitate and not a quality label for individual contributors.

The checked-in snapshot contains 687 human-authored records from 88 public issue and pull-request threads. It covers Apache Arrow, Django, Go, Kubernetes, VS Code, NumPy, CPython, and Rust. Records newer than `2025-12-31T23:59:59Z` are rejected by validation.

## Sampling

Four one-month windows represent different stages of the GitHub collaboration history: February 2019, May 2021, August 2023, and November 2025. For each repository and window, the collector searches three outcome strata:

- closed issue;
- merged pull request;
- closed pull request that was not merged.

For each stratum, the collector filters human-authored entries from the first 100 search results ordered by creation time and chooses one with a stable SHA-256-derived index. Merged and unmerged threads are both included to avoid treating acceptance as proof of communication quality.

Eight of the 96 theoretical strata had no usable GitHub result. Django had no GitHub issue result in the four windows; its [official contribution flow](https://docs.djangoproject.com/en/dev/internals/contributing/writing-code/submitting-patches/) uses Trac tickets for non-trivial work. Go had no merged GitHub pull request in the four windows; its [official contribution guide](https://go.dev/doc/contribute) identifies Gerrit as the primary review workflow and GitHub pull requests as a synchronized entry path. These are recorded as selection gaps rather than backfilled with a different query.

The selection is deterministic for the observed search pages, but it is not a representative random sample of all open source. GitHub search indexes, edited comments, deleted accounts, migrated issue trackers, and repository workflows can change.

## Data boundary

The collector reads public bodies in memory and immediately reduces them to:

- canonical repository, thread, and message URLs;
- creation time and GitHub author-association category;
- artifact and thread-outcome categories;
- a coarse length bucket;
- transparent lexical features such as code spans, links, issue references, questions, requests, uncertainty, validation language, courtesy markers, and project automation commands.

Raw bodies, titles, usernames, display names, avatars, reactions, email addresses, and attachments are not written to the corpus. Bots are excluded. The records are de-identified but not anonymous: their exact public source URLs deliberately allow a reviewer to return to the original message and author. The validator rejects raw-text and username-shaped fields, post-cutoff timestamps, duplicate source URLs, unknown repositories, unselected threads, thread-count drift, and summary drift.

On 2026-09-01, a secondary read-only audit revisited the 687 checked-in exact source URLs and classified GitHub-rendered user-mention links and blockquotes. It reduced the rendered bodies to aggregate counts and source-located examples in memory; it did not add bodies, usernames, or a resampled thread set to the repository.

The corpus is stored in [research/corpus-v1](../research/corpus-v1/). Rebuild it with a read-only GitHub token:

```bash
GITHUB_TOKEN=... python3 scripts/build_corpus.py
```

## Descriptive results

`technical anchor` means that the message contains at least one code span, link, issue reference, or validation marker. Percentages below are unweighted record counts; active threads and projects contribute more messages.

| Artifact | Records | Technical anchor | Question | Request | Courtesy | Under 240 characters |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Issue body | 28 | 24 (86%) | 10 (36%) | 15 (54%) | 8 (29%) | 1 (4%) |
| Issue comment | 162 | 103 (64%) | 42 (26%) | 57 (35%) | 34 (21%) | 76 (47%) |
| Pull-request body | 56 | 46 (82%) | 17 (30%) | 21 (38%) | 14 (25%) | 17 (30%) |
| Pull-request comment | 353 | 210 (59%) | 100 (28%) | 125 (35%) | 120 (34%) | 179 (51%) |
| Inline review comment | 58 | 36 (62%) | 14 (24%) | 24 (41%) | 4 (7%) | 50 (86%) |
| Inline review reply | 30 | 10 (33%) | 4 (13%) | 2 (7%) | 1 (3%) | 28 (93%) |

### Contextual addressing audit

`Maintainer` below means a GitHub `MEMBER`, `OWNER`, or `COLLABORATOR` association. `Mention` counts rendered user-mention links, including one mention inside quoted text; `blockquote` counts rendered Markdown blockquotes. These are descriptive message counts, not quality scores or requirements.

| Artifact | Records | Mention | Blockquote | Maintainer records | Maintainer mention | Maintainer blockquote |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Issue body | 28 | 5 | 1 | 9 | 2 | 0 |
| Issue comment | 162 | 33 | 20 | 51 | 8 | 6 |
| Pull-request body | 56 | 9 | 0 | 20 | 5 | 0 |
| Pull-request comment | 353 | 99 | 44 | 163 | 46 | 16 |
| Inline review comment | 58 | 0 | 0 | 41 | 0 | 0 |
| Inline review reply | 30 | 2 | 2 | 22 | 0 | 2 |
| **Total** | **687** | **148** | **67** | **306** | **61** | **24** |

Within maintainer-authored flat issue and pull-request comments, 54 of 214 messages contain a rendered account mention, 22 use a blockquote, and six use both. Examples include a [Go issue reply](https://github.com/golang/go/issues/76228#issuecomment-3518183258) that addresses the reporter before requesting bounded diagnostics, a [CPython issue reply](https://github.com/python/cpython/issues/107565#issuecomment-1694382170) that quotes the open question and hands the remaining decision to another participant, and a [Rust pull-request reply](https://github.com/rust-lang/rust/pull/58057#issuecomment-462736828) that answers two quoted questions and routes each follow-up. The absence of maintainer mentions from the 22 inline review replies is the counterexample: visible threading often supplies the addressee already.

The fixed manual audit covered the first four issue bodies, pull-request bodies, inline review comments, and inline replies after sorting each artifact by record ID. It checked the source text in place without copying it into the repository.

## Findings used by the skill

1. **Repository structure outranks a generic ideal.** The [Kubernetes PR](https://github.com/kubernetes/kubernetes/pull/101731) uses bot commands and a release-note block, while the [Django PR](https://github.com/django/django/pull/20287) uses a Trac ticket and checklist. A rewrite must preserve those protocols even when a shorter generic body looks cleaner.
2. **Issue and PR bodies usually carry inspectable anchors.** The [NumPy issue](https://github.com/numpy/numpy/issues/24350) ties failures to commands and paths, while another [NumPy issue](https://github.com/numpy/numpy/issues/30272) includes a reproducer and exact error. The skill should prefer supplied evidence over added narrative, without turning the presence of a test command into a passing result.
3. **Inline review is local and often terse.** In the sample, 50 of 58 inline comments are under 240 characters. The audited comments range from a direct syntax correction in [Kubernetes](https://github.com/kubernetes/kubernetes/pull/119872#discussion_r1296896127) to a focused documentation request in [Arrow](https://github.com/apache/arrow/pull/37150#discussion_r1293604146) and an uncertainty-preserving question in [Arrow](https://github.com/apache/arrow/pull/3584#discussion_r255054145). Do not expand every local comment into a standalone bug report or invent impact to fill a template.
4. **No cross-project severity syntax emerged.** None of the 58 inline comments matched the corpus's explicit `blocking:`, `non-blocking:`, `nit:`, `suggestion:`, or `question:` syntax. This does not show that labels are bad; it shows that labels must follow project convention or resolve real ambiguity rather than being added mechanically.
5. **Replies are incremental state.** In the sample, 28 of 30 inline replies are under 240 characters and only two begin with acknowledgment language. Audited replies include a concise agreement in [Django](https://github.com/django/django/pull/17173#discussion_r1306407645), an observed failure in [VS Code](https://github.com/microsoft/vscode/pull/68418#discussion_r256004466), and a contextual result in [Kubernetes](https://github.com/kubernetes/kubernetes/pull/73739#discussion_r268604071). A rewrite should add the decision, change, or evidence without restating settled context.
6. **Questions and uncertainty are normal engineering states.** Questions appear in 14 of 58 inline comments and uncertainty markers in 15. Do not turn a question into a finding or remove a qualification merely to sound decisive.
7. **Automation language is project-specific protocol.** The snapshot contains 71 human-authored slash-command markers, concentrated in issue and pull-request discussions. Preserve exact commands and keep them separate from prose.
8. **Addressing depends on thread shape.** Mentions and focused quotations form a material minority of flat maintainer conversation, especially for delayed replies, multiple questions, and handoffs. Preserve or add them when they make the recipient or point explicit; do not impose them on inline replies whose UI already carries that context.

## What the corpus cannot establish

- A merged pull request does not prove that every message in it is exemplary.
- Lexical features do not measure correctness, courtesy, trust, or review quality.
- GitHub does not represent mailing lists, Gerrit, Trac, chat, design documents, or private maintainer discussions.
- The sample is English-dominant and cannot validate Chinese translation behavior.
- Record counts are not balanced by project or thread, so percentages are descriptive rather than population estimates.
- The corpus does not measure whether `humanizer-cs` output reduces clarification rounds; that requires model forward tests and maintainer evaluation.
- The presence of a mention or blockquote does not prove it was necessary, and its absence does not make a reply unclear. The audit supports contextual use, not a frequency target.

The repository's MIT license covers the collector, validation code, documentation, and derived factual records. It does not copy, relicense, or claim ownership of the linked GitHub messages.
