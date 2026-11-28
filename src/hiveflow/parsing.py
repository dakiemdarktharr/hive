import json


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate action key: ' + key)
        result[key] = value
    return result


def action_object(text):
    """Accept one object, optionally enclosed in one complete JSON code fence.

    Never salvage truncated JSON or select a convenient object out of a longer answer.
    Raw model output is retained by the ledger regardless of normalization.
    """
    source = text.strip()
    if source.startswith('```json\n') and source.endswith('\n```'):
        source = source[8:-4].strip()
    elif source.startswith('```\n') and source.endswith('\n```'):
        source = source[4:-4].strip()
    try:
        obj = json.loads(source, object_pairs_hook=_unique_keys)
        if not isinstance(obj, dict):
            raise ValueError()
        return obj
    except (ValueError, TypeError):
        return {"op": "invalid", "raw": text}
