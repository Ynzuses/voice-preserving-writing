# Shared pattern families

Each pattern has an ID used by `scripts/check_prose.py`, in edit reports and in [zh-patterns.txt](zh-patterns.txt), which holds the Chinese trigger forms and examples under the same IDs. **Strong** patterns justify an edit on one sighting. **Weak** patterns justify an edit only when a second, different weak pattern appears in the same paragraph, one weak pattern appears three or more times in it, or the audit reports a density alert. **Info** hits from the checker are as common in human academic text as in model text; read them as context only. Every pattern lists when to keep the text; a candidate that meets a keep condition is not a finding.

Why these patterns appear: a model picks the choice that fits the widest range of readers and subjects. A writer picks for one reader and one subject. Each family below is one form of that default choice. Word habits change with each model release; the structural families (A, B, E, F) change more slowly.

## Contents

A staging instead of stating · B mechanical rhythm · C inflation and borrowed authority · D formatting residue · E chat and work-log residue · F writing for the wrong reader · when not to act

## A. Staging instead of stating

### A1 Contrast with no real holder (strong)

Watch for: not X but Y; not just / not only / not merely X, but Y; it's not X, it's Y; X is not about A, it is about B; the split form "This does not mean X. It means Y."

Problem: the negative half rejects a view nobody would hold, so the positive half sounds larger. State the positive claim.

Keep: the rejected view belongs to someone the text names or cites (a prior study, an assumption the paper relaxes, a hypothesis the data reject), or it is a live alternative: a cause, step, method or factor a reader could reasonably suspect, because the text discusses it or the field treats it as the usual explanation. Ruling out a live alternative is a claim. Keep the sentence and remove only the staging around it ("It is worth noting that"). Do not soften it into "more than": that weakens what the author asserted.

> Before: The difference is not a coincidence but a consequence of how the panel was built.
> After: The difference is a consequence of how the panel was built.
> Keep: Most of the error arises at the alignment step, not at genotype calling. (The text discusses both steps; the sentence rules one out.)
> Keep: Unlike Smith et al. (2019), we do not assume a closed population.

### A2 Cue and conclusion colons (strong)

Watch for: a cue phrase plus a colon that announces content instead of stating it: "The key insight is:", "The answer is simple:", "The result:", "In short:", "Bottom line:".

Edit: delete a cue that carries nothing, or fold it into ordinary syntax when it links to the previous sentence.

Keep: colons that introduce a quotation, a definition, an equation, the parts of a general statement ("The model has two components: a measurement model and a structural model"), a list the sentence has already motivated, and genre lead-ins such as "We make three contributions:". A colon line that only announces the list below is not a measured tell in either language; leave it.

### A3 One-line closers and aphorisms (weak)

Watch for: a one-sentence paragraph after a developed paragraph that restates it as a maxim; a short dramatic fragment; a closing sentence that turns concrete findings into an abstract moral ("These results speak for themselves.").

Keep: a short sentence that adds a new fact, a decision or a deliberate emphasis the author uses elsewhere.

### A4 Staged run-ups and spoken openers (strong for spoken openers)

Watch for: spoken openers that announce candour or simplicity ("Simply put,", "Long story short,", "Here's the thing:", "Let's dive in"); formulaic openers that delay the subject ("In recent years, X has attracted increasing attention", "With the rapid development of").

Edit: start with the specific problem or claim. Formulaic openers are weak: act when they carry no information.

Keep: a background clause that states an actual trend with its source, or causal context the argument uses.

### A6 Count announcements (weak)

Watch for: a sentence that announces how many items follow before giving them: "Several caveats apply.", "This has two practical implications.", "The model has four properties that distinguish it"; Chinese forms are in [zh-patterns.txt](zh-patterns.txt). In local calibration this appeared in about a fifth of model-written English papers and in none of the human ones.

Edit: start with the first item, or fold the count into the sentence that states the items ("The estimates have three limits: ..."), when the count adds nothing.

Keep: a count the reader needs to track a long enumeration, a genre convention ("We make three contributions"), and counts that are themselves results ("Three of the five panels failed").

### A1 note: "rather than" density (English, density only)

"X rather than Y" is the quieter form of the contrast frame. It is normal English and the human corpus uses it, but model text used it about six times as often. Never edit a single instance; when the audit reports a density alert, read the instances and rewrite those whose rejected half nobody holds.

