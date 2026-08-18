# Engineering summaries

Use this reference for weekly reports, manager-facing status, project summaries,
executive report sections, release summaries, and internship progress updates.

- [Boundary](#boundary)
- [Status truth](#status-truth)
- [Choose the compression boundary](#choose-the-compression-boundary)
- [Build the summary before polishing sentences](#build-the-summary-before-polishing-sentences)
- [Layer evidence](#layer-evidence)
- [Weekly report section jobs](#weekly-report-section-jobs)
- [Read back without the evidence](#read-back-without-the-evidence)
- [Chinese summaries](#chinese-summaries)

## Boundary

Rewrite supplied status evidence. Do not discover work, render or send email,
choose recipients, disclose private identity, publish portfolio text, or infer
maintainer decisions.

Repository privacy, employment, authorship, and disclosure rules outrank this
generic summary shape.

A compact summary is a decision surface, not a smaller evidence dump. A full
technical report has a different job: preserve the commands, methodology,
failure paths, and causal support its readers need. When the source is a full
report, tighten or add its executive summary without deleting required detail
from the report body.

## Status truth

Keep reporter-owned completion separate from external acceptance:

- `done`: the reporter finished the local work or the change is merged,
  accepted, sent, or published by the owning process.
- `submitted`, `open`, or `waiting review`: the reporter has handed off work,
  but a maintainer, reviewer, manager, or release process still owns the next
  decision.
- `blocked`: the next action requires a named external decision, missing
  evidence, credentials, environment, or approval.
- `not pursued`: another issue, PR, or owner already covers the work, or the
  candidate failed a contribution-value gate.

Do not count an open PR, proposed issue, draft email, or green local check as an
accepted outcome unless the source evidence says it was accepted.

## Choose the compression boundary

Before rewriting, identify:

1. the reader and the decision they need to make;
2. whether the requested artifact is a compact summary, a summary section plus
   evidence, or a detailed technical report;
3. which facts must remain in the main text because they change status, value,
   risk, ownership, or the next action;
4. where supporting evidence already lives.

Do not invent an appendix, evidence matrix, business value, acceptance
condition, or next action. If the source lacks a decision-relevant fact, keep
the gap visible instead of filling it with a generic claim.

## Build the summary before polishing sentences

1. Extract every supplied work item and freeze its status, owner, locator,
   evidence strength, and unresolved boundary.
2. Group related implementation steps, PRs, tests, and investigations under
   the outcome or decision they jointly support. A separate command or PR is
   not automatically a separate main item.
3. Prefer 3-5 independent outcomes for a weekly or executive summary when the
   source naturally supports that grouping. Use fewer or more when the work or
   required template has genuinely different boundaries.
4. Draft each item as `result or state + object + value/risk + next action or
   owner`. Omit a slot when the source does not support it.
5. Order items by reader impact: decision or blocker first, delivered result
   next, supporting work last.

Do not impose an arbitrary character limit. Remove a sentence when it adds no
fact, value, risk, decision, or next action; retain necessary context even when
that makes the summary longer.

## Layer evidence

Keep in the summary:

- the delivered or submitted state;
- the concrete project, component, or artifact;
- counts and locators that let the reader verify the work;
- one practical effect, residual risk, decision, or ownership boundary;
- the next action when it is known.

Keep detailed commands, proof chains, test mechanics, theory, low-level object
transitions, and alternative hypotheses in the supplied evidence section or
technical report. Bring one of them into the summary only when it explains a
decision, release risk, blocker, or surprising result. Never remove evidence
from a report whose purpose is investigation, reproduction, incident analysis,
or design review.

## Shape

Prefer rows or bullets that a manager can scan in 15 seconds:

```text
Result or state
Object and locator
Evidence
Value, risk, or blocker
Next action or owner
```

Start with the result or state, then name the project/component and locator.
Use PR and issue numbers as locators, not as achievements by themselves.

Good:

```text
- AI Agent Book PR #439: submitted and validated; waiting for maintainer review.
  Risk: merge timing is outside my control.
```

Weak:

```text
- Did lots of AI Agent Book work, including #439. Progress is good.
```

## Weekly report section jobs

When the source has separate sections, keep their jobs distinct:

- progress: what changed, current state, practical effect, and external state;
- learning: the concrete event or object and the future engineering rule it
  changed;
- question: a decision, tradeoff, or blocker someone can answer, plus why the
  answer changes the next step;
- next plan: an object, observable end state, and material dependency.

Reject a learning that only lists terms. Reject a question that merely asks
for a status update. Do not repeat the same accomplishment across progress,
learning, and plan sections.

## Evidence and wording

- Bind numbers to an object: `2 PRs merged`, `4 review comments addressed`,
  `57 tests passed`, not `many` or `a lot`.
- Name the project, component, operation, or artifact behind a technical
  learning. Avoid empty phrases such as "learned a lot" or "improved quality".
- Preserve established terms such as CI, E2E, PR Review, Feature Proposal
  Review, mTLS, CRD, and project names.
- Report validation as observed: local command, CI job, reviewer approval,
  merge, release, or explicit skipped tier.
- Mention blockers only when they change ownership, timing, risk, or next
  action.

## Read back without the evidence

For a manager-facing summary, read only the final summary once. In about 15
seconds, the reader should be able to identify:

- the main outcomes;
- what each outcome was intended to achieve;
- what remains risky, blocked, or externally owned;
- what happens next.

If proof mechanics or unexplained terminology hide those answers, revise the
summary. Then compare the result against the source again so compression has
not changed status, evidence strength, or protected literals.

## Chinese summaries

For Chinese manager-facing text, keep English project terms and technical
locators when they are the stable names in source evidence. Use compact status
phrases such as `已提交`, `已合入`, `等待 maintainer review`, `本地验证通过`,
`未继续实现`, and `需要审批`.

Prefer ordinary engineering language when an internal label does not change a
decision. For code, API, protocol, or security design, use the concrete Chinese
meaning such as `方案`, `要求`, `规则`, `约束`, or `接口约定`; use `合同` only for
an actual company, legal, procurement, or business contract. Preserve an
established project term when replacing it would reduce precision or
searchability.
