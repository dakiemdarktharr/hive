"""Fixed lexical retrieval diagnostic for MuSiQue paragraph holders.

The ranker sees public paragraphs only. It is not an LLM or a workflow score.
"""

from collections import Counter
import math
import re

from .musique_data import peer_view


_TOKEN = re.compile(r"[a-z0-9]+")


def tokens(text):
    return _TOKEN.findall(text.lower())


def paragraph_scores(question, paragraphs):
    """Case-local BM25, one global IDF table shared by all arms."""
    query = set(tokens(question))
    documents = [Counter(tokens(p['title'] + ' ' + p['text'])) for p in paragraphs]
    n = len(documents)
    average = sum(sum(doc.values()) for doc in documents) / max(n, 1)
    frequency = Counter(token for doc in documents for token in doc)
    scores = {}
    for paragraph, doc in zip(paragraphs, documents):
        length = sum(doc.values())
        score = 0.0
        for token in query:
            if not doc[token]:
                continue
            idf = math.log1p((n - frequency[token] + 0.5) /
                             (frequency[token] + 0.5))
            normalizer = doc[token] + 1.2 * (0.25 + 0.75 * length / max(average, 1))
            score += idf * doc[token] * 2.2 / normalizer
        scores[paragraph['idx']] = score
    return scores


def ranked_indices(paragraphs, scores):
    return [p['idx'] for p in sorted(paragraphs,
                                    key=lambda p: (-scores[p['idx']], p['idx']))]


def initial_peer_top1(public):
    paragraphs = public['paragraphs']
    scores = paragraph_scores(public['question'], paragraphs)
    holders = sorted({p['holder'] for p in paragraphs})
    return [ranked_indices([p for p in paragraphs if p['holder'] == owner], scores)[0]
            for owner in holders]


def initial_peer_prompt_view(public, peer_id):
    """Question plus at most one initially surfaced local paragraph."""
    local = peer_view(public, peer_id)
    paragraphs = local['paragraphs']
    if paragraphs:
        scores = paragraph_scores(public['question'], public['paragraphs'])
        best_idx = ranked_indices(paragraphs, scores)[0]
        local['paragraphs'] = [p for p in paragraphs if p['idx'] == best_idx]
    return local
