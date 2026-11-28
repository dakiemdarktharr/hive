"""Shared, label-free evidence windows for bounded ConfRAG comparisons.

This is retrieval infrastructure shared by every arm. A window's offsets refer
to the original website content; ranking never reads answer annotations.
"""

from collections import Counter
import math
import re


_STOP = frozenset('a an and are as at be been by can did do does for from had has have '
                  'how in into is it of on or that the their there these this to was '
                  'were what when where which who why will with would'.split())


def _prose(text):
    """Text used only for ranking; returned windows always retain original bytes."""
    text = re.sub(r'!?\[([^\]]*)\]\([^\n)]*\)', r'\1', text)
    text = re.sub(r'https?://\S+', ' ', text)
    return text


def _body_fraction(text):
    lines = _prose(text).splitlines()
    useful = sum(len(line) for line in lines if len(_terms(line)) >= 7 and
                 not line.lstrip().startswith(('* ', '- ', '# ', '|', '[')))
    return min(1.0, useful/max(1, len(text)))


def _terms(text):
    return [term for term in re.findall(r'[a-z0-9]+', text.casefold())
            if len(term) > 1 and term not in _STOP]


def _chunks(text, width, overlap):
    start, ordinal = 0, 0
    while start < len(text):
        end = min(start + width, len(text))
        yield ordinal, start, end, text[start:end]
        if end == len(text):
            break
        start, ordinal = end - overlap, ordinal + 1


def bounded_windows(case, *, width=720, overlap=80, per_site=2, ranking='bm25'):
    """Rank fixed original-source chunks and return at most two per website.

    All source positions are decided from public question/source bytes only.
    Adjacent, overlapping chunks are not both selected for one source.
    """
    if not (160 <= width <= 1600 and 0 <= overlap < width//2 and
            1 <= per_site <= 4 and ranking in ('bm25', 'prose')):
        raise ValueError('invalid retrieval bounds')
    if not isinstance(case.get('question'), str) or not isinstance(case.get('websites'), list):
        raise ValueError('invalid public ConfRAG case')
    question = set(_terms(case['question']))
    if not question:
        question = set(re.findall(r'[a-z0-9]+', case['question'].casefold()))
    output = []
    indexes = set()
    for site in case['websites']:
        idx, text = site['index'], site['content']
        if type(idx) is not int or idx in indexes or not isinstance(text, str) or not text:
            raise ValueError('invalid website')
        indexes.add(idx)
        candidates = []
        for ordinal, start, end, quote in _chunks(text, width, overlap):
            terms = _terms(_prose(quote) if ranking == 'prose' else quote)
            candidates.append((ordinal, start, end, quote, Counter(terms)))
        n = len(candidates)
        df = Counter(term for _, _, _, _, counts in candidates for term in counts)
        ranked = []
        for ordinal, start, end, quote, counts in candidates:
            length = max(1, sum(counts.values()))
            score = sum(math.log1p((n - df[term] + .5)/(df[term] + .5)) *
                        counts[term] * 2.2/(counts[term] + 1.2*(.25+.75*length/100))
                        for term in question if term in counts)
            if ranking == 'prose':
                score *= .15 + .85*_body_fraction(quote)
            ranked.append((-score, ordinal, start, end, quote))
        ranked.sort()
        chosen = []
        for neg_score, ordinal, start, end, quote in ranked:
            if any(start < old_end and old_start < end for old_start, old_end in chosen):
                continue
            chosen.append((start, end))
            output.append({'index': idx, 'span_id': f'{idx}@{ordinal:04d}',
                           'start': start, 'end': end, 'text': quote,
                           'retrieval_score': -neg_score})
            if len(chosen) == per_site:
                break
    return output


def validate_windows(case, windows):
    sources = {site['index']: site['content'] for site in case['websites']}
    seen = set()
    for window in windows:
        key = (window['index'], window['span_id'])
        if key in seen or window['index'] not in sources:
            raise ValueError('duplicate or unavailable window')
        seen.add(key)
        if sources[window['index']][window['start']:window['end']] != window['text']:
            raise ValueError('window bytes differ from original source')
    return True
