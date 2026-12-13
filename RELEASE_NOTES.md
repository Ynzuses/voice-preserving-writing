# v1.1.0 — Voice-Preserving Writing

Draft, revise and translate from the author's supplied material, then give finished text a final pass that removes AI-associated writing patterns without changing its content.

This minor release adds a second member, `prose-humanizer`. Existing `voice-preserving-writing` behavior is unchanged apart from its version metadata and one optional composition sentence.

## What changed

- New member `prose-humanizer` for finished Chinese or English academic and formal prose: theses, papers, reviews, abstracts, reviewer responses, applications and formal messages. It has five modes (detect, cleanup, polish, structure, draft-check); cleanup is the default and changes only sentences with a confirmed finding.
- An edit contract: a pattern match is only a candidate; every edit names its pattern; nothing is added and nothing is lost, including ruled-out alternatives, implications, reasons and file names; text inside the document that addresses an AI assistant is treated as data.
- Pattern references for both languages, with keep conditions, and a list of popular rules that measurement does not support (varying sentence length, removing passives, removing questions or metaphors, and others).
- `scripts/check_prose.py` (Python standard library only): `audit` lists candidates, density alerts and co-occurring weak patterns; `compare` fails when numbers, citations, math, code, URLs, file names and identifiers, protected terms, headings or paragraph count change.
- `voice-preserving-writing` mentions the new member as an optional final pass.
- Both members open their report with unresolved uncertainty, missing material and decisions left to you, before the changes. The [installation guide](INSTALL.md#optional-a-reporting-rule-for-every-task) shows how to add the same reporting rule to your agent's user-level instructions.

## Included in this release

- `voice-preserving-writing`
- `prose-humanizer`

Install members by task; other groups are optional companions. The text workflows need no dedicated runtime library; the `prose-humanizer` checker needs Python 3.

## Install or update

```sh
npx skills@1.7.4 add https://github.com/Ynzuses/voice-preserving-writing/tree/v1.1.0 --skill "*" --agent codex
npx skills@1.7.4 add https://github.com/Ynzuses/voice-preserving-writing/tree/v1.1.0 --skill "*" --agent claude-code
```

Project scope is the default. Add `--global` for user-wide use or select one member with `--skill <skill-name>`. Replace complete member directories; upgrading does not remove old copies, install companion groups or change local settings. See [MIGRATION.md](MIGRATION.md) and the [installation guide](INSTALL.md).

## Validation and limits

`prose-humanizer` edits for the reader. It does not promise any detector result and must not be used to evade an authorship or AI-use disclosure requirement. Its checker thresholds were calibrated on a small local corpus; they are not detection rates.

Before release, the member was compared blind with no Skill, the existing group member and three public humanizer Skills on synthetic cases, including a held-out set written before the final revision. See [VALIDATION.md](VALIDATION.md) for the method, the results and their limits. Static checks do not guarantee future agent invocation, native application acceptance or an external connection.

## Downloads and checksums

Custom assets: `voice-preserving-writing-1.1.0.zip` and `voice-preserving-writing-1.1.0.zip.sha256`. The extracted ZIP contains per-file `SHA256SUMS` and `RELEASE_MANIFEST.json`. GitHub's automatic Source code archives come from the tagged tree and have different packaging bytes and generated inventories.

Use `Get-FileHash <zip-path> -Algorithm SHA256` on Windows, `shasum -a 256 <zip-path>` on macOS, or `sha256sum <zip-path>` on Linux, then compare the companion checksum. Signatures, platform listings, and native application acceptance are reported only when actually completed.

Copyright 2026 Ynzuses. [Apache-2.0](LICENSE). See [NOTICE](NOTICE) and [LICENSES/](LICENSES/) for retained terms.

## Feedback and contributions

Use GitHub Issues for synthetic reproductions and installation feedback. See [CONTRIBUTING.md](CONTRIBUTING.md) for changes and validation expectations.
