"""Gold-blind RAMDocs partitioning for a Colab-only development study.

The dataset's document annotations and answer fields are scoring-only. This
module does not infer or validate truth from a source text or its digest.
"""

import hashlib

from .common import digest


def split_indices(row_count, development_rows, salt):
    if not isinstance(row_count, int) or not isinstance(development_rows, int):
        raise ValueError('split sizes must be integers')
    if row_count < 2 or not 0 < development_rows < row_count or not salt:
        raise ValueError('invalid split sizes or salt')
    ranked = sorted(range(row_count), key=lambda i: (digest([salt, i]), i))
    return {'development': sorted(ranked[:development_rows]),
            'confirmation': sorted(ranked[development_rows:])}


def partition_row(raw, row_index, peer_count):
    """Return policy-visible case and separately sealed scorer fields."""
    if not isinstance(raw, dict) or not isinstance(row_index, int) or row_index < 0:
        raise ValueError('invalid row')
    question = raw.get('question')
    documents = raw.get('documents')
    if not isinstance(question, str) or not question.strip():
        raise ValueError('missing question')
    if not isinstance(documents, list) or not documents or not isinstance(peer_count, int) or peer_count < 2:
        raise ValueError('invalid documents or peer count')
    for field in ('gold_answers', 'wrong_answers', 'disambig_entity'):
        if not isinstance(raw.get(field), list):
            raise ValueError('missing scorer field '+field)
    case_id = f'ramdocs-{row_index:04d}'
    order = sorted(range(len(documents)), key=lambda j: (digest(['ramdocs-holder-v1', case_id, j]), j))
    holders = {j: position % peer_count for position, j in enumerate(order)}
    visible, annotations = [], []
    for j, doc in enumerate(documents):
        if not isinstance(doc, dict) or not isinstance(doc.get('text'), str) or not doc['text'].strip():
            raise ValueError('invalid document text')
        if doc.get('type') not in ('correct', 'misinfo', 'noise') or not isinstance(doc.get('answer'), str):
            raise ValueError('missing document scorer annotation')
        doc_id = f'd{j:02d}'
        root = hashlib.sha256(doc['text'].encode('utf-8')).hexdigest()
        visible.append({'doc_id': doc_id, 'holder': f'peer-{holders[j]}',
                        'root': root, 'text': doc['text']})
        annotations.append({'doc_id': doc_id, 'type': doc['type'], 'answer': doc['answer']})
    public = {'case_id': case_id, 'question': question, 'peer_count': peer_count,
              'documents': visible}
    gold = {'case_id': case_id, 'gold_answers': raw['gold_answers'],
            'wrong_answers': raw['wrong_answers'],
            'disambig_entity': raw['disambig_entity'],
            'document_annotations': annotations}
    return public, gold
