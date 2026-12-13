# Not reasons to change

Popular de-AI rules disagree with each other, and several fail when human and model text are measured side by side. This file records which rules this skill keeps, which it drops, and why. Read it before acting on a rule from another guide and before adding a rule of your own.

## Contents

Decisions · How to add or change a rule · Local calibration · Sources

## Decisions

| Rule found elsewhere | Evidence | Decision here |
| --- | --- | --- |
| Vary sentence length ("burstiness") | In paired Chinese non-fiction, the coefficient of variation of sentence length was 0.58 for model text and 0.67 for human text, and the mean difference between adjacent sentences was 21.7 characters in both [L]. Local calibration found more long sentences in pre-2023 human academic text than in model text, in both languages | Not a reason. Split a sentence only for a reader problem (lost subject, two claims with different evidence) |
| Remove passive voice | Abstract passives were rare in model Chinese (0.09 per 1,000 characters), and the share of passive sentences did not differ (human 3.2%, model 4.5%) [L]. Methods sections use the passive by convention | Not a reason. Fix only a stack of passives that hides who did what when the reader needs to know |
| Delete connectives | Spoken connectives were more common in human Chinese than in model text [L]. Additive openers in runs are a model habit [J] | Delete runs of additive openers (Moreover, Furthermore; Chinese forms in [zh-patterns.txt](zh-patterns.txt) B3). Keep connectives that state a logical relation (Thus, Although, In contrast, and their Chinese equivalents) |
| Remove all dashes | Per 1,000 Chinese characters: Claude 4.25, DeepSeek 5.16, GPT 0.11, human 0.80 [L] | Keep as a weak, density-based rule. The rate depends on the model and the genre; in local academic calibration Claude matched the human rate (see Local calibration) |
| Remove colons | Conclusion-cue colons ("the key is:") were about 2.1 times as common in model text; colons that introduce a list were an order of magnitude more common in human text [L]. General-to-specific colons are standard Chinese punctuation (GB/T 15834) | Change only cue and conclusion colons (A2) |
| Remove ordinal or numbered headings | Reversed on the second, paired round: human 8.6%, model 4.9% [L] | Dropped. The model habit is over-sectioning, which [academic.md](academic.md) covers |
| Remove questions and metaphors | Body-text questions were about 17 times as common in human text, and metaphor markers 2.4 times [L] | Not a reason. Only persona metaphors for a tool or method (Z7) stay, as a weak rule |
| Rewrite "this means" restatements | Reversed on the paired round: more common in human text [L] | Not a reason |
| Add specific numbers ("be concrete") | No difference after pairing by topic and facts (δ −0.06) [L]. Example rewrites in some popular guides insert numbers the source did not contain | Never add numbers, names or sources. Report the gap instead |
| "Not X but Y" contrast frames | Same direction in both rounds (δ +0.88 and +0.72) [L]; every guide surveyed agrees | Strong rule (A1), both languages |
| Adjacent sentences with the same skeleton | About 1.6 times as common in model text for pairs and 2.75 times for runs of three [L] | Weak rule (B1); act on a run of three |
| Long premodifiers before the head noun (Chinese) | δ +0.48 and +0.54 in non-fiction [L]; reversed in local academic calibration, where human journal text had more | Not a reason alone in academic Chinese (Z1); edit when the head noun is lost |
| English AI vocabulary lists | At least 13.5% of 2024 PubMed abstracts were processed with LLMs, estimated from excess word use in over 15 million abstracts [K1]. A 2026 preprint estimates LLM-assisted writing in 77% of 2025 PubMed Central full texts and 89% in December 2025 [K2] | Weak only (C1). The words are now common in human-edited text too, and lists date quickly |
| Lower an AI-detector score | Seven detectors flagged non-native English essays as AI-generated at an average false-positive rate of 61.22% [G] | Not a goal. This skill does not target or promise detector results |

`[L]` figures come from the lieflat-less-ai-tone research notes (two rounds: 629 articles, then 270 topic- and fact-matched pairs, Chinese non-fiction). Its authors note that the numbers age as models change. This file cites the findings only; it copies no text from that CC BY-NC source.

