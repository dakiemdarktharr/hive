"""Shared structural format, not a reasoning or semantic verification method.

All legal sentence subsets (one to three) are derived from public document IDs.
No label, gold rationale, retrieval correctness or quality flag enters the schema.
"""
from copy import deepcopy
from itertools import combinations
import math
import json

from .scifact import validate_predictions


CONTRACT = 'per_document_compact_v3'
NATIVE_CONTRACT = 'per_document_predictions_v2_constrained'
DECODER = 'lm-format-enforcer==0.11.3'
MAX_ENUM_VALUES = 250000


def native_schema(documents):
    """Constrain original full-label JSON, preserving its prompt and answer space.

    Exact document multiplicity, N/empty consistency, duplicate sentences and
    the three-rationale limit remain post-validation duties. LMFE 0.11.3 rejects
    the third rationale token when maxItems=3 is used for this nested array.
    The decoder never supplies semantic evidence.
    """
    if not documents:
        raise ValueError('native contract requires public documents')
    branches = []
    seen = set()
    for doc in documents:
        key = str(doc['doc_id'])
        ids = [s['id'] for s in doc['sentences']]
        if not key.isdecimal() or key in seen:
            raise ValueError('unique numeric public document IDs required')
        if not ids or any(type(i) is not int for i in ids) or ids != list(range(len(ids))):
            raise ValueError('contiguous zero-based public sentence IDs required')
        seen.add(key)
        branches.append({'type': 'object', 'required': ['doc_id', 'label', 'sentences'],
                         'additionalProperties': False,
                         'properties': {'doc_id': {'enum': [key]},
                                        'label': {'enum': ['SUPPORT', 'CONTRADICT', 'NOT_ENOUGH_INFO']},
                                        'sentences': {'type': 'array',
                                                      'items': {'type': 'integer', 'enum': ids}}}})
    return {'type': 'object', 'required': ['predictions'], 'additionalProperties': False,
            'properties': {'predictions': {'type': 'array', 'minItems': len(documents),
                                            'maxItems': len(documents), 'items': {'anyOf': branches}}}}


def compact_schema(documents):
    if not documents:
        raise ValueError('compact contract requires public documents')
    properties = {}
    total = 0
    for doc in documents:
        key = str(doc['doc_id'])
        if not key.isdecimal() or key in properties:
            raise ValueError('unique numeric public document IDs required')
        ids = [s['id'] for s in doc['sentences']]
        if not ids or any(type(i) is not int for i in ids) or ids != list(range(len(ids))):
            raise ValueError('contiguous zero-based public sentence IDs required by native SciFact')
        count = 1 + 2 * sum(math.comb(len(ids), n) for n in range(1, min(3, len(ids)) + 1))
        total += count
        if total > MAX_ENUM_VALUES:
            raise ValueError('public structural schema size limit exceeded; retain failed episode')
        values = ['N']
        for n in range(1, min(3, len(ids)) + 1):
            for subset in combinations(sorted(ids), n):
                suffix = ','.join(map(str, subset))
                values.extend(('S:' + suffix, 'C:' + suffix))
        properties[key] = {'type': 'string', 'enum': values}
    return {'type': 'object', 'required': list(properties), 'additionalProperties': False,
            'properties': properties}


def decode_compact(obj, documents):
    schema = compact_schema(documents)
    if not isinstance(obj, dict) or set(obj) != set(schema['properties']):
        raise ValueError('exactly one compact value per supplied document required')
    predictions = []
    for doc_id, prop in schema['properties'].items():
        value = obj[doc_id]
        if not isinstance(value, str) or value not in prop['enum']:
            raise ValueError('invalid compact label or sentence references')
        if value == 'N':
            label, sentences = 'NOT_ENOUGH_INFO', []
        else:
            label = 'SUPPORT' if value.startswith('S:') else 'CONTRADICT'
            sentences = list(map(int, value[2:].split(',')))
        predictions.append({'doc_id': doc_id, 'label': label, 'sentences': sentences})
    return validate_predictions({'predictions': predictions}, documents)


def encode_compact(prediction, documents):
    result = {}
    for doc in documents:
        doc_id = str(doc['doc_id'])
        item = prediction.get(doc_id)
        result[doc_id] = ('N' if item is None else
                         ('S:' if item['label'] == 'SUPPORT' else 'C:') +
                         ','.join(map(str, sorted(item['sentences']))))
    if decode_compact(result, documents) != prediction:
        # Sentence order is immaterial in the native evaluator.
        normalized = {k: {**v, 'sentences': sorted(v['sentences'])} for k, v in prediction.items()}
        if decode_compact(result, documents) != normalized:
            raise ValueError('prediction cannot be encoded under the public compact contract')
    return result


def decode_compact_text(raw, documents):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate compact document key')
            result[key] = value
        return result
    return decode_compact(json.loads(raw, object_pairs_hook=unique), documents)


class SchemaModel:
    """Per-request schema binding; shared model reservation is unchanged."""
    def __init__(self, model, schema):
        self.model = model
        self.schema = deepcopy(schema)

    def reservation(self, prompt):
        return self.model.reservation(prompt)

    def generate(self, prompt, seed):
        return self.model.generate(prompt, seed, json_schema=deepcopy(self.schema))
