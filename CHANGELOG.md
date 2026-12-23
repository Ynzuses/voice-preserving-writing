# Changelog

## 1.1.1 - 2026-12-23

Patch release; instructions only. `voice-preserving-writing`: when the user deletes a whole paragraph, the calibration reference has the agent list what the paragraph carried (definitions, transitions, enumeration items, content referred back to), accept the cut and repair those breaks without restoring the content; a reverted edit is recorded as the user's choice for that document and not proposed again, with one note allowed when the reverted wording misstates a fact. The final read as the reader now asks how else a reader could understand a count, choice or cause, and keeps the user's own ways of supplying a missing premise. `prose-humanizer`: a kept number whose list or population is no longer stated is reported as a gap for the drafting step; a `compare` FAIL is acceptable for an addition the user asked for, such as a supplied link, as well as for a requested cut. Scripts, tests, pattern IDs and options are unchanged.

## 1.1.0 - 2026-12-14

Minor release. Adds the `prose-humanizer` member: a final-pass editor for finished Chinese and English academic and formal prose that removes AI-associated patterns with minimal, rule-backed edits. It ships pattern references for both languages, measured "not a reason to change" decisions, two lexicons and a standard-library checker (`check_prose.py audit` and `compare`) with unit tests. `voice-preserving-writing` changes only its version metadata and one optional composition sentence. Third-party MIT notices for derived lexicon entries are retained in `LICENSES/`. Both members now open their report with unresolved uncertainty, missing material and decisions left to the user, and the installation guide shows how to add that reporting rule to an agent's user-level instructions.

## 1.0.1 - 2026-11-11

Documentation patch: installation and invocation guidance now covers Claude Code (`--agent claude-code`, invocation by name) alongside Codex, and fixed-tag links, the installer pin and asset names refer to v1.0.1. No member instruction, script, test, template or schema changes beyond the version metadata.

## 1.0.0 - 2026-10-20

First stable Voice-Preserving Writing group; 1 declared members. See MIGRATION.md and RELEASE_NOTES.md.

## Pre-stable history

### Release documentation preparation (2026-10-20, before publication)

Added scope and task examples, pinned skills.sh setup and removal instructions, dependency guidance, and release notes. The public version remains 1.0.0; documentation preparation alone does not establish release publication or deployment.

### English public documentation (2026-10-21, before the stable release)

Standardized README, installation, release notes, and changelog prose in English. Existing runtime behavior, Skill IDs, and the first-stable 1.0.0 contract are unchanged.

### Community reporting before stable publication

Added a structured bug-report form and completed the contribution guidance for the stable repository.
