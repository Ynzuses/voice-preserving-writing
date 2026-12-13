# English patterns

Read with [shared-patterns.md](shared-patterns.md). The pattern IDs are the same; this file adds what is specific to English and to English written by non-native authors.

## Contents

Lexicon tiers · N1 nominalization chains · N2 typography · N3 calques and non-native idiom · N4 overlong sentences · language errors are not patterns · examples

## Lexicon tiers

`assets/lexicon-en.tsv` lists terms with a tier, a family and a source code.

| Tier | Meaning | How to use |
| --- | --- | --- |
| marker | Rare words whose frequency rose sharply in model-assisted text (delve, underscore, showcase, intricate, meticulous) | Weak. Edit when another weak pattern is in the same paragraph, or when the document has a C1 density alert |
| phrase | Multi-word boilerplate (plays a crucial role, sheds light on, paves the way, to the best of our knowledge) | Weak, in the family listed (C2, C4, E2, A4) |
| common | Ordinary words whose use rose after 2023 (crucial, comprehensive, enhance, insights, notably, robust) | Count toward density only. Never edit one on its own |

Source codes: `K25` Kobak et al. 2025, an excess-vocabulary study of more than 15 million PubMed abstracts from 2010 to 2024; `WP` the Wikipedia guide "Signs of AI writing"; `JB` junbolian/Academic-Humanizer (MIT); `HZ` op7418/Humanizer-zh (MIT); `OBS` the maintainers' own observation, kept only after local calibration.

Word lists age fastest. Kobak et al. found the excess words shifting between model generations, and a model told to avoid them shifts to neighbours. Treat the list as a pointer to read the sentence, not as a ban, and replace a marker with the plain word the author would use ("examine", "show", "detailed"), not with a rarer synonym.

Keep: technical senses (robust standard errors, fitness landscape, harness as a physical device), defined terms, quotations and titles, and words the author uses in their own earlier writing.

## N1 Nominalization chains (weak)

Watch for: three or more nouns or "of" phrases stacked where a verb would carry the action ("the implementation of an optimization of the estimation procedure", "performance evaluation result comparison").

Edit: make the main action a verb with a clear subject ("we optimized how the procedure estimates X"), keeping every technical noun the reader needs.

Keep: established compound terms (genome-wide association study, false discovery rate control), names of variables and methods, and titles.

## N2 Typography

- **Dashes (B4):** em dashes as all-purpose connectors are a Claude habit in particular. Replace by the relation between the clauses. Keep en dashes in ranges (2010–2024) and joint names (Hardy–Weinberg).
- **Quotes:** straight and curly quotes mixed in one document; normalize to the document's majority form.
- **Headings:** Title Case in a venue that uses sentence case, or the reverse. Follow the venue or the author's existing headings; in cleanup mode report rather than change heading text.
- **Bold labels (D1):** "**Key finding:** ..." paragraphs in running prose. Fold the label into the sentence or delete it.

## N3 Calques and non-native idiom (polish mode)

These are not signs of model text. They are common in English written by speakers of Chinese and other languages, and a model often copies them when translating. Fix them in polish mode or when the user asks for language correction; in cleanup mode list them in the report unless they are part of a finding.

| Calque | Idiomatic options |
| --- | --- |
| with the (rapid) development of X | as X matured; since X became available; or state the specific change |
| play an important role in | name the role: X controls, limits, accounts for |
| make contributions to | contribute to; or state what was contributed |
| so as to | to |
| more and more | increasingly; or the actual trend with its source |
| in recent years, X has attracted increasing attention | start with the specific problem |
| the reason is because | the reason is that; because |
| has a great influence on | strongly affects; or the measured effect |
| according to the results | the results show; or cite the table |

## N4 Overlong sentences (not a finding alone)

The checker lists sentences above 35 words. Pre-2023 human academic English has more long sentences than model text, so length alone is not a reason to split.

Split or restructure only when the reader loses the subject, the verb arrives after a long run-up, or two claims with different evidence share one sentence. Keep long sentences that list matched conditions, define a procedure, or state a result with its qualifiers.

## Language errors are not patterns

Articles, countability ("an evidence", "researches"), agreement, tense consistency and preposition choice are language quality, not AI habits. Correct them when the user asked for editing beyond pattern removal; otherwise list them briefly after the pattern report. Never present a grammar fix as a "humanizing" edit.

## Examples

> Before: This study delves into the intricate interplay between sampling depth and imputation accuracy, shedding light on a crucial yet underexplored question.
> After: This study examines how sampling depth affects imputation accuracy.
> Why: C1 markers (delves, intricate) and a C2 phrase in one sentence, plus an evaluative tail. "Underexplored" is a novelty claim (C4) with no search behind it in the text; it goes to the report, not into a stronger claim.

> Before: The method is not merely faster—it is fundamentally more accurate.
> After: The method is faster and more accurate.
> Why: A1 contrast frame with a dash; "fundamentally" adds a strength the results did not state. If the results support only one of the two claims, report it.

> Keep: Imputation accuracy declined at depths below 0.5×, particularly for rare variants, and we therefore restricted the association analysis to variants with a minor allele frequency above 1%.
> Why: 36 words, but one result, its condition and the decision it caused. "Particularly" carries content here.
