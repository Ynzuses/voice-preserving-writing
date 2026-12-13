#!/usr/bin/env python3
"""Audit Chinese or English prose for AI-associated patterns and verify revisions.

  audit FILE            list candidate pattern matches with line numbers and
                        per-document rates; candidates are not findings.
  compare ORIG REVISED  check that numbers, citations, math, code, URLs,
                        protected terms, headings and paragraph count survived
                        a revision, and list changed claim-strength words and
                        changed sentences. Exit status 1 when an invariant changed.

Standard library only. No network access. Reads only the files named on the
command line and writes only to standard output or the --output file.
"""
from __future__ import annotations

import argparse
import collections
import difflib
import json
import re
import sys
from pathlib import Path

VERSION = '1.1.0'
HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / 'assets'

CJK = r'\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff'
CJK_RE = re.compile(f'[{CJK}]')
ZH_DELIMS = '，。；：、？！（）()“”‘’「」『』《》,;:?!\u3000 \t'

# Document-level alert thresholds. A rate above its threshold turns a weak
# pattern into a document-level finding. Values come from the local calibration
# on human-written pre-2023 academic text (see the reference
# not-reasons-to-change.md for the calibration summary). Units: zh per 1,000
# CJK characters, en per 1,000 words, para per 100 paragraphs.
THRESHOLDS = {
    'B4-dash': {'zh': 1.2, 'en': 1.5},
    'C1-common': {'zh': 0.8, 'en': 1.5},
    'C1-lexicon': {'zh': 0.8, 'en': 0.9},
    'B1-skeleton': {'zh': 12.0, 'en': 12.0},
    'A1-rather-than': {'en': 0.75},
}
# Density alerts need enough text for a rate to mean anything; shorter texts
# rely on same-paragraph co-occurrence only.
MIN_ALERT_SIZE = {'zh': 1500, 'en': 600}

# Context patterns: measured at least as often in human academic text as in
# model text, so a hit is never a finding and never counts toward a cluster.
INFO = {
    'zh': {'Z1-long-premodifier', 'Z2-when-frame', 'Z5-de-chain', 'Z6-light-verb', 'Z9-long-sentence', 'C3-vague-attribution',
           'A3-one-line-closer', 'D3-half-width-punct', 'B2-enumeration'},
    'en': {'N4-long-sentence', 'A1-rather-than', 'D3-half-width-punct'},
}

STRONG = {'A1-contrast', 'A2-cue-colon', 'A4-spoken-opener', 'E1-chatbot', 'E5-previous-draft', 'D2-markdown-residue'}

FAMILY_NAMES = {
    'A': 'staging instead of stating', 'B': 'mechanical rhythm', 'C': 'inflation and borrowed authority',
    'D': 'formatting residue', 'E': 'chat and work-log residue', 'Z': 'Chinese-specific', 'N': 'English-specific',
}


def configure_stdout():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass


def read_text(path):
    data = Path(path).read_bytes()
    for enc in ('utf-8-sig', 'gb18030'):
        try:
            return data.decode(enc).replace('\r\n', '\n').replace('\r', '\n')
        except UnicodeDecodeError:
            continue
    raise SystemExit(f'Cannot decode {path} as UTF-8 or GB18030')


# ---------------------------------------------------------------- masking

def _blank(match):
    return re.sub(r'[^\n]', ' ', match.group(0))


MASKS = [
    re.compile(r'\A---\n.*?\n---\n', re.S),               # YAML front matter
    re.compile(r'^(```|~~~).*?^\1[^\n]*$', re.S | re.M),   # fenced code
    re.compile(r'`[^`\n]+`'),                               # inline code
    re.compile(r'\$\$.+?\$\$', re.S),
    re.compile(r'(?<![\\$\w])\$(?=\S)[^$\n]+?(?<=\S)\$(?![\w$])'),
    re.compile(r'\\\(.+?\\\)', re.S),
    re.compile(r'\\\[.+?\\\]', re.S),
    re.compile(r'\\(?:begin)\{(equation|align|gather|multline|eqnarray|verbatim|lstlisting)\*?\}.*?\\end\{\1\*?\}', re.S),
    re.compile(r'\\(?:cite[a-z]*|ref|eqref|label|autoref|cref)\{[^}]*\}'),
    re.compile(r'https?://\S+|www\.\S+'),
    re.compile(r'\]\([^)\n]*\)'),                          # Markdown link targets
    re.compile(r'<[^<>\n]{1,200}>'),                       # HTML tags and autolinks
    re.compile(r'“[^“”\n]{1,120}”|「[^「」\n]{1,120}」|『[^『』\n]{1,120}』'),
    re.compile(r'(?<![\w])"[^"\n]{1,120}"(?![\w])'),
    re.compile(r'‘[^‘’\n]{1,80}’'),
]


def mask(text):
    for rx in MASKS:
        text = rx.sub(_blank, text)
    return text


# ---------------------------------------------------------------- structure

LIST_ITEM = re.compile(r'^\s*(?:[-*+•]\s+|\d{1,3}[.)、]\s*|[（(]\d{1,3}[)）]\s*|[一二三四五六七八九十]{1,3}、)')
HEADING = re.compile(r'^\s*(?:#{1,6}\s+\S|\\(?:part|chapter|section|subsection|subsubsection|paragraph)\*?\{)')
TABLE = re.compile(r'^\s*\|')
QUOTE = re.compile(r'^\s*>')
PLAIN_HEADING = re.compile(r'^\s*(?:\d+(?:\.\d+)*|[一二三四五六七八九十]+[、.])\s*\S.{0,30}$')
ORDINAL_OPEN = re.compile(r'^\s*(?:第[一二三四五六七八九十\d]+[，,、]|首先|其次|再次|最后|[（(]?\d+[)）.、]|(?:First|Second|Third|Fourth|Finally|Next|Then)\b)', re.I)


def is_zh(s):
    cjk = len(CJK_RE.findall(s))
    latin = len(re.findall(r'[A-Za-z]', s))
    return cjk > 0 and cjk >= 0.3 * (cjk + latin / 4)


