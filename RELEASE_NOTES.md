# v1.1.1 — Voice-Preserving Writing

Draft, revise and translate from the author's supplied material, then give finished text a final pass that removes AI-associated writing patterns without changing its content.

This patch changes instructions only. It comes from a revision round in which the author deleted a paragraph and reverted some of the agent's edits.

## What changed

- **Deleted paragraphs.** When you delete a whole paragraph, `voice-preserving-writing` keeps the cut and repairs what it leaves behind: an enumeration that no longer matches, a term the paragraph defined that later text still uses, and sentences that still refer back to it. It does not restore the deleted content.
- **Reverted edits.** When you revert one of the agent's edits, the reverted wording counts as your choice for that document, and the same change is not proposed again. If the agent thinks the reverted wording misstates a fact, it says so once and shows both versions.
- **A second reading of key sentences.** The final read as the reader now asks how else someone who has seen only the text could understand a count, choice or cause, and states the missing fact where it is first needed. Your own ways of supplying such facts, such as a reason stated directly or a premise in parentheses, are kept.
- **`prose-humanizer`: numbers without their source.** When a table or summary keeps a count but no longer says which list it counts, the report names this as a gap for the drafting step instead of guessing.
- **`prose-humanizer`: additions you asked for.** A `compare` FAIL is acceptable for an addition you asked for, such as a link you supplied, as well as for a cut you asked for; the report names it. Any other addition is still undone.

Scripts, tests, lexicons, pattern IDs, options and output fields are unchanged.

## Included in this release

- `voice-preserving-writing`
- `prose-humanizer`

Install members by task; other groups are optional companions. The text workflows need no dedicated runtime library; the `prose-humanizer` checker needs Python 3.

## Install or update

```sh
npx skills@1.7.4 add https://github.com/Ynzuses/voice-preserving-writing/tree/v1.1.1 --skill "*" --agent codex
npx skills@1.7.4 add https://github.com/Ynzuses/voice-preserving-writing/tree/v1.1.1 --skill "*" --agent claude-code
```

Project scope is the default. Add `--global` for user-wide use or select one member with `--skill <skill-name>`. Replace complete member directories; upgrading does not remove old copies, install companion groups or change local settings. See [MIGRATION.md](MIGRATION.md) and the [installation guide](INSTALL.md).

## Validation and limits

The group's 18 unit tests and official Skill validation were re-run on the source and on an independent candidate copy. No model-behavior evaluation was run for this patch. The blind evaluation described in [VALIDATION.md](VALIDATION.md) was made on 1.1.0.

`prose-humanizer` edits for the reader. It does not promise any detector result and must not be used to evade an authorship or AI-use disclosure requirement.

## Downloads and checksums

Custom assets: `voice-preserving-writing-1.1.1.zip` and `voice-preserving-writing-1.1.1.zip.sha256`. The extracted ZIP contains per-file `SHA256SUMS` and `RELEASE_MANIFEST.json`. GitHub's automatic Source code archives come from the tagged tree and have different packaging bytes and generated inventories.

Use `Get-FileHash <zip-path> -Algorithm SHA256` on Windows, `shasum -a 256 <zip-path>` on macOS, or `sha256sum <zip-path>` on Linux, then compare the companion checksum. Signatures, platform listings, and native application acceptance are reported only when actually completed.

Copyright 2026 Ynzuses. [Apache-2.0](LICENSE). See [NOTICE](NOTICE) and [LICENSES/](LICENSES/) for retained terms.

## Feedback and contributions

Use GitHub Issues for synthetic reproductions and installation feedback. See [CONTRIBUTING.md](CONTRIBUTING.md) for changes and validation expectations.
