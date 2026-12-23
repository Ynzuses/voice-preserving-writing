# Stable group provenance

Maintainer and distribution copyright holder: Ynzuses. License: Apache-2.0, with retained component notices. This 1.0.0 group is an ownership and distribution refactor of maintained methods. It does not adopt third-party Skills as original work or ship private documents, full texts, applicant profiles, machine inventories or development Git history.

Member set: `voice-preserving-writing` and, from 1.1.0, `prose-humanizer`. Broader subject lists in the historical provenance below describe earlier method development and reviews, not additional bundled members or runtime dependencies. Original component notices and applicable terms are retained. No new upstream license or market comparison was performed as part of grouping.

## prose-humanizer (1.1.0)

The instructions, references, checker and tests were written for this distribution. Before writing them, the maintainer read the public documentation of these MIT-licensed projects and recorded ideas to reuse: blader/humanizer, op7418/Humanizer-zh, hardikpandya/stop-slop, AIScientists-Dev/academic-humanizer, conorbronsdon/avoid-ai-writing, MrGeDiao/shuorenhua, junbolian/Academic-Humanizer, matsuikentaro1/humanizer_academic, JensHeitmann/humanizer-stack, Haojae/scipilot-writing-skill and gabelul/slopbuster. Ideas such as treating a match as a candidate, the order in which constraints are resolved, and the should-change versus keep evaluation design were re-expressed in new text. No instruction text or code was copied from these projects.

Lexicon entries marked `JB` (junbolian/Academic-Humanizer) and `HZ` (op7418/Humanizer-zh) are derived from those projects' word and phrase lists. Their MIT notices are retained in [LICENSES/](LICENSES/) and listed in [NOTICE](NOTICE). Entries marked `K25` come from the excess-vocabulary findings of Kobak et al. (2025), and entries marked `WP` from the Wikipedia guide "Signs of AI writing". Entries marked `OBS` are the maintainer's own observations, kept only after local calibration.

Measured findings from larashero3-dotcom/lieflat-less-ai-tone (CC BY-NC 4.0) are cited with attribution in `references/not-reasons-to-change.md` and `references/zh-patterns.txt`. No text from that project is included. Scripts from third-party projects were not run.

The calibration corpus and the evaluation records (synthetic cases, all arm outputs and judge scores) are kept by the maintainer and are not distributed. Published academic texts in the corpus are used only for aggregate rates; no passage from them appears in this distribution. All examples in the references are synthetic.

## Instruction refinements (1.1.1)

The 1.1.1 changes generalize a maintainer's revision rounds on research writing, in which the maintainer deleted a paragraph, reverted agent edits and supplied missing premises in parentheses. Only the repair rules are kept. No document text, paper, number or reviewer wording is included, and no external source was used.

## Pre-stable provenance record

# Source boundary

Maintainer and copyright holder for this distribution: Ynzuses. License: Apache-2.0.

The 0.4.0 Skill consists of authored instructions, three references and UI metadata. It supersedes the prepared 0.3.0 distribution with short applied-answer guidance, clearer reconstruction and local-edit boundaries, protection of accepted passages, and exact integration of adopted edits. Calibration and finalized-source translation guidance is retained. The receiver imports these instructions without wording changes and adds license metadata and distribution documentation; text files use LF and a single final newline.

The source-side community review compared directory descriptions of jrabbott/skills-catalogue's preserve-user-voice and andrewmccall/skills' writing-voice. Their redistribution terms were not established by that review, and no source text or implementation from them was incorporated. The received record describes independently expressed lessons about voice evidence and restrained revision scope.

No private writing sample, reviewer comment, biography, detector result or source-machine state is included. Users provide their own content and evidence during a task. Other document-engineering or research Skills are optional environment capabilities, not bundled code.

The supplied validation record describes eight synthetic Agent executions on 2026-10-17. Receiver checks on 2026-10-20 verify the saved artifacts and package structure; they do not constitute a new independent Agent evaluation. Internal handoff records, machine inventories and validation working files are excluded from this distribution.