class Para:
    __slots__ = ('kind', 'start', 'text', 'raw', 'breaks', 'lang', 'index')

    def __init__(self, kind, start, lines, raw_lines):
        self.kind = kind
        self.start = start
        zh = is_zh(''.join(lines))
        joiner = '' if zh else ' '
        self.breaks = []
        pos = 0
        parts = []
        for line in lines:
            self.breaks.append(pos)
            stripped = line.strip()
            parts.append(stripped)
            pos += len(stripped) + len(joiner)
        self.text = joiner.join(parts)
        self.raw = joiner.join(l.strip() for l in raw_lines)
        self.lang = 'zh' if zh else 'en'
        self.index = -1

    def line_of(self, offset):
        k = 0
        for i, b in enumerate(self.breaks):
            if b <= offset:
                k = i
        return self.start + k


def paragraphs(text):
    masked = mask(text)
    lines, raw = masked.split('\n'), text.split('\n')
    out, buf, rbuf, start = [], [], [], 0

    def flush():
        nonlocal buf, rbuf
        if buf and ''.join(buf).strip():
            out.append(Para('prose', start, buf, rbuf))
        buf, rbuf = [], []

    for i, line in enumerate(lines, 1):
        rline = raw[i - 1]
        if not line.strip():
            flush()
            continue
        if HEADING.match(rline):
            flush(); out.append(Para('heading', i, [line], [rline])); continue
        if TABLE.match(rline):
            flush(); out.append(Para('table', i, [line], [rline])); continue
        if QUOTE.match(rline):
            flush(); out.append(Para('quote', i, [line], [rline])); continue
        if LIST_ITEM.match(rline):
            flush(); out.append(Para('list', i, [line], [rline])); continue
        if not buf:
            start = i
        buf.append(line); rbuf.append(rline)
    flush()
    k = 0
    for p in out:
        if p.kind == 'prose':
            p.index = k
            k += 1
    return out


ABBREV = ''.join(r'(?<!\b' + a.replace('.', r'\.') + r'\.)' for a in (
    'et al', 'e.g', 'i.e', 'vs', 'Fig', 'Figs', 'Eq', 'Eqs', 'No', 'Ref', 'approx', 'cf', 'Sec', 'Tab', 'Supp', 'Dr', 'Mr', 'Ms', 'St', 'al'))
EN_SENT = re.compile(ABBREV + r'(?<=[.!?])["”’)\]]?\s+(?=["“(\[]?[A-Z0-9])')
ZH_SENT = re.compile(r'(?<=[。！？!?])[”’」』）)]?')


def sentences(p):
    """Return (offset, sentence) pairs for a paragraph."""
    text = p.text
    out = []
    if p.lang == 'zh':
        pos = 0
        for m in ZH_SENT.finditer(text):
            end = m.end()
            if end > pos:
                seg = text[pos:end]
                if seg.strip():
                    out.append((pos, seg))
                pos = end
        if pos < len(text) and text[pos:].strip():
            out.append((pos, text[pos:]))
    else:
        pos = 0
        for m in EN_SENT.finditer(text):
            seg = text[pos:m.start()]
            if seg.strip():
                out.append((pos, seg))
            pos = m.end()
        if text[pos:].strip():
            out.append((pos, text[pos:]))
    return [(o, s.strip()) for o, s in out if len(s.strip()) > 1]


def zh_len(s):
    return len(CJK_RE.findall(s)) + len(re.findall(r'[A-Za-z]+|\d+', s))


def en_words(s):
    return len(re.findall(r"[A-Za-z][A-Za-z'’-]*|\d[\d.,]*", s))


# ---------------------------------------------------------------- lexicons

def load_lexicon(lang):
    path = ASSETS / f'lexicon-{lang}.tsv'
    items = []
    if not path.exists():
        return items
    for n, line in enumerate(path.read_text(encoding='utf-8').splitlines()):
        if n == 0 or not line.strip() or line.startswith('#'):
            continue
        cols = line.split('\t')
        term, tier, family = cols[0], cols[1], cols[2]
        note = cols[4] if len(cols) > 4 else ''
        if term.startswith('re:'):
            pat = term[3:]
        else:
            pat = re.escape(term)
        if lang == 'en':
            rx = re.compile(r'(?<![A-Za-z-])' + pat + r'(?![A-Za-z])', re.I)
        else:
            rx = re.compile(pat)
        items.append((rx, tier, family, term, note))
    return items


# ---------------------------------------------------------------- patterns

ZH = {
    'A1-contrast': [
        r'(?<![要是])不是[^。！？；\n]{1,40}?[，,]?\s*而是',
        r'并非[^。！？；\n]{1,40}?[，,]?\s*而是',
        r'不在于[^。！？；\n]{1,40}?而在于',
        r'与其说[^。！？；\n]{1,40}?不如说',
        r'看似[^。！？；\n]{1,30}?[，,]\s*(?:实则|其实|实际上)',
        r'你以为[^。！？；\n]{1,30}?其实',
        r'说到底',
        r'不仅(?:仅)?是[^。！？；\n]{1,30}?[，,]\s*更是',
    ],
    'A2-cue-colon': [
        r'(?:一句话(?:总结|结论|概括|说)?|核心(?:是|在于)|关键(?:是|在于)|本质上|结论(?:是|很简单)?|答案(?:是|很简单)|原因(?:很简单|在于)|简单来说|简而言之|换句话说|总结(?:一下|来说)?|问题(?:是|在于)|真相是|重点是|要点是|底线是)[：:]',
    ],
    'A4-spoken-opener': [r'说白了|说穿了|先说结论|讲真|坦白说|实话实说'],
    'B5-stacked-hedge': [r'(?:可能|或许|也许|大概|在一定程度上|某种程度上)[^。，；]{0,6}?(?:可能|或许|也许|大概)'],
    'C3-vague-attribution': [r'(?:有|许多|大量|不少|一些|部分|相关)?(?:研究|学者|专家|文献|报道)(?:普遍)?(?:表明|认为|指出|发现|显示)'],
    'E1-chatbot': [r'好问题|希望(?:这|以上)[^。]{0,8}(?:对您|对你|能)[^。]{0,6}帮助|如有(?:任何)?(?:疑问|问题)[^。]{0,8}(?:随时|欢迎)|作为(?:一个)?(?:AI|人工智能)|我很乐意|当然可以[！!]|以下是(?:为您|您|你)'],
    'E2-meta': [r'本(?:节|章|部分)将|下面(?:我们)?将|接下来(?:我们)?(?:将|来)|如前所述|上文已述|本文(?:的)?结构安排如下|本文(?:的)?其余部分|让我们(?:深入)?(?:看看|探讨|来看)|综上所述|总而言之'],
    'E3-worklog': [r'审计|台账|核验|校验脚本|流水线|管线|健全性检查|兜底|护栏|收据|冻结|回归测试|候选版本'],
    'E5-previous-draft': [r'上一(?:版|稿)|(?:本次|这次)修改|修改后的版本|已根据[^。]{0,8}(?:意见|建议)[^。]{0,4}修改|刚补充的'],
    'Z2-when-frame': [r'当(?!且仅当)(?![^，。；]{0,40}[=<>≤≥$\d])[^，。；！？\n]{4,40}?时[，,]'],
    'Z3-topic-shell': [r'(?:对于|对)[^，。；\n]{1,20}?(?:来说|而言)|就[^，。；\n]{1,15}?而言'],
    'Z6-light-verb': [r'进行(?:了)?[^，。；]{0,6}?(?:分析|研究|处理|优化|测试|评估|比较|讨论|调整|检验|计算|统计|探讨|验证|改进|描述)'],
    'Z7-persona-metaphor': [r'(?:像|如同|宛如|好比|相当于)(?:一位|一个|一名)[^，。]{0,10}?(?:导师|助手|管家|秘书|审查员|守门人|向导|侦探|医生|指挥家|伙伴|老师)'],
}

