"""Gold-blind projection and topic-group split for public ContraQA v1.0."""

import hashlib

from .common import digest


def split_topics(rows, development_topics, salt):
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError('rows must be a nonempty sequence')
    topics = {row['topic_id'] for row in rows}
    if not isinstance(development_topics, int) or not 0 < development_topics < len(topics) or not salt:
        raise ValueError('invalid grouped split')
    if any(not isinstance(topic, str) or not topic for topic in topics):
        raise ValueError('invalid topic id')
    rank = sorted(topics, key=lambda topic: (digest([salt, topic]), topic))
    dev = set(rank[:development_topics])
    result = {'development': [], 'confirmation': []}
    for index, row in enumerate(rows):
        result['development' if row['topic_id'] in dev else 'confirmation'].append(index)
    return result


def partition_row(raw, peer_count):
    if not isinstance(raw, dict) or not isinstance(peer_count, int) or peer_count < 2:
        raise ValueError('invalid row or peer count')
    case_id, topic_id, question = (raw.get(key) for key in ('question_id', 'topic_id', 'question'))
    if not all(isinstance(value, str) and value.strip() for value in (case_id, topic_id, question)):
        raise ValueError('missing row identity or question')
    paragraphs = raw.get('paragraphs')
    if not isinstance(paragraphs, list) or not paragraphs or not all(
            isinstance(value, str) and value.strip() for value in paragraphs):
        raise ValueError('invalid paragraphs')
    if not isinstance(raw.get('answers'), list) or not isinstance(raw.get('conflicting_answer_pairs'), list):
        raise ValueError('missing scorer answers or conflicts')
    if not isinstance(raw.get('evidences'), list):
        raise ValueError('missing scorer evidence')
    order = sorted(range(len(paragraphs)), key=lambda j: (digest(['contraqa-holder-v1', case_id, j]), j))
    holders = {j: position % peer_count for position, j in enumerate(order)}
    visible = [{'paragraph_id': j, 'holder': f'peer-{holders[j]}',
                'root': hashlib.sha256(text.encode('utf-8')).hexdigest(), 'text': text}
               for j, text in enumerate(paragraphs)]
    public = {'case_id': case_id, 'question': question, 'peer_count': peer_count,
              'paragraphs': visible}
    gold = {'case_id': case_id, 'topic_id': topic_id,
            'answers': raw['answers'], 'conflicting_answer_pairs': raw['conflicting_answer_pairs'],
            'evidences': raw['evidences'], 'answer_type': raw.get('answer_type'),
            'question_type': raw.get('question_type')}
    return public, gold
