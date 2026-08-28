# Research: humanizers for developer collaboration

Observed at: 2026-07-24

## Question

What should a humanizer preserve when the text is an issue, pull request, code review comment, review reply, or bilingual maintainer discussion rather than an article?

## Existing skills

The audit used current public source and pinned the inspected revisions.

| Project | Inspected revision | License | Useful ideas | Missing developer-collaboration behavior |
| --- | --- | --- | --- | --- |
| [blader/humanizer](https://github.com/blader/humanizer/tree/523374dee72d67c7b2b5f858ea0094ffda49c3ac) | `523374d`, v2.9.1 packaging state | MIT | No-fabrication rule, voice calibration, false-positive guards, portable packaging | General prose patterns dominate; no issue/PR/review contract, severity model, repository policy gate, or bilingual terminology control |
| [Aboudjem/humanizer-skill](https://github.com/Aboudjem/humanizer-skill/tree/9a7f35b7b9ad8c3abd71f10757ec9f91fb8ae165) | `9a7f35b` | MIT | Detect/rewrite/edit modes, technical voice, local CLI, tested pattern counts | Optimizes 53 writing patterns, voice profiles, and AI-tell scores; technical work is treated mainly as README/blog prose |
| [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing/tree/27156c7ae69fade80f2a3410e6899b780248709d) | `27156c7` | MIT | Context-sensitive false positives, detector tests, minimal edit mode, no unsupported specificity | Still organized around content profiles and stylometric/lexical signals; does not protect review severity, verification claims, or posting policy |
| [stephenturner/skill-deslop](https://github.com/stephenturner/skill-deslop/tree/a906154bef375d9d49ed2ad7da13b2db16f0d3d2) | `a906154` | MIT | Progressive references, scientific-register exceptions, directness/trust/density rubric | Scientific papers and technical blogs are the closest domain, but GitHub collaboration state and repository governance are absent |
| [ranxi2001/Onefly-Dev-Skills](https://github.com/ranxi2001/Onefly-Dev-Skills/tree/95e1f72e5e4666d447045b451b2fc34108e59d3d) | `95e1f72` | No license found at the inspected revision | Evidence-oriented issue, PR, and code-review workflows; reviewer attention budgets | It is a workflow collection rather than a humanizer and its text is not reused because no open-source license was present |

No inspected project made all of these first-class: artifact-specific contracts, repository AI policy, evidence-level preservation, review severity, exact test claims, and restrained English-Chinese terminology.

### Additional source review

Observed on 2026-08-28, [LB623/no-negative-echo](https://github.com/LB623/no-negative-echo/tree/c771b7e6b0bd908c7690e401007a5044cbaf47e0) at `c771b7e` under the MIT License separates discarded session-only alternatives from facts that a final artifact still needs. The useful product distinction is between an unsaved or rejected conversational proposal and an actual change from the repository or user-approved baseline. `humanizer-cs` adopts that distinction only for developer communication: titles, PR bodies, comments, and engineering summaries should not promote abandoned drafting history into project history, while real removals, migrations, compatibility constraints, safety facts, requested comparisons, quotations, audits, and domain negation remain explicit. The upstream scanner, installation workflow, filename/code surfaces, and high-assurance mutation procedure are outside this skill's communication-only boundary and are not imported.

## Primary engineering guidance

| Source | Relevant contract |
| --- | --- |
| [Google: How to write code review comments](https://google.github.io/eng-practices/review/reviewer/comments.html) | Be courteous, explain reasoning, address code rather than the developer, and label required versus optional comments |
| [Google: The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html) | Review optimizes code health; personal preference does not override equally valid engineering choices |
| [Conventional Comments](https://conventionalcomments.org/) | A small label/decorations/subject/discussion structure can make review intent machine-readable and explicit |
| [Kubernetes pull request process](https://www.kubernetes.dev/docs/guide/pull-requests/) | Contributors own correctness and review cost; current policy requires disclosure for AI-assisted PRs and prohibits AI-generated review responses |
| [Google: Write for a global audience](https://developers.google.com/style/translation) | Consistent terminology and unambiguous sentence structure reduce translation drift |
| [Kubernetes Chinese localization style](https://kubernetes.io/zh-cn/docs/contribute/localization_zh/) | Preserve API resource capitalization, define abbreviations, maintain a project glossary, and distinguish terms by technical context |
| [Agent Skills specification](https://agentskills.io/specification) | Keep a small `SKILL.md`, load focused references on demand, and validate portable metadata and paths |

## Findings

The initial guidance review is now paired with a historical field corpus. [Historical communication corpus v1](corpus-v1.md) contains 687 de-identified derived records from 88 public threads across eight mature projects, sampled in 2019, 2021, 2023, and 2025. It preserves source URLs and transparent lexical features without storing bodies or usernames.

The field evidence supports the trust and artifact boundaries while adding two false-positive guards: inline review comments can rely on their diff location and should not be expanded mechanically, and review replies are incremental state rather than standalone summaries. It also found no universal severity-label syntax, so labels remain project- and ambiguity-dependent.

1. **Article humanization is mostly surface-oriented.** Existing skills contain valuable no-fabrication and false-positive rules, but their dominant units are paragraphs, rhythm, vocabulary, and voice profiles.
2. **Developer trust is stateful.** A single verb can change an artifact's truth: `observed`, `reproduced`, `confirmed`, `fixed`, and `passed` imply different evidence.
3. **Artifacts have different contracts.** An issue should survive a changed solution; a PR indexes behavior and validation; a review finding needs a reachable consequence; a reply must answer the current thread at the current revision.
4. **Severity is semantic data.** Polishing a suggestion into a blocker or softening a correctness defect into a preference is not a style edit.
5. **Policy precedes voice.** Repository-specific AI rules can permit one artifact and prohibit another. A humanizer that ignores this boundary reduces trust even when its prose improves.
6. **Technical translation needs restraint.** Searchable identifiers, canonical capitalization, normative force, causal language, and negative scope must survive English-Chinese rewriting.
7. **Authenticity should not be simulated.** Injected anecdotes, emotions, typos, slang, and random sentence variation imitate a person but do not make a technical claim more credible.

## Product decisions

- Use the project name and skill name `humanizer-cs`; define CS explicitly as computer science and software-engineering collaboration.
- Ship one skill with focused references instead of four duplicated artifact skills.
- Rank defects as P0 trust, P1 reviewability, and P2 style.
- Default to a minimal rewrite and offer an audit-only mode.
- Refuse detector-evasion framing and policy-prohibited output.
- Support English, Simplified Chinese, and mixed technical text in the first release.
- Use no network service, detector score, or external runtime dependency.
- Maintain original wording and independent examples; do not copy the inspected skills.

## Remaining research

- Forward-test the skill with maintainers from different language communities.
- Measure whether rewritten artifacts reduce clarification rounds without hiding uncertainty.
- Add independent manual coding and inter-rater agreement before treating corpus observations as qualitative labels.
- Add Gerrit, mailing-list, and non-English evidence without copying raw contributor text into the repository.
- Add other languages only with a maintainer-reviewed terminology and modality guide.
- Evaluate whether issue, PR, and review behavior eventually justify separate skills; do not split them only for packaging aesthetics.