EN = {
    'A1-contrast': [
        r"\bnot (?:just|only|merely|simply)\b[^.;:!?]{1,80}?\bbut\b",
        r"\b(?:it|this|that)(?:'s| is| was) not (?:about )?[^.;!?]{1,60}?[;,—–]\s*(?:it|this|that)(?:'s| is| was)\b",
        r"\b(?:isn't|is not|wasn't|was not) about [^.;!?]{1,60}?[;,.—–]\s*(?:it's|it is|it was)\b",
        r"\bThis (?:does not|doesn't) mean\b[^.]{1,80}\.\s+(?:It|This) means\b",
    ],
    'A2-cue-colon': [
        r"\b(?:The|Our) (?:key|real|short|simple|main|core|big) (?:insight|answer|point|takeaway|truth|reason|problem|catch|lesson|idea) (?:is|was|here is)\s*:",
        r"\b(?:The (?:result|upshot|bottom line|takeaway|kicker|catch|verdict)|Bottom line|In short|Put simply|Simply put|In a word|Here's the thing|Here's why|The answer is simple|The short version)\s*:",
    ],
    'A4-spoken-opener': [r"(?:^|(?<=[.!?]\s))(?:Simply put|Long story short|Bottom line|Let's (?:dive|delve|take a (?:closer )?look|break (?:it|this) down)|Here's (?:what|why|the thing)|In today's (?:fast-paced|rapidly evolving|ever-changing))\b"],
    'B5-stacked-hedge': [r"\b(?:may|might|could) (?:potentially|possibly|perhaps|conceivably)\b|\bpotentially (?:could|may|might)\b|\bperhaps (?:may|might|could)\b"],
    'C2-ing-tail': [r",\s+(?:highlighting|underscoring|emphasizing|emphasising|showcasing|reflecting|signaling|signalling|marking|paving|fostering|underlining|cementing|solidifying)\b[^.;]{0,120}[.;]"],
    'C3-vague-attribution': [r"\b(?:experts|researchers|scholars|observers|critics|many|some)\s+(?:believe|argue|suggest|have (?:argued|suggested|noted)|note|agree)\b"],
    'C5-copula-avoidance': [r"\b(?:serves|served|serving|stands|stood|acts|acted|functions|functioned) as (?:a|an|the)\b|\bboasts\b"],
    'E1-chatbot': [r"\b(?:Great question|I hope this helps|Hope this helps|Certainly!|Of course!|Let me know if|Feel free to|As an AI|I'd be happy to|I would be happy to)\b"],
    'E2-meta': [r"\bIn this (?:section|paper|review|chapter|article),? (?:we|I) (?:will )?(?:discuss|describe|present|explore|examine|outline|review)\b|\bWe now turn to\b|\bAs (?:mentioned|noted|discussed|stated) (?:above|earlier|previously|before)\b|\bThe remainder of this (?:paper|article|review) is organized\b|\bBefore (?:proceeding|we proceed)\b|\bIn summary, this section\b"],
    'E3-worklog': [r"\b(?:pipeline|audit(?:ed|s|ing)?|ledger|sanity[- ]check|guardrails?|verification (?:layer|step|protocol)|receipt|frozen baseline|candidate build|regression test)\b"],
    'E4-coined-label': [r"\b(?:certification|verification|validation|safeguard|trust|governance|assurance|integrity) (?:protocol|layer|framework|mechanism|pipeline|loop|engine)\b"],
    'E5-previous-draft': [r"\b(?:the (?:previous|earlier|original|last) (?:draft|version)|as revised (?:above|here)|per your (?:comments|feedback|request)|(?:I|we) (?:have )?(?:revised|updated|changed) (?:this|the) (?:paragraph|section|text))\b"],
    'N3-calque': [r"\bwith the (?:rapid )?development of\b|\bmake[s]? (?:a |great |important )?contributions? to\b|\bso as to\b"],
    'A6-count-announce': [
        r"\b(?:for|has|have|had|with|raises?|involves?) (?:two|three|four|five|several) (?:main |key |important |distinct |practical |broad )?(?:reasons|properties|advantages|limitations|caveats|questions|lessons|features|implications|consequences|observations|findings)\b",
        r"(?:^|(?<=[.!?]\s))(?:Several|Two|Three|Four|A few) (?:caveats|limitations|points|questions|considerations|issues|lessons|observations|features|findings) (?:apply|remain|arise|deserve|stand out|follow|emerge|are worth)\b",
    ],
    'A1-rather-than': [r"\brather than\b"],
}

