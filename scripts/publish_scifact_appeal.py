"""Publish a content-free numerical projection of a completed hosted appeal replay.

This reads already scored Colab output. It never calls a model or scorer. Full
SciFact text, free-form appeals, responses and prompts stay in the private tar.
"""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _json(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def _error(value):
    if value is None:
        return None
    if not isinstance(value, dict) or not isinstance(value.get('type'), str):
        raise ValueError('unexpected private error format')
    message = str(value.get('message', ''))
    return {'type': value['type'], 'message_sha256': hashlib.sha256(message.encode()).hexdigest(),
            'message_bytes': len(message.encode())}


def _private_call(value):
    if _digest(value['prompt']) != value['prompt_sha256']:
        raise ValueError('private prompt hash mismatch')
    keep = {key: value[key] for key in ('label', 'seed', 'input_tokens', 'output_tokens',
            'seconds', 'cpu_seconds', 'peak_vram_bytes', 'decoding', 'started_utc',
            'finished_utc', 'prompt_sha256')}
    keep['prompt_bytes'] = len(value['prompt'].encode())
    keep['text_sha256'] = hashlib.sha256(value['text'].encode()).hexdigest()
    keep['text_bytes'] = len(value['text'].encode())
    return keep


def _private_attempt(value):
    if _digest(value['prompt']) != value['prompt_sha256']:
        raise ValueError('private attempt prompt hash mismatch')
    keep = {key: value[key] for key in ('label', 'seed', 'input_tokens', 'output_tokens',
            'status', 'started_utc', 'finished_utc', 'prompt_sha256')}
    keep['prompt_bytes'] = len(value['prompt'].encode())
    return keep


def _projection(row):
    fields = ('run_id', 'freeze_hash', 'claim_id', 'base_method', 'arm', 'seed',
              'target_doc_id', 'appeal_actor', 'reviewer', 'repeat_votes',
              'prediction', 'prediction_any', 'secondary_scoring_prediction', 'initial_prediction',
              'initial_proposal', 'initial_ledger', 'extra_ledger',
              'wall_seconds', 'scope', 'score', 'score_any',
              'target_correct_offline')
    keep = {key: row[key] for key in fields if key in row}
    required = set(fields) - {'score_any', 'secondary_scoring_prediction'}
    if not required <= set(keep):
        raise ValueError('missing scored row fields')
    keep['extra_calls'] = [_private_call(item) for item in row['extra_calls']]
    keep['extra_attempts'] = [_private_attempt(item) for item in row['extra_attempts']]
    keep['retrieved'] = [{key: item[key] for key in ('doc_id', 'score')}
                         for item in row['retrieved']]
    keep['error'] = _error(row['error'])
    keep['initial_error'] = _error(row['initial_error'])
    appeal = row.get('appeal')
    keep['appeal'] = None if appeal is None else {
        'doc_id': appeal['doc_id'], 'sentence_ids': appeal['sentence_ids'],
        'source_hash': appeal['source_hash'],
        'private_text_sha256': hashlib.sha256(_json({key: appeal[key] for key in (
            'claim_facet', 'contradiction_explanation', 'plausible_veto_reason')})).hexdigest()}
    response = row.get('response')
    keep['response'] = None if response is None else {
        'doc_id': response['doc_id'], 'decision': response['decision'],
        'sentence_ids': response['sentence_ids'], 'reason_code': response['reason_code'],
        'private_explanation_sha256': hashlib.sha256(response['explanation'].encode()).hexdigest()}
    return keep


def publish(capture_extracted, audit_extracted, capture_archive, audit_archive, destination, stem):
    capture_extracted, audit_extracted, capture_archive, audit_archive, destination = map(
        Path, (capture_extracted, audit_extracted, capture_archive, audit_archive, destination))
    evidence = capture_extracted / 'evidence'
    replay = evidence / 'replay'
    audit_evidence = audit_extracted / 'evidence'
    audit = audit_evidence / 'audit'
    manifest = json.loads((replay / 'manifest.json').read_text(encoding='utf-8'))
    summary = json.loads((audit / 'summary.json').read_text(encoding='utf-8'))
    audit_manifest = json.loads((audit / 'audit-manifest.json').read_text(encoding='utf-8'))
    raw_hashes = json.loads((audit / 'raw-sha256.json').read_text(encoding='utf-8'))
    ready = json.loads((evidence / 'contracts' / 'manifest.json').read_text(encoding='utf-8'))
    audit_ready = json.loads((audit_evidence / 'contracts' / 'manifest.json').read_text(encoding='utf-8'))
    decoder = json.loads((evidence / 'decoder-audit.json').read_text(encoding='utf-8'))
    state = json.loads((replay / 'driver-state.json').read_text(encoding='utf-8'))
    schedule = manifest['schedule']
    scored = sorted((audit / 'scored').glob('*.json'))
    results = sorted((replay / 'results').glob('*.json'))
    if (manifest['source'] != ready.get('source') or ready.get('status') != 'passed' or
            summary.get('capture_source') != manifest['source'] or
            summary.get('audit_source') != audit_ready.get('source') or
            audit_ready.get('status') != 'passed' or
            audit_manifest.get('audit_source') != audit_ready.get('source') or
            audit_manifest.get('capture_source') != manifest['source'] or
            audit_manifest.get('scored_count') != 192 or
            not audit_manifest.get('gold_loaded_after_raw_validation') or
            decoder.get('source') != manifest['source'] or decoder.get('status') != 'passed' or
            len(decoder.get('fixtures', [])) != 4 or
            summary.get('capture_freeze_hash') != manifest['hash'] or
            audit_manifest.get('capture_freeze_hash') != manifest['hash'] or
            summary.get('scheduled') != 192 or summary.get('completed') != 192 or
            state.get('completed_results') != 192 or
            len(schedule) != 192 or len(scored) != 192 or len(results) != 192 or
            manifest['config']['stage'] != 'development_contested_veto_replay' or
            manifest['config']['confirmation_eligible']):
        raise ValueError('incomplete or inconsistent hosted replay')
    scheduled_ids = {case['run_id'] for case in schedule}
    if len(scheduled_ids) != 192 or {path.stem for path in scored} != scheduled_ids or \
            {path.stem for path in results} != scheduled_ids:
        raise ValueError('replay run IDs do not match frozen schedule')
    if set(raw_hashes) != {path.name for path in results} or any(
            _sha(path) != raw_hashes[path.name] for path in results):
        raise ValueError('private raw result hash mismatch')
    canonical_hash = hashlib.sha256(json.dumps(raw_hashes, sort_keys=True, ensure_ascii=False,
                                              separators=(',', ':')).encode()).hexdigest()
    if (summary.get('raw_results_hash') != canonical_hash or
            audit_manifest.get('raw_results_hash') != canonical_hash):
        raise ValueError('audit raw-result manifest mismatch')
    destination.mkdir(parents=True, exist_ok=True)
    archive = destination / (stem + '-numerical.zip')
    receipt_path = destination / (stem + '-receipt.json')
    if archive.exists() or receipt_path.exists():
        raise FileExistsError('refusing to replace replay evidence')
    entries = {
        'replay/manifest.json': (replay / 'manifest.json').read_bytes(),
        'audit/summary.json': (audit / 'summary.json').read_bytes(),
        'audit/audit-manifest.json': (audit / 'audit-manifest.json').read_bytes(),
        'audit/raw-sha256.json': (audit / 'raw-sha256.json').read_bytes(),
        'replay/model-runtime.json': (replay / 'model-runtime.json').read_bytes(),
        'replay/driver-state.json': (replay / 'driver-state.json').read_bytes(),
        'contracts/manifest.json': (evidence / 'contracts' / 'manifest.json').read_bytes(),
        'contracts/tests.xml': (evidence / 'contracts' / 'tests.xml').read_bytes(),
        'audit-contracts/manifest.json': (audit_evidence / 'contracts' / 'manifest.json').read_bytes(),
        'audit-contracts/tests.xml': (audit_evidence / 'contracts' / 'tests.xml').read_bytes(),
        'decoder-audit.json': (evidence / 'decoder-audit.json').read_bytes(),
        'bootstrap-commands.json': (evidence / 'bootstrap-commands.json').read_bytes(),
        'gpu-gate.txt': (evidence / 'gpu-gate.txt').read_bytes(),
        'README.txt': ("Numerical projection of a complete private Colab SciFact train replay. "
                       "Prompts, claims, source abstracts, generated explanations and full "
                       "errors remain private. Failed and inactive episodes remain in the "
                       "192-case schedule. This is neither end-to-end nor held-out.\n").encode(),
    }
    for path in scored:
        row = json.loads(path.read_text(encoding='utf-8'))
        if row['run_id'] != path.stem or row['freeze_hash'] != manifest['hash']:
            raise ValueError('scored row has wrong identity or freeze')
        entries['numerical/' + path.name] = _json(_projection(row))
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED) as package:
        for name, data in sorted(entries.items()):
            item = zipfile.ZipInfo(name, date_time=(2026, 11, 28, 0, 0, 0))
            item.compress_type = zipfile.ZIP_DEFLATED
            package.writestr(item, data)
    xml = ET.fromstring((evidence / 'contracts' / 'tests.xml').read_text(encoding='utf-8'))
    receipt = {'source': manifest['source'], 'freeze_hash': manifest['hash'],
               'stage': manifest['config']['stage'], 'scheduled': 192, 'completed': 192,
               'capture_source': manifest['source'], 'audit_source': audit_ready['source'],
               'raw_private_bytes': capture_archive.stat().st_size,
               'raw_private_sha256': _sha(capture_archive),
               'audit_private_bytes': audit_archive.stat().st_size,
               'audit_private_sha256': _sha(audit_archive),
               'raw_private_distribution': 'author workspace and private executed Colab notebook',
               'public_numerical_bytes': archive.stat().st_size,
               'public_numerical_sha256': _sha(archive),
               'capture_tests': [node.attrib for node in xml.iter('testsuite')],
               'audit_tests': [node.attrib for node in ET.fromstring(
                   (audit_evidence / 'contracts' / 'tests.xml').read_text(encoding='utf-8')).iter('testsuite')],
               'decoder_fixtures': len(decoder['fixtures']),
               'inactive_repeat_normalizations': summary['inactive_repeat_normalizations'],
               'raw_results_hash': canonical_hash,
               'summary_groups': summary['groups'],
               'scope': summary['inference_status']}
    receipt_path.write_bytes(_json(receipt))
    return receipt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture-extracted', required=True)
    parser.add_argument('--audit-extracted', required=True)
    parser.add_argument('--capture-archive', required=True)
    parser.add_argument('--audit-archive', required=True)
    parser.add_argument('--destination', required=True)
    parser.add_argument('--stem', required=True)
    args = parser.parse_args()
    print(json.dumps(publish(args.capture_extracted, args.audit_extracted,
                             args.capture_archive, args.audit_archive,
                             args.destination, args.stem), indent=2))


if __name__ == '__main__':
    main()