## How to add or change a rule

1. Read 20 random hits of the candidate rule in your own text before trusting its frequency.
2. Count structural patterns against the number of comparable elements (sentences, lists, colons), not against total length.
3. Keep a rule only if it is clearly more common in model text than in comparable human text, ideally about twice as common, and rare in the human text.
4. Set any density threshold so that few human documents (about 5%) exceed it.
5. Record the measurement date and the models measured. Recheck after major model releases.

## Local calibration

The tiers and thresholds in `scripts/check_prose.py` were set on a small paired corpus kept outside this repository. Human side: 15 Chinese academic texts published 2016–2020 and 24 English academic texts published 2003–2022, all before general-purpose chat models. Model side: 20 Chinese texts (15 Claude, 3 GPT, 2 mixed) and 14 English texts (Claude) written on matched topics. Rates are per 1,000 Chinese characters or English words. Samples of hits were read before any rate was trusted.

| Measure | Chinese, human / model | English, human / model |
| --- | --- | --- |
| Documents with a density alert | 0/15 / 5/20 | 0/24 / 7/14 |
| Documents with any strong hit | 2/15 / 8/20 | 4/24 / 1/14 |
| Same-paragraph weak clusters per document | 0.47 / 0.45 | 0.83 / 0 |

What this changed:

- Density thresholds sit above every human document measured. A density alert is a prompt to read the text, not a verdict on who wrote it.
- Clusters of weak patterns were as common in human Chinese text as in model text, and more common in human English. A cluster tells you where to read; the edit still needs a reader problem.
- The clearest Chinese signals were conclusion-cue colons (0/15 human documents, 6/20 model), work-log framing (0/15, 4/20), parallel skeletons (4.4 times the human rate) and contrast frames (4.5 times, almost all from GPT text; Claude text was at 0.8 times).
- Claude's academic English rarely used the 2024 excess-vocabulary list: 0.04 hits per 1,000 words against 0.31 in the pre-2023 human papers. Its traces were structural: "rather than" contrasts at 5.9 times the human rate and count announcements ("Several caveats apply") in 3/14 model texts and no human text. Lexicon hits stay as a density rule, mainly for other models and older output.
- Dashes in academic Chinese: Claude text matched the human journal rate and GPT text used 0.7 times it, unlike the non-fiction comparison in [L]. The dash rule stays weak and density-based.
- Long sentences, long premodifiers (Z1), cascaded possessives (Z5), light verbs (Z6), conditional time frames (Z2) and vague attribution were at least as common in human academic text. The checker lists them as context and never counts them toward a cluster.
- Half-width punctuation in the Chinese human texts came from PDF extraction, so it is context in plain mode and a strong finding only in Word mode, when the rest of the text uses full-width punctuation.

These counts are small. They set tiers and thresholds; they are not detection rates, and they must not be used to judge whether a text was written with a model.

## Sources

- [K1] Kobak D, González-Márquez R, Horvát E-Á, Lause J. Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances* 11(27): eadt3813 (2025). doi:10.1126/sciadv.adt3813
- [K2] Holzwarth, González-Márquez, Kobak. Most biomedical publications show signs of LLM-assisted writing. arXiv:2608.10715 (2026), preprint, not peer-reviewed.
- [G] Liang W, Yuksekgonul M, Mao Y, Wu E, Zou J. GPT detectors are biased against non-native English writers. *Patterns* 4(7): 100779 (2023). doi:10.1016/j.patter.2023.100779
- [L] larashero3-dotcom/lieflat-less-ai-tone, RESEARCH.md (CC BY-NC 4.0), read at commit fe77df0.
- [J] junbolian/Academic-Humanizer (MIT), read at commit 62b0a02.
- Related: El Attar et al. 2026 (Findings of IJCNLP-AACL 2026, doi:10.18653/2026.findings-aacl.10) found that most interpretable features of AI text are domain-dependent; only lexical richness held across model families and domains. Russell et al. 2026 (StoryScope, arXiv:2604.03136) studied fiction only.