ZH_RX = {k: [re.compile(p) for p in v] for k, v in ZH.items()}
EN_RX = {k: [re.compile(p, re.I) for p in v] for k, v in EN.items()}

ZH_ADDITIVE = re.compile(r'^(?:此外|另外|同时|与此同时|而且|并且|再者|除此之外|不仅如此|更重要的是|此外，)')
EN_ADDITIVE = re.compile(r'^(?:Moreover|Furthermore|Additionally|In addition|Also|Besides|What is more|What\'s more)\b')
ZH_COMMENT_OPEN = re.compile(r'^(?:听起来|看起来|值得注意的是|更重要的是|关键在于|问题在于|需要指出的是|不难看出|显然|可以看出)')
ZH_ANAPHOR = re.compile(r'[这那其此该]|上述|以上|前者|后者')
EN_COMMENT_OPEN = re.compile(r'^(?:More importantly|Crucially|The catch is|The problem is|What matters is|Importantly|Interestingly|Notably)\b')
ZH_PREMOD_START = re.compile(r'(?:一种|一个|一套|一类|这种|这类|该|此|这一|提出了?|采用了?|建立了?|构建了?|设计了?|开发了?|使用了?|利用了?|给出了?|发展了?|是|为)')


def premodifier(seg):
    """Length of a stacked pre-nominal modifier (two or more 的) before a short head, else 0."""
    des = [i for i, ch in enumerate(seg) if ch == '的']
    if len(des) < 2:
        return 0
    last = des[-1]
    head = len(seg) - last - 1
    if not 2 <= head <= 12:
        return 0
    start = 0
    for m in ZH_PREMOD_START.finditer(seg, 0, des[0]):
        start = m.end()
    length = last - start
    return length if length >= 15 else 0
DASH_ZH = re.compile(r'——|—(?!—)')
DASH_EN = re.compile(r'(?<!\d)\s?—\s?(?!\d)|\s–\s|\s--\s|(?<!-)---(?!-)')
HALF_PUNCT = re.compile(f'(?<=[{CJK}])[,;:?!]|[,;:?!](?=[{CJK}])|(?<=[{CJK}])\\((?=[{CJK}])|(?<=[{CJK}])\\)')
MD_RESIDUE = re.compile(r'\*\*[^*\n]+\*\*|__[^_\n]+__|^#{1,6}\s|`[^`\n]+`|\[[^\]\n]+\]\([^)\n]+\)|^\s*[-*+]\s+\S|^\|.*\|\s*$', re.M)
BOLD_LABEL = re.compile(r'^\s*(?:[-*+]\s+)?\*\*[^*\n]{1,40}\*\*\s*[:：]')
CITATION_NEAR = re.compile(r'\[[\d,\s–\-@;]+\]|\[@|\(\D{2,40},?\s*(?:19|20)\d{2}[a-z]?\)|等[,，]?\s*(?:19|20)\d{2}|et al\.')


