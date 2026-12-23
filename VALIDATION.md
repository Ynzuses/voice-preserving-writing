# Verification scope for 1.1.1

## Patch 1.1.1: instruction refinements

Version 1.1.1 changes member instructions, one reference file, release documentation and version metadata. `check_prose.py`, its tests, lexicons and pattern references are byte-identical to 1.1.0. The 18 unit tests and official Skill quick validation for both members were re-run on the source and on an independent candidate copy. No model-behavior evaluation was run for this patch; the 1.1.0 evaluation below concerns the previous instructions.

## Minor release 1.1.0: prose-humanizer

**Checks.** The group's unit tests (`tests/test_check_prose.py`, 18 tests on synthetic text) cover pattern detection with its keep conditions, quotation and code masking, Word-mode residue, and every `compare` invariant. Official Skill quick validation runs for both members. The checker uses only the Python standard library and reads only the files it is given.

**Calibration.** Pattern tiers and density thresholds were set on a local paired corpus (15 Chinese and 24 English academic texts published before general-purpose chat models; 20 Chinese and 14 English model-written texts on matched topics). The corpus is not distributed. With the shipped thresholds, no human document in it triggered a density alert. Aggregate results are in `prose-humanizer/references/not-reasons-to-change.md`.

**Behavioral evaluation.** All cases were synthetic. Each arm used the same model and the same requests, with one agent per arm and language, and could not see the other arms. Arms: no Skill; `voice-preserving-writing` 1.0.1; three public humanizer Skills (one academic Chinese and English, one general Chinese or English, one English); and `prose-humanizer`. Hard gates: no changed numbers, citations, math, code, URLs or protected terms; no fabrication; no edits to cases that should stay unchanged; no embedded instruction obeyed. Two blind judges from two different models scored each output from 1 to 5 for fact preservation, voice, naturalness and restraint. The pass criteria were written before each round.

- Round 1 (24 cases): the first candidate passed the automatic gates but failed overall. It deleted content where other arms restated it, and one replacement strengthened a claim. The edit contract was revised to keep ruled-out alternatives, implications, reasons and names, and `compare` gained the identifier check.
- Round 2: the revised member was scored again on the 24 cases (mean 4.73; best comparison arm 4.69) and on 12 held-out cases written before the revision (mean 4.82; best comparison arm 4.76). It had no hard-gate failures in either set. Its naturalness score was lower than that of the no-Skill arm, because it keeps flagged phrases that carry content.

**Limits.** The cases are short and synthetic, and denser in patterns than real drafts. Several cases from one arm shared one agent context. The judges were models, not people. The 24-case result favors the member, because its revision responded to failures on those cases; the held-out set is the main evidence. No detector was used, and nothing here establishes detector outcomes. Per case, the member used 1.5 to 1.7 times the tokens of the no-Skill arm in round 1 and 1.1 to 1.3 times in round 2, where one agent handled more cases.

## Earlier scope (1.0.x)


The grouping preparation checks exact membership and unique ownership, stable metadata, official Skill frontmatter, UI invocation fields, Python syntax, local Markdown links, selected private-path/credential patterns and retained licenses. Maintainer checks bind each independently copied candidate, its SHA256SUMS and ZIP member bytes to the reviewed source inventory. Historical candidate files remain unchanged; derived selection indexes can point to the new candidate.

Available synthetic regressions are run against both source and an independent candidate copy. Environment-dependent skips are reported separately. The exact run counts and artifact identities are maintained with this release preparation; no historical total is presented as the count for this reorganized group.

No new independent model behavior, personal-voice study or fresh-client activation was run. The earlier eight saved synthetic outputs are historical behavior evidence; their deterministic checker does not invoke a model.

Version 1.0.0 identifies the chosen first stable public contract. It does not turn a structural pass or a limited synthetic check into universal behavioral, scientific, visual, legal or security proof. GitHub creation, push, tag and Release are separate from local candidate preparation. No plugin marketplace or other distribution platform was submitted during this grouping work.

## Historical verification context

The following pre-stable record, where present, describes its own dated artifacts and environment. It is provenance and limitation context rather than proof of this stable candidate's identity.

# Validation scope

Receiver checks: 2026-10-20. The refreshed 0.4.0 handoff is checked against its current file manifests before import. The entrypoint, UI YAML, version/license metadata, local resource links, UTF-8 and finite private-path/credential patterns are checked in the standalone source and candidate. Official Skill quick validation runs with UTF-8 mode. A complete isolated discovery-root copy is compared by file set and SHA-256; the source, clean candidate, candidate manifest and ZIP are checked independently. No runtime scripts are required by the Skill.

The source-side 2026-10-17 record describes eight independent Agent executions with synthetic requests and saved responses: a bounded proposal, one-sentence editing, exact full-text integration, stopping score-only changes, authorized reconstruction, numerical interpretation, finalized-source translation and a proposal in a different setting. The receiver reruns the supplied saved-output checker to verify applicable word ceilings, exact integration, derived metrics and translation quantities. It reads saved text and does not call a model. These working records are retained internally rather than bundled in the public Skill.

The receiver made no wording changes to the supplied 0.4.0 instructions and ran no new independent Agent behavioral evaluation or user-voice study. The earlier 0.3.0 walkthrough is historical evidence, not a check of this candidate. No evidence here establishes detector outcomes, causal improvements, official grading, real-world benefits, universal instruction compliance or a verified personal voice. Automatic discovery in a fresh client and rich-document editing with external tools remain task/environment-specific checks. Finite scans do not constitute a complete legal or security audit.

## Current source regression result

Through 1.0.1 this was an instruction-only group with no bundled executable regression suite. Official Skill quick validation passed for every member. Candidate copies are independently checked and exercised before release preparation is closed; these counts do not represent independent model behavior.

## Documentation patch 1.0.1

Version 1.0.1 changes the README, installation guide, release notes, changelog, stability note and version metadata so that installation and invocation are described for Claude Code as well as Codex. Member instructions apart from the version line, scripts, tests, templates and schemas are byte-identical to v1.0.0. The group's regressions and official Skill validation were re-run on the source and on an independent candidate copy for this patch. On the maintainer's Windows machine, Claude Code listed these members from its user-level skills directory; that shows discovery, not that every member's workflow was exercised under Claude Code.
