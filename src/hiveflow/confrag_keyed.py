"""Shared five-source output contract for the next ConfRAG development version.

Every arm can use this contract. Structural coverage is guaranteed by fixed
source keys; semantic grouping still depends on the model and is scored.
"""


def keyed_schema(case):
    ids = [site['index'] for site in case['websites']]
    if len(ids) != 5 or len(set(ids)) != 5 or any(type(i) is not int for i in ids):
        raise ValueError('exactly five distinct integer source IDs required')
    keys = ['source_'+str(i) for i in ids]
    value = {'type': 'object', 'additionalProperties': False,
             'required': ['group', 'answer', 'reason'],
             'properties': {
                 'group': {'type': 'integer', 'enum': list(range(1, 6))},
                 'answer': {'type': 'string', 'maxLength': 160},
                 'reason': {'type': 'string', 'maxLength': 180}}}
    return {'type': 'object', 'additionalProperties': False,
            'required': ['sources'], 'properties': {
                'sources': {'type': 'object', 'additionalProperties': False,
                            'required': keys,
                            'properties': {key: value for key in keys}}}}


def materialize_keyed(raw, case):
    """Make a complete partition from validated source-keyed model output."""
    ids = [site['index'] for site in case['websites']]
    expected = {'source_'+str(i) for i in ids}
    if not isinstance(raw, dict) or set(raw) != {'sources'} or \
            not isinstance(raw['sources'], dict) or set(raw['sources']) != expected:
        raise ValueError('source-keyed output must cover all five sources')
    groups = {}
    for idx in ids:
        entry = raw['sources']['source_'+str(idx)]
        if not isinstance(entry, dict) or set(entry) != {'group', 'answer', 'reason'} or \
                type(entry['group']) is not int or entry['group'] not in range(1, 6) or \
                not isinstance(entry['answer'], str) or not isinstance(entry['reason'], str):
            raise ValueError('invalid source assignment')
        groups.setdefault(entry['group'], []).append((idx, entry))
    answers = []
    for _, members in sorted(groups.items()):
        answer = next((item['answer'].strip() for _, item in members
                       if item['answer'].strip()), 'Unknown')
        reason = next((item['reason'].strip() for _, item in members
                       if item['reason'].strip()), '')
        answers.append({'index': [idx for idx, _ in members],
                        'answer': answer, 'reason': [reason] if reason else []})
    return {'answers': answers}