def snippet(text, start, end, width=36):
    a = max(0, start - width // 2)
    b = min(len(text), end + width // 2)
    s = text[a:b].replace('\n', ' ')
    return ('…' if a else '') + s + ('…' if b < len(text) else '')


class Audit:
    def __init__(self, text, mode='md', max_zh=90, max_en=35):
        self.text = text
        self.mode = mode
        self.max_zh = max_zh
        self.max_en = max_en
        self.paras = paragraphs(text)
        self.hits = []
        self.size = {'zh': 0, 'en': 0}
        self.counts = {'zh': collections.Counter(), 'en': collections.Counter()}
        self.prose_paras = {'zh': 0, 'en': 0}
        self.lex = {'zh': load_lexicon('zh'), 'en': load_lexicon('en')}

    def add(self, pid, lang, line, text, note='', count=True):
        if count:
            self.counts[lang][pid] += 1
        tier = 'strong' if pid in STRONG else ('info' if pid in INFO[lang] else 'weak')
        self.hits.append({'id': pid, 'tier': tier, 'lang': lang, 'line': line, 'text': text, 'note': note})

    def run(self):
        prose = [p for p in self.paras if p.kind in ('prose', 'list')]
        for p in prose:
            if p.lang == 'zh':
                self.size['zh'] += len(CJK_RE.findall(p.text))
            else:
                self.size['en'] += en_words(p.text)
            if p.kind == 'prose':
                self.prose_paras[p.lang] += 1
            self.scan_para(p)
        self.scan_structure()
        if self.mode == 'word':
            full = len(re.findall(r'[，；：？！（）]', self.text))
            half = sum(1 for h in self.hits if h['id'] == 'D3-half-width-punct')
            if full > half:
                for h in self.hits:
                    if h['id'] == 'D3-half-width-punct':
                        h['tier'] = 'strong'
            for m in MD_RESIDUE.finditer(self.text):
                line = self.text.count('\n', 0, m.start()) + 1
                lang = 'zh' if is_zh(self.text[max(0, m.start() - 40):m.end() + 40]) else 'en'
                self.add('D2-markdown-residue', lang, line, m.group(0)[:60].strip())
        return self

    def scan_para(self, p):
        t, lang = p.text, p.lang
        table = ZH_RX if lang == 'zh' else EN_RX
        for pid, rxs in table.items():
            for rx in rxs:
                for m in rx.finditer(t):
                    if pid == 'C3-vague-attribution':
                        sent_end = min([i for i in (t.find('。', m.end()), t.find('.', m.end())) if i >= 0] or [len(t)])
                        if CITATION_NEAR.search(p.raw[max(0, m.start() - 60):sent_end + 1]):
                            continue
                    self.add(pid, lang, p.line_of(m.start()), snippet(t, m.start(), m.end()))
        for rx, tier, family, term, note in self.lex[lang]:
            for m in rx.finditer(t):
                if tier == 'common':
                    self.counts[lang]['C1-common'] += 1
                else:
                    self.counts[lang]['C1-lexicon'] += 1
                    self.add(f'{family}-lexicon' if family != 'C1' else 'C1-lexicon', lang,
                             p.line_of(m.start()), snippet(t, m.start(), m.end()), note, count=family != 'C1')
        dash = DASH_ZH if lang == 'zh' else DASH_EN
        for m in dash.finditer(t):
            self.add('B4-dash', lang, p.line_of(m.start()), snippet(t, m.start(), m.end()))
        if lang == 'zh':
            for clause in re.finditer(r'[^，。；：？！,;:?!]+', t):
                c = clause.group(0)
                if c.count('、') >= 2:
                    self.add('B2-enumeration', lang, p.line_of(clause.start()), c[:60], f'{c.count("、") + 1} items')
                for seg in re.finditer(r'[^' + re.escape(ZH_DELIMS) + r']+', c):
                    s = seg.group(0)
                    if s.count('的') >= 3:
                        self.add('Z5-de-chain', lang, p.line_of(clause.start() + seg.start()), s[:60])
                    pre = premodifier(s)
                    if pre:
                        self.add('Z1-long-premodifier', lang, p.line_of(clause.start() + seg.start()), s[:60],
                                 f'{pre} characters before the head noun')
            if self.mode != 'plain':
                for m in HALF_PUNCT.finditer(p.raw):
                    self.add('D3-half-width-punct', lang, p.line_of(min(m.start(), len(t) - 1)),
                             snippet(p.raw, m.start(), m.end(), 16), count=True)
        if BOLD_LABEL.match(p.raw):
            self.add('D1-bold-label', lang, p.start, p.raw[:50])
        sents = sentences(p)
        limit = self.max_zh if lang == 'zh' else self.max_en
        for off, s in sents:
            n = zh_len(s) if lang == 'zh' else en_words(s)
            if n > limit:
                self.add('Z9-long-sentence' if lang == 'zh' else 'N4-long-sentence', lang, p.line_of(off),
                         s[:50] + '…', f'{n} {"characters" if lang == "zh" else "words"}')
        add_rx = ZH_ADDITIVE if lang == 'zh' else EN_ADDITIVE
        flags = [bool(add_rx.match(s)) for _, s in sents]
        for i in range(1, len(flags)):
            if flags[i] and flags[i - 1]:
                self.add('B3-additive-run', lang, p.line_of(sents[i][0]), sents[i][1][:50])

    def signature(self, s, lang):
        if ORDINAL_OPEN.match(s):
            return None
        if lang == 'zh':
            if zh_len(s) <= 10 or s.count('，') < 1:
                return None
            return (s.count('，'), '：' in s, zh_len(s) // 15, s[:1])
        words = s.split()
        if len(words) < 8 or s.count(',') < 1:
            return None
        return (s.count(','), ':' in s or ';' in s, len(words) // 6, words[0].lower())

    def scan_structure(self):
        prose = [p for p in self.paras if p.kind == 'prose']
        for p in prose:
            sents = sentences(p)
            sigs = [self.signature(s, p.lang) for _, s in sents]
            run = 1
            for i in range(1, len(sigs)):
                if sigs[i] is not None and sigs[i] == sigs[i - 1]:
                    run += 1
                    self.counts[p.lang]['B1-skeleton'] += 1
                    if run == 2:
                        self.hits.append({'id': 'B1-skeleton', 'tier': 'weak', 'lang': p.lang,
                                          'line': p.line_of(sents[i][0]),
                                          'text': sents[i - 1][1][:30] + ' | ' + sents[i][1][:30], 'note': 'pair'})
                    elif run == 3:
                        self.hits[-1]['note'] = 'run of 3 or more'
                else:
                    run = 1
        prev_add, prev_para = False, None
        for k, p in enumerate(prose):
            first = sentences(p)[:1]
            if not first:
                continue
            s = first[0][1]
            add_rx = ZH_ADDITIVE if p.lang == 'zh' else EN_ADDITIVE
            is_add = bool(add_rx.match(s))
            if is_add and prev_add:
                self.add('B3-additive-run', p.lang, p.start, s[:50], 'consecutive paragraph openings')
            prev_add = is_add
            if k > 0:
                if p.lang == 'zh' and ZH_COMMENT_OPEN.match(s) and not ZH_ANAPHOR.search(s[:12]):
                    self.add('Z4-comment-open', p.lang, p.start, s[:50])
                if p.lang == 'en' and EN_COMMENT_OPEN.match(s):
                    self.add('Z4-comment-open', p.lang, p.start, s[:50])
            sents = sentences(p)
            if (prev_para is not None and len(sents) == 1 and len(sentences(prev_para)) >= 3
                    and re.search(r'[。！？.!?][”’"」）)]?\s*$', s) and not PLAIN_HEADING.match(s)):
                n = zh_len(s) if p.lang == 'zh' else en_words(s)
                if n <= (25 if p.lang == 'zh' else 14):
                    self.add('A3-one-line-closer', p.lang, p.start, s[:50])
            prev_para = p

    def rates(self):
        out = {}
        for lang in ('zh', 'en'):
            size = self.size[lang]
            if not size:
                continue
            unit = 1000.0 / size
            r = {k: round(v * unit, 3) for k, v in self.counts[lang].items()}
            paras = self.prose_paras[lang]
            if paras:
                r['B1-skeleton'] = round(self.counts[lang]['B1-skeleton'] * 100.0 / paras, 3)
            out[lang] = {'size': size, 'unit': 'per 1,000 CJK characters' if lang == 'zh' else 'per 1,000 words',
                         'prose_paragraphs': paras, 'rates': r}
        return out

    def alerts(self):
        out = []
        for lang, info in self.rates().items():
            if info['size'] < MIN_ALERT_SIZE[lang]:
                continue
            for pid, limits in THRESHOLDS.items():
                if lang in limits and info['rates'].get(pid, 0) > limits[lang]:
                    out.append({'id': pid, 'lang': lang, 'rate': info['rates'][pid], 'threshold': limits[lang]})
        return out

    def clusters(self):
        """Paragraphs where two or more distinct weak patterns co-occur, or one
        weak pattern repeats three or more times (marked with x<count>)."""
        by_para = collections.defaultdict(set)
        repeats = collections.defaultdict(collections.Counter)
        starts = sorted((p.start, p) for p in self.paras if p.kind in ('prose', 'list'))
        for h in self.hits:
            if h['tier'] != 'weak':
                continue
            owner = None
            for st, p in starts:
                if st <= h['line']:
                    owner = p
            if owner is not None:
                by_para[owner.start].add(h['id'])
                repeats[owner.start][h['id']] += 1
        out = {}
        for line, ids in sorted(by_para.items()):
            heavy = [f'{i} x{n}' for i, n in sorted(repeats[line].items()) if n >= 3]
            if len(ids) >= 2 or heavy:
                out[line] = sorted(ids) if len(ids) >= 2 and not heavy else sorted(set(ids) - {h.split(' ')[0] for h in heavy}) + heavy
        return out


def print_audit(a, path, out):
    order = {'strong': 0, 'weak': 1, 'info': 2}
    hits = sorted(a.hits, key=lambda h: (order[h['tier']], h['id'], h['line']))
    w = out.write
    w(f'check_prose {VERSION} audit: {path}\n')
    for lang, info in a.rates().items():
        w(f'  {lang}: {info["size"]} {"CJK characters" if lang == "zh" else "words"}, {info["prose_paragraphs"]} prose paragraphs\n')
    w('Candidates are locations to read, not findings. Decide each one against the pattern reference.\n')
    w('[info] patterns are as common in human academic text; they are context, never a reason to edit alone.\n\n')
    groups = collections.OrderedDict()
    for h in hits:
        groups.setdefault((h['tier'], h['id']), []).append(h)
    for (tier, pid), items in groups.items():
        w(f'[{tier}] {pid} ({len(items)})\n')
        for h in items[:(10 if tier == 'info' else 40)]:
            note = f'  [{h["note"]}]' if h['note'] else ''
            w(f'  L{h["line"]}: {h["text"]}{note}\n')
        shown = 10 if tier == 'info' else 40
        if len(items) > shown:
            w(f'  ... {len(items) - shown} more\n')
    alerts = a.alerts()
    w('\nDensity alerts (rate above the calibrated human threshold):\n')
    short = [lang for lang, info in a.rates().items() if info['size'] < MIN_ALERT_SIZE[lang]]
    if short:
        w(f'  not computed for {", ".join(short)}: text too short for a rate; use paragraph co-occurrence\n')
    elif not alerts:
        w('  none\n')
    for al in alerts:
        w(f'  {al["id"]} [{al["lang"]}]: {al["rate"]} > {al["threshold"]}\n')
    clusters = a.clusters()
    w('\nParagraphs with two or more distinct weak patterns, or one repeated three or more times:\n')
    if not clusters:
        w('  none\n')
    for line, ids in clusters.items():
        w(f'  paragraph at L{line}: {", ".join(ids)}\n')


# ---------------------------------------------------------------- compare

NUM = re.compile(r'(?<![A-Za-z0-9_.])[-+−]?\d[\d,]*(?:\.\d+)?(?:[eE][-+−]?\d+)?\s?[%‰]?')
ZH_NUM = re.compile(r'(?:[零〇二两三四五六七八九十百千万亿][零〇一二两三四五六七八九十百千万亿]*|一[零〇一二两三四五六七八九十百千万亿]+)(?=[个次轮年月日天小时分钟秒倍组篇项种位名人条份层类代批周株尾头只对级期章节页处段句字步套台例])')
CITES = [
    re.compile(r'\[\s*\d+(?:\s*[,，–\-~]\s*\d+)*\s*\]'),
    re.compile(r'\[@[^\]]+\]|(?<![\w@])@[A-Za-z][\w:-]+'),
    re.compile(r'\\cite[a-z]*\{[^}]*\}'),
    re.compile(r'\((?:[A-Z][A-Za-z\'’\-]+(?: (?:et al\.|and|&) ?[A-Z]?[A-Za-z\'’\-]*)?,? (?:19|20)\d{2}[a-z]?(?:[;,] ?)?)+\)'),
    re.compile(r'[A-Z][A-Za-z\'’\-]+(?: et al\.| and [A-Z][A-Za-z\'’\-]+)? \((?:19|20)\d{2}[a-z]?\)'),
    re.compile(f'[{CJK}]{{1,4}}等?[（(](?:19|20)\\d{{2}}[a-z]?[)）]'),
    re.compile(f'[（(][{CJK}]{{1,4}}等?[,，]\\s*(?:19|20)\\d{{2}}[a-z]?[)）]'),
]
MATH = [re.compile(r'\$\$.+?\$\$', re.S), re.compile(r'(?<![\\$\w])\$(?=\S)[^$\n]+?(?<=\S)\$(?![\w$])'),
        re.compile(r'\\\(.+?\\\)', re.S), re.compile(r'\\\[.+?\\\]', re.S),
        re.compile(r'\\(?:begin)\{(equation|align|gather|multline)\*?\}.*?\\end\{\1\*?\}', re.S)]
REFS = re.compile(r'\\(?:ref|eqref|label|autoref|cref)\{[^}]*\}')
CODE = [re.compile(r'^(```|~~~).*?^\1[^\n]*$', re.S | re.M), re.compile(r'`[^`\n]+`')]
URLS = re.compile(r'https?://[^\s)>\]]+|\]\([^)\n]+\)')
# File names, paths and code identifiers in running text: methods detail a reader may need.
FILE_EXT = ('py|R|r|sh|bash|pl|rb|js|ts|java|c|cpp|h|jl|m|ipynb|Rmd|qmd|csv|tsv|txt|json|yaml|yml|toml|xml|'
            'vcf|bcf|bam|sam|cram|fa|fasta|fq|fastq|gz|bz2|zip|tar|bed|gff|gff3|gtf|md|tex|bib|docx|doc|xlsx|xls|'
            'pptx|pdf|png|jpg|jpeg|svg|tif|tiff|html|log|cfg|ini|conf|sql|db|sqlite|parquet|h5|hdf5|rds|RData|nc|smk|nf|wdl')
IDENTS = [re.compile(r'(?<![A-Za-z0-9_./\\-])(?:[A-Za-z0-9_.\-]+/)*[A-Za-z0-9_\-]+\.(?:' + FILE_EXT + r')(?![A-Za-z0-9_])'),
          re.compile(r'(?<![A-Za-z0-9_./\\-])[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+/?(?![A-Za-z0-9_])'),
          re.compile(r'(?<![A-Za-z0-9_./\\-])[A-Za-z0-9_.\-]+/(?:[A-Za-z0-9_.\-]+/)*(?![A-Za-z0-9_])')]
QUAL_ZH = ['可能', '或许', '也许', '大概', '大约', '约', '近', '通常', '一般', '往往', '多数', '部分', '超过', '不足', '至少',
           '至多', '仅', '只', '尚未', '未', '不', '没有', '无', '非', '并非', '未必', '似乎', '提示', '表明', '显示', '证明',
           '推测', '假设', '据称', '在一定程度上', '如果', '若', '除非', '除了']
QUAL_EN = ['may', 'might', 'could', 'likely', 'unlikely', 'possibly', 'probably', 'perhaps', 'suggest', 'suggests',
           'suggested', 'indicate', 'indicates', 'indicated', 'appear', 'appears', 'seem', 'seems', 'approximately',
           'about', 'around', 'nearly', 'roughly', 'at least', 'at most', 'up to', 'more than', 'less than', 'fewer than',
           'only', 'not', 'no', 'never', 'none', 'neither', 'nor', 'without', 'cannot', "n't", 'unless', 'except',
           'if', 'whether', 'typically', 'usually', 'often', 'generally', 'sometimes', 'show', 'shows', 'prove', 'proves',
           'demonstrate', 'demonstrates', 'significant', 'significantly']


def norm_num(s):
    s = s.replace('−', '-').replace(' ', '')
    if re.fullmatch(r'[-+]?\d{1,3}(?:,\d{3})+(?:\.\d+)?[%‰]?', s):
        s = s.replace(',', '')
    return s.rstrip(',')


def collect(rxs, text, norm=lambda s: s.strip()):
    c = collections.Counter()
    for rx in rxs:
        for m in rx.finditer(text):
            c[norm(m.group(0))] += 1
    return c


def numbers(text):
    t = text
    for rx in CODE + [URLS]:
        t = rx.sub(' ', t)
    full = str.maketrans('０１２３４５６７８９．％', '0123456789.%')
    t = t.translate(full)
    c = collections.Counter(norm_num(m.group(0)) for m in NUM.finditer(t))
    c.update('zh:' + m.group(0) for m in ZH_NUM.finditer(t))
    return c


def qualifiers(text):
    c = collections.Counter()
    has_zh = bool(CJK_RE.search(text))
    for q in sorted(QUAL_ZH, key=len, reverse=True):
        if has_zh:
            c['zh:' + q] = len(re.findall(re.escape(q), text))
    low = text.lower()
    for q in QUAL_EN:
        if q == "n't":
            c['en:' + q] = low.count("n't")
        else:
            c['en:' + q] = len(re.findall(r'(?<![a-z])' + re.escape(q) + r'(?![a-z])', low))
    # a longer Chinese qualifier contains shorter ones; keep the raw counts but
    # subtract nested occurrences so that replacing 并非 with 不是 shows as a change
    for longer, shorter in (('并非', '非'), ('尚未', '未'), ('未必', '未')):
        if 'zh:' + shorter in c:
            c['zh:' + shorter] -= c.get('zh:' + longer, 0)
    return +c


def headings(text):
    out = []
    for line in text.split('\n'):
        m = re.match(r'^\s*(#{1,6})\s+(.*\S)\s*$', line)
        if m:
            out.append(f'h{len(m.group(1))} {m.group(2)}')
        m = re.match(r'^\s*\\(part|chapter|section|subsection|subsubsection)\*?\{(.*)\}', line)
        if m:
            out.append(f'{m.group(1)} {m.group(2)}')
    return out


def para_count(text):
    return len([b for b in re.split(r'\n\s*\n', text) if b.strip()])


def sentence_list(text):
    out = []
    for p in paragraphs(text):
        p.text = p.raw
        out.extend(s for _, s in sentences(p))
    return out


def identifiers(text):
    """File names, paths and snake_case names; URLs are checked separately."""
    plain = URLS.sub(' ', text)
    found = collections.Counter()
    spans = []
    for rx in IDENTS:
        for m in rx.finditer(plain):
            if any(a <= m.start() and m.end() <= b for a, b in spans):
                continue
            spans.append((m.start(), m.end()))
            found[m.group(0)] += 1
    return found


def link_target(s):
    """Reduce a Markdown link target '](x)' to x so that converting a link to plain text keeps it."""
    s = s.strip()
    return s[2:-1].strip() if s.startswith('](') and s.endswith(')') else s


def diff_counter(a, b):
    lost = {k: a[k] - b.get(k, 0) for k in a if a[k] > b.get(k, 0)}
    added = {k: b[k] - a.get(k, 0) for k in b if b[k] > a.get(k, 0)}
    return lost, added


def compare(orig, rev, protect=(), allow_structure=False, strict=False, changes=False, word=False):
    report = {'invariants': {}, 'review': {}, 'passed': True}

    def check(name, a, b, hard=True):
        lost, added = diff_counter(a, b)
        ok = not lost and not added
        target = report['invariants'] if hard else report['review']
        target[name] = {'ok': ok, 'lost': lost, 'added': added}
        if hard and not ok:
            report['passed'] = False

    check('numbers', numbers(orig), numbers(rev))
    check('citations', collect(CITES, orig, lambda s: re.sub(r'\s+', '', s)), collect(CITES, rev, lambda s: re.sub(r'\s+', '', s)))
    check('math', collect(MATH, orig), collect(MATH, rev))
    check('latex_refs', collect([REFS], orig), collect([REFS], rev))
    if word:
        # Word-bound text drops code markup; the code text itself must survive.
        spans = collections.Counter(m.group(0).strip('`').strip() for rx in CODE for m in rx.finditer(orig))
        kept = collections.Counter({k: min(v, rev.count(k)) for k, v in spans.items()})
        check('code_text', spans, kept)
    else:
        check('code', collect(CODE, orig), collect(CODE, rev))
    check('urls_and_link_targets', collect([URLS], orig, link_target), collect([URLS], rev, link_target))
    check('identifiers', identifiers(orig), identifiers(rev))
    if protect:
        pa = collections.Counter({t: orig.count(t) for t in protect})
        pb = collections.Counter({t: rev.count(t) for t in protect})
        check('protected_terms', +pa, +pb)
    ha, hb = headings(orig), headings(rev)
    head_ok = ha == hb
    pc = (para_count(orig), para_count(rev))
    structure = {'headings_ok': head_ok, 'headings_original': ha if not head_ok else None,
                 'headings_revised': hb if not head_ok else None, 'paragraphs': {'original': pc[0], 'revised': pc[1]}}
    if allow_structure:
        report['review']['structure'] = structure
    else:
        report['invariants']['structure'] = structure
        if not head_ok or pc[0] != pc[1]:
            report['passed'] = False
    check('claim_strength_words', qualifiers(orig), qualifiers(rev), hard=strict)
    caps_a = set(re.findall(r'\b[A-Z][A-Za-z0-9-]{2,}\b', orig))
    caps_b = set(re.findall(r'\b[A-Z][A-Za-z0-9-]{2,}\b', rev))
    sent_initial = set(re.findall(r'(?:^|[.!?]\s+)([A-Z][a-z]+)\b', rev, re.M))
    new_caps = sorted(caps_b - caps_a - sent_initial)
    report['review']['new_capitalized_terms'] = new_caps
    sa, sb = sentence_list(orig), sentence_list(rev)
    sm = difflib.SequenceMatcher(a=sa, b=sb, autojunk=False)
    changed = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != 'equal':
            changed.append({'op': op, 'original': sa[i1:i2], 'revised': sb[j1:j2]})
    report['review']['sentences'] = {'original': len(sa), 'revised': len(sb),
                                     'unchanged': sum(i2 - i1 for op, i1, i2, _, _ in sm.get_opcodes() if op == 'equal'),
                                     'changed_blocks': len(changed)}
    if changes:
        report['review']['changed_sentences'] = changed
    return report


def print_compare(r, a, b, out):
    w = out.write
    w(f'check_prose {VERSION} compare: {a} -> {b}\n')
    w('Invariants (a change fails the check):\n')
    for name, v in r['invariants'].items():
        if name == 'structure':
            p = v['paragraphs']
            ok = v['headings_ok'] and p['original'] == p['revised']
            w(f'  {"ok  " if ok else "FAIL"} structure: headings {"unchanged" if v["headings_ok"] else "changed"}; paragraphs {p["original"]} -> {p["revised"]}\n')
            if not v['headings_ok']:
                w(f'       original: {v["headings_original"]}\n       revised:  {v["headings_revised"]}\n')
            continue
        w(f'  {"ok  " if v["ok"] else "FAIL"} {name}\n')
        if v['lost']:
            w(f'       lost:  {v["lost"]}\n')
        if v['added']:
            w(f'       added: {v["added"]}\n')
    w('For review (decide whether each difference is an intended, rule-backed edit):\n')
    for name, v in r['review'].items():
        if name == 'claim_strength_words':
            w(f'  claim-strength words: {"unchanged" if v["ok"] else "changed"}\n')
            if v['lost']:
                w(f'       lost:  {v["lost"]}\n')
            if v['added']:
                w(f'       added: {v["added"]}\n')
        elif name == 'new_capitalized_terms':
            w(f'  new capitalized terms: {v if v else "none"}\n')
        elif name == 'sentences':
            w(f'  sentences: {v["original"]} -> {v["revised"]}, unchanged {v["unchanged"]}, changed blocks {v["changed_blocks"]}\n')
        elif name == 'changed_sentences':
            for blk in v:
                w(f'  - {blk["op"]}\n')
                for s in blk['original']:
                    w(f'      < {s}\n')
                for s in blk['revised']:
                    w(f'      > {s}\n')
        elif name == 'structure':
            w(f'  structure (allowed to change): {v}\n')
    w(f'\nResult: {"PASS" if r["passed"] else "FAIL"}\n')


# ---------------------------------------------------------------- CLI

def main(argv=None):
    configure_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--version', action='version', version=VERSION)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('audit', help='list candidate pattern matches')
    a.add_argument('file')
    a.add_argument('--mode', choices=['md', 'plain', 'word'], default='md',
                   help='word also reports Markdown residue for text bound for Word')
    a.add_argument('--max-zh-chars', type=int, default=90)
    a.add_argument('--max-en-words', type=int, default=35)
    a.add_argument('--json', action='store_true')
    a.add_argument('--output')
    c = sub.add_parser('compare', help='verify that a revision kept its invariants')
    c.add_argument('original')
    c.add_argument('revised')
    c.add_argument('--protect', help='UTF-8 file with one protected term per line')
    c.add_argument('--allow-structure', action='store_true', help='report heading and paragraph changes without failing')
    c.add_argument('--strict', action='store_true', help='also fail when claim-strength words change')
    c.add_argument('--changes', action='store_true', help='list every changed sentence')
    c.add_argument('--word', action='store_true',
                   help='target is Word or a form: code markup may go, code text must stay; implies --allow-structure')
    c.add_argument('--json', action='store_true')
    c.add_argument('--output')
    args = ap.parse_args(argv)
    out = open(args.output, 'w', encoding='utf-8', newline='\n') if args.output else sys.stdout
    try:
        if args.cmd == 'audit':
            au = Audit(read_text(args.file), args.mode, args.max_zh_chars, args.max_en_words).run()
            if args.json:
                json.dump({'version': VERSION, 'file': args.file, 'rates': au.rates(), 'alerts': au.alerts(),
                           'clusters': au.clusters(), 'hits': au.hits}, out, ensure_ascii=False, indent=1)
                out.write('\n')
            else:
                print_audit(au, args.file, out)
            return 0
        protect = []
        if args.protect:
            protect = [l.strip() for l in read_text(args.protect).split('\n') if l.strip()]
        r = compare(read_text(args.original), read_text(args.revised), protect,
                    args.allow_structure or args.word, args.strict, args.changes, args.word)
        if args.json:
            json.dump(r, out, ensure_ascii=False, indent=1)
            out.write('\n')
        else:
            print_compare(r, args.original, args.revised, out)
        return 0 if r['passed'] else 1
    finally:
        if args.output:
            out.close()


if __name__ == '__main__':
    raise SystemExit(main())
