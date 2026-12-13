# Academic and application text

Read when the text is a paper, thesis, review, abstract, reviewer response, grant or application material. The rules apply to Chinese and English; Chinese forms of the same patterns are in [zh-patterns.txt](zh-patterns.txt).

## Contents

Section by section · claim verbs and evidence · terminology · edit in place or rebuild from claims · outline-level patterns · reviewer responses · grants and applications

## Section by section

| Section | Typical model habits | Keep |
| --- | --- | --- |
| Abstract | Significance opener before the problem; evaluative closer ("These findings provide new insights into..."); claims stronger than the results | Required structured headings; the one sentence of implication the venue expects, at the strength the results support |
| Introduction | "In recent years" and "with the development of" openers; vague attribution with no citation; novelty padding; a gap stated as "remains underexplored" with no search behind it | Background that the argument uses, with its sources; one gap statement tied to cited work |
| Methods | Work-log framing (stages, checks, reruns, file names); coined labels for ordinary steps; restating why each step is good | Passive voice; procedural detail; parameter values; software names and versions |
| Results | Interpretation and praise mixed into reporting ("a remarkable improvement"); contrast frames; one-line closers that restate the table | Every number with its comparison and condition; neutral reporting verbs |
| Discussion | Each paragraph closing on a broad moral; inflated implications; a "challenges and future directions" list unconnected to the results | Explanation before extension; limits that bound a specific result; future work that follows from a limit |
| Conclusion | Repeating the abstract; new claims not in the results | A short summary, which is the section's job |

## Claim verbs and evidence

A cleanup never strengthens a claim and never weakens a supported one. Check that the verb matches the evidence the text gives.

| Evidence in the text | Fitting verbs | Overreach to report |
| --- | --- | --- |
| Formal proof | prove, show, establish | |
| Controlled experiment, adequate power | show, demonstrate, find | prove |
| Observational association | is associated with, coincides with | causes, drives, determines |
| Single dataset or simulation | suggest, indicate, in this dataset | generalizes, universally |
| Reasoning or prior work only | propose, argue, may, could | show, confirm |

When the verb overreaches, report it in cleanup mode; change it only in polish mode with the author's agreement, because the author may hold evidence the text does not show. Never add a hedge the author did not need, and never delete the last hedge on a real uncertainty.

## Terminology

- One concept, one term. A model rotates synonyms ("method", "approach", "framework", "pipeline") for variety; in academic text a new word implies a new thing. Use the author's defined term throughout.
- Define an abbreviation once and then use it. Do not re-expand it in every section unless the venue requires it.
- Do not replace a technical term with a plainer synonym to sound natural.

## Edit in place or rebuild from claims

- **Author-written text with some model edits:** edit in place. Most sentences stay.
- **A model-drafted introduction or discussion that reads as generic throughout:** with polish or structure authority, list its claims in order with their citations, confirm the list with the author when possible, then write each paragraph from the list. Run `compare` with `--allow-structure` and check that every claim and citation survived.
- Without that authority, run cleanup and report that the section needs rebuilding.

## Outline-level patterns (structure mode)

Report these in cleanup and polish; act only in structure mode or with explicit authority.

- **Over-sectioning:** a heading every one or two paragraphs; sections of equal length regardless of content. (Ordinal or numbered headings are not themselves a pattern.)
- **Recap endings:** every section ends with a paragraph that restates it. In a teaching text one recap per chapter is normal; one per subsection is not.
- **List as argument:** bulleted fragments where the reader needs the relation between the items.
- **Parallel shells:** every subsection follows the same template (definition, advantages, limitations, outlook) whether or not the subject has those parts.
- **Detached outlook:** a final "challenges and future directions" section whose items do not follow from any result or limit in the text.

## Reviewer responses

- Answer first, then point to the change: "We added the sensitivity analysis (Methods, para 4; Table S3)."
- Thank the reviewer once at the top of the letter, or where a comment changed the paper. Formula praise on every comment ("We thank the reviewer for this insightful comment") is filler.
- Disagree with the reason and the evidence. Do not stage it as a contrast with a view nobody holds.
- Every promised change must exist in the revised manuscript. Report any that does not.

## Grants and applications

- Claims match feasibility: an aim that depends on preliminary data cites it; a timeline matches the stated resources.
- The first page carries the problem, the aim and why this team can do it. Move a significance preamble later or delete it.
- Inflation (transformative, unprecedented, paradigm) costs credibility with expert reviewers. Replace it with the concrete outcome and who uses it.
- Application statements and messages to a supervisor follow the same contract: the author's facts, the author's voice, nothing added. Do not invent motivation, anecdotes or enthusiasm.