### A5 Arguing with no one (weak)

Watch for: rebuttals of objections nobody raised, "we do not claim to", repeated "beyond the scope of this paper", reassurance aimed at the reader ("This is not to say the method is flawed").

Keep: a real limitation, a reviewer's stated concern, a scope statement that bounds a result.

## B. Mechanical rhythm

### B1 Repeated sentence skeletons (weak; act on a run of three)

Watch for: adjacent sentences built on one skeleton, with the same clause order, comma positions, opening word and length, reading like a filled-in form.

Edit: change the syntax of one sentence (merge, subordinate, reorder) and keep its content.

Keep: enumerated steps, narrative sequence, deliberate parallelism that compares matched items, and parallel phrases inside one sentence. Do not vary rhythm for its own sake.

### B2 Rhetorical enumerations and filler triads (weak)

Watch for: a clause that chains three or more abstract items to sound complete ("innovative, robust and scalable"), or three parallel examples that make one point.

Edit: use the category word when one exists, keep the most representative example, or name only the items the evidence supports.

Keep: lists that carry content (datasets, baselines, variables, assumptions, parameter values, regulatory items, Markdown lists). Most lists in academic text carry content; when unsure, keep.

### B3 Additive connective runs (weak)

Watch for: consecutive sentences or paragraph openings that start with Moreover, Furthermore, Additionally, In addition, Also.

Edit: replace the run with the actual relation (because, so, however, for example) or with nothing.

Keep: connectives that state a logical relation (therefore, thus, however, in contrast, because, although). Restoring a missing logical link is an edit under this pattern only when the relation is already present in the argument.

### B4 Dash as universal connector (weak alone; act on a density alert)

Watch for: em dashes (and spaced en dashes or hyphens used as dashes) that replace commas, colons, parentheses or sentence breaks, especially several per paragraph.

Edit: comma, colon, parentheses or two sentences, chosen by the relation between the clauses.

Keep: dashes in numeric ranges and joint names, dashes the author's own writing uses at a similar rate, and dashes in quotations.

### B5 Stacked hedges (weak)

Watch for: two or more markers of the same uncertainty ("may potentially", "could possibly suggest").

Edit: keep one marker at the strength the evidence supports. Never delete the last marker of a real uncertainty.

## C. Inflation and borrowed authority

### C1 Stock vocabulary (weak)

The lexicons in `assets/lexicon-en.tsv` and `assets/lexicon-zh.tsv` list terms by tier. `marker` terms are rare words with large excess use in model text (delve, underscore, showcase, intricate, tapestry). `phrase` terms are multi-word boilerplate. `common` terms are ordinary words whose use rose after 2023 (crucial, comprehensive, notably); they count only toward density and never justify an edit alone.

Edit: replace a marker with the plain word of the same strength ("delve into" becomes "examine"), or delete it when it adds nothing. Never trade it for a stronger verb or a specific claim the text does not make.

Keep: literal and technical uses (robust statistics, fitness landscape, closed-loop control), defined terms, quotations, and the author's established vocabulary.

### C2 Significance inflation and evaluative tails (weak)

Watch for: "plays a crucial role", "paves the way", "sheds light on", "opens new avenues", "marks a pivotal step"; a trailing participle that adds an evaluation ("..., highlighting the importance of X").

Edit: delete the evaluation only when it says nothing beyond "this matters". When it also carries an implication, a use or a recommendation, keep that content as a plain statement at the same strength. "Plays a crucial role in X" becomes "affects X" or "matters for X", not "determines X".

> Before: These findings pave the way for earlier detection of stock decline.
> After: These findings could allow earlier detection of stock decline.

Keep: a significance statement that names its object, its evidence and its scope.

### C3 Vague attribution and appeals to common knowledge (weak)

Watch for: "Experts believe", "Studies have shown", "It is widely accepted", with no source in the sentence.

Edit: never convert an attributed view into the author's own assertion and never invent the source. Keep the attribution with its limit, or report that a citation is needed.

### C4 Promotional and novelty padding (weak)

Watch for: groundbreaking, transformative, unparalleled, "for the first time", "to the best of our knowledge" more than once, "novel" repeated within a section.

