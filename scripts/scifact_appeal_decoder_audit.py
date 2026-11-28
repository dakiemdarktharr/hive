"""Hosted tokenizer/LMFE fixture check for appeal schemas; no model weights."""
import argparse
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import time

from hiveflow.common import atomic_json, digest, require_colab
from hiveflow.scifact_appeal import (appeal_schema, response_schema, repeat_schema,
                                     validate_appeal, validate_response, validate_repeat)


def main():
    require_colab()
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    parser.add_argument('--readiness', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    ready = json.loads(Path(args.readiness).read_text(encoding='utf-8'))
    if ready.get('source') != source or ready.get('status') != 'passed':
        raise RuntimeError('same-source hosted contracts required')
    if version('lm-format-enforcer') != '0.11.3' or version('transformers') != '4.57.3':
        raise RuntimeError('pinned decoder and transformers required')
    from lmformatenforcer import JsonSchemaParser
    from lmformatenforcer.integrations.transformers import (build_token_enforcer_tokenizer_data,
                                                            build_transformers_prefix_allowed_tokens_fn)
    from transformers import AutoTokenizer
    import torch
    model = json.loads((root / 'configs/scifact-appeal-replay.json').read_text())['model']
    before = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(model['id'], revision=model['revision'], trust_remote_code=False)
    tokenizer_data = build_token_enforcer_tokenizer_data(tokenizer)
    setup_seconds = time.perf_counter() - before
    prompt = tokenizer.apply_chat_template([{'role': 'user', 'content': 'Public JSON schema check.'}],
                                           tokenize=True, add_generation_prompt=True)
    target, allowed = '38587347', [0, 5, 24]
    fixtures = [
        ('appeal', json.dumps({'doc_id': target, 'sentence_ids': [5, 24],
          'claim_facet': 'survival increases', 'contradiction_explanation': 'The source reports no increase',
          'plausible_veto_reason': 'The cohort may be narrower'}, separators=(',', ':')),
         appeal_schema(target, allowed), lambda raw: validate_appeal(raw, target, allowed)),
        ('response_K', json.dumps({'doc_id': target, 'decision': 'K', 'sentence_ids': [5],
          'reason_code': 'explicit_refutation', 'explanation': 'The source states no increase'},
          separators=(',', ':')),
         response_schema(target, allowed), lambda raw: validate_response(raw, target, allowed)),
        ('response_U', json.dumps({'doc_id': target, 'decision': 'U', 'sentence_ids': [],
          'reason_code': 'uncertain', 'explanation': 'Scope remains unresolved'}, separators=(',', ':')),
         response_schema(target, allowed), lambda raw: validate_response(raw, target, allowed)),
        ('repeat', json.dumps({target: 'K'}, separators=(',', ':')),
         repeat_schema(target), lambda raw: validate_repeat(raw, target)),
    ]
    results = []
    for name, text, schema, validator in fixtures:
        validator(text)
        fn = build_transformers_prefix_allowed_tokens_fn(tokenizer_data, JsonSchemaParser(schema))
        expected = tokenizer.encode(text, add_special_tokens=False)
        if tokenizer.decode(expected) != text:
            raise RuntimeError('tokenizer changed legal fixture')
        emitted = []
        for index, token in enumerate(expected):
            allowed_tokens = fn(0, torch.tensor(prompt + emitted))
            if token not in allowed_tokens:
                raise RuntimeError(f'legal {name} token forbidden at {index}: {tokenizer.decode([token])!r}; '
                                   f'accepted_prefix={tokenizer.decode(emitted)[-100:]!r}')
            emitted.append(token)
        if tokenizer.eos_token_id not in fn(0, torch.tensor(prompt + emitted)):
            raise RuntimeError(f'cannot terminate legal {name} output')
        results.append({'name': name, 'schema_sha256': digest(schema), 'text_sha256': digest(text),
                        'tokens_checked': len(expected), 'eos_allowed': True})
    out = Path(args.out)
    if out.exists():
        raise FileExistsError('new decoder audit output required')
    atomic_json(out, {'source': source, 'status': 'passed', 'model': model['id'],
                      'revision': model['revision'], 'decoder': model['json_decoder'],
                      'setup_seconds': setup_seconds, 'fixtures': results,
                      'weights_loaded': False, 'inference': False})
    print(json.dumps({'source': source, 'fixtures': len(results), 'status': 'passed'}))


if __name__ == '__main__':
    main()
