"""Hosted CPU check of real pinned tokenizer/LMFE integration; no weights/inference."""
import argparse
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import time

from hiveflow.common import atomic_json, digest, require_colab
from hiveflow.scifact_format import DECODER, compact_schema, decode_compact_text, native_schema
from hiveflow.scifact import validate_predictions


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
    config = json.loads((root/'configs/scifact-compact-panel.json').read_text(encoding='utf-8'))
    model = config['model']
    started = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(model['id'], revision=model['revision'], trust_remote_code=False)
    data = build_token_enforcer_tokenizer_data(tokenizer)
    setup = time.perf_counter() - started
    documents = [{'doc_id': '11', 'sentences': [{'id': 0}, {'id': 1}, {'id': 2}]},
                 {'doc_id': '15', 'sentences': [{'id': 0}]}]
    schema = compact_schema(documents)
    prompt = tokenizer.apply_chat_template([{'role': 'user', 'content': 'Public structural test. JSON:'}],
                                           tokenize=True, add_generation_prompt=True)
    rows = []
    fixtures=[('compact',text,schema) for text in
              ('{"11":"S:0,2","15":"N"}', '{"15":"C:0","11":"N"}',
               '{ "11": "N", "15": "S:0" }')]
    native=native_schema(documents)
    fixtures += [('native',text,native) for text in (
        '{"predictions":[{"doc_id":"11","label":"SUPPORT","sentences":[0,2]},{"doc_id":"15","label":"NOT_ENOUGH_INFO","sentences":[]}]}',
        '{"predictions":[{"label":"CONTRADICT","sentences":[0],"doc_id":"15"},{"sentences":[],"doc_id":"11","label":"NOT_ENOUGH_INFO"}]}',
        '{"predictions":[{"doc_id":"11","sentences":[2,0,1],"label":"SUPPORT"},{"doc_id":"15","sentences":[0],"label":"CONTRADICT"}]}')]
    three_documents = documents + [{'doc_id': '25', 'sentences': [{'id': i} for i in range(25)]}]
    fixtures.append(('native_three_docs',
                     '{"predictions":[{"doc_id":"11","label":"SUPPORT","sentences":[2,0,1]},'
                     '{"doc_id":"15","label":"NOT_ENOUGH_INFO","sentences":[]},'
                     '{"doc_id":"25","label":"CONTRADICT","sentences":[24,0,13]}]}',
                     native_schema(three_documents)))
    for fixture_index,(contract,text,fixture_schema) in enumerate(fixtures):
        fixture_documents = three_documents if contract == 'native_three_docs' else documents
        if contract=='compact':decode_compact_text(text, documents)
        else:validate_predictions(json.loads(text),fixture_documents)
        fn = build_transformers_prefix_allowed_tokens_fn(data, JsonSchemaParser(fixture_schema))
        generated = []
        expected = tokenizer.encode(text, add_special_tokens=False)
        if tokenizer.decode(expected) != text:
            raise RuntimeError('tokenizer roundtrip changed fixture')
        for token_index, token in enumerate(expected):
            allowed = fn(0, torch.tensor(prompt + generated))
            if token not in allowed:
                raise RuntimeError('real tokenizer prefix forbids a legal output token: '
                                   f'fixture={fixture_index}:{contract}, token_index={token_index}, '
                                   f'token_id={token}, token_text={tokenizer.decode([token])!r}, '
                                   f'accepted_prefix={tokenizer.decode(generated)[-100:]!r}')
            generated.append(token)
        allowed = fn(0, torch.tensor(prompt + generated))
        if tokenizer.eos_token_id not in allowed:
            raise RuntimeError('decoder cannot terminate a complete output')
        rows.append({'contract':contract,'schema_sha256':digest(fixture_schema),
                     'text_sha256': digest(text), 'tokens_checked': len(expected), 'eos_allowed': True})
    out = Path(args.out)
    if out.exists():
        raise FileExistsError('new decoder audit output required')
    atomic_json(out, {'source': source, 'status': 'passed', 'decoder': DECODER,
                     'tokenizer_model': model['id'], 'tokenizer_revision': model['revision'],
                     'schema_sha256': digest(schema), 'setup_seconds': setup, 'fixtures': rows,
                     'weights_loaded': False, 'inference': False, 'semantic_correctness_guarantee': False})
    print(json.dumps({'source': source, 'fixtures': len(rows), 'status': 'passed',
                      'setup_seconds': setup, 'weights_loaded': False}))


if __name__ == '__main__':
    main()