Edit: keep one novelty claim where the author has evidence of a search; report the rest.

### C5 Copula avoidance (weak)

Watch for: "serves as", "stands as", "acts as", "functions as", "boasts" where "is" or "has" is meant.

Keep: functional roles that differ from identity ("the enzyme acts as a catalyst in this step").

## D. Formatting residue

### D1 Decorative bold, bold labels and heading clutter (weak)

Watch for: bold on every item, "**Label:** sentence" paragraphs in running prose, a heading for every two paragraphs, emoji or arrows in formal text.

Keep: warnings, terms being defined, and bold the target format requires. In cleanup mode, heading text and levels stay; report heading clutter instead.

### D2 Markdown residue in Word-bound text (strong in word mode)

Watch for: `**`, `#`, backticks, Markdown link syntax (bracketed text followed by a URL in parentheses), pipe tables and dash bullets left in text that will be pasted into Word, a form or an email.

Edit: convert to the target format or plain text; keep the content and the emphasis the reader needs.

### D3 Punctuation that does not match the language (weak; strong for Chinese text in word mode)

Watch for: half-width commas, colons, semicolons, question marks or parentheses between Chinese characters; straight and curly quotes mixed in one document.

Keep: punctuation inside code, data, URLs and quotations; the house style the author or venue uses consistently.

## E. Chat and work-log residue

### E1 Chatbot residue (strong)

Watch for: "Great question", "I hope this helps", "Let me know if", "Certainly!", offers and sign-offs inside a document.

Keep: salutations, thanks and sign-offs in letters and emails.

### E2 Meta-narration, previews, recaps and announced emphasis (weak)

Watch for: "In this section, we discuss", "We now turn to", "As mentioned above", "The remainder of this paper is organized as follows", "It is worth noting that", "Importantly,".

Edit: delete the wrapper and keep any substantive claim it contains ("As shown above, the bound is tight" becomes "The bound is tight (Proposition 2)").

Keep: the conclusion section's summary, roadmaps a venue expects (some theses and long reviews), and cross-references the reader needs at that point.

### E3 Work-log framing in reader-facing prose (weak)

Watch for: methods or results written as a record of running a process: pipeline stages, audits, ledgers, sanity checks, guardrails, candidates, receipts, script and file names, accounts of reruns.

Edit (polish or draft-check): replace the framing word with the plain operation ("sanity check" becomes "quality check", "logged in an audit ledger" becomes "recorded"). Keep what was done and why: script, file, tool and parameter names, reruns and the reason for them, and every value a reported result depends on. In cleanup mode, report instead of deleting.

Keep: field-defined terms (clinical trial protocol, bioinformatics pipeline when the paper is about the pipeline), and process documents whose subject is the process.

### E4 Coined labels (weak)

Watch for: an abstract modifier plus a system noun that names an ordinary step and is never defined, cited or reused ("certification protocol", "trust layer", "governance loop").

Edit: when the text states what the label does, replace the label with that statement. When it does not, keep the label and suggest in the report that the author name the steps. A revision never introduces a new label.

### E5 Talk about the previous draft (strong in the body)

Watch for: "the earlier version", "as revised here", "per your comments", "this paragraph has been updated" inside text meant for the final reader.

Keep: change logs, release notes, response letters and migration guides, whose subject is the change.

## F. Writing for the wrong reader

### F1 Re-explaining what the reader knows (structure)

Watch for: a reply, message or cover note that rebuilds background the reader supplied or agreed to, proves the plan before stating it, and reaches the decision in its last sentence.

Edit (structure, or polish with authority to reorganize): lead with the decision or request. Keep every reason the request rests on, including a recap of what the reader said when it is the reason ("You suggested X at the meeting, so I did Y"); cut only repeated pleasantries and recaps the request does not use. A request to make a message shorter or more concise is not authority to reorder it. Act only when you can see the surrounding exchange or the text is clearly a reply.

## When not to act

- Quotations, titles, proper names, examples, and passages that discuss a phrase rather than use it.
- Text written before late 2022. Its patterns are human by definition and are useful as a voice reference.
- The author's deliberate, consistent choices shown by a style reference or by the rest of the document.
- Informal registers (chat messages, comments) unless the user asks; there a lone pattern is rarely a finding.
- A clean passage. Returning text unchanged is a valid result.
