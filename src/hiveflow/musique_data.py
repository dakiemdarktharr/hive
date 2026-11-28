"""Gold-blind MuSiQue-Full projection with equal-rank paragraph holders."""

import hashlib

from .common import digest


def hop_kind(group_id):
    if not isinstance(group_id, str):
        raise ValueError('MuSiQue group id must be a string')
    prefix = group_id.split('__', 1)[0]
    if prefix.startswith('2hop'):
        return '2hop'
    if prefix.startswith('3hop'):
        return '3hop'
    if prefix.startswith('4hop'):
        return '4hop'
    raise ValueError('unexpected MuSiQue hop id: ' + group_id)


def holder(group_id, paragraph_idx, peer_count):
    if not isinstance(paragraph_idx, int) or isinstance(paragraph_idx, bool) or paragraph_idx < 0:
        raise ValueError('invalid paragraph index')
    if not isinstance(peer_count, int) or peer_count < 2:
        raise ValueError('invalid peer count')
    key = f'hiveflow-musique-owner-v0|{group_id}|{paragraph_idx}'.encode('utf-8')
    return int.from_bytes(hashlib.sha256(key).digest()[:4], 'big') % peer_count


def select_groups(group_hops, per_hop, salt):
    if not salt or set(per_hop) != {'2hop', '3hop', '4hop'}:
        raise ValueError('unexpected selection configuration')
    chosen = []
    for kind in ('2hop', '3hop', '4hop'):
        count = per_hop[kind]
        if not isinstance(count, int) or count < 1:
            raise ValueError('each hop stratum needs a positive group count')
        candidates = [group_id for group_id, label in group_hops.items() if label == kind]
        if len(candidates) < count:
            raise ValueError('insufficient groups for ' + kind)
        ranked = sorted(candidates, key=lambda group_id: (digest([salt, group_id]), group_id))
        chosen.extend(ranked[:count])
    return chosen


def partition_row(raw, peer_count):
    group_id, question = raw.get('id'), raw.get('question')
    if not isinstance(group_id, str) or not group_id or not isinstance(question, str) or not question:
        raise ValueError('missing MuSiQue identity or question')
    hop_kind(group_id)
    paragraphs = raw.get('paragraphs')
    if not isinstance(paragraphs, list) or not paragraphs:
        raise ValueError('missing paragraphs')
    if not isinstance(raw.get('answerable'), bool):
        raise ValueError('answerable must be bool')
    if not isinstance(raw.get('answer'), str) or not isinstance(raw.get('answer_aliases'), list):
        raise ValueError('missing answer fields')
    if not isinstance(raw.get('question_decomposition'), list):
        raise ValueError('missing decomposition')
    indices = [p.get('idx') for p in paragraphs]
    if len(set(indices)) != len(indices):
        raise ValueError('duplicate paragraph index')
    visible = []
    for paragraph in paragraphs:
        idx, title, text = (paragraph.get(k) for k in ('idx', 'title', 'paragraph_text'))
        if (not isinstance(idx, int) or isinstance(idx, bool) or idx < 0 or
                not isinstance(title, str) or not title or
                not isinstance(text, str) or not text or
                not isinstance(paragraph.get('is_supporting'), bool)):
            raise ValueError('invalid paragraph')
        visible.append({'idx': idx, 'title': title, 'text': text,
                        'holder': f'peer-{holder(group_id, idx, peer_count)}',
                        'root': hashlib.sha256(text.encode('utf-8')).hexdigest()})
    source_fingerprint = [(p['idx'], p['root']) for p in visible]
    case_id = digest(['hiveflow-musique-case-v0', group_id, question,
                      source_fingerprint])[:24]
    public = {'case_id': case_id, 'question': question,
              'peer_count': peer_count, 'paragraphs': visible}
    gold = {'case_id': case_id, 'group_id': group_id,
            'hop_kind': hop_kind(group_id),
            'answerable': raw['answerable'], 'answer': raw['answer'],
            'answer_aliases': raw['answer_aliases'],
            'support_idxs': [p['idx'] for p in paragraphs if p['is_supporting']],
            'question_decomposition': raw['question_decomposition']}
    return public, gold


def peer_view(public, peer_id):
    """Only this holder's source bytes enter one peer's model context."""
    if not isinstance(peer_id, int) or isinstance(peer_id, bool) or not 0 <= peer_id < public['peer_count']:
        raise ValueError('invalid peer id')
    own = f'peer-{peer_id}'
    allowed = {'case_id', 'question', 'peer_count', 'paragraphs'}
    if set(public) != allowed:
        raise ValueError('unexpected public policy fields')
    return {'case_id': public['case_id'], 'question': public['question'],
            'peer_id': own,
            'paragraphs': [p for p in public['paragraphs'] if p['holder'] == own]}
