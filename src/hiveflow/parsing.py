import json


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
        obj = json.loads(source)
        if not isinstance(obj, dict):
            raise ValueError()
        return obj
    except (ValueError, TypeError):
        return {"op": "invalid", "raw": text}
