# humanizer-cs

[简体中文](README.zh-CN.md)

Trustworthy developer communication for AI-assisted open source.

`humanizer-cs` revises GitHub issues, pull requests, code review comments, review replies, maintainer discussions, weekly reports, and engineering summaries. It protects technical claims, verification boundaries, review severity, status ownership, project terminology, and repository policy before it touches style.

Here, `CS` means computer science and software engineering, not customer service.

This is not an AI-detector bypass. It does not add fake personality, invent tests, impersonate a contributor, or hide assistance where disclosure is required.

## Why this exists

Most humanizer skills are built for articles, blogs, academic prose, or detector scores. Developer collaboration has a different trust model:

- an issue must separate observed behavior from a hypothesized root cause;
- a pull request must describe the contract change, validation, and residual risk;
- a review comment must make severity, trigger, impact, and evidence clear;
- a review reply must answer the technical request without claiming unperformed work;
- a discussion reply should add one useful fact, decision, question, or action instead of replaying the thread;
- a flat or multi-party reply should name the supplied or verified participant and quote the exact point when those anchors make the addressee or handoff clear;
- a final title or summary should describe the accepted repository state, not promote a discarded session-only proposal into project history;
- a weekly report or status summary must group related activity into a few independent outcomes, expose results and next decisions in a short scan, and keep detailed proof in the supplied evidence layer;
- English-Chinese translation must preserve identifiers, normative language, and project terminology;
- repository policy can forbid AI assistance for a specific artifact even when it allows AI elsewhere.

The detailed landscape review is in [docs/research.md](docs/research.md). The [historical communication corpus](docs/corpus-v1.md) grounds artifact calibration in 687 de-identified derived records from 88 pre-2026 public threads across eight mature projects. The product invariants and evaluation model are in [docs/design.md](docs/design.md).

## Trust contract

The skill applies four gates in order:

1. **Policy:** read the target project's current AI, disclosure, template, and contribution rules.
2. **Technical truth:** freeze identifiers, evidence level, test results, severity, and uncertainty.
3. **Communication:** fit the issue, PR, review, reply, discussion, or summary contract and remove low-signal AI phrasing.
4. **Formatting:** reject fixed-column hard wrapping in prose while preserving Markdown structure and explicit repository rules.

If project policy forbids AI assistance for the requested artifact, the skill stops without generating paste-ready text.

## Example

Before:

> Great work overall! However, it is important to note that this implementation could potentially lead to issues with retries. Would it perhaps be better to consider returning the error?

After:

> blocking: this drops the retry signal when `Update` returns a transient error.
>
> `Reconcile` receives `nil`, so the queue forgets the item and the desired state can remain stale until another event arrives. Please return the error here and cover the timeout path in the controller test.

The rewrite is more human because its judgment is inspectable, not because it contains casual language.

## Install

Agent Skills clients can install it with:

```bash
npx skills add ranxi2001/humanizer-cs --copy
```

Manual installation uses the standard skill directory:

```bash
cp -R skills/humanizer-cs /path/to/your/skills/
```

The runtime artifact is [`skills/humanizer-cs/SKILL.md`](skills/humanizer-cs/SKILL.md). It follows the open Agent Skills directory format. Rewriting and auditing remain local and make no network calls. The optional updater uses Python 3.10 or newer and contacts only the GitHub API and codeload endpoints for `ranxi2001/humanizer-cs`.

### Update checks

Starting with `v0.4.6`, the installed skill can check for stable GitHub Releases when it is used. A successful check is cached outside the skill directory for 24 hours. It never installs an update by itself: the agent reports the exact tag and commit, then waits for explicit user confirmation before replacing any files.

Installations from `v0.4.5` or earlier do not contain the updater and need one manual reinstall to enter this update path:

```bash
mv /path/to/your/skills/humanizer-cs /path/to/your/skills/humanizer-cs-v0.4.5.backup
npx skills add ranxi2001/humanizer-cs --global --skill humanizer-cs --copy
```

Adapt the path to the actual installation. The move preserves the old version because the `skills` CLI has no overwrite flag; select the intended agent when prompted. Users of another installer can move the directory the same way and then repeat their original install command.

The bundled updater can also be run directly:

```bash
python3 /path/to/humanizer-cs/scripts/update.py check --force --json
python3 /path/to/humanizer-cs/scripts/update.py upgrade \
  --version v0.5.2 --release-id RELEASE_ID --commit FULL_COMMIT_SHA \
  --confirm CONFIRMATION_KEY_FROM_CHECK
```

Run `upgrade` from outside the installed skill directory. The command accepts only the release ID, commit, and confirmation key returned by the check that the user approved; do not replace them with values from a later check. It validates the installed manifest, downloads the confirmed commit into a staging directory, validates the new manifest, and keeps the previous installation as a backup. Local modifications cause the upgrade to stop instead of being overwritten. Set `HUMANIZER_CS_NO_UPDATE_CHECK=1` to disable passive checks. No telemetry or local content is sent.

## Use

```text
Use $humanizer-cs to rewrite this PR body without changing its test claims.
Use $humanizer-cs in audit mode on these review comments.
Use $humanizer-cs to tighten this weekly status summary for my manager.
Use $humanizer-cs to turn this evidence-heavy report into a 15-second executive summary without deleting the technical evidence.
Use $humanizer-cs to translate this issue to Chinese and preserve Kubernetes API terms.
```

The skill supports:

- `rewrite`: return the revised artifact;
- `audit`: report trust, reviewability, and style defects without rewriting;
- English, Simplified Chinese, and mixed technical text;
- summary-first weekly reports, executive summaries, and manager-facing status updates;
- Chinese research notes, experiment reports, incident summaries, and status tables;
- project templates and project-specific terminology;
- incremental comments and replies with an explicit no-post gate;
- contextual `@handle` and focused-blockquote addressing with inline-reply false-positive guards;
- policy-blocked output when AI assistance is not allowed.

## Repository layout

```text
skills/humanizer-cs/     Portable skill and on-demand references
evals/cases.json         Bilingual artifact-level behavior cases
scripts/validate.py      Dependency-free package and fixture validation
scripts/evaluate_model.py Recorded model-output scoring
tests/                   Validator tests
docs/                    Research and design decisions
research/corpus-v1/      Source index and de-identified derived features
```

## Develop

Python 3.11 or newer is required for repository validation. The skill itself is plain Markdown.

```bash
make check
```

Corpus refresh is optional and requires a read-only GitHub token; normal validation is offline and uses the checked-in derived snapshot.

Recorded model-output scoring is available with:

```bash
make evaluate-model MODEL_OUTPUTS=/path/to/recorded-outputs.json
```

Contributors with Codex's `skill-creator` installed can also run `make validate-skill` for its additional format check.

See [CONTRIBUTING.md](CONTRIBUTING.md) before changing a trust invariant or adding a language.

## License

MIT. See [LICENSE](LICENSE).
